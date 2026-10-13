"""Accuracy check with bootstrap confidence intervals.

A single score on 200 test rows is a noisy estimate. The bootstrap shows how
noisy: it resamples the test rows with replacement many times, recomputes the
score each time, and reports the range that holds the middle 95% of the scores.

Thresholds come from AuditConfig and are configurable heuristics, not legal limits.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, recall_score

from ..config import AuditConfig
from ..data import AuditDataset
from ..requirement_refs import ACCURACY
from ..result import FAIL, NEEDS_REVIEW, PASS, CheckResult

# Labels are converted to 1 (positive / favourable) and 0 (negative) first, so
# every metric function below receives two arrays of 0s and 1s.
# A dict of functions: Python functions are objects and can be stored like any value.
# `lambda` defines a small anonymous function, like a Java lambda expression.
METRICS = {
    "accuracy": lambda y_true, y_pred: accuracy_score(y_true, y_pred),
    "macro_f1": lambda y_true, y_pred: f1_score(
        y_true, y_pred, average="macro", zero_division=0
    ),
    # Recall on the unfavourable class: of the truly "bad" cases, the share caught.
    "recall_negative_class": lambda y_true, y_pred: recall_score(
        y_true, y_pred, pos_label=0, zero_division=0
    ),
}


def bootstrap_ci(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    metric_fn,
    n_bootstrap: int,
    confidence_level: float,
    random_state: int,
) -> tuple[float, float]:
    """Percentile bootstrap confidence interval for metric_fn(y_true, y_pred)."""
    rng = np.random.default_rng(random_state)   # seeded random generator
    n = len(y_true)
    scores = np.empty(n_bootstrap)
    for i in range(n_bootstrap):
        # Draw n row positions with replacement: some rows repeat, some are left out.
        idx = rng.integers(0, n, size=n)
        scores[i] = metric_fn(y_true[idx], y_pred[idx])

    alpha = 1.0 - confidence_level              # 0.05 for a 95% interval
    low, high = np.quantile(scores, [alpha / 2, 1 - alpha / 2])
    return float(low), float(high)


def check_accuracy(
    model, data: AuditDataset, config: AuditConfig, metric: str = "macro_f1"
) -> CheckResult:
    """Score `model` on `data` with one metric and a bootstrap confidence interval.

    Status rule (a heuristic):
        fail          the score is below the threshold
        needs_review  the score meets the threshold but the lower end of the
                      confidence interval does not, so the evidence is inconclusive
        pass          the whole confidence interval is at or above the threshold
    """
    if metric not in METRICS:
        raise ValueError(f"Unknown metric {metric!r}. Choose from {sorted(METRICS)}")
    metric_fn = METRICS[metric]

    # Compare with the positive label to get True/False, then convert to 1/0.
    y_true = (data.y.astype(str) == data.positive_label).to_numpy().astype(int)
    y_pred = (
        np.asarray(model.predict(data.X)).astype(str) == data.positive_label
    ).astype(int)

    value = float(metric_fn(y_true, y_pred))
    ci_low, ci_high = bootstrap_ci(
        y_true,
        y_pred,
        metric_fn,
        config.n_bootstrap,
        config.confidence_level,
        config.random_state,
    )

    threshold = config.min_performance.get(metric)   # .get returns None if the key is missing
    if threshold is None:
        status = NEEDS_REVIEW
    elif value < threshold:
        status = FAIL
    elif ci_low < threshold:
        status = NEEDS_REVIEW
    else:
        status = PASS

    # What a model that always predicts the larger class would score on accuracy.
    majority_rate = float(max(y_true.mean(), 1 - y_true.mean()))

    return CheckResult(
        check_id=f"ACC-01-{metric}",
        requirement_ref=ACCURACY,
        name=f"Predictive performance ({metric})",
        metric=metric,
        value=value,
        threshold=threshold,
        status=status,
        evidence={
            "dataset": data.name,
            "n_rows": len(y_true),
            "ci_low": ci_low,
            "ci_high": ci_high,
            "confidence_level": config.confidence_level,
            "n_bootstrap": config.n_bootstrap,
            "majority_class_accuracy": majority_rate,
        },
        notes=(
            "Percentile bootstrap over the evaluation rows. The interval covers "
            "sampling noise in this dataset only, not changes in the population "
            "over time. The threshold is a configurable heuristic."
        ),
    )
