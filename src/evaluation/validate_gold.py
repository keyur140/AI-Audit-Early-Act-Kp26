"""Check the files in data/gold/ for format problems: missing or invalid values.

    python -m evaluation.validate_gold

It checks FORMAT only: required columns, allowed values, ids that exist,
duplicates and empty cells. It never judges whether an answer is right, and
it never changes a file.

Exit code 0 when there are no errors (warnings are allowed), 1 otherwise.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from regulation_mapper.extract import TESTABILITY_CLASSES
from regulation_mapper.risk import TIERS

from .templates import (
    MANUAL_AUDIT_COLUMNS,
    MISSED_COLUMNS,
    REQUIREMENT_GOLD_COLUMNS,
)

YES_NO = {"yes", "no"}
CORRECTNESS = {"yes", "partly", "no"}
STATUSES = {"pass", "fail", "needs_review"}
AGREEMENT = {"yes", "partly", "no"}


class Report:
    """Collects errors (must fix) and warnings (worth a look)."""

    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def _read_csv(path: Path, columns: list[str], report: Report) -> list[dict] | None:
    if not path.exists():
        report.warn(f"{path.name}: file not found")
        return None
    with path.open(encoding="utf-8-sig", newline="") as f:   # utf-8-sig also accepts files saved by Excel
        reader = csv.DictReader(f)
        missing = [c for c in columns if c not in (reader.fieldnames or [])]
        if missing:
            report.error(f"{path.name}: missing columns {missing}")
            return None
        return list(reader)


def _check_value(report: Report, file: str, row_id: str, column: str, value: str, allowed: set[str]) -> None:
    """An empty cell is a warning (not done yet); a value outside `allowed` is an error."""
    value = value.strip().lower()
    if not value:
        report.warn(f"{file} {row_id}: {column} is empty")
    elif value not in allowed:
        report.error(f"{file} {row_id}: {column} = {value!r}, expected one of {sorted(allowed)}")


def validate_requirement_gold(root: Path, report: Report) -> None:
    path = root / "data" / "gold" / "requirement_gold.csv"
    rows = _read_csv(path, REQUIREMENT_GOLD_COLUMNS, report)
    if rows is None:
        return
    known = set()
    requirements_file = root / "results" / "requirements.json"
    if requirements_file.exists():
        from regulation_mapper.extract import load_extraction

        known = {r.requirement_id for x in load_extraction(requirements_file) for r in x.requirements}

    seen = set()
    for row in rows:
        rid = row["requirement_id"].strip()
        if rid in seen:
            report.error(f"{path.name}: duplicate requirement_id {rid}")
        seen.add(rid)
        if known and rid not in known:
            report.error(f"{path.name}: requirement_id {rid} is not in results/requirements.json")
        _check_value(report, path.name, rid, "is_requirement", row["is_requirement"], YES_NO)
        # The other judgements only make sense for real requirements.
        if row["is_requirement"].strip().lower() != "no":
            _check_value(report, path.name, rid, "correctly_stated", row["correctly_stated"], CORRECTNESS)
            _check_value(report, path.name, rid, "gold_testability", row["gold_testability"], set(TESTABILITY_CLASSES))
            _check_value(report, path.name, rid, "applies_to_system", row["applies_to_system"], YES_NO)
    if known and seen != known:
        report.warn(f"{path.name}: {len(known - seen)} extracted requirement(s) have no row")


def validate_missed(root: Path, report: Report) -> None:
    path = root / "data" / "gold" / "missed_requirements.csv"
    rows = _read_csv(path, MISSED_COLUMNS, report)
    if rows is None:
        return
    chunk_ids = _known_chunk_ids(root)
    for row in rows:
        if not row["requirement_text"].strip():
            continue   # an unused blank row is fine
        mid = row["missed_id"]
        if not row["chunk_id"].strip():
            report.error(f"{path.name} {mid}: requirement_text given but chunk_id is empty")
        elif chunk_ids and row["chunk_id"].strip() not in chunk_ids:
            report.error(f"{path.name} {mid}: chunk_id {row['chunk_id']!r} does not exist")
        _check_value(report, path.name, mid, "gold_testability", row["gold_testability"], set(TESTABILITY_CLASSES))
        _check_value(report, path.name, mid, "applies_to_system", row["applies_to_system"], YES_NO)


def validate_manual_audit(root: Path, report: Report) -> None:
    path = root / "data" / "gold" / "manual_audit.csv"
    rows = _read_csv(path, MANUAL_AUDIT_COLUMNS, report)
    if rows is None:
        return
    results_file = root / "results" / "audit_results.json"
    known = set()
    if results_file.exists():
        known = {e["result_id"] for e in json.loads(results_file.read_text(encoding="utf-8"))["results"]}
    for row in rows:
        rid = row["result_id"].strip()
        if known and rid not in known:
            report.error(f"{path.name}: result_id {rid} is not in results/audit_results.json")
        _check_value(report, path.name, rid, "manual_status", row["manual_status"], STATUSES)
        if row["agrees_with_reasoning"].strip():
            _check_value(report, path.name, rid, "agrees_with_reasoning", row["agrees_with_reasoning"], AGREEMENT)
        value = row["manual_value"].strip()
        if value and value.lower() != "n/a":
            try:
                float(value)
            except ValueError:
                report.error(f"{path.name} {rid}: manual_value {value!r} is not a number or n/a")


def validate_json_gold(root: Path, report: Report) -> None:
    """Format of retrieval_questions.json and risk_cases.json."""
    chunk_ids = _known_chunk_ids(root)
    path = root / "data" / "gold" / "retrieval_questions.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        ids = [q.get("id") for q in data.get("questions", [])]
        if len(ids) != len(set(ids)):
            report.error(f"{path.name}: duplicate question ids")
        for q in data.get("questions", []):
            if not q.get("question", "").strip():
                report.error(f"{path.name} {q.get('id')}: empty question")
            if not q.get("expected_chunk_ids"):
                report.error(f"{path.name} {q.get('id')}: no expected_chunk_ids")
            for cid in q.get("expected_chunk_ids", []):
                if chunk_ids and cid not in chunk_ids:
                    report.error(f"{path.name} {q.get('id')}: chunk id {cid} does not exist")
        if "DRAFT" in data.get("status", ""):
            report.warn(f"{path.name}: still marked DRAFT (not yet reviewed)")
    path = root / "data" / "gold" / "risk_cases.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        for case in data.get("cases", []):
            if case.get("expected_tier") not in TIERS:
                report.error(f"{path.name} {case.get('id')}: expected_tier {case.get('expected_tier')!r} not in {TIERS}")
            for cid in case.get("expected_chunk_ids", []):
                if chunk_ids and cid not in chunk_ids:
                    report.error(f"{path.name} {case.get('id')}: chunk id {cid} does not exist")
        if "DRAFT" in data.get("status", ""):
            report.warn(f"{path.name}: still marked DRAFT (not yet reviewed)")


def _known_chunk_ids(root: Path) -> set[str]:
    clean = root / "regulations" / "clean"
    if not clean.exists():
        return set()
    from regulation_mapper.build import load_all_chunks

    return {c.chunk_id for c in load_all_chunks(root / "regulations")}


def validate(project_root: str | Path = ".") -> Report:
    root = Path(project_root)
    report = Report()
    validate_requirement_gold(root, report)
    validate_missed(root, report)
    validate_manual_audit(root, report)
    validate_json_gold(root, report)
    return report


def main() -> None:
    report = validate(".")
    for message in report.errors:
        print("ERROR  ", message)
    # Empty cells are expected while you work, so show a count instead of every line.
    empty = [w for w in report.warnings if w.endswith("is empty")]
    for message in report.warnings:
        if not message.endswith("is empty"):
            print("WARNING", message)
    print(f"\n{len(report.errors)} error(s), {len(report.warnings)} warning(s) "
          f"({len(empty)} empty judgement cells still to fill in)")
    raise SystemExit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
