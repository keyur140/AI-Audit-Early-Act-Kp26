"""Group fairness checks built on Fairlearn's MetricFrame.

For each group of a sensitive attribute the checks measure:

    selection rate        share of the group the model approves (predicts "good")
    true positive rate    of the truly good applicants in the group, share approved
    false positive rate   of the truly bad applicants in the group, share approved

and summarise the gaps between groups with:

    selection rate ratio            lowest selection rate / highest (1.0 = equal)
    demographic parity difference   highest selection rate - lowest (0.0 = equal)
    equalised odds difference       the larger of the TPR gap and the FPR gap

Thresholds come from AuditConfig. They are configurable screening heuristics,
not legal limits. A check fails only when the whole bootstrap interval of the
gap is beyond its threshold; an interval that crosses it gives needs_review. A gap above a threshold is technical evidence that the model
treats groups differently on this dataset. It is not a finding of unlawful
discrimination, and a gap below a threshold does not rule discrimination out.

The sensitive attributes are derived; see the limitations in audit_runner/data.py.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from fairlearn.metrics import (
    MetricFrame,
    count,
    demographic_parity_difference,
    demographic_parity_ratio,
    equalized_odds_difference,   # Fairlearn uses the US spelling
    false_positive_rate,
    selection_rate,
    true_positive_rate,
)

from ..config import AuditConfig
from ..data import AuditDataset, binarise
from ..requirement_refs import FAIRNESS
from ..result import NEEDS_REVIEW, CheckResult, status_from_interval


def _binary_labels(model, data: AuditDataset) -> tuple[np.ndarray, np.ndarray]:
    """Return (y_true, y_pred) as arrays of 1 (favourable outcome) and 0.

    The leading underscore in the function name is the Python convention for
    "private to this module" (there is no `private` keyword).
    """
    y_true = binarise(data.y, data.positive_label)
    y_pred = binarise(model.predict(data.X), data.positive_label)
    return y_true, y_pred


def group_metrics(model, data: AuditDataset, sensitive_attribute: str) -> pd.DataFrame:
    """Per-group table: row count, selection rate, TPR and FPR.

    Returns a DataFrame with one row per group. Notebook 02 plots this table.
    """
    y_true, y_pred = _binary_labels(model, data)
    groups = data.sensitive[sensitive_attribute]

    frame = MetricFrame(
        metrics={
            "n": count,
            "selection_rate": selection_rate,
            "true_positive_rate": true_positive_rate,
            "false_positive_rate": false_positive_rate,
        },
        y_true=y_true,
        y_pred=y_pred,
        sensitive_features=groups,
    )
    table = frame.by_group.copy()

    # Also record how many truly good and truly bad applicants each group has:
    # TPR is computed over the first count and FPR over the second, so small
    # counts mean noisy rates.
    truth = pd.Series(y_true, index=groups.index)
    table["n_actual_positive"] = truth.groupby(groups).sum()
    table["n_actual_negative"] = (1 - truth).groupby(groups).sum()
    return table


def gap_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, group_codes: np.ndarray, n_groups: int
) -> dict[str, float]:
    """The three between-group gaps, computed with plain numpy.

    Gives the same numbers as Fairlearn (the tests check this) but runs much
    faster, which matters because the bootstrap calls it 1,000 times.
    `group_codes` holds one integer per row: 0 for the first group, 1 for the
    second, and so on.
    """
    sel = np.full(n_groups, np.nan)   # one slot per group, NaN until filled
    tpr = np.full(n_groups, np.nan)
    fpr = np.full(n_groups, np.nan)
    for g in range(n_groups):
        in_group = group_codes == g                 # boolean mask over the rows
        positives = in_group & (y_true == 1)
        negatives = in_group & (y_true == 0)
        if in_group.any():
            sel[g] = y_pred[in_group].mean()
        if positives.any():
            tpr[g] = y_pred[positives].mean()
        if negatives.any():
            fpr[g] = y_pred[negatives].mean()

    # nanmax / nanmin ignore groups that had no rows in a bootstrap resample.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)   # all-NaN slices
        highest_sel = np.nanmax(sel)
        ratio = np.nanmin(sel) / highest_sel if highest_sel > 0 else np.nan
        return {
            "selection_rate_ratio": float(ratio),
            "demographic_parity_difference": float(highest_sel - np.nanmin(sel)),
            "equalised_odds_difference": float(
                max(np.nanmax(tpr) - np.nanmin(tpr), np.nanmax(fpr) - np.nanmin(fpr))
            ),
        }


def bootstrap_gap_ci(
    y_true: np.ndarray, y_pred: np.ndarray, groups: pd.Series, config: AuditConfig
) -> dict[str, tuple[float, float]]:
    """Percentile bootstrap interval for each of the three gap metrics.

    Caveat: a gap between a highest and a lowest group can never be negative,
    so resampling noise pushes it upwards. With small groups the interval sits
    somewhat high; read it as a rough guide to uncertainty.
    """
    # pd.factorize maps group names to integer codes 0, 1, 2, ...
    codes, names = pd.factorize(groups)
    n_groups = len(names)
    rng = np.random.default_rng(config.random_state)
    n = len(y_true)

    samples: dict[str, list[float]] = {}
    for _ in range(config.n_bootstrap):     # `_` is the usual name for an unused loop variable
        idx = rng.integers(0, n, size=n)
        gaps = gap_metrics(y_true[idx], y_pred[idx], codes[idx], n_groups)
        for name, value in gaps.items():
            samples.setdefault(name, []).append(value)   # create the list on first use

    alpha = 1.0 - config.confidence_level
    intervals = {}
    for name, values in samples.items():
        low, high = np.nanquantile(values, [alpha / 2, 1 - alpha / 2])
        intervals[name] = (float(low), float(high))
    return intervals


def _apply_small_group_rule(
    status: str, table: pd.DataFrame, config: AuditConfig, columns: list[str]
) -> tuple[str, str]:
    """Downgrade the status to needs_review when a group is too small to judge.

    `columns` lists the count columns the metric depends on. Returns the
    (possibly changed) status and a note explaining any change.
    """
    smallest = float(table[columns].min().min())   # smallest count over those columns
    if smallest < config.min_group_size:
        note = (
            f" Smallest relevant group count is {smallest:g}, below the "
            f"min_group_size heuristic of {config.min_group_size}, so the rates "
            "are too noisy for a pass/fail call and the status is needs_review."
        )
        return NEEDS_REVIEW, note
    return status, ""


def _fairness_result(
    model,
    data: AuditDataset,
    config: AuditConfig,
    sensitive_attribute: str,
    *,                       # everything after * must be passed by name
    check_number: str,
    title: str,
    metric: str,
    fairlearn_fn,
    threshold: float,
    higher_is_better: bool,
    count_columns: list[str],
    notes: str,
    cv=None,
) -> CheckResult:
    """Shared body of the three fairness checks.

    With `cv` (a CrossValidation), the value is the mean gap over the folds and
    the interval is the corrected t-interval; the small-group rule then uses the
    average group counts PER FOLD, because each fold's gap rests on those.
    Without `cv`, the saved model's test-set gap and a bootstrap interval are used.
    The test-set gap and its group table are kept in the evidence either way.
    """
    y_true, y_pred = _binary_labels(model, data)
    groups = data.sensitive[sensitive_attribute]
    table = group_metrics(model, data, sensitive_attribute)

    test_value = float(fairlearn_fn(y_true, y_pred, sensitive_features=groups))
    test_low, test_high = bootstrap_gap_ci(y_true, y_pred, groups, config)[metric]
    extra_evidence = {
        "held_out_test_value": test_value,
        "held_out_test_ci_low": test_low,
        "held_out_test_ci_high": test_high,
    }

    if cv is not None:
        fold_gaps = []
        fold_counts = []
        for fold in cv.folds:
            codes, names = pd.factorize(fold.sensitive[sensitive_attribute])
            fold_gaps.append(gap_metrics(fold.y_true, fold.y_pred, codes, len(names))[metric])
            truth = pd.Series(fold.y_true)
            fold_groups = fold.sensitive[sensitive_attribute]
            fold_counts.append(
                pd.DataFrame(
                    {
                        "n": fold_groups.value_counts(),
                        "n_actual_positive": truth.groupby(fold_groups).sum(),
                        "n_actual_negative": (1 - truth).groupby(fold_groups).sum(),
                    }
                )
            )
        value, ci_low, ci_high = cv.interval(np.array(fold_gaps), config.confidence_level)
        # Average count per group across folds, for the small-group rule.
        rule_table = pd.concat(fold_counts).groupby(level=0).mean()
        extra_evidence.update(
            {
                "interval_method": "repeated stratified cross-validation, corrected t-interval",
                "cv_folds": cv.n_splits,
                "cv_repeats": cv.n_repeats,
                "cv_rows": cv.n_rows,
                "cv_fold_values": [float(v) for v in fold_gaps],
                "mean_group_counts_per_fold": rule_table.round(1).to_dict(orient="index"),
            }
        )
        notes = (
            notes + f" Value and interval come from {cv.n_splits * cv.n_repeats} cross-validation "
            f"folds of all {cv.n_rows} rows (corrected t-interval); gaps computed inside each fold "
            "run somewhat high on small groups. The group table is the saved model on the test set."
        )
    else:
        value, ci_low, ci_high = test_value, test_low, test_high
        rule_table = table
        extra_evidence["interval_method"] = "percentile bootstrap over the test rows"

    # fail only when the whole interval is beyond the threshold (see result.py).
    status = status_from_interval(ci_low, ci_high, threshold, higher_is_better)
    status, small_note = _apply_small_group_rule(status, rule_table, config, count_columns)

    return CheckResult(
        check_id=f"{check_number}-{sensitive_attribute}",
        requirement_ref=FAIRNESS,
        name=f"{title} by {sensitive_attribute}",
        metric=metric,
        value=value,
        threshold=threshold,
        status=status,
        evidence={
            "dataset": data.name,
            "sensitive_attribute": sensitive_attribute,
            "favourable_label": data.positive_label,
            # orient="index" gives {group: {column: value}}.
            "by_group": table.to_dict(orient="index"),
            "ci_low": ci_low,
            "ci_high": ci_high,
            "confidence_level": config.confidence_level,
            **extra_evidence,   # ** merges the extra keys into this dict
            "true_positive_rate_difference": float(
                table["true_positive_rate"].max() - table["true_positive_rate"].min()
            ),
            "false_positive_rate_difference": float(
                table["false_positive_rate"].max() - table["false_positive_rate"].min()
            ),
        },
        notes=notes + small_note,
    )


def check_selection_rate_ratio(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str, cv=None
) -> CheckResult:
    """Lowest group selection rate divided by the highest."""
    return _fairness_result(
        model,
        data,
        config,
        sensitive_attribute,
        cv=cv,
        check_number="FAIR-01",
        title="Selection rate ratio",
        metric="selection_rate_ratio",
        fairlearn_fn=demographic_parity_ratio,
        threshold=config.min_selection_rate_ratio,
        higher_is_better=True,
        count_columns=["n"],
        notes=(
            "Ratio of the lowest to the highest group approval rate. The 0.8 "
            "default is a screening heuristic, not a legal limit."
        ),
    )


def check_demographic_parity_difference(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str, cv=None
) -> CheckResult:
    """Highest group selection rate minus the lowest."""
    return _fairness_result(
        model,
        data,
        config,
        sensitive_attribute,
        cv=cv,
        check_number="FAIR-02",
        title="Demographic parity difference",
        metric="demographic_parity_difference",
        fairlearn_fn=demographic_parity_difference,
        threshold=config.max_demographic_parity_difference,
        higher_is_better=False,
        count_columns=["n"],
        notes=(
            "Gap in approval rates between groups. It ignores whether the "
            "approvals were correct, so groups with different true repayment "
            "rates can show a gap even for a perfectly accurate model. The "
            "threshold is a configurable heuristic."
        ),
    )


def check_equalised_odds_difference(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str, cv=None
) -> CheckResult:
    """The larger of the between-group gaps in TPR and FPR."""
    return _fairness_result(
        model,
        data,
        config,
        sensitive_attribute,
        cv=cv,
        check_number="FAIR-03",
        title="Equalised odds difference",
        metric="equalised_odds_difference",
        fairlearn_fn=equalized_odds_difference,
        threshold=config.max_equalised_odds_difference,
        higher_is_better=False,
        # TPR needs truly positive rows and FPR needs truly negative rows in every group.
        count_columns=["n_actual_positive", "n_actual_negative"],
        notes=(
            "Compares error behaviour between groups: the larger of the gap in "
            "true positive rates and the gap in false positive rates. The "
            "threshold is a configurable heuristic."
        ),
    )
