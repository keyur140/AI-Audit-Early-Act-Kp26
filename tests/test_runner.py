"""Tests for run_all, the model card and the fast fairness gap function."""

import json
from dataclasses import replace

import numpy as np
import pytest
from fairlearn.metrics import (
    demographic_parity_difference,
    demographic_parity_ratio,
    equalized_odds_difference,
)

from audit_runner import run_all
from audit_runner.checks.fairness import gap_metrics
from audit_runner.model_card import PLACEHOLDER, build_model_card, check_model_card
from audit_runner.runner import run_model_checks


def test_fast_gap_metrics_match_fairlearn():
    rng = np.random.default_rng(0)
    y_true = rng.integers(0, 2, size=300)
    y_pred = rng.integers(0, 2, size=300)
    codes = rng.integers(0, 3, size=300)                # three groups: 0, 1, 2

    ours = gap_metrics(y_true, y_pred, codes, n_groups=3)

    assert ours["selection_rate_ratio"] == pytest.approx(
        demographic_parity_ratio(y_true, y_pred, sensitive_features=codes)
    )
    assert ours["demographic_parity_difference"] == pytest.approx(
        demographic_parity_difference(y_true, y_pred, sensitive_features=codes)
    )
    assert ours["equalised_odds_difference"] == pytest.approx(
        equalized_odds_difference(y_true, y_pred, sensitive_features=codes)
    )


# A module-scoped fixture runs once for this file: run_all is the slow part.
@pytest.fixture(scope="module")
def audit_output(tmp_path_factory, linear_model, forest_model, synthetic_train, synthetic_test):
    from audit_runner import AuditConfig

    config = AuditConfig(
        sensitive_attributes=("group",),
        n_bootstrap=100,
        n_robustness_repeats=2,
        shap_background_size=30,
        shap_n_explain=20,
        shap_n_reruns=2,
        shap_top_k=2,
    )
    root = tmp_path_factory.mktemp("project")
    output = run_all(
        {"linear": linear_model, "forest": forest_model},
        (synthetic_train, synthetic_test),
        config,
        model_versions={"linear": "linear-abc", "forest": "forest-def"},
        project_root=root,
    )
    return root, output


def test_run_all_writes_one_json_file_matching_the_return_value(audit_output):
    root, output = audit_output
    saved = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))
    assert saved == output


def test_result_ids_are_unique_and_cover_data_and_both_models(audit_output):
    _, output = audit_output
    ids = [entry["result_id"] for entry in output["results"]]
    assert len(ids) == len(set(ids))
    assert {entry["scope"] for entry in output["results"]} == {"data", "linear", "forest"}
    # 4 data checks (3 + 1 sensitive attribute) and 11 checks per model.
    assert len(ids) == 4 + 2 * 11
    assert "forest:FAIR-02-group" in ids
    assert "data:DQ-04-group" in ids


def test_every_result_has_a_valid_status_and_the_config_is_recorded(audit_output):
    _, output = audit_output
    assert all(e["status"] in ("pass", "fail", "needs_review") for e in output["results"])
    assert output["config"]["min_selection_rate_ratio"] == 0.8
    assert output["run"]["models"] == {"linear": "linear-abc", "forest": "forest-def"}


def test_run_all_writes_model_cards_and_never_writes_its_own_log(audit_output):
    root, output = audit_output
    card = (root / "reports" / "model_cards" / "linear.md").read_text(encoding="utf-8")
    assert "# Model card: linear" in card
    assert "linear-abc" in card
    assert not (root / "results" / "logs").exists()            # the audit wrote no log
    log_result = next(e for e in output["results"] if e["result_id"] == "linear:LOG-01")
    assert log_result["status"] == "needs_review"               # no log supplied: not measurable
    assert log_result["evidence"]["measurable"] is False


def test_supplied_deployment_log_is_found_and_checked(tmp_path, linear_model, synthetic_train, synthetic_test, fast_config):
    import json as json_module

    from audit_runner import PredictionLogger, find_deployment_logs

    log_dir = tmp_path / "deployment_logs"
    PredictionLogger(linear_model, "linear-abc", log_dir / "linear_predictions.jsonl").predict(synthetic_test.X)
    (log_dir / "linear_request_count.json").write_text(json_module.dumps({"requests": len(synthetic_test.X)}))

    logs = find_deployment_logs(log_dir)
    assert logs["linear"]["expected_records"] == len(synthetic_test.X)
    results, _ = run_model_checks("linear", linear_model, "linear-abc", synthetic_train, synthetic_test,
                                  fast_config, tmp_path, supplied_log=logs["linear"])
    log_result = next(r for r in results if r.check_id == "LOG-01")
    assert log_result.status == "pass"

    # The same log checked against a different model version is not complete.
    results, _ = run_model_checks("linear", linear_model, "linear-NEW", synthetic_train, synthetic_test,
                                  fast_config, tmp_path, supplied_log=logs["linear"])
    log_result = next(r for r in results if r.check_id == "LOG-01")
    assert log_result.status == "fail"
    assert "model version does not match the audited model" in log_result.evidence["problem_counts"]


def test_model_card_numbers_come_from_the_results(
    tmp_path, linear_model, synthetic_train, synthetic_test, fast_config
):
    results, card = run_model_checks(
        "linear", linear_model, "linear-abc", synthetic_train, synthetic_test, fast_config, tmp_path
    )
    accuracy = next(r for r in results if r.check_id == "ACC-01-accuracy")
    assert f"| ACC-01-accuracy | accuracy | {accuracy.value:.3f} |" in card


def test_model_card_check_statuses(
    tmp_path, linear_model, synthetic_train, synthetic_test, fast_config
):
    # Without human-supplied facts the card has placeholders: needs_review.
    results, card = run_model_checks(
        "linear", linear_model, "v1", synthetic_train, synthetic_test, fast_config, tmp_path
    )
    assert PLACEHOLDER in card
    incomplete = check_model_card(card, fast_config)
    assert incomplete.status == "needs_review"
    assert "Intended use" in incomplete.evidence["sections_needing_human_input"]

    # With the facts supplied every section is filled: pass.
    # dataclasses.replace returns a copy of the config with some fields changed.
    filled_config = replace(
        fast_config,
        model_card_info={
            "owner": "Test owner",
            "intended_use": "Demonstration only.",
            "out_of_scope_use": "Real lending decisions.",
            "human_oversight": "A credit officer reviews every rejection.",
        },
    )
    filled_card = build_model_card(
        "linear", linear_model, "v1", synthetic_train, synthetic_test, results[:-1], filled_config
    )
    complete = check_model_card(filled_card, filled_config)
    assert complete.status == "pass"
    assert complete.value == 1.0

    # A card with a section removed fails.
    broken = filled_card.replace("## Limitations\n", "")
    assert check_model_card(broken, filled_config).status == "fail"
