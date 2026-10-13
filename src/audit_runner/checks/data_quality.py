"""Data quality checks: missing values, duplicates, class balance, group representation.

These look only at the data, not at any model. Thresholds come from AuditConfig
and are configurable heuristics, not legal limits.
"""

from __future__ import annotations

from ..config import AuditConfig          # two dots = the parent package (audit_runner)
from ..data import AuditDataset
from ..requirement_refs import DATA_GOVERNANCE
from ..result import CheckResult, status_from_threshold


def check_missing_values(data: AuditDataset, config: AuditConfig) -> CheckResult:
    """Share of missing cells in the worst column."""
    # isna() marks missing cells as True; mean() of True/False gives the share of True.
    missing_by_column = data.X.isna().mean()
    worst_fraction = float(missing_by_column.max())
    columns_with_missing = missing_by_column[missing_by_column > 0]

    return CheckResult(
        check_id="DQ-01",
        requirement_ref=DATA_GOVERNANCE,
        name="Missing values",
        metric="max_missing_fraction_per_column",
        value=worst_fraction,
        threshold=config.max_missing_fraction,
        status=status_from_threshold(
            worst_fraction, config.max_missing_fraction, higher_is_better=False
        ),
        evidence={
            "dataset": data.name,
            "n_rows": len(data.X),
            "n_columns": data.X.shape[1],
            "total_missing_cells": int(data.X.isna().sum().sum()),
            "columns_with_missing": columns_with_missing.to_dict(),
        },
        notes=(
            "Counts only cells that are empty (NaN). Values that are present but "
            "mean 'unknown', such as a category called 'no known savings', are "
            "not counted and need a manual look."
        ),
    )


def check_duplicates(data: AuditDataset, config: AuditConfig) -> CheckResult:
    """Share of rows that are exact copies of an earlier row (features and label)."""
    # Put features and label in one table so a duplicate means "same in every column".
    table = data.X.assign(_label=data.y.astype(str))
    n_duplicates = int(table.duplicated().sum())
    fraction = n_duplicates / len(table)

    return CheckResult(
        check_id="DQ-02",
        requirement_ref=DATA_GOVERNANCE,
        name="Duplicate rows",
        metric="duplicate_row_fraction",
        value=fraction,
        threshold=config.max_duplicate_fraction,
        status=status_from_threshold(
            fraction, config.max_duplicate_fraction, higher_is_better=False
        ),
        evidence={
            "dataset": data.name,
            "n_rows": len(table),
            "n_duplicate_rows": n_duplicates,
        },
        notes=(
            "Exact duplicates only. Two different applicants can legitimately "
            "share every attribute, so duplicates are a prompt to investigate."
        ),
    )


def check_class_balance(data: AuditDataset, config: AuditConfig) -> CheckResult:
    """Share of rows in the smaller label class."""
    # value_counts(normalize=True) gives each class as a share of all rows.
    shares = data.y.astype(str).value_counts(normalize=True)
    minority_fraction = float(shares.min())

    return CheckResult(
        check_id="DQ-03",
        requirement_ref=DATA_GOVERNANCE,
        name="Class balance",
        metric="minority_class_fraction",
        value=minority_fraction,
        threshold=config.min_minority_class_fraction,
        status=status_from_threshold(
            minority_fraction, config.min_minority_class_fraction, higher_is_better=True
        ),
        evidence={
            "dataset": data.name,
            "n_rows": len(data.y),
            "class_counts": data.y.astype(str).value_counts().to_dict(),
            "class_fractions": shares.to_dict(),
            "majority_class_fraction": float(shares.max()),
        },
        notes=(
            "The majority class fraction is the accuracy of a model that always "
            "predicts the majority class. Read accuracy figures against it."
        ),
    )


def check_group_representation(
    data: AuditDataset, config: AuditConfig, sensitive_attribute: str
) -> CheckResult:
    """Share of rows in the smallest group of one sensitive attribute."""
    groups = data.sensitive[sensitive_attribute]
    counts = groups.value_counts()
    shares = groups.value_counts(normalize=True)
    smallest_fraction = float(shares.min())

    # Share of the favourable label inside each group (the "base rate").
    # groupby splits the rows by group, then mean() is taken per group.
    is_positive = data.y.astype(str) == data.positive_label
    base_rates = is_positive.groupby(groups).mean()

    return CheckResult(
        check_id=f"DQ-04-{sensitive_attribute}",
        requirement_ref=DATA_GOVERNANCE,
        name=f"Group representation by {sensitive_attribute}",
        metric="smallest_group_fraction",
        value=smallest_fraction,
        threshold=config.min_group_fraction,
        status=status_from_threshold(
            smallest_fraction, config.min_group_fraction, higher_is_better=True
        ),
        evidence={
            "dataset": data.name,
            "sensitive_attribute": sensitive_attribute,
            "group_counts": counts.to_dict(),
            "group_fractions": shares.to_dict(),
            "positive_label": data.positive_label,
            "positive_label_rate_by_group": base_rates.to_dict(),
        },
        notes=(
            "Measures representation inside this dataset only. It does not "
            "compare with the population the system would be used on, which "
            "needs external reference data. Sensitive attributes are derived; "
            "see the limitations in audit_runner/data.py."
        ),
    )
