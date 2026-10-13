"""Tests for the data quality checks, using tiny tables with known answers."""

import numpy as np
import pandas as pd
import pytest

from audit_runner import AuditConfig, AuditDataset
from audit_runner.checks import (
    check_class_balance,
    check_duplicates,
    check_group_representation,
    check_missing_values,
)


def test_missing_values_pass_on_complete_data(tiny_data, config):
    result = check_missing_values(tiny_data, config)
    assert result.value == 0.0
    assert result.status == "pass"


def test_missing_values_reports_worst_column(config):
    # Column a: 1 of 4 missing (25%). Column b: complete.
    X = pd.DataFrame({"a": [1.0, np.nan, 3.0, 4.0], "b": [1, 2, 3, 4]})
    data = AuditDataset(
        X=X,
        y=pd.Series(["good", "bad", "good", "bad"]),
        sensitive=pd.DataFrame({"group": ["A", "A", "B", "B"]}),
    )
    result = check_missing_values(data, config)
    assert result.value == 0.25
    assert result.status == "fail"                      # 0.25 > default 0.05
    assert result.evidence["columns_with_missing"] == {"a": 0.25}
    assert result.evidence["total_missing_cells"] == 1


def test_duplicates_counts_exact_copies_including_label(config):
    # Rows 0 and 1 are identical. Row 2 has the same features but another label,
    # so it is not a duplicate.
    X = pd.DataFrame({"a": [1, 1, 1, 2]})
    data = AuditDataset(
        X=X,
        y=pd.Series(["good", "good", "bad", "bad"]),
        sensitive=pd.DataFrame({"group": ["A", "A", "B", "B"]}),
    )
    result = check_duplicates(data, config)
    assert result.evidence["n_duplicate_rows"] == 1
    assert result.value == 0.25
    assert result.status == "fail"


def test_class_balance(tiny_data, config):
    result = check_class_balance(tiny_data, config)
    assert result.value == 0.5                          # 4 good, 4 bad
    assert result.status == "pass"
    assert result.evidence["class_counts"] == {"good": 4, "bad": 4}


def test_class_balance_fails_when_minority_is_rare(config):
    data = AuditDataset(
        X=pd.DataFrame({"a": range(10)}),
        y=pd.Series(["good"] * 9 + ["bad"]),            # list * n repeats the list
        sensitive=pd.DataFrame({"group": ["A"] * 10}),
    )
    result = check_class_balance(data, config)
    assert result.value == pytest.approx(0.1)           # approx: float comparison with tolerance
    assert result.status == "fail"                      # 0.1 < default 0.20


def test_group_representation(tiny_data, config):
    result = check_group_representation(tiny_data, config, "group")
    assert result.check_id == "DQ-04-group"
    assert result.value == 0.5
    assert result.status == "pass"
    assert result.evidence["group_counts"] == {"A": 4, "B": 4}
    assert result.evidence["positive_label_rate_by_group"] == {"A": 0.5, "B": 0.5}


def test_group_representation_fails_for_a_tiny_group():
    data = AuditDataset(
        X=pd.DataFrame({"a": range(20)}),
        y=pd.Series(["good"] * 20),
        sensitive=pd.DataFrame({"group": ["A"] * 19 + ["B"]}),
    )
    result = check_group_representation(data, AuditConfig(), "group")
    assert result.value == pytest.approx(0.05)
    assert result.status == "fail"                      # 0.05 < default 0.10
