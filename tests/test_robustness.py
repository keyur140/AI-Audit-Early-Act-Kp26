"""Tests for the robustness checks."""

import numpy as np
import pandas as pd
import pytest

from audit_runner import AuditConfig, AuditDataset
from audit_runner.checks import check_missing_value_robustness, check_noise_robustness
from audit_runner.checks.robustness import add_gaussian_noise, blank_random_cells


class ThresholdModel:
    """Approves when income is above 0. Missing income counts as "not above"."""

    def predict(self, X):
        return np.where(X["income"] > 0, "good", "bad")


class StrictModel(ThresholdModel):
    """Like ThresholdModel, but refuses rows with missing values (as many real models do)."""

    def predict(self, X):
        if X.isna().any().any():
            raise ValueError("Input X contains NaN.")
        return super().predict(X)   # super() calls the parent class, as in Java


@pytest.fixture
def income_data():
    rng = np.random.default_rng(0)
    income = rng.normal(size=400)
    X = pd.DataFrame({"income": income, "city": rng.choice(["x", "y"], size=400)})
    y = pd.Series(np.where(income > 0, "good", "bad"))     # the model is perfect on clean data
    return AuditDataset(X=X, y=y, sensitive=pd.DataFrame({"group": ["A"] * 400}))


def test_add_gaussian_noise_changes_only_numeric_columns(income_data):
    rng = np.random.default_rng(1)
    noisy = add_gaussian_noise(income_data.X, level=0.5, rng=rng)
    assert not np.allclose(noisy["income"], income_data.X["income"])
    assert (noisy["city"] == income_data.X["city"]).all()
    # The noise has about half the spread of the column itself.
    added = noisy["income"] - income_data.X["income"]
    assert added.std() == pytest.approx(0.5 * income_data.X["income"].std(), rel=0.15)


def test_add_gaussian_noise_does_not_modify_the_input(income_data):
    before = income_data.X.copy()
    add_gaussian_noise(income_data.X, level=1.0, rng=np.random.default_rng(1))
    pd.testing.assert_frame_equal(income_data.X, before)


def test_blank_random_cells_hits_about_the_requested_share(income_data):
    blanked = blank_random_cells(income_data.X, 0.2, np.random.default_rng(1))
    share = blanked.isna().to_numpy().mean()
    assert share == pytest.approx(0.2, abs=0.05)


def test_noise_drop_grows_with_the_noise_level(income_data):
    config = AuditConfig(n_robustness_repeats=5)
    result = check_noise_robustness(ThresholdModel(), income_data, config)
    drops = [row["drop"] for row in result.evidence["by_level"]]
    assert result.evidence["baseline_score"] == 1.0
    assert drops[0] < drops[-1]                 # more noise, bigger drop
    assert result.value == pytest.approx(drops[2])   # 0.5 is the third level
    assert result.status == "fail"              # half a standard deviation hurts this model


def test_noise_check_passes_when_threshold_is_generous(income_data):
    config = AuditConfig(n_robustness_repeats=3, max_performance_drop=0.9)
    assert check_noise_robustness(ThresholdModel(), income_data, config).status == "pass"


def test_missing_values_reports_a_drop_for_a_tolerant_model(income_data):
    config = AuditConfig(n_robustness_repeats=3)
    result = check_missing_value_robustness(ThresholdModel(), income_data, config)
    assert result.value is not None and result.value > 0
    assert len(result.evidence["by_level"]) == len(config.missing_fractions)


def test_missing_values_is_not_measurable_when_the_model_cannot_predict(income_data):
    result = check_missing_value_robustness(StrictModel(), income_data, AuditConfig())
    assert result.status == "needs_review"
    assert result.value is None
    assert result.evidence["measurable"] is False
    assert result.notes.startswith("Not measurable")
    assert result.evidence["error_type"] == "ValueError"
    assert "NaN" in result.evidence["error_message"]
