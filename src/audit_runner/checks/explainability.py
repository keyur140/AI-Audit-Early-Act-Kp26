"""Explainability check using SHAP.

SHAP gives each feature a contribution to one prediction: positive values push
the prediction towards the favourable outcome, negative values away from it.

This module produces three things:

    global importance   mean absolute SHAP value per feature over many rows
    local cases         the top contributions for a few individual applicants
    stability           how much the importance ranking changes when SHAP is
                        rerun with a different background (reference) sample

How it works with the pipelines from notebook 01: the pipeline one-hot encodes
categorical columns, so the model sees about 60 columns. SHAP is computed on
those, and the values of all one-hot columns that came from the same original
column are summed, giving one value per original feature.

LIMITATIONS:
- Works for pipelines with a "pre" (ColumnTransformer) step and a "clf" step
  that is a linear model or a tree ensemble. Anything else returns needs_review.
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

from ..config import AuditConfig
from ..data import AuditDataset
from ..requirement_refs import EXPLAINABILITY
from ..result import NEEDS_REVIEW, CheckResult, status_from_threshold


def _dense(matrix) -> np.ndarray:
    """One-hot encoders return a sparse matrix; SHAP wants an ordinary array."""
    if scipy.sparse.issparse(matrix):
        return matrix.toarray()
    return np.asarray(matrix)


def original_feature_for_each_column(preprocessor) -> list[str]:
    """For every column the model sees, name the original column it came from.

    Example: the encoded columns "housing_own", "housing_rent" and
    "housing_for free" all map back to "housing".
    """
    mapping: list[str] = []
    # transformers_ holds (name, fitted transformer, columns) for each branch.
    for name, transformer, columns in preprocessor.transformers_:
        if name == "remainder" or transformer == "drop":
            continue
        if hasattr(transformer, "categories_"):
            # A one-hot encoder: one output column per category of each input column.
            for column, categories in zip(columns, transformer.categories_):
                mapping.extend([column] * len(categories))
        else:
            # A scaler or similar: one output column per input column.
            mapping.extend(list(columns))
    return mapping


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
        NotImplementedError: if the model type is not supported.
    """
    try:
        preprocessor = model.named_steps["pre"]
        classifier = model.named_steps["clf"]
    except (AttributeError, KeyError) as error:
        raise NotImplementedError(
            "Expected a scikit-learn Pipeline with steps 'pre' and 'clf'."
        ) from error

    X_encoded = _dense(preprocessor.transform(X))
    background_encoded = _dense(preprocessor.transform(background))
    positive_index = list(classifier.classes_).index(positive_label)

    if hasattr(classifier, "coef_"):
        # Linear model: exact SHAP values in log-odds units, for classes_[1].
        explainer = shap.LinearExplainer(classifier, background_encoded)
        values = np.asarray(explainer.shap_values(X_encoded))
        if positive_index == 0:
            values = -values   # flip the sign so positive still means "towards favourable"
    elif hasattr(classifier, "estimators_"):
        # Tree ensemble: SHAP values in probability units.
        explainer = shap.TreeExplainer(
            classifier,
            data=background_encoded,
            feature_perturbation="interventional",
            model_output="probability",
        )
        values = explainer.shap_values(X_encoded, check_additivity=False)
        # Depending on the SHAP version this is a list (one array per class)
        # or one array with a last axis for the class.
        if isinstance(values, list):
            values = values[positive_index]
        else:
            values = np.asarray(values)
            if values.ndim == 3:
                values = values[:, :, positive_index]
    else:
        raise NotImplementedError(
            f"No SHAP explainer configured for {type(classifier).__name__}."
        )

    # Sum the one-hot columns that belong to the same original feature.
    mapping = original_feature_for_each_column(preprocessor)
    encoded = pd.DataFrame(values, index=X.index)
    # .T swaps rows and columns, so groupby can group the (former) columns by name.
    by_feature = encoded.T.groupby(mapping, sort=False).sum().T
    return by_feature[list(X.columns)]   # same column order as the input table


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
