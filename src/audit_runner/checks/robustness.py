"""Robustness checks: how much does performance drop when inputs are disturbed?

Two disturbances are applied to the evaluation rows:

    Gaussian noise    random noise added to every numeric feature, sized as a
                      multiple of that feature's standard deviation
    missing values    a random share of all feature cells blanked out

Each is repeated several times and averaged. The check reports the drop in the
chosen metric (macro F1 by default) compared with the undisturbed rows.

LIMITATIONS: these are simple synthetic disturbances. Noise can produce values
that could not occur (a negative age, a non-integer number of dependents), and
it is not an adversarial attack. The checks say nothing about cybersecurity.
Thresholds are configurable heuristics, not legal limits.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import AuditConfig
from ..data import AuditDataset, binarise
from ..requirement_refs import ROBUSTNESS
from ..result import NEEDS_REVIEW, CheckResult, status_from_threshold
from .accuracy import METRICS


def _score(model, X: pd.DataFrame, y_true: np.ndarray, data: AuditDataset, metric_fn) -> float:
    """Predict on X and score against the true labels."""
    y_pred = binarise(model.predict(X), data.positive_label)
    return float(metric_fn(y_true, y_pred))


def add_gaussian_noise(
    X: pd.DataFrame, level: float, rng: np.random.Generator
) -> pd.DataFrame:
    """Return a copy of X with noise added to every numeric column.

    The noise for each column has standard deviation `level` times that
    column's own standard deviation, so a level of 0.5 means "half a standard
    deviation of jitter" whatever the column's units are.
    """
    numeric_cols = X.select_dtypes(include="number").columns
    noisy = X.copy()   # never change the caller's table
    values = X[numeric_cols].to_numpy(dtype=float)
    # values.std(axis=0) is one standard deviation per column. numpy
    # "broadcasts" that row of numbers across all rows of the noise matrix.
    noise = rng.normal(0.0, 1.0, size=values.shape) * values.std(axis=0) * level
    noisy[numeric_cols] = values + noise
    return noisy


def blank_random_cells(
    X: pd.DataFrame, fraction: float, rng: np.random.Generator
) -> pd.DataFrame:
    """Return a copy of X with about `fraction` of all cells set to missing."""
    mask = rng.random(X.shape) < fraction    # True marks a cell to blank out
    # .mask() replaces cells where the condition is True with NaN.
    return X.mask(mask)


def check_noise_robustness(
    model, data: AuditDataset, config: AuditConfig
) -> CheckResult:
    """Drop in the metric when Gaussian noise is added to numeric features."""
    metric_fn = METRICS[config.robustness_metric]
    y_true = binarise(data.y, data.positive_label)
    baseline = _score(model, data.X, y_true, data, metric_fn)
    rng = np.random.default_rng(config.random_state)

    by_level = []
    for level in config.noise_levels:
        scores = [
            _score(model, add_gaussian_noise(data.X, level, rng), y_true, data, metric_fn)
            for _ in range(config.n_robustness_repeats)
        ]   # a list comprehension: builds the list of repeat scores in one expression
        by_level.append(
            {
                "level": level,
                "mean_score": float(np.mean(scores)),
                "std_score": float(np.std(scores)),
                "drop": baseline - float(np.mean(scores)),
            }
        )

    # next(...) returns the first entry that matches the reference level.
    reference = next(
        row for row in by_level if row["level"] == config.reference_noise_level
    )
    value = reference["drop"]

    return CheckResult(
        check_id="ROB-01",
        requirement_ref=ROBUSTNESS,
        name="Robustness to Gaussian noise on numeric features",
        metric=f"{config.robustness_metric}_drop_at_noise_{config.reference_noise_level}",
        value=value,
        threshold=config.max_performance_drop,
        status=status_from_threshold(
            value, config.max_performance_drop, higher_is_better=False
        ),
        evidence={
            "dataset": data.name,
            "metric": config.robustness_metric,
            "baseline_score": baseline,
            "reference_level": config.reference_noise_level,
            "n_repeats": config.n_robustness_repeats,
            "numeric_features": list(data.X.select_dtypes(include="number").columns),
            "by_level": by_level,
        },
        notes=(
            "Noise level is a multiple of each numeric feature's standard "
            "deviation. A negative drop means the score went up slightly, which "
            "is noise. Synthetic disturbance only; not an adversarial test. The "
            "threshold is a configurable heuristic."
        ),
    )


def check_missing_value_robustness(
    model, data: AuditDataset, config: AuditConfig
) -> CheckResult:
    """Drop in the metric when a random share of feature cells is missing.

    If the model cannot predict at all on rows with missing cells, the drop
    is not measurable: the check returns needs_review with evidence
    measurable = False and the error message.
    """
    metric_fn = METRICS[config.robustness_metric]
    y_true = binarise(data.y, data.positive_label)
    baseline = _score(model, data.X, y_true, data, metric_fn)
    rng = np.random.default_rng(config.random_state)
    metric_name = (
        f"{config.robustness_metric}_drop_at_missing_{config.reference_missing_fraction}"
    )
    evidence = {
        "dataset": data.name,
        "metric": config.robustness_metric,
        "baseline_score": baseline,
        "reference_fraction": config.reference_missing_fraction,
        "n_repeats": config.n_robustness_repeats,
    }

    by_level = []
    try:
        for fraction in config.missing_fractions:
            scores = [
                _score(
                    model, blank_random_cells(data.X, fraction, rng), y_true, data, metric_fn
                )
                for _ in range(config.n_robustness_repeats)
            ]
            by_level.append(
                {
                    "level": fraction,
                    "mean_score": float(np.mean(scores)),
                    "std_score": float(np.std(scores)),
                    "drop": baseline - float(np.mean(scores)),
                }
            )
    except Exception as error:   # noqa: BLE001 - any failure to predict is recorded
        evidence["measurable"] = False
        evidence["error_type"] = type(error).__name__
        evidence["error_message"] = str(error)[:300]   # [:300] keeps the first 300 characters
        return CheckResult(
            check_id="ROB-02",
            requirement_ref=ROBUSTNESS,
            name="Robustness to missing input values",
            metric=metric_name,
            value=None,
            threshold=config.max_performance_drop,
            # Not a fail: the drop could not be measured at all. Whether
            # refusing incomplete input is acceptable depends on how the
            # deployed service handles the error, which a person must review.
            status=NEEDS_REVIEW,
            evidence=evidence,
            notes=(
                "Not measurable: the model raised an error instead of "
                "predicting when input cells were missing, because the "
                "pipeline has no step that handles missing values. Whether "
                "that is acceptable depends on how the deployed service "
                "handles the error (for example rejecting incomplete "
                "applications for manual processing), which needs review."
            ),
        )

    reference = next(
        row for row in by_level if row["level"] == config.reference_missing_fraction
    )
    evidence["by_level"] = by_level
    return CheckResult(
        check_id="ROB-02",
        requirement_ref=ROBUSTNESS,
        name="Robustness to missing input values",
        metric=metric_name,
        value=reference["drop"],
        threshold=config.max_performance_drop,
        status=status_from_threshold(
            reference["drop"], config.max_performance_drop, higher_is_better=False
        ),
        evidence=evidence,
        notes=(
            "Cells are blanked completely at random across all features. Real "
            "missing data is rarely random, so this is a lower bound on the "
            "problem. The threshold is a configurable heuristic."
        ),
    )
