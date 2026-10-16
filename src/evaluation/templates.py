"""Generate the EMPTY gold-standard and manual-audit templates in data/gold/.

    python -m evaluation.templates            # refuses to overwrite a file that has entries
    python -m evaluation.templates --force    # overwrite even then (careful)

Templates written:

    requirement_gold.csv     one row per extracted requirement id, for judging
                             each requirement the extractor produced
    missed_requirements.csv  blank rows for requirements the extractor MISSED
    manual_audit.csv         one row per automated check result, for the
                             manual audit

Only identifying and reference columns are filled in (ids, article, the
extractor's text and choices, so you can see what you are judging). Every
judgement column is left empty for you. See docs/gold_standard_guide.md.

The extractor's own testability and applicability are deliberately NOT copied
into your judgement columns, to avoid anchoring your answers to them.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from regulation_mapper.extract import load_extraction

# Column lists. The first group in each is reference information; the rest
# are for you to fill in. validate_gold.py checks against these.
REQUIREMENT_GOLD_COLUMNS = [
    "requirement_id", "article", "paragraphs", "chunk_ids", "extracted_text",
    "is_requirement", "correctly_stated", "gold_testability", "applies_to_system", "notes",
]
REQUIREMENT_GOLD_JUDGEMENTS = ["is_requirement", "correctly_stated", "gold_testability", "applies_to_system"]

MISSED_COLUMNS = ["missed_id", "chunk_id", "requirement_text", "gold_testability", "applies_to_system", "notes"]
MISSED_BLANK_ROWS = 15

MANUAL_AUDIT_COLUMNS = [
    "result_id", "check", "requirement_ref",
    "manual_status", "manual_value", "evidence_reviewed", "agrees_with_reasoning", "notes",
]
MANUAL_AUDIT_JUDGEMENTS = ["manual_status"]


def _has_entries(path: Path, judgement_columns: list[str]) -> bool:
    """True if any judgement cell in an existing file is filled in."""
    if not path.exists():
        return False
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if any((row.get(column) or "").strip() for column in judgement_columns):
                return True
    return False


def _write(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def generate(project_root: str | Path = ".", force: bool = False) -> dict[str, int]:
    """Write the three templates. Returns {file name: rows written}."""
    root = Path(project_root)
    gold_dir = root / "data" / "gold"
    gold_dir.mkdir(parents=True, exist_ok=True)

    requirements = [
        r for result in load_extraction(root / "results" / "requirements.json") for r in result.requirements
    ]
    audit = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))

    plan = [
        (
            gold_dir / "requirement_gold.csv",
            REQUIREMENT_GOLD_COLUMNS,
            REQUIREMENT_GOLD_JUDGEMENTS,
            [
                {
                    "requirement_id": r.requirement_id,
                    "article": r.article,
                    "paragraphs": " ".join(r.paragraphs),
                    "chunk_ids": " ".join(r.chunk_ids),
                    "extracted_text": r.text,
                }
                for r in requirements
            ],
        ),
        (
            gold_dir / "missed_requirements.csv",
            MISSED_COLUMNS,
            ["chunk_id", "requirement_text"],
            [{"missed_id": f"MISSED-{n:02d}"} for n in range(1, MISSED_BLANK_ROWS + 1)],
        ),
        (
            gold_dir / "manual_audit.csv",
            MANUAL_AUDIT_COLUMNS,
            MANUAL_AUDIT_JUDGEMENTS,
            [
                {"result_id": e["result_id"], "check": e["name"], "requirement_ref": e["requirement_ref"]}
                for e in audit["results"]
            ],
        ),
    ]

    written = {}
    for path, columns, judgements, rows in plan:
        if _has_entries(path, judgements) and not force:
            print(f"Skipped {path.name}: it already has entries. Use --force to overwrite.")
            continue
        _write(path, columns, rows)
        written[path.name] = len(rows)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(prog="evaluation.templates")
    parser.add_argument("--force", action="store_true", help="overwrite files that already have entries")
    args = parser.parse_args()
    for name, count in generate(".", force=args.force).items():
        print(f"Wrote data/gold/{name} ({count} rows)")


if __name__ == "__main__":
    main()
