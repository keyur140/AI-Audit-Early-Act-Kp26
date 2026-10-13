"""Tests for the prediction logger and the log completeness check.

`tmp_path` is a built-in pytest fixture: a fresh temporary folder per test.
"""

import json

from audit_runner import AuditConfig, PredictionLogger
from audit_runner.checks import check_log_completeness
from audit_runner.prediction_logger import model_version_from_file, read_log

from conftest import FixedModel


def test_logger_writes_one_complete_record_per_row(tiny_data, tmp_path):
    log_path = tmp_path / "log.jsonl"
    logger = PredictionLogger(FixedModel(tiny_data.y.to_numpy()), "model-v1", log_path)

    predictions = logger.predict(tiny_data.X)

    assert list(predictions) == list(tiny_data.y)       # predictions pass through unchanged
    records, unreadable = read_log(log_path)
    assert unreadable == 0
    assert len(records) == 8
    first = records[0]
    assert first["model_version"] == "model-v1"
    assert first["inputs"] == {"income": 1.0}
    assert first["prediction"] == "good"
    assert len({r["record_id"] for r in records}) == 8  # all ids are unique


def test_logger_appends_instead_of_overwriting(tiny_data, tmp_path):
    log_path = tmp_path / "log.jsonl"
    logger = PredictionLogger(FixedModel(tiny_data.y.to_numpy()), "model-v1", log_path)
    logger.predict(tiny_data.X)
    logger.predict(tiny_data.X)
    assert len(read_log(log_path)[0]) == 16


def test_complete_log_passes(tiny_data, tmp_path):
    log_path = tmp_path / "log.jsonl"
    PredictionLogger(FixedModel(tiny_data.y.to_numpy()), "model-v1", log_path).predict(tiny_data.X)
    result = check_log_completeness(
        log_path, AuditConfig(), expected_input_columns=["income"], expected_records=8
    )
    assert result.value == 1.0
    assert result.status == "pass"
    assert result.evidence["model_versions_seen"] == ["model-v1"]


def test_missing_log_file_fails(tmp_path):
    result = check_log_completeness(tmp_path / "absent.jsonl", AuditConfig())
    assert result.status == "fail"
    assert result.evidence["log_exists"] is False


def test_incomplete_records_are_counted(tmp_path):
    good = {
        "record_id": "1",
        "timestamp": "2026-10-13T10:00:00+00:00",
        "model_version": "v1",
        "inputs": {"income": 1.0},
        "prediction": "good",
    }
    no_version = dict(good, record_id="2", model_version=None)         # copy with changes
    bad_time = dict(good, record_id="3", timestamp="yesterday")
    no_income = dict(good, record_id="4", inputs={"other": 1})
    lines = [json.dumps(r) for r in (good, no_version, bad_time, no_income)]
    lines.append("this line is not json")
    log_path = tmp_path / "log.jsonl"
    log_path.write_text("\n".join(lines), encoding="utf-8")

    result = check_log_completeness(log_path, AuditConfig(), expected_input_columns=["income"])

    assert result.value == 1 / 5                        # only the first of five lines is complete
    assert result.status == "fail"
    assert result.evidence["n_unreadable_lines"] == 1
    assert result.evidence["problem_counts"] == {
        "missing field: model_version": 1,
        "invalid timestamp": 1,
        "missing input columns": 1,
    }


def test_wrong_number_of_records_fails(tiny_data, tmp_path):
    log_path = tmp_path / "log.jsonl"
    PredictionLogger(FixedModel(tiny_data.y.to_numpy()), "model-v1", log_path).predict(tiny_data.X)
    result = check_log_completeness(log_path, AuditConfig(), expected_records=10)
    assert result.value == 1.0                          # the records present are complete
    assert result.status == "fail"                      # but two predictions were not logged
    assert "Expected 10 records but found 8" in result.notes


def test_model_version_changes_with_the_file_contents(tmp_path):
    path = tmp_path / "my_model.joblib"
    path.write_bytes(b"first")
    first = model_version_from_file(path)
    path.write_bytes(b"second")
    second = model_version_from_file(path)
    assert first.startswith("my_model-") and second.startswith("my_model-")
    assert first != second
