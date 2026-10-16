"""Record-keeping check: is the prediction log complete?

A log record counts as complete when:
    - every required field is present and not empty,
    - its timestamp can be parsed as a date and time,
    - its inputs contain every expected feature column.

The check only READS a log handed over by the system under audit. It never
writes the log it checks, so a pass cannot come from the audit's own logging.
With no log supplied the result is "not measurable" (needs_review).

The check verifies the structure of the log. It cannot tell whether logging is
switched on everywhere the model is used, or how long logs are kept; those need
a human review. The threshold is a configurable heuristic, not a legal limit.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ..config import AuditConfig
from ..prediction_logger import read_log
from ..requirement_refs import RECORD_KEEPING
from ..result import FAIL, NEEDS_REVIEW, CheckResult, status_from_threshold


def _is_empty(value) -> bool:
    """True for None, empty text and empty containers."""
    return value is None or value == "" or value == {} or value == []


def _timestamp_is_valid(value) -> bool:
    try:
        datetime.fromisoformat(str(value))
        return True
    except ValueError:
        return False


def check_log_completeness(
    log_path: str | Path | None,
    config: AuditConfig,
    expected_input_columns: list[str] | None = None,
    expected_records: int | None = None,
    expected_model_version: str | None = None,
) -> CheckResult:
    """Share of log records that are complete.

    Args:
        log_path: The JSON Lines log supplied by the system under audit, or
            None if none was supplied.
        config: Settings (required fields and the completeness threshold).
        expected_input_columns: Feature columns every record should hold.
        expected_records: How many predictions the service reports it made,
            counted independently of the log. If given, a log with a
            different number of records fails.
        expected_model_version: Version of the model being audited. Records
            from another version count as incomplete.
    """
    base = dict(
        check_id="LOG-01",
        requirement_ref=RECORD_KEEPING,
        name="Prediction log completeness",
        metric="complete_record_fraction",
        threshold=config.min_log_completeness,
    )

    if log_path is None:
        return CheckResult(
            **base,
            value=None,
            status=NEEDS_REVIEW,
            evidence={"log_supplied": False, "measurable": False},
            notes=(
                "Not measurable: the system under audit supplied no prediction "
                "log. The audit does not create the log it checks, so "
                "record-keeping needs a log from the operator."
            ),
        )

    log_path = Path(log_path)
    if not log_path.exists():
        # **base unpacks the dict into named arguments.
        return CheckResult(
            **base,
            value=0.0,
            status=FAIL,
            evidence={"log_path": log_path.name, "log_supplied": True, "log_exists": False},
            notes="No prediction log was found, so predictions cannot be traced.",
        )

    records, unreadable = read_log(log_path)
    expected_columns = set(expected_input_columns or [])

    n_complete = 0
    problems: dict[str, int] = {}   # problem description -> number of records affected

    def count_problem(description: str) -> None:
        problems[description] = problems.get(description, 0) + 1

    for record in records:
        complete = True
        for field_name in config.required_log_fields:
            if field_name not in record or _is_empty(record[field_name]):
                count_problem(f"missing field: {field_name}")
                complete = False
        if "timestamp" in record and not _timestamp_is_valid(record["timestamp"]):
            count_problem("invalid timestamp")
            complete = False
        version = record.get("model_version")
        if expected_model_version and version and version != expected_model_version:
            count_problem("model version does not match the audited model")
            complete = False
        inputs = record.get("inputs")
        if expected_columns and isinstance(inputs, dict):
            if expected_columns - set(inputs):   # set difference: expected but absent
                count_problem("missing input columns")
                complete = False
        if complete:
            n_complete += 1

    total = len(records) + unreadable   # unreadable lines count as incomplete records
    value = n_complete / total if total else 0.0
    status = status_from_threshold(value, config.min_log_completeness, higher_is_better=True)

    notes = (
        "Checks the structure of the log only. Whether logging covers every "
        "use of the model, and retention and access control, need human review."
    )
    if total == 0:
        status = FAIL
        notes = "The prediction log exists but is empty. " + notes
    if expected_records is not None and len(records) != expected_records:
        status = FAIL
        notes = (
            f"Expected {expected_records} records but found {len(records)}. " + notes
        )

    return CheckResult(
        **base,
        value=value,
        status=status,
        evidence={
            "log_path": log_path.name,
            "log_supplied": True,
            "log_exists": True,
            "expected_model_version": expected_model_version,
            "n_records": len(records),
            "n_expected_records": expected_records,
            "n_complete_records": n_complete,
            "n_unreadable_lines": unreadable,
            "required_fields": list(config.required_log_fields),
            "problem_counts": problems,
            "model_versions_seen": sorted(
                {str(r.get("model_version")) for r in records if r.get("model_version")}
            ),
        },
        notes=notes,
    )
