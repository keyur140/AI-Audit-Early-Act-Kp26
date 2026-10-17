"""Generate the EMPTY gold-standard and manual-audit templates, and label-free samples.

    python -m evaluation.templates                 # the five empty templates
    python -m evaluation.templates --samples       # the two random samples to label
    python -m evaluation.templates --force         # overwrite files that already have entries (careful)

Templates written to data/gold/:

    requirement_gold.csv      one row per extracted requirement id
    missed_requirements.csv   blank rows for requirements the extractor MISSED
    manual_audit.csv          one row per automated check result
    retrieval_questions.json  blank question entries for the retrieval evaluation
    risk_cases.json           blank system descriptions for the risk-tier evaluation

Samples written to data/gold/ (random, with a recorded seed):

    requirement_gold_sample.csv   40 extracted requirements
    manual_audit_sample.csv       10 automated checks

Only identifying and reference columns are filled in: ids, article, paragraph,
cited passage ids and the extracted text, which is the item being judged.
Every judgement column is left empty. No label produced by the tools (the
extractor's testability, the grounding result, the applicability decision,
the pipeline's statuses or its link to a provision) and no draft judgement
is copied into any template or sample. See docs/gold_standard_guide.md.

This module never reads the *_ai_draft files.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

from regulation_mapper.extract import load_extraction
from regulation_mapper.risk import TIERS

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

# The sample of checks hides requirement_ref too: it is the pipeline's own
# link from a check to a provision, i.e. a tool label.
MANUAL_SAMPLE_COLUMNS = [
    "result_id", "check",
    "manual_status", "manual_value", "evidence_reviewed", "agrees_with_reasoning", "notes",
]

REQUIREMENT_SAMPLE_FILE = "requirement_gold_sample.csv"
MANUAL_SAMPLE_FILE = "manual_audit_sample.csv"
SAMPLE_SEED = 20261017            # recorded in the research log and the guide
REQUIREMENT_SAMPLE_SIZE = 40
CHECK_SAMPLE_SIZE = 10

RETRIEVAL_TEMPLATE_SLOTS = 15
RISK_TEMPLATE_SLOTS = 10
TEMPLATE_STATUS = "TEMPLATE: to be written by Keyur. When finished, replace this text with who wrote it and when."


def retrieval_template() -> dict:
    """Empty retrieval_questions.json: the format only, no questions."""
    return {
        "status": TEMPLATE_STATUS,
        "notes": (
            "One entry per question. question: a question about the EU AI Act, in your own words. "
            "expected_chunk_ids: the chunk id(s) in regulations/clean/eu_ai_act.jsonl that answer it. "
            "Leave unused entries blank or delete them; add more with the next ids."
        ),
        # The part of the Act the retrieval evaluation searches (articles and annexes only).
        "filters": {"source": "eu_ai_act", "section_type": ["article", "annex"]},
        "questions": [
            {"id": f"RQ-{n:02d}", "question": "", "expected_chunk_ids": []}
            for n in range(1, RETRIEVAL_TEMPLATE_SLOTS + 1)
        ],
    }


def risk_template() -> dict:
    """Empty risk_cases.json: the format only, no cases."""
    return {
        "status": TEMPLATE_STATUS,
        "notes": (
            "One entry per case. description: a short description of an AI system, in your own words. "
            f"expected_tier: one of {', '.join(TIERS)}. "
            "expected_chunk_ids: the passage(s) in regulations/clean/eu_ai_act.jsonl that support the tier "
            "(may stay empty for not_covered_by_retrieved or insufficient_context). "
            "Leave unused entries blank or delete them; add more with the next ids."
        ),
        "cases": [
            {"id": f"RC-{n:02d}", "description": "", "expected_tier": "", "expected_chunk_ids": []}
            for n in range(1, RISK_TEMPLATE_SLOTS + 1)
        ],
    }


def _has_entries(path: Path, judgement_columns: list[str]) -> bool:
    """True if any judgement cell in an existing CSV file is filled in."""
    if not path.exists():
        return False
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if any((row.get(column) or "").strip() for column in judgement_columns):
                return True
    return False


def _json_has_entries(path: Path, list_key: str, text_key: str) -> bool:
    """True if any entry of an existing JSON template has its main text filled in."""
    if not path.exists():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    return any((entry.get(text_key) or "").strip() for entry in data.get(list_key, []))


def _write(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _requirement_reference_row(requirement) -> dict:
    """Reference columns only: what is being judged and where it comes from."""
    return {
        "requirement_id": requirement.requirement_id,
        "article": requirement.article,
        "paragraphs": " ".join(requirement.paragraphs),
        "chunk_ids": " ".join(requirement.chunk_ids),
        "extracted_text": requirement.text,
    }


def _load_inputs(root: Path) -> tuple[list, dict]:
    requirements = [
        r for result in load_extraction(root / "results" / "requirements.json") for r in result.requirements
    ]
    audit = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))
    return requirements, audit


def generate(project_root: str | Path = ".", force: bool = False) -> dict[str, int]:
    """Write the five empty templates. Returns {file name: rows or entries written}."""
    root = Path(project_root)
    gold_dir = root / "data" / "gold"
    gold_dir.mkdir(parents=True, exist_ok=True)
    requirements, audit = _load_inputs(root)

    csv_plan = [
        (gold_dir / "requirement_gold.csv", REQUIREMENT_GOLD_COLUMNS, REQUIREMENT_GOLD_JUDGEMENTS,
         [_requirement_reference_row(r) for r in requirements]),
        (gold_dir / "missed_requirements.csv", MISSED_COLUMNS, ["chunk_id", "requirement_text"],
         [{"missed_id": f"MISSED-{n:02d}"} for n in range(1, MISSED_BLANK_ROWS + 1)]),
        (gold_dir / "manual_audit.csv", MANUAL_AUDIT_COLUMNS, MANUAL_AUDIT_JUDGEMENTS,
         [{"result_id": e["result_id"], "check": e["name"], "requirement_ref": e["requirement_ref"]}
          for e in audit["results"]]),
    ]
    written = {}
    for path, columns, judgements, rows in csv_plan:
        if _has_entries(path, judgements) and not force:
            print(f"Skipped {path.name}: it already has entries. Use --force to overwrite.")
            continue
        _write(path, columns, rows)
        written[path.name] = len(rows)

    json_plan = [
        (gold_dir / "retrieval_questions.json", "questions", "question", retrieval_template()),
        (gold_dir / "risk_cases.json", "cases", "description", risk_template()),
    ]
    for path, list_key, text_key, template in json_plan:
        if _json_has_entries(path, list_key, text_key) and not force:
            print(f"Skipped {path.name}: it already has entries. Use --force to overwrite.")
            continue
        path.write_text(json.dumps(template, indent=2), encoding="utf-8")
        written[path.name] = len(template[list_key])
    return written


def generate_samples(
    project_root: str | Path = ".",
    seed: int = SAMPLE_SEED,
    n_requirements: int = REQUIREMENT_SAMPLE_SIZE,
    n_checks: int = CHECK_SAMPLE_SIZE,
    force: bool = False,
) -> dict[str, list[str]]:
    """Write the two random samples to label. Returns {file name: sampled ids}.

    Simple random samples without replacement. The ids are sorted before
    sampling so the result depends only on the seed, and the sampled rows keep
    the order of the source files (article order) to make labelling easier.
    """
    root = Path(project_root)
    gold_dir = root / "data" / "gold"
    gold_dir.mkdir(parents=True, exist_ok=True)
    requirements, audit = _load_inputs(root)

    requirement_ids = sorted(r.requirement_id for r in requirements)
    chosen_requirements = set(random.Random(seed).sample(requirement_ids, n_requirements))
    check_ids = sorted(e["result_id"] for e in audit["results"])
    # A different seed for the second sample, so the two draws are independent.
    chosen_checks = set(random.Random(seed + 1).sample(check_ids, n_checks))

    plan = [
        (gold_dir / REQUIREMENT_SAMPLE_FILE, REQUIREMENT_GOLD_COLUMNS, REQUIREMENT_GOLD_JUDGEMENTS,
         [_requirement_reference_row(r) for r in requirements if r.requirement_id in chosen_requirements]),
        (gold_dir / MANUAL_SAMPLE_FILE, MANUAL_SAMPLE_COLUMNS, MANUAL_AUDIT_JUDGEMENTS,
         [{"result_id": e["result_id"], "check": e["name"]}
          for e in audit["results"] if e["result_id"] in chosen_checks]),
    ]
    written = {}
    for path, columns, judgements, rows in plan:
        if _has_entries(path, judgements) and not force:
            print(f"Skipped {path.name}: it already has entries. Use --force to overwrite.")
            continue
        _write(path, columns, rows)
        id_column = columns[0]
        written[path.name] = [row[id_column] for row in rows]
    return written


def main() -> None:
    parser = argparse.ArgumentParser(prog="evaluation.templates")
    parser.add_argument("--samples", action="store_true", help="write the two random samples instead of the templates")
    parser.add_argument("--seed", type=int, default=SAMPLE_SEED, help="random seed for the samples")
    parser.add_argument("--force", action="store_true", help="overwrite files that already have entries")
    args = parser.parse_args()
    if args.samples:
        for name, ids in generate_samples(".", seed=args.seed, force=args.force).items():
            print(f"Wrote data/gold/{name} ({len(ids)} rows, seed {args.seed})")
    else:
        for name, count in generate(".", force=args.force).items():
            print(f"Wrote data/gold/{name} ({count} rows or entries)")


if __name__ == "__main__":
    main()
