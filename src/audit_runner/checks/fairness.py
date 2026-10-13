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
not legal limits. A gap above a threshold is technical evidence that the model
treats groups differently on this dataset. It is not a finding of unlawful
discrimination, and a gap below a threshold does not rule discrimination out.

The sensitive attributes are derived; see the limitations in audit_runner/data.py.
"""

from __future__ import annotations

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
from ..data import AuditDataset
from ..requirement_refs import FAIRNESS
from ..result import NEEDS_REVIEW, CheckResult, status_from_threshold


def _binary_labels(model, data: AuditDataset) -> tuple[np.ndarray, np.ndarray]:
    """Return (y_true, y_pred) as arrays of 1 (favourable outcome) and 0.

    The leading underscore in the function name is the Python convention for
    "private to this module" (there is no `private` keyword).
    """
    y_true = (data.y.astype(str) == data.positive_label).to_numpy().astype(int)
    y_pred = (
        np.asarray(model.predict(data.X)).astype(str) == data.positive_label
    ).astype(int)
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


def _common_evidence(
    table: pd.DataFrame, data: AuditDataset, sensitive_attribute: str
) -> dict:
    """Evidence shared by all three fairness checks."""
    return {
        "dataset": data.name,
        "sensitive_attribute": sensitive_attribute,
        "favourable_label": data.positive_label,
        # orient="index" gives {group: {column: value}}.
        "by_group": table.to_dict(orient="index"),
    }


def _apply_small_group_rule(
    status: str, table: pd.DataFrame, config: AuditConfig, columns: list[str]
) -> tuple[str, str]:
    """Downgrade the status to needs_review when a group is too small to judge.

    `columns` lists the count columns the metric depends on. Returns the
    (possibly changed) status and a note explaining any change.
    """
    smallest = int(table[columns].min().min())   # smallest count over those columns
    if smallest < config.min_group_size:
        note = (
            f" Smallest relevant group count is {smallest}, below the "
            f"min_group_size heuristic of {config.min_group_size}, so the rates "
            "are too noisy for a pass/fail call and the status is needs_review."
        )
        return NEEDS_REVIEW, note
    return status, ""


def check_selection_rate_ratio(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str
) -> CheckResult:
    """Lowest group selection rate divided by the highest."""
    y_true, y_pred = _binary_labels(model, data)
    groups = data.sensitive[sensitive_attribute]
    table = group_metrics(model, data, sensitive_attribute)

    value = float(
        demographic_parity_ratio(y_true, y_pred, sensitive_features=groups)
    )
    status = status_from_threshold(
        value, config.min_selection_rate_ratio, higher_is_better=True
    )
    status, small_note = _apply_small_group_rule(status, table, config, ["n"])

    return CheckResult(
        check_id=f"FAIR-01-{sensitive_attribute}",
        requirement_ref=FAIRNESS,
        name=f"Selection rate ratio by {sensitive_attribute}",
        metric="selection_rate_ratio",
        value=value,
        threshold=config.min_selection_rate_ratio,
        status=status,
        evidence=_common_evidence(table, data, sensitive_attribute),
        notes=(
            "Ratio of the lowest to the highest group approval rate. The 0.8 "
            "default is a screening heuristic, not a legal limit." + small_note
        ),
    )


def check_demographic_parity_difference(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str
) -> CheckResult:
    """Highest group selection rate minus the lowest."""
    y_true, y_pred = _binary_labels(model, data)
    groups = data.sensitive[sensitive_attribute]
    table = group_metrics(model, data, sensitive_attribute)

    value = float(
        demographic_parity_difference(y_true, y_pred, sensitive_features=groups)
    )
    status = status_from_threshold(
        value, config.max_demographic_parity_difference, higher_is_better=False
    )
    status, small_note = _apply_small_group_rule(status, table, config, ["n"])

    return CheckResult(
        check_id=f"FAIR-02-{sensitive_attribute}",
        requirement_ref=FAIRNESS,
        name=f"Demographic parity difference by {sensitive_attribute}",
        metric="demographic_parity_difference",
        value=value,
        threshold=config.max_demographic_parity_difference,
        status=status,
        evidence=_common_evidence(table, data, sensitive_attribute),
        notes=(
            "Gap in approval rates between groups. It ignores whether the "
            "approvals were correct, so groups with different true repayment "
            "rates can show a gap even for a perfectly accurate model. The "
            "threshold is a configurable heuristic." + small_note
        ),
    )


def check_equalised_odds_difference(
    model, data: AuditDataset, config: AuditConfig, sensitive_attribute: str
) -> CheckResult:
    """The larger of the between-group gaps in TPR and FPR."""
    y_true, y_pred = _binary_labels(model, data)
    groups = data.sensitive[sensitive_attribute]
    table = group_metrics(model, data, sensitive_attribute)

    value = float(
        equalized_odds_difference(y_true, y_pred, sensitive_features=groups)
    )
    status = status_from_threshold(
        value, config.max_equalised_odds_difference, higher_is_better=False
    )
    # TPR needs truly positive rows and FPR needs truly negative rows in every group.
    status, small_note = _apply_small_group_rule(
        status, table, config, ["n_actual_positive", "n_actual_negative"]
    )

    evidence = _common_evidence(table, data, sensitive_attribute)
    evidence["true_positive_rate_difference"] = float(
        table["true_positive_rate"].max() - table["true_positive_rate"].min()
    )
    evidence["false_positive_rate_difference"] = float(
        table["false_positive_rate"].max() - table["false_positive_rate"].min()
    )

    return CheckResult(
        check_id=f"FAIR-03-{sensitive_attribute}",
        requirement_ref=FAIRNESS,
        name=f"Equalised odds difference by {sensitive_attribute}",
        metric="equalised_odds_difference",
        value=value,
        threshold=config.max_equalised_odds_difference,
        status=status,
        evidence=evidence,
        notes=(
            "Compares error behaviour between groups: the larger of the gap in "
            "true positive rates and the gap in false positive rates. The "
            "threshold is a configurable heuristic." + small_note
        ),
    )
