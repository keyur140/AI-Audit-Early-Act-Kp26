"""Check the files in data/gold/ for format problems: missing or invalid values.

    python -m evaluation.validate_gold

It checks FORMAT only: required columns, allowed values, ids that exist,
duplicates, conflicts between a template and a sample, and partly filled rows.
It never judges whether an answer is right, and it never changes a file.
It never reads the *_ai_draft files.

Rows or entries that are still completely blank are counted, not reported one
by one: they simply have not been done yet.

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
    MANUAL_AUDIT_JUDGEMENTS,
    MANUAL_SAMPLE_COLUMNS,
    MANUAL_SAMPLE_FILE,
    MISSED_COLUMNS,
    REQUIREMENT_GOLD_COLUMNS,
    REQUIREMENT_GOLD_JUDGEMENTS,
    REQUIREMENT_SAMPLE_FILE,
)

YES_NO = {"yes", "no"}
CORRECTNESS = {"yes", "partly", "no"}
STATUSES = {"pass", "fail", "needs_review"}
AGREEMENT = {"yes", "partly", "no"}


class Report:
    """Collects errors (must fix), warnings (worth a look) and counts of work not done yet."""

    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.not_done: dict[str, int] = {}   # file name -> blank rows or entries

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
    """In a started row, an empty cell is a warning and a value outside `allowed` is an error."""
    value = (value or "").strip().lower()
    if not value:
        report.warn(f"{file} {row_id}: {column} is empty")
    elif value not in allowed:
        report.error(f"{file} {row_id}: {column} = {value!r}, expected one of {sorted(allowed)}")


def _known_requirement_ids(root: Path) -> set[str]:
    path = root / "results" / "requirements.json"
    if not path.exists():
        return set()
    from regulation_mapper.extract import load_extraction

    return {r.requirement_id for x in load_extraction(path) for r in x.requirements}


def _known_result_ids(root: Path) -> set[str]:
    path = root / "results" / "audit_results.json"
    if not path.exists():
        return set()
    return {e["result_id"] for e in json.loads(path.read_text(encoding="utf-8"))["results"]}


def _validate_requirement_file(path: Path, known: set[str], report: Report) -> dict[str, dict]:
    """Check one requirement file (template or sample). Returns its started rows by id."""
    rows = _read_csv(path, REQUIREMENT_GOLD_COLUMNS, report)
    if rows is None:
        return {}
    started, seen, blank = {}, set(), 0
    for row in rows:
        rid = row["requirement_id"].strip()
        if rid in seen:
            report.error(f"{path.name}: duplicate requirement_id {rid}")
        seen.add(rid)
        if known and rid not in known:
            report.error(f"{path.name}: requirement_id {rid} is not in results/requirements.json")
        if not any((row[c] or "").strip() for c in REQUIREMENT_GOLD_JUDGEMENTS):
            blank += 1
            continue
        started[rid] = row
        _check_value(report, path.name, rid, "is_requirement", row["is_requirement"], YES_NO)
        # The other judgements only make sense for real requirements.
        if row["is_requirement"].strip().lower() != "no":
            _check_value(report, path.name, rid, "correctly_stated", row["correctly_stated"], CORRECTNESS)
            _check_value(report, path.name, rid, "gold_testability", row["gold_testability"], set(TESTABILITY_CLASSES))
            _check_value(report, path.name, rid, "applies_to_system", row["applies_to_system"], YES_NO)
    report.not_done[path.name] = blank
    return started


def _validate_manual_file(path: Path, columns: list[str], known: set[str], report: Report) -> dict[str, dict]:
    """Check one manual-audit file (template or sample). Returns its started rows by id."""
    rows = _read_csv(path, columns, report)
    if rows is None:
        return {}
    started, blank = {}, 0
    for row in rows:
        rid = row["result_id"].strip()
        if known and rid not in known:
            report.error(f"{path.name}: result_id {rid} is not in results/audit_results.json")
        if not any((row[c] or "").strip() for c in ("manual_status", "manual_value", "evidence_reviewed")):
            blank += 1
            continue
        started[rid] = row
        _check_value(report, path.name, rid, "manual_status", row["manual_status"], STATUSES)
        if row["agrees_with_reasoning"].strip():
            _check_value(report, path.name, rid, "agrees_with_reasoning", row["agrees_with_reasoning"], AGREEMENT)
        value = row["manual_value"].strip()
        if value and value.lower() != "n/a":
            try:
                float(value)
            except ValueError:
                report.error(f"{path.name} {rid}: manual_value {value!r} is not a number or n/a")
    report.not_done[path.name] = blank
    return started


def _check_conflicts(first: dict, second: dict, columns: list[str], names: tuple[str, str], report: Report) -> None:
    """The same id judged differently in a template and in a sample is an error."""
    for rid in sorted(set(first) & set(second)):
        a = [(first[rid].get(c) or "").strip().lower() for c in columns]
        b = [(second[rid].get(c) or "").strip().lower() for c in columns]
        if a != b:
            report.error(f"{rid} is judged differently in {names[0]} and {names[1]}")


def validate_requirement_gold(root: Path, report: Report) -> None:
    known = _known_requirement_ids(root)
    full = _validate_requirement_file(root / "data" / "gold" / "requirement_gold.csv", known, report)
    sample_path = root / "data" / "gold" / REQUIREMENT_SAMPLE_FILE
    sample = _validate_requirement_file(sample_path, known, report) if sample_path.exists() else {}
    _check_conflicts(full, sample, REQUIREMENT_GOLD_JUDGEMENTS, ("requirement_gold.csv", REQUIREMENT_SAMPLE_FILE), report)


def validate_missed(root: Path, report: Report) -> None:
    path = root / "data" / "gold" / "missed_requirements.csv"
    rows = _read_csv(path, MISSED_COLUMNS, report)
    if rows is None:
        return
    chunk_ids = _known_chunk_ids(root)
    blank = 0
    for row in rows:
        if not row["requirement_text"].strip():
            blank += 1
            continue   # an unused blank row is fine
        mid = row["missed_id"]
        if not row["chunk_id"].strip():
            report.error(f"{path.name} {mid}: requirement_text given but chunk_id is empty")
        elif chunk_ids and row["chunk_id"].strip() not in chunk_ids:
            report.error(f"{path.name} {mid}: chunk_id {row['chunk_id']!r} does not exist")
        _check_value(report, path.name, mid, "gold_testability", row["gold_testability"], set(TESTABILITY_CLASSES))
        _check_value(report, path.name, mid, "applies_to_system", row["applies_to_system"], YES_NO)
    report.not_done[path.name] = blank


def validate_manual_audit(root: Path, report: Report) -> None:
    known = _known_result_ids(root)
    full = _validate_manual_file(root / "data" / "gold" / "manual_audit.csv", MANUAL_AUDIT_COLUMNS, known, report)
    sample_path = root / "data" / "gold" / MANUAL_SAMPLE_FILE
    sample = (
        _validate_manual_file(sample_path, MANUAL_SAMPLE_COLUMNS, known, report) if sample_path.exists() else {}
    )
    _check_conflicts(full, sample, MANUAL_AUDIT_JUDGEMENTS, ("manual_audit.csv", MANUAL_SAMPLE_FILE), report)


def validate_json_gold(root: Path, report: Report) -> None:
    """Format of retrieval_questions.json and risk_cases.json. Blank entries are not errors."""
    chunk_ids = _known_chunk_ids(root)

    path = root / "data" / "gold" / "retrieval_questions.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        questions = data.get("questions", [])
        ids = [q.get("id") for q in questions]
        if len(ids) != len(set(ids)):
            report.error(f"{path.name}: duplicate question ids")
        blank = 0
        for q in questions:
            text, expected = (q.get("question") or "").strip(), q.get("expected_chunk_ids") or []
            if not text and not expected:
                blank += 1
                continue
            if not text:
                report.error(f"{path.name} {q.get('id')}: expected_chunk_ids given but the question is empty")
            if not expected:
                report.error(f"{path.name} {q.get('id')}: no expected_chunk_ids")
            for cid in expected:
                if chunk_ids and cid not in chunk_ids:
                    report.error(f"{path.name} {q.get('id')}: chunk id {cid} does not exist")
        report.not_done[path.name] = blank
        if "TEMPLATE" in data.get("status", "") or "DRAFT" in data.get("status", ""):
            report.warn(f"{path.name}: status still says TEMPLATE or DRAFT")

    path = root / "data" / "gold" / "risk_cases.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        blank = 0
        for case in data.get("cases", []):
            text, tier = (case.get("description") or "").strip(), (case.get("expected_tier") or "").strip()
            if not text and not tier and not case.get("expected_chunk_ids"):
                blank += 1
                continue
            if not text:
                report.error(f"{path.name} {case.get('id')}: tier or chunk ids given but the description is empty")
            if tier not in TIERS:
                report.error(f"{path.name} {case.get('id')}: expected_tier {tier!r} not in {TIERS}")
            for cid in case.get("expected_chunk_ids") or []:
                if chunk_ids and cid not in chunk_ids:
                    report.error(f"{path.name} {case.get('id')}: chunk id {cid} does not exist")
        report.not_done[path.name] = blank
        if "TEMPLATE" in data.get("status", "") or "DRAFT" in data.get("status", ""):
            report.warn(f"{path.name}: status still says TEMPLATE or DRAFT")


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
    # Empty cells inside started rows are expected while you work, so show a count.
    empty = [w for w in report.warnings if w.endswith("is empty")]
    for message in report.warnings:
        if not message.endswith("is empty"):
            print("WARNING", message)
    print("\nNot done yet (blank rows or entries): "
          + ", ".join(f"{name} {count}" for name, count in report.not_done.items()))
    print(f"{len(report.errors)} error(s), {len(report.warnings)} warning(s) "
          f"({len(empty)} empty cells in rows you have started)")
    raise SystemExit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
