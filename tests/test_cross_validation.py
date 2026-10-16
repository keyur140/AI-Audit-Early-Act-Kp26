"""Tests for repeated cross-validation and the corrected interval."""

import numpy as np
import pytest
from scipy import stats

from audit_runner import AuditConfig
from audit_runner.checks import check_accuracy, check_demographic_parity_difference
from audit_runner.cross_validation import combine, corrected_interval, cross_validate


def test_corrected_interval_by_hand():
    scores = np.array([0.70, 0.72, 0.74, 0.76, 0.78] * 5)       # 25 fold scores
    mean, low, high = corrected_interval(scores, n_splits=5, n_repeats=5, confidence_level=0.95)
    variance = (1 / 25 + 1 / 4) * scores.var(ddof=1)            # corrected variance of the mean
    half = stats.t.ppf(0.975, df=24) * np.sqrt(variance)
    assert mean == pytest.approx(0.74)
    assert (low, high) == (pytest.approx(0.74 - half), pytest.approx(0.74 + half))
    # The correction makes the interval much wider than the naive standard error would.
    naive = stats.t.ppf(0.975, df=24) * scores.std(ddof=1) / np.sqrt(25)
    assert half > 2.5 * naive


def test_corrected_interval_ignores_missing_folds():
    mean, low, high = corrected_interval(np.array([0.5, np.nan, 0.7]), 5, 1, 0.95)
    assert mean == pytest.approx(0.6)


def test_cross_validate_produces_one_prediction_per_row_per_repeat(linear_model, synthetic_train, synthetic_test):
    config = AuditConfig(cv_folds=5, cv_repeats=2)
    data = combine(synthetic_train, synthetic_test, "all")
    cv = cross_validate(linear_model, data, config)
    assert len(cv.folds) == 10
    assert sum(len(f.y_true) for f in cv.folds) == 2 * len(data.X)   # every row held out once per repeat
    assert cv.n_rows == len(data.X)


def test_train_transform_is_applied_to_training_folds_only(linear_model, synthetic_train, synthetic_test):
    seen = []

    def spy(train, rng):
        seen.append(len(train.X))
        return train

    data = combine(synthetic_train, synthetic_test, "all")
    cv = cross_validate(linear_model, data, AuditConfig(cv_folds=5, cv_repeats=1), train_transform=spy)
    assert len(seen) == 5 and all(n == len(data.X) * 4 // 5 for n in seen)
    assert sum(len(f.y_true) for f in cv.folds) == len(data.X)


def test_checks_use_the_cv_interval_and_keep_the_test_value(linear_model, synthetic_train, synthetic_test):
    config = AuditConfig(cv_folds=5, cv_repeats=2, n_bootstrap=100, sensitive_attributes=("group",))
    cv = cross_validate(linear_model, combine(synthetic_train, synthetic_test, "all"), config)

    accuracy = check_accuracy(linear_model, synthetic_test, config, "accuracy", cv=cv)
    assert accuracy.evidence["interval_method"].startswith("repeated stratified")
    assert len(accuracy.evidence["cv_fold_scores"]) == 10
    assert accuracy.value == pytest.approx(np.mean(accuracy.evidence["cv_fold_scores"]))
    assert accuracy.evidence["ci_low"] < accuracy.value < accuracy.evidence["ci_high"]
    assert "held_out_test_value" in accuracy.evidence

    gap = check_demographic_parity_difference(linear_model, synthetic_test, config, "group", cv=cv)
    assert len(gap.evidence["cv_fold_values"]) == 10
    assert gap.value == pytest.approx(np.mean(gap.evidence["cv_fold_values"]))
    assert set(gap.evidence["mean_group_counts_per_fold"]) == {"A", "B"}
