"""Tests for the accuracy check and its bootstrap confidence interval."""

import numpy as np
import pandas as pd
import pytest

from audit_runner import AuditConfig, AuditDataset
from audit_runner.checks import check_accuracy
from audit_runner.checks.accuracy import METRICS, bootstrap_ci

from conftest import FixedModel


def test_perfect_model_scores_one_and_passes(tiny_data, config):
    model = FixedModel(tiny_data.y.to_numpy())          # predictions = the truth
    result = check_accuracy(model, tiny_data, config, metric="macro_f1")
    assert result.value == 1.0
    assert result.evidence["ci_low"] == 1.0
    assert result.evidence["ci_high"] == 1.0
    assert result.status == "pass"


def test_metric_values_match_hand_calculation(tiny_data, config):
    # Truth:      good good bad  bad  good good bad  bad
    # Prediction: good good good bad  good bad  bad  bad
    # 6 of 8 correct. Of the 4 truly bad, 3 are predicted bad.
    model = FixedModel(["good", "good", "good", "bad", "good", "bad", "bad", "bad"])
    assert check_accuracy(model, tiny_data, config, "accuracy").value == 0.75
    assert check_accuracy(model, tiny_data, config, "recall_negative_class").value == 0.75


def test_always_predicting_good_fails_recall_on_bad(tiny_data, config):
    model = FixedModel(["good"] * 8)
    result = check_accuracy(model, tiny_data, config, "recall_negative_class")
    assert result.value == 0.0
    assert result.status == "fail"


def test_needs_review_when_interval_straddles_threshold():
    # 100 rows, 65 predicted correctly: accuracy 0.65 with a wide interval.
    rng = np.random.default_rng(0)
    y = np.array(["good"] * 50 + ["bad"] * 50)
    predictions = y.copy()
    wrong = rng.choice(100, size=35, replace=False)
    predictions[wrong] = np.where(y[wrong] == "good", "bad", "good")   # flip those labels
    data = AuditDataset(
        X=pd.DataFrame({"a": range(100)}),
        y=pd.Series(y),
        sensitive=pd.DataFrame({"group": ["A"] * 100}),
    )
    config = AuditConfig(n_bootstrap=500, min_performance={"accuracy": 0.60})
    result = check_accuracy(FixedModel(predictions), data, config, "accuracy")

    assert result.value == pytest.approx(0.65)
    assert result.evidence["ci_low"] < 0.60 < result.evidence["ci_high"]
    assert result.status == "needs_review"


def test_bootstrap_is_reproducible_and_ordered():
    y_true = np.array([1, 0] * 50)
    y_pred = np.array([1, 1, 0, 0] * 25)
    first = bootstrap_ci(y_true, y_pred, METRICS["accuracy"], 300, 0.95, random_state=1)
    second = bootstrap_ci(y_true, y_pred, METRICS["accuracy"], 300, 0.95, random_state=1)
    assert first == second                              # same seed, same interval
    assert first[0] <= 0.5 <= first[1]                  # true accuracy is 0.5


def test_unknown_metric_is_rejected(tiny_data, config):
    with pytest.raises(ValueError):
        check_accuracy(FixedModel(["good"] * 8), tiny_data, config, metric="auc")
