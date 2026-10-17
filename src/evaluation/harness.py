"""Evaluation harness: score the pipeline against your gold files and collect every metric.

    python -m evaluation.harness

Reads (all optional; whatever is missing is reported as "not available"):

    data/gold/requirement_gold.csv       your judgement of extracted requirements (full template)
    data/gold/requirement_gold_sample.csv  your judgement of the random sample of 40
    data/gold/missed_requirements.csv    requirements the extractor missed
    data/gold/manual_audit.csv           your manual audit statuses (full template)
    data/gold/manual_audit_sample.csv    your manual audit of the random sample of 10
    data/gold/manual_audit_time.csv      your timed sessions (timer.py)
    results/requirements.json            the extractor's output
    results/applicability.json           the applicability filter's decisions
    results/audit_results.json           the automated audit
    results/timings.json                 how long each automated step took
    results/evaluation/*.json, *.csv     retrieval, risk, five-run and seeded-fault results

Writes:

    results/evaluation/harness_summary.json
    results/evaluation/requirement_agreement.csv   one row per judged requirement

Definitions (for the methods chapter):

    precision        extracted requirements you judged real / extracted requirements you judged,
                     with a 95% Wilson interval (important when only a sample is judged)
    recall           extracted requirements you judged real /
                     (those + requirements you listed as missed). When only a sample is
                     judged, the number of real extracted requirements is estimated as
                     precision x all extracted, and recall is reported as an estimate.
                     Recall assumes missed_requirements.csv lists every missed obligation.
    unsupported rate extracted requirements you judged not real / judged (a content-level
                     hallucination measure, complementing the citation-level grounding check)
    agreement        share of requirements where your class equals the pipeline's, with
                     Cohen's kappa correcting for chance agreement

The harness only reads your files, never the *_ai_draft files. Run validate_gold.py first
to catch format problems.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pandas as pd

from regulation_mapper.extract import load_extraction

from .metrics import accuracy, cohen_kappa, wilson_interval
from .pipeline_eval import compare_with_manual_audit
from .templates import MANUAL_SAMPLE_FILE, REQUIREMENT_SAMPLE_FILE
from .timer import total_minutes
from .timings import load_timings


def _read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _norm(value: str | None) -> str:
    return (value or "").strip().lower()


def _agreement(predicted: list[str], gold: list[str]) -> dict:
    """Accuracy, kappa and confusion counts for two lists of labels."""
    if not gold:
        return {"n": 0}
    result = {"n": len(gold), "agreement": accuracy(predicted, gold)}
    if len(set(predicted) | set(gold)) > 1:
        result["cohen_kappa"] = cohen_kappa(predicted, gold)
    result["confusion"] = (
        pd.crosstab(pd.Series(predicted, name="pipeline"), pd.Series(gold, name="gold")).to_dict()
    )
    return result


def judged_requirement_rows(root: Path) -> tuple[dict[str, dict], dict[str, str]]:
    """Judged rows from the full template and the sample: ({id: row}, {id: file name}).

    A row counts as judged once is_requirement is filled in. If the same id is
    judged in both files, the full template wins (validate_gold.py reports it).
    """
    rows: dict[str, dict] = {}
    source: dict[str, str] = {}
    for name in ("requirement_gold.csv", REQUIREMENT_SAMPLE_FILE):
        for row in _read_csv(root / "data" / "gold" / name):
            rid = row["requirement_id"].strip()
            if _norm(row.get("is_requirement")) and rid not in rows:
                rows[rid], source[rid] = row, name
    return rows, source


def requirement_metrics(root: Path) -> tuple[dict, pd.DataFrame]:
    """Precision, recall, correctness and per-requirement agreement for the extractor."""
    gold_rows, gold_source = judged_requirement_rows(root)
    missed = [r for r in _read_csv(root / "data" / "gold" / "missed_requirements.csv") if r.get("requirement_text", "").strip()]
    requirements_file = root / "results" / "requirements.json"
    if not requirements_file.exists():
        return {"note": "results/requirements.json not found"}, pd.DataFrame()

    extracted = {r.requirement_id: r for x in load_extraction(requirements_file) for r in x.requirements}
    applicability_file = root / "results" / "applicability.json"
    applicable = {}
    if applicability_file.exists():
        applicable = {a["requirement_id"]: a["applicable"] for a in json.loads(applicability_file.read_text(encoding="utf-8"))}

    rows = []
    for rid, requirement in extracted.items():
        gold = gold_rows.get(rid, {})
        verdict = _norm(gold.get("is_requirement"))
        if not verdict:
            continue   # not judged yet
        rows.append(
            {
                "requirement_id": rid,
                "grounded": requirement.grounded,
                "is_requirement": verdict,
                "correctly_stated": _norm(gold.get("correctly_stated")),
                "pipeline_testability": requirement.testability,
                "gold_testability": _norm(gold.get("gold_testability")),
                "pipeline_applies": "yes" if applicable.get(rid, True) else "no",
                "gold_applies": _norm(gold.get("applies_to_system")),
            }
        )
    table = pd.DataFrame(rows)
    summary: dict = {
        "n_extracted": len(extracted),
        "n_judged": len(table),
        "judged_from": pd.Series(list(gold_source.values()), dtype=str).value_counts().to_dict(),
        "n_missed_listed": len(missed),
    }
    if table.empty:
        summary["note"] = "no requirement has been judged yet (template or sample)"
        return summary, table

    real = table[table["is_requirement"] == "yes"]
    summary["precision"] = len(real) / len(table)
    summary["precision_ci95"] = wilson_interval(len(real), len(table))
    summary["unsupported_rate"] = 1 - summary["precision"]
    if len(table) == len(extracted):
        summary["recall"] = len(real) / (len(real) + len(missed)) if (len(real) + len(missed)) else None
    else:
        # Only a sample is judged: scale the share of real requirements to all extracted ones.
        estimated_real = summary["precision"] * len(extracted)
        summary["recall_estimated"] = (
            estimated_real / (estimated_real + len(missed)) if (estimated_real + len(missed)) else None
        )
        summary["note"] = (
            f"Judged a sample of {len(table)} of {len(extracted)} extracted requirements: precision and "
            "agreement describe the sample (see precision_ci95); recall is an estimate and assumes "
            "missed_requirements.csv lists every obligation missed in Articles 9 to 15."
        )
    # Precision among only the requirements that passed the grounding check (those a report would show).
    grounded = table[table["grounded"]]
    summary["precision_grounded_only"] = (grounded["is_requirement"] == "yes").mean() if len(grounded) else None
    summary["correctly_stated_share"] = real["correctly_stated"].value_counts(normalize=True).to_dict()

    judged_testability = real[real["gold_testability"] != ""]
    summary["testability"] = _agreement(
        judged_testability["pipeline_testability"].tolist(), judged_testability["gold_testability"].tolist()
    )
    judged_applies = real[real["gold_applies"] != ""]
    summary["applicability"] = _agreement(
        judged_applies["pipeline_applies"].tolist(), judged_applies["gold_applies"].tolist()
    )

    table["testability_agrees"] = table["pipeline_testability"] == table["gold_testability"]
    table["applicability_agrees"] = table["pipeline_applies"] == table["gold_applies"]
    return summary, table


def hallucination_metrics(root: Path) -> dict:
    """Citation-level hallucination from the grounding check (single run and five runs)."""
    out = {}
    requirements_file = root / "results" / "requirements.json"
    if requirements_file.exists():
        requirements = [r for x in load_extraction(requirements_file) for r in x.requirements]
        false_quote = [
            r for r in requirements
            if not r.grounded and any("too short" not in p for p in r.grounding_problems)
        ]
        out["single_run"] = {
            "n": len(requirements),
            "hallucination_rate": len(false_quote) / len(requirements) if requirements else None,
        }
    five_runs = root / "results" / "evaluation" / "extraction_summary.json"
    if five_runs.exists():
        data = json.loads(five_runs.read_text(encoding="utf-8"))
        out["five_runs"] = {
            "hallucination_rate": data.get("hallucination_rate"),
            "unverifiable_rate": data.get("unverifiable_rate"),
            "requirements_per_run": data.get("requirements_per_run"),
        }
    return out


def seeded_fault_metrics(root: Path) -> dict:
    """Detection of each target check under each fault, set against its false-alarm rate."""
    path = root / "results" / "evaluation" / "seeded_faults_model_summary.csv"
    if not path.exists():
        return {"note": "seeded-fault results not found"}
    summary = pd.read_csv(path)
    clean = summary[summary["scenario"] == "clean"].set_index("check_id")["detection_rate"]
    rows = []
    for _, row in summary[summary["is_target_check"]].iterrows():
        rows.append(
            {
                "scenario": row["scenario"],
                "severity": row["severity"],
                "check_id": row["check_id"],
                "detection_rate": row["detection_rate"],
                "false_alarm_rate": clean.get(row["check_id"]),
                "flag_rate": row["flag_rate"],
            }
        )
    logging_path = root / "results" / "evaluation" / "seeded_faults_logging_summary.csv"
    logging = pd.read_csv(logging_path).to_dict(orient="records") if logging_path.exists() else []
    return {"model_checks": rows, "logging_check": logging}


def time_metrics(root: Path) -> dict:
    manual_minutes, sessions = total_minutes(root)
    timings = load_timings(root)
    automated_seconds = sum(step["seconds"] for step in timings.values())
    return {
        "manual_minutes": manual_minutes,
        "manual_sessions": sessions,
        "automated_seconds_by_step": {step: t["seconds"] for step, t in timings.items()},
        "automated_minutes_total": automated_seconds / 60,
        "note": "Automated time excludes your time reviewing its output, which the timer can also record.",
    }


def _load(root: Path, name: str):
    path = root / "results" / "evaluation" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def run_harness(project_root: str | Path = ".") -> dict:
    root = Path(project_root)
    out_dir = root / "results" / "evaluation"
    out_dir.mkdir(parents=True, exist_ok=True)

    requirements, table = requirement_metrics(root)
    if not table.empty:
        table.to_csv(out_dir / "requirement_agreement.csv", index=False)

    audit_file = root / "results" / "audit_results.json"
    manual = {"note": "results/audit_results.json not found"}
    reasoning = {}
    manual_file = root / "data" / "gold" / "manual_audit.csv"
    if not manual_file.exists() and not (root / "data" / "gold" / MANUAL_SAMPLE_FILE).exists():
        manual = {"note": "no manual audit file found"}
    elif audit_file.exists():
        audit = json.loads(audit_file.read_text(encoding="utf-8"))
        manual = compare_with_manual_audit(audit, [manual_file, root / "data" / "gold" / MANUAL_SAMPLE_FILE])
        rows = _read_csv(manual_file) + _read_csv(root / "data" / "gold" / MANUAL_SAMPLE_FILE)
        answers = [_norm(r.get("agrees_with_reasoning")) for r in rows if _norm(r.get("agrees_with_reasoning"))]
        reasoning = pd.Series(answers).value_counts().to_dict() if answers else {}

    summary = {
        "requirements_vs_gold": requirements,
        "hallucination": hallucination_metrics(root),
        "manual_audit_agreement": manual,
        "manual_agrees_with_pipeline_reasoning": reasoning,
        "retrieval": _load(root, "retrieval_summary.json"),
        "risk_classification": _load(root, "risk_classifier_summary.json"),
        "narrative_five_runs": _load(root, "narrative_summary.json"),
        "seeded_faults": seeded_fault_metrics(root),
        "time": time_metrics(root),
    }
    (out_dir / "harness_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    return summary


def main() -> None:
    summary = run_harness(".")
    req = summary["requirements_vs_gold"]
    print("Requirements vs gold:", {k: req.get(k) for k in ("n_judged", "precision", "recall", "unsupported_rate")}
          if "precision" in req else req.get("note"))
    print("Manual audit:", summary["manual_audit_agreement"].get("agreement", summary["manual_audit_agreement"].get("note")))
    print("Time:", f"manual {summary['time']['manual_minutes']:.1f} min,",
          f"automated {summary['time']['automated_minutes_total']:.1f} min")
    print("Saved results/evaluation/harness_summary.json")


if __name__ == "__main__":
    main()
