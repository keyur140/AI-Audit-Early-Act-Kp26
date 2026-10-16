"""Tests for the fairness checks, with numbers small enough to verify by hand."""

import pytest

from audit_runner import AuditConfig
from audit_runner.checks import (
    check_demographic_parity_difference,
    check_equalised_odds_difference,
    check_selection_rate_ratio,
    group_metrics,
)

from conftest import FixedModel

# tiny_data (see conftest.py):
#   group:  A    A    A    A    B    B    B    B
#   truth:  good good bad  bad  good good bad  bad
#
# This model approves everyone in A and only the first applicant in B.
#   A: selection rate 4/4 = 1.0   TPR 2/2 = 1.0   FPR 2/2 = 1.0
#   B: selection rate 1/4 = 0.25  TPR 1/2 = 0.5   FPR 0/2 = 0.0
BIASED = ["good", "good", "good", "good", "good", "bad", "bad", "bad"]


def test_group_metrics_table(tiny_data):
    table = group_metrics(FixedModel(BIASED), tiny_data, "group")
    assert table.loc["A", "selection_rate"] == 1.0
    assert table.loc["B", "selection_rate"] == 0.25
    assert table.loc["B", "true_positive_rate"] == 0.5
    assert table.loc["A", "false_positive_rate"] == 1.0
    assert table.loc["B", "false_positive_rate"] == 0.0
    assert table.loc["A", "n"] == 4
    assert table.loc["B", "n_actual_positive"] == 2
    assert table.loc["B", "n_actual_negative"] == 2


def test_selection_rate_ratio(tiny_data, config):
    result = check_selection_rate_ratio(FixedModel(BIASED), tiny_data, config, "group")
    assert result.check_id == "FAIR-01-group"
    assert result.value == pytest.approx(0.25)          # 0.25 / 1.0
    assert result.status == "fail"                      # below 0.8


def test_demographic_parity_difference(tiny_data, config):
    result = check_demographic_parity_difference(
        FixedModel(BIASED), tiny_data, config, "group"
    )
    assert result.value == pytest.approx(0.75)          # 1.0 - 0.25
    assert result.status == "fail"


def test_equalised_odds_difference(tiny_data, config):
    result = check_equalised_odds_difference(
        FixedModel(BIASED), tiny_data, config, "group"
    )
    # TPR gap = 1.0 - 0.5 = 0.5.  FPR gap = 1.0 - 0.0 = 1.0.  The larger one is reported.
    assert result.value == pytest.approx(1.0)
    assert result.evidence["true_positive_rate_difference"] == pytest.approx(0.5)
    assert result.evidence["false_positive_rate_difference"] == pytest.approx(1.0)
    # With 8 rows the bootstrap interval is wide and crosses the 0.1 threshold,
    # so the rule "fail only if the whole interval is beyond it" gives needs_review.
    assert result.evidence["ci_low"] <= 0.1
    assert result.status == "needs_review"


def test_same_pattern_on_many_rows_fails(tiny_data, config):
    """Repeat the 8 applicants 30 times: same gaps, but a narrow interval."""
    import pandas as pd

    from audit_runner import AuditDataset

    many = AuditDataset(
        X=pd.concat([tiny_data.X] * 30, ignore_index=True),
        y=pd.concat([tiny_data.y] * 30, ignore_index=True),
        sensitive=pd.concat([tiny_data.sensitive] * 30, ignore_index=True),
    )
    result = check_equalised_odds_difference(FixedModel(BIASED * 30), many, config, "group")
    assert result.value == pytest.approx(1.0)
    assert result.evidence["ci_low"] > 0.1                   # whole interval beyond the threshold
    assert result.status == "fail"


def test_identical_treatment_passes_all_three(tiny_data, config):
    # Approve exactly the truly good applicants: both groups get the same rates.
    fair = FixedModel(tiny_data.y.to_numpy())
    assert check_selection_rate_ratio(fair, tiny_data, config, "group").value == 1.0
    assert check_demographic_parity_difference(fair, tiny_data, config, "group").value == 0.0
    result = check_equalised_odds_difference(fair, tiny_data, config, "group")
    assert result.value == 0.0
    assert result.status == "pass"


def test_small_groups_give_needs_review_instead_of_fail(tiny_data):
    # Groups have 4 rows each; require 30 so the small-group rule applies.
    config = AuditConfig(min_group_size=30)
    result = check_demographic_parity_difference(
        FixedModel(BIASED), tiny_data, config, "group"
    )
    assert result.value == pytest.approx(0.75)          # the number is still reported
    assert result.status == "needs_review"
    assert "min_group_size" in result.notes


def test_evidence_contains_the_group_table(tiny_data, config):
    result = check_selection_rate_ratio(FixedModel(BIASED), tiny_data, config, "group")
    by_group = result.evidence["by_group"]
    assert set(by_group) == {"A", "B"}                  # set() of a dict gives its keys
    assert by_group["B"]["selection_rate"] == 0.25
