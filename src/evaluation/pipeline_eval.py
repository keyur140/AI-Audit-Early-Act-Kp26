"""Evaluation of the retrieval and LLM stages against the gold data in data/gold/.

    evaluate_retrieval        recall at k and mean reciprocal rank (no LLM)
    evaluate_risk_classifier  accuracy of the risk tier over repeated runs (LLM)
    evaluate_extraction       grounding (hallucination) rate, stability across
                              runs and coverage of the gold checklist (LLM)
    evaluate_report_narrative share of LLM-written sentences rejected by the
                              number and citation checks (LLM)
    compare_with_manual_audit agreement between automated and manual statuses

The LLM functions take the LLM client as a parameter, so tests can pass a fake.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pandas as pd

from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import extract_for_articles
from regulation_mapper.llm import QUOTE_TOO_SHORT, LLMClient
from regulation_mapper.retrieval import Retriever
from regulation_mapper.risk import classify_risk, retrieve_classification_passages
from reporting.narrative import llm_narrative

from .metrics import accuracy, cohen_kappa, hit_at_k, recall_at_k, reciprocal_rank, summarise


def load_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------

def evaluate_retrieval(
    retriever: Retriever, gold: dict, ks: tuple[int, ...] = (1, 3, 5, 10)
) -> tuple[pd.DataFrame, dict]:
    """Score retrieval on the gold questions.

    Returns (one row per question, summary dict with the mean of each metric).
    """
    filters = gold.get("filters", {})
    # Blank template entries (no question yet) are skipped.
    questions = [q for q in gold.get("questions", []) if (q.get("question") or "").strip() and q.get("expected_chunk_ids")]
    if not questions:
        return pd.DataFrame(), {"n_questions": 0, "note": "no gold questions written yet"}
    rows = []
    for item in questions:
        hits = retriever.search(item["question"], k=max(ks), **filters)
        retrieved = [hit.chunk.chunk_id for hit in hits]
        expected = item["expected_chunk_ids"]
        row = {"id": item["id"], "question": item["question"], "top_hit": retrieved[0] if retrieved else ""}
        for k in ks:
            row[f"hit@{k}"] = hit_at_k(retrieved, expected, k)
            row[f"recall@{k}"] = recall_at_k(retrieved, expected, k)
        row["reciprocal_rank"] = reciprocal_rank(retrieved, expected)
        rows.append(row)

    table = pd.DataFrame(rows)
    summary = {"n_questions": len(table), "mrr": float(table["reciprocal_rank"].mean())}
    for k in ks:
        summary[f"hit@{k}"] = float(table[f"hit@{k}"].mean())
        summary[f"recall@{k}"] = float(table[f"recall@{k}"].mean())
    return table, summary


# ---------------------------------------------------------------------------
# Risk classifier
# ---------------------------------------------------------------------------

def evaluate_risk_classifier(
    retriever: Retriever, llm: LLMClient, gold: dict, n_runs: int = 5
) -> tuple[pd.DataFrame, dict]:
    """Classify every gold case n_runs times and score against the expected tier."""
    # Blank template entries (no description yet) are skipped.
    cases = [c for c in gold.get("cases", []) if (c.get("description") or "").strip() and c.get("expected_tier")]
    if not cases:
        return pd.DataFrame(), {"n_cases": 0, "note": "no gold risk cases written yet"}
    rows = []
    for run in range(1, n_runs + 1):
        for case in cases:
            passages = retrieve_classification_passages(retriever, case["description"])
            answer = classify_risk(case["description"], passages, llm)
            passage_ids = [p.chunk_id for p in passages]
            rows.append(
                {
                    "run": run,
                    "id": case["id"],
                    "expected": case["expected_tier"],
                    "predicted": answer.tier,
                    "llm_tier": answer.llm_tier,
                    "correct": answer.tier == case["expected_tier"],
                    "grounded": answer.grounded,
                    # Could the LLM have seen the passage it needed?
                    "evidence_retrieved": all(e in passage_ids for e in case["expected_chunk_ids"]),
                }
            )
    table = pd.DataFrame(rows)
    per_run = table.groupby("run")["correct"].mean().tolist()
    # A case is stable when every run gave it the same tier.
    stable = table.groupby("id")["predicted"].nunique().eq(1)
    summary = {
        "n_cases": len(cases),
        "n_runs": n_runs,
        "accuracy": summarise(per_run),
        "ungrounded_rate": float(1 - table["grounded"].mean()),
        "share_of_cases_stable_across_runs": float(stable.mean()),
        "evidence_retrieved_rate": float(table["evidence_retrieved"].mean()),
    }
    return table, summary


# ---------------------------------------------------------------------------
# Requirement extraction
# ---------------------------------------------------------------------------

def load_gold_checklist(gold_dir: str | Path) -> list[dict]:
    """Passage-level gold rows built from requirement_gold.csv and missed_requirements.csv.

    Returns one dict per judged passage: {"chunk_id", "contains_requirement", "gold_testability"}.
    A passage contains a requirement if any requirement you judged real, or any
    requirement you listed as missed, cites it. Its gold testability is that of
    the first such requirement. Rows you have not judged are ignored.
    """
    gold_dir = Path(gold_dir)
    passages: dict[str, dict] = {}

    def add(chunk_id: str, is_real: bool, testability: str) -> None:
        entry = passages.setdefault(
            chunk_id, {"chunk_id": chunk_id, "contains_requirement": "no", "gold_testability": ""}
        )
        if is_real:
            entry["contains_requirement"] = "yes"
            if not entry["gold_testability"]:
                entry["gold_testability"] = testability

    for path, is_missed in ((gold_dir / "requirement_gold.csv", False), (gold_dir / "missed_requirements.csv", True)):
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):   # each row becomes a dict keyed by the header
                if is_missed:
                    if row.get("requirement_text", "").strip() and row.get("chunk_id", "").strip():
                        add(row["chunk_id"].strip(), True, row.get("gold_testability", "").strip().lower())
                    continue
                verdict = row.get("is_requirement", "").strip().lower()
                if not verdict:
                    continue
                for chunk_id in row.get("chunk_ids", "").split():
                    add(chunk_id, verdict == "yes", row.get("gold_testability", "").strip().lower())
    return list(passages.values())


def evaluate_extraction(
    chunks: list[Chunk],
    llm: LLMClient,
    articles: list[str],
    gold_checklist: list[dict] | None = None,
    n_runs: int = 5,
) -> tuple[pd.DataFrame, dict]:
    """Run the extractor n_runs times and measure grounding, stability and coverage.

    Two failure rates are reported separately:
        hallucination_rate   share of requirements whose citation or quote is
                             false (cites a passage that was not shown, or
                             quotes words that are not in the cited passage)
        unverifiable_rate    share whose quote is genuine but too short to
                             count as evidence
    Both kinds are left out of reports, but only the first is a hallucination.
    """
    rows = []
    for run in range(1, n_runs + 1):
        for result in extract_for_articles(chunks, llm, articles):
            for requirement in result.requirements:
                rows.append(
                    {
                        "run": run,
                        "article": result.article,
                        "requirement_id": requirement.requirement_id,
                        "testability": requirement.testability,
                        "grounded": requirement.grounded,
                        # Failed only because the (genuine) quote is too short?
                        "only_too_short": bool(requirement.grounding_problems)
                        and set(requirement.grounding_problems) == {QUOTE_TOO_SHORT},
                        "chunk_ids": requirement.chunk_ids,
                    }
                )
    table = pd.DataFrame(rows)
    if table.empty:
        return table, {"n_runs": n_runs, "note": "no requirements were extracted"}

    counts = table.groupby("run").size().tolist()
    table["hallucinated"] = ~table["grounded"] & ~table["only_too_short"]   # ~ is "not"
    hallucination = table.groupby("run")["hallucinated"].mean().tolist()
    unverifiable = table.groupby("run")["only_too_short"].mean().tolist()
    summary = {
        "n_runs": n_runs,
        "requirements_per_run": summarise([float(c) for c in counts]),
        "hallucination_rate": summarise(hallucination),
        "unverifiable_rate": summarise(unverifiable),
        "testability_share": table["testability"].value_counts(normalize=True).to_dict(),
    }

    if gold_checklist:
        gold_yes = {row["chunk_id"] for row in gold_checklist if row["contains_requirement"].strip().lower() == "yes"}
        gold_no = {row["chunk_id"] for row in gold_checklist if row["contains_requirement"].strip().lower() == "no"}
        gold_class = {row["chunk_id"]: row["gold_testability"].strip() for row in gold_checklist if row["gold_testability"].strip()}
        coverage, false_extraction, agreement = [], [], []
        for _, run_table in table[table["grounded"]].groupby("run"):
            cited = {cid for ids in run_table["chunk_ids"] for cid in ids}
            if gold_yes:
                coverage.append(len(cited & gold_yes) / len(gold_yes))
            if gold_no:
                false_extraction.append(len(cited & gold_no) / len(gold_no))
            # Testability agreement: compare each requirement with the gold class of its first passage.
            pairs = [
                (row["testability"], gold_class[row["chunk_ids"][0]])
                for _, row in run_table.iterrows()
                if row["chunk_ids"] and row["chunk_ids"][0] in gold_class
            ]
            if pairs:
                agreement.append(accuracy([p[0] for p in pairs], [p[1] for p in pairs]))
        if coverage:
            summary["gold_passage_coverage"] = summarise(coverage)
        if false_extraction:
            summary["extraction_from_non_requirement_passages"] = summarise(false_extraction)
        if agreement:
            summary["testability_agreement_with_gold"] = summarise(agreement)
    else:
        summary["note"] = "gold checklist not filled in yet: coverage and testability agreement not computed"
    return table, summary


# ---------------------------------------------------------------------------
# Report narrative
# ---------------------------------------------------------------------------

def evaluate_report_narrative(audit_output: dict, llm: LLMClient, n_runs: int = 5) -> dict:
    """How often does LLM-written narrative break the number and citation rules?

    Faithfulness is enforced by construction (rejected sentences never reach
    the report), so the interesting number is how many sentences get rejected.
    """
    results_by_id = {entry["result_id"]: entry for entry in audit_output["results"]}
    groups: dict[str, list[dict]] = {}
    for entry in audit_output["results"]:
        groups.setdefault(entry["requirement_ref"], []).append(entry)

    rejection_rates, reasons = [], []
    for _ in range(n_runs):
        accepted_total = rejected_total = 0
        for entries in groups.values():
            accepted, rejected = llm_narrative(entries, results_by_id, llm)
            accepted_total += len(accepted)
            rejected_total += len(rejected)
            reasons += [item["reason"] for item in rejected]
        total = accepted_total + rejected_total
        rejection_rates.append(rejected_total / total if total else 0.0)
    return {
        "n_runs": n_runs,
        "sentence_rejection_rate": summarise(rejection_rates),
        "rejection_reasons": pd.Series(reasons).value_counts().to_dict() if reasons else {},
    }


# ---------------------------------------------------------------------------
# Manual audit comparison
# ---------------------------------------------------------------------------

def read_manual_statuses(manual_csvs) -> dict[str, str]:
    """{result_id: manual status} from one or more manual-audit files (template and/or sample).

    Rows with no status are ignored. If an id has a status in more than one
    file, the first file wins; validate_gold.py reports such conflicts.
    """
    if isinstance(manual_csvs, (str, Path)):
        manual_csvs = [manual_csvs]
    statuses: dict[str, str] = {}
    for path in manual_csvs:
        path = Path(path)
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                status = (row.get("manual_status") or "").strip().lower()
                if status and row["result_id"] not in statuses:
                    statuses[row["result_id"]] = status
    return statuses


def compare_with_manual_audit(audit_output: dict, manual_csvs) -> dict:
    """Agreement between the automated statuses and the manual audit.

    `manual_csvs` is one path or a list of paths (the full template and the
    sample). Rows where manual_status is empty are ignored, so this works on
    partly filled-in files.
    """
    manual = read_manual_statuses(manual_csvs)
    automated = {entry["result_id"]: entry["status"] for entry in audit_output["results"]}

    pairs = [(automated[rid], status) for rid, status in manual.items() if rid in automated]
    if not pairs:
        return {"n_compared": 0, "note": "no manual statuses filled in yet"}
    auto, human = [p[0] for p in pairs], [p[1] for p in pairs]
    result = {
        "n_compared": len(pairs),
        "n_checks_total": len(automated),
        "agreement": accuracy(auto, human),
        # crosstab: rows = automated status, columns = manual status.
        "confusion": pd.crosstab(
            pd.Series(auto, name="automated"), pd.Series(human, name="manual")
        ).to_dict(),
    }
    if len(set(auto) | set(human)) > 1:
        result["cohen_kappa"] = cohen_kappa(auto, human)
    return result
