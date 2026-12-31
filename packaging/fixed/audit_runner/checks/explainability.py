# Corrected copy for the PyPI package, from 0.1.3 on (ISSUES #32). It takes the place of
# src/audit_runner/checks/explainability.py, which made the frozen results and stays as it is.
# Changed: original_feature_for_each_column and the functions it uses, and shap_values_by_feature.
"""Explainability check using SHAP.

SHAP gives each feature a contribution to one prediction: positive values push
the prediction towards the favourable outcome, negative values away from it.

This module produces three things:

    global importance   mean absolute SHAP value per feature over many rows
    local cases         the top contributions for a few individual applicants
    stability           how much the importance ranking changes when SHAP is
                        rerun with a different background (reference) sample

How it works: the pipeline prepares the columns (one-hot encoding, scaling, filling
gaps), so the model can see more or fewer columns than the table has. SHAP is computed
on what the model sees, and the values of all columns that came from the same original
column are summed, giving one value per original feature. A column that the pipeline
leaves out gets 0, because the model never sees it.

LIMITATIONS:
- Works for pipelines with a "pre" step (usually a ColumnTransformer) and a "clf" step
  that is a linear model or a tree ensemble. Anything else returns needs_review.
- A step that mixes several columns into one, such as PCA, cannot be traced back to
  single features. That returns needs_review too, with the reason.
- A FunctionTransformer that does not name its outputs is taken to change each column
  on its own, as numpy.log1p does.
- Units differ between model types: log-odds for the linear model and
  probability for the tree ensemble. Compare rankings and shares, not raw values.
- SHAP describes what the model does, not what is true in the world. A feature
  with high importance is not shown to cause repayment or default.
- The stability threshold is a configurable heuristic, not a legal limit.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
import scipy.sparse
import shap
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder

from ..config import AuditConfig
from ..data import AuditDataset
from ..requirement_refs import EXPLAINABILITY
from ..result import NEEDS_REVIEW, CheckResult, status_from_threshold


def _dense(matrix) -> np.ndarray:
    """One-hot encoders return a sparse matrix; SHAP wants an ordinary array."""
    if scipy.sparse.issparse(matrix):
        return matrix.toarray()
    return np.asarray(matrix)


def _positions(columns, names: list) -> list[int]:
    """Turn a ColumnTransformer column choice into positions in `names`.

    A choice can be one name, a list of names, numbers, True/False values or a slice.
    """
    everything = pd.Series(range(len(names)), index=names)
    if isinstance(columns, slice):
        by_name = isinstance(columns.start, str) or isinstance(columns.stop, str)
        chosen = everything.loc[columns] if by_name else everything.iloc[columns]
        return chosen.tolist()
    if np.isscalar(columns):
        columns = [columns]
    columns = list(columns)
    if columns and isinstance(columns[0], str):
        return everything.loc[columns].tolist()
    return everything.iloc[columns].tolist()   # numbers, or one True/False per column


def _one_hot_sources(encoder: OneHotEncoder, sources: list[str]) -> list[str]:
    """One output per category, except dropped ones; rare categories can share one output."""
    rare = getattr(encoder, "infrequent_categories_", None)
    result: list[str] = []
    for i, source in enumerate(sources):
        n_outputs = len(encoder.categories_[i])
        if rare is not None and rare[i] is not None:
            n_outputs += 1 - len(rare[i])
        if encoder.drop_idx_ is not None and encoder.drop_idx_[i] is not None:
            n_outputs -= 1
        result.extend([source] * n_outputs)
    return result


def _sources_by_name(transformer, sources: list[str]) -> list[str]:
    """Trace the outputs of any other step by the names scikit-learn gives them."""
    kind = type(transformer).__name__
    if not hasattr(transformer, "get_feature_names_out"):
        if isinstance(transformer, FunctionTransformer):
            return sources
        raise NotImplementedError(f"The step {kind} does not name its output columns.")
    # Names the step knows its inputs by. Without any, "x0", "x1", ... stand in.
    inputs = list(getattr(transformer, "feature_names_in_", [f"x{i}" for i in range(len(sources))]))
    result = []
    for output in transformer.get_feature_names_out(inputs):
        found = [i for i, name in enumerate(inputs) if output == name]
        found = found or [
            i for i, name in enumerate(inputs)
            if output.startswith(f"{name}_") or output == f"missingindicator_{name}"
        ]
        if len(found) != 1:
            raise NotImplementedError(
                f"The output '{output}' of the step {kind} cannot be traced back to one input column."
            )
        result.append(sources[found[0]])
    return result


def _trace(transformer, sources: list[str]) -> list[str]:
    """For every output column of a fitted step, name the original column it came from.

    `sources` holds the original column behind each INPUT column of the step.
    """
    if isinstance(transformer, str):   # "drop" or "passthrough"
        return [] if transformer == "drop" else sources
    if isinstance(transformer, Pipeline):
        for _, step in transformer.steps:
            sources = sources if step is None else _trace(step, sources)
        return sources
    if isinstance(transformer, ColumnTransformer):
        names = list(getattr(transformer, "feature_names_in_", range(len(sources))))
        result = []
        # transformers_ holds (name, fitted transformer, columns) for each branch,
        # and the branch "remainder" for the columns that no other branch takes.
        for _, branch, columns in transformer.transformers_:
            result.extend(_trace(branch, [sources[i] for i in _positions(columns, names)]))
        return result
    if isinstance(transformer, OneHotEncoder):
        return _one_hot_sources(transformer, sources)
    return _sources_by_name(transformer, sources)


def original_feature_for_each_column(preprocessor, columns=None) -> list[str]:
    """For every column the model sees, name the original column it came from.

    Example: the encoded columns "housing_own", "housing_rent" and
    "housing_for free" all map back to "housing".

    Args:
        preprocessor: The fitted "pre" step.
        columns: Column names of the input table. Default: the names the step was fitted with.

    Raises:
        NotImplementedError: if a step mixes columns, so that they cannot be told apart.
    """
    return _trace(preprocessor, list(preprocessor.feature_names_in_ if columns is None else columns))


def shap_values_by_feature(
    model, X: pd.DataFrame, background: pd.DataFrame, positive_label: str
) -> pd.DataFrame:
    """SHAP values towards `positive_label`, one column per original feature.

    Args:
        model: Fitted pipeline with steps "pre" and "clf".
        X: Rows to explain.
        background: Reference rows. SHAP measures each contribution relative
            to the average prediction on these rows.
        positive_label: The favourable outcome.

    Raises:
        NotImplementedError: if the model type or a preparation step is not supported.
    """
    try:
        preprocessor = model.named_steps["pre"]
        classifier = model.named_steps["clf"]
    except (AttributeError, KeyError) as error:
        raise NotImplementedError(
            "Expected a scikit-learn Pipeline with steps 'pre' and 'clf'."
        ) from error

    mapping = original_feature_for_each_column(preprocessor, X.columns)
    X_encoded = _dense(preprocessor.transform(X))
    background_encoded = _dense(preprocessor.transform(background))
    if len(mapping) != X_encoded.shape[1]:
        raise NotImplementedError(
            f"The model sees {X_encoded.shape[1]} columns, but {len(mapping)} could be traced back."
        )
    positive_index = list(classifier.classes_).index(positive_label)

    if hasattr(classifier, "coef_"):
        # Linear model: exact SHAP values in log-odds units, for classes_[1].
        explainer = shap.LinearExplainer(classifier, background_encoded)
        values = np.asarray(explainer.shap_values(X_encoded))
        if positive_index == 0:
            values = -values   # flip the sign so positive still means "towards favourable"
    elif hasattr(classifier, "estimators_"):
        # Tree ensemble: SHAP values in probability units.
        try:
            explainer = shap.TreeExplainer(
                classifier,
                data=background_encoded,
                feature_perturbation="interventional",
                model_output="probability",
            )
        except Exception as error:   # SHAP has its own error type for models it cannot read
            raise NotImplementedError(
                f"SHAP cannot explain {type(classifier).__name__}: {error}"
            ) from error
        values = explainer.shap_values(X_encoded, check_additivity=False)
        # Depending on the SHAP version this is a list (one array per class)
        # or one array with a last axis for the class.
        if isinstance(values, list):
            values = values[positive_index]
        else:
            values = np.asarray(values)
            if values.ndim == 3:
                values = values[:, :, positive_index]
            elif positive_index == 0:
                values = -values   # one array for classes_[1], as with the linear model
    else:
        raise NotImplementedError(
            f"No SHAP explainer configured for {type(classifier).__name__}."
        )

    # Sum the columns that belong to the same original feature.
    encoded = pd.DataFrame(values, index=X.index)
    # .T swaps rows and columns, so groupby can group the (former) columns by name.
    by_feature = encoded.T.groupby(mapping, sort=False).sum().T
    # Same column order as the input table; 0 for a column the pipeline leaves out.
    return by_feature.reindex(columns=list(X.columns), fill_value=0.0)


def global_importance(shap_table: pd.DataFrame) -> pd.Series:
    """Mean absolute SHAP value per feature, largest first."""
    return shap_table.abs().mean().sort_values(ascending=False)


def _local_cases(
    model, X: pd.DataFrame, y: pd.Series, shap_table: pd.DataFrame, positive_label: str, top_k: int
) -> list[dict]:
    """Pick three applicants and list the top contributions for each."""
    classifier = model.named_steps["clf"]
    positive_index = list(classifier.classes_).index(positive_label)
    probability = model.predict_proba(X)[:, positive_index]
    predictions = model.predict(X)

    # argmax / argmin return the POSITION of the largest / smallest value.
    chosen = {
        "most confident approval": int(np.argmax(probability)),
        "most confident rejection": int(np.argmin(probability)),
        "most borderline": int(np.argmin(np.abs(probability - 0.5))),
    }

    cases = []
    for label, position in chosen.items():
        contributions = shap_table.iloc[position]   # .iloc selects by position
        top = contributions.abs().sort_values(ascending=False).head(top_k).index
        cases.append(
            {
                "case": label,
                "row_index": str(X.index[position]),
                "predicted_probability_favourable": float(probability[position]),
                "prediction": str(predictions[position]),
                "true_label": str(y.iloc[position]),
                "top_contributions": [
                    {
                        "feature": feature,
                        "feature_value": str(X.iloc[position][feature]),
                        "shap_value": float(contributions[feature]),
                    }
                    for feature in top
                ],
            }
        )
    return cases


def check_explainability(
    model, data: AuditDataset, config: AuditConfig, background: AuditDataset
) -> CheckResult:
    """Global importance, local cases and rerun stability of SHAP explanations.

    Args:
        model: Fitted pipeline.
        data: Rows to explain (a sample of config.shap_n_explain rows is used).
        config: Settings.
        background: Dataset the SHAP background samples are drawn from
            (normally the training set).

    The reported value is the LOWEST Spearman rank correlation between the
    global importance rankings of any two reruns. 1.0 means every rerun ranks
    the features identically.
    """
    n_explain = min(config.shap_n_explain, len(data.X))
    X_explain = data.X.sample(n=n_explain, random_state=config.random_state)
    y_explain = data.y.loc[X_explain.index]   # .loc selects by index label

    importances = []    # one importance Series per rerun
    first_table = None
    try:
        for rerun in range(config.shap_n_reruns):
            background_sample = background.X.sample(
                n=min(config.shap_background_size, len(background.X)),
                random_state=config.random_state + rerun,   # a different sample each rerun
            )
            table = shap_values_by_feature(
                model, X_explain, background_sample, data.positive_label
            )
            if first_table is None:
                first_table = table
            # Keep a fixed feature order so the reruns can be compared.
            importances.append(table.abs().mean()[list(data.X.columns)])
    except NotImplementedError as error:
        return CheckResult(
            check_id="EXP-01",
            requirement_ref=EXPLAINABILITY,
            name="Explanation stability (SHAP)",
            metric="min_spearman_rank_correlation_between_reruns",
            value=None,
            threshold=config.min_shap_rank_correlation,
            status=NEEDS_REVIEW,
            evidence={"dataset": data.name, "error_message": str(error)},
            notes="SHAP explanations could not be produced for this model type.",
        )

    # Compare every pair of reruns.
    correlations = []
    top_k_overlaps = []
    for first, second in combinations(importances, 2):   # all pairs, like a nested loop
        correlations.append(float(spearmanr(first, second).statistic))
        top_first = set(first.sort_values(ascending=False).head(config.shap_top_k).index)
        top_second = set(second.sort_values(ascending=False).head(config.shap_top_k).index)
        # Jaccard overlap: shared items / all items (1.0 = same top-k set).
        top_k_overlaps.append(len(top_first & top_second) / len(top_first | top_second))

    # With a single rerun there are no pairs to compare.
    value = min(correlations) if correlations else None
    status = (
        status_from_threshold(value, config.min_shap_rank_correlation, higher_is_better=True)
        if value is not None
        else NEEDS_REVIEW
    )

    importance = global_importance(first_table)
    shares = importance / importance.sum()

    return CheckResult(
        check_id="EXP-01",
        requirement_ref=EXPLAINABILITY,
        name="Explanation stability (SHAP)",
        metric="min_spearman_rank_correlation_between_reruns",
        value=value,
        threshold=config.min_shap_rank_correlation,
        status=status,
        evidence={
            "dataset": data.name,
            "n_rows_explained": n_explain,
            "background_size": min(config.shap_background_size, len(background.X)),
            "n_reruns": config.shap_n_reruns,
            "shap_units": (
                "log-odds" if hasattr(model.named_steps["clf"], "coef_") else "probability"
            ),
            "mean_spearman_rank_correlation": (
                float(np.mean(correlations)) if correlations else None
            ),
            "min_top_k_overlap": min(top_k_overlaps) if top_k_overlaps else None,
            "top_k": config.shap_top_k,
            "global_importance": importance.to_dict(),
            "global_importance_share": shares.to_dict(),
            "local_cases": _local_cases(
                model, X_explain, y_explain, first_table, data.positive_label, config.shap_top_k
            ),
        },
        notes=(
            "Stability is measured across reruns with different background "
            "samples from the training data. Global importance and local cases "
            "come from the first rerun. SHAP describes the model's behaviour, "
            "not real-world causes. The threshold is a configurable heuristic."
        ),
    )
