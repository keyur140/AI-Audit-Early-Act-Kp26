"""Tests for the SHAP explainability check, on a small synthetic dataset."""

import numpy as np
import pytest

from audit_runner.checks import check_explainability, shap_values_by_feature
from audit_runner.checks.explainability import original_feature_for_each_column

from conftest import FixedModel


def test_one_hot_columns_map_back_to_their_original_feature(linear_model):
    mapping = original_feature_for_each_column(linear_model.named_steps["pre"])
    # colour has three categories, so three encoded columns; then the two numeric ones.
    assert mapping == ["colour", "colour", "colour", "signal", "noise"]


# parametrize runs the same test once per value: here once per model fixture.
@pytest.mark.parametrize("model_fixture", ["linear_model", "forest_model"])
def test_shap_table_has_one_column_per_original_feature(
    model_fixture, synthetic_train, synthetic_test, request
):
    model = request.getfixturevalue(model_fixture)   # look a fixture up by name
    table = shap_values_by_feature(
        model, synthetic_test.X.head(15), synthetic_train.X.head(40), "good"
    )
    assert list(table.columns) == ["signal", "noise", "colour"]
    assert table.shape == (15, 3)
    assert np.isfinite(table.to_numpy()).all()


@pytest.mark.parametrize("model_fixture", ["linear_model", "forest_model"])
def test_informative_feature_outranks_the_noise_feature(
    model_fixture, synthetic_train, synthetic_test, fast_config, request
):
    model = request.getfixturevalue(model_fixture)
    result = check_explainability(model, synthetic_test, fast_config, synthetic_train)
    importance = result.evidence["global_importance"]
    assert list(importance)[0] == "signal"          # the first key is the top feature
    assert importance["signal"] > importance["noise"]
    assert sum(result.evidence["global_importance_share"].values()) == pytest.approx(1.0)


def test_positive_shap_means_towards_the_favourable_label(
    linear_model, synthetic_train, synthetic_test
):
    table = shap_values_by_feature(linear_model, synthetic_test.X, synthetic_train.X, "good")
    # Higher `signal` makes "good" more likely, so its SHAP value should rise with it.
    correlation = np.corrcoef(synthetic_test.X["signal"], table["signal"])[0, 1]
    assert correlation > 0.99


def test_result_structure_and_stability(linear_model, synthetic_train, synthetic_test, fast_config):
    result = check_explainability(linear_model, synthetic_test, fast_config, synthetic_train)
    assert result.check_id == "EXP-01"
    assert 0.0 <= result.value <= 1.0
    assert result.evidence["n_reruns"] == 3
    assert result.evidence["shap_units"] == "log-odds"
    cases = result.evidence["local_cases"]
    assert [c["case"] for c in cases] == [
        "most confident approval",
        "most confident rejection",
        "most borderline",
    ]
    assert len(cases[0]["top_contributions"]) == fast_config.shap_top_k
    assert cases[0]["predicted_probability_favourable"] > cases[1]["predicted_probability_favourable"]


def test_unsupported_model_gives_needs_review(synthetic_train, synthetic_test, fast_config):
    model = FixedModel(["good"] * len(synthetic_test.X))   # not a pipeline
    result = check_explainability(model, synthetic_test, fast_config, synthetic_train)
    assert result.status == "needs_review"
    assert result.value is None
