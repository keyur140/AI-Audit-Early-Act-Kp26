# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Collect every headline number of the frozen results into one facts file.

KP26 habit "code writes every number": the README, docs/RESULTS.md and the wiki never contain a typed result.
They are rendered from templates whose placeholders name a fact in docs/kp26/facts.json, and this script is the
only place where those facts are computed. It only READS the frozen results; it never changes them.

    python tools/kp26_facts.py            # writes docs/kp26/facts.json
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import benchmarks

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "kp26" / "facts.json"


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows(rel: str) -> list[dict]:
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def seeded_fault_facts() -> dict[str, float]:
    """Detection rate of the target checks at the strongest severity of each planted fault."""
    facts: dict[str, float] = {}
    model = [r for r in rows("results/evaluation/seeded_faults_model_summary.csv") if r["is_target_check"] == "True"]
    by_scenario: dict[str, list[dict]] = {}
    for r in model:
        by_scenario.setdefault(r["scenario"], []).append(r)
    for scenario, items in sorted(by_scenario.items()):
        top = max(float(r["severity"]) for r in items)
        strongest = [r for r in items if float(r["severity"]) == top]
        best = max(float(r["detection_rate"]) for r in strongest)
        facts[f"fault_{scenario}_severity"] = top
        facts[f"fault_{scenario}_best_detection"] = best
        facts[f"fault_{scenario}_runs"] = int(strongest[0]["runs"])
    clean = [r for r in rows("results/evaluation/seeded_faults_model_summary.csv") if r["scenario"] == "clean"]
    facts["fault_clean_false_alarm_max"] = max(float(r["detection_rate"]) for r in clean)
    logging = rows("results/evaluation/seeded_faults_logging_summary.csv")
    target = [r for r in logging if r["is_target_check"] == "True"]
    facts["fault_logging_scenarios"] = len(target)
    facts["fault_logging_detected"] = sum(float(r["detection_rate"]) == 1.0 for r in target)
    facts["fault_logging_clean_false_alarm"] = max(float(r["detection_rate"]) for r in logging if r["scenario"] == "clean")
    return facts


def build() -> dict[str, float]:
    f: dict[str, float] = {}

    audit = load("results/audit_results.json")
    results = audit["results"]
    status = Counter(r["status"] for r in results)
    f["audit_checks"] = len(results)
    f["audit_pass"] = status.get("pass", 0)
    f["audit_fail"] = status.get("fail", 0)
    f["audit_needs_review"] = status.get("needs_review", 0)
    f["audit_check_families"] = len({r["check_id"].split("-")[0] for r in results})
    f["audit_models"] = len(audit["run"]["models"])
    f["data_train_rows"] = audit["dataset"]["train"]["n_rows"]
    f["data_test_rows"] = audit["dataset"]["test"]["n_rows"]
    f["data_features"] = audit["dataset"]["n_features"]

    reqs = load("results/requirements.json")
    f["req_articles"] = len(reqs)
    f["req_extracted"] = sum(len(a["requirements"]) for a in reqs)
    f["req_first_article"] = min(int(a["article"]) for a in reqs)
    f["req_last_article"] = max(int(a["article"]) for a in reqs)
    for a in reqs:
        f[f"req_art_{a['article']}"] = len(a["requirements"])

    h = load("results/evaluation/harness_summary.json")
    g = h["requirements_vs_gold"]
    f["gold_req_judged"] = g["n_judged"]
    f["gold_req_extracted"] = g["n_extracted"]
    f["gold_precision"] = g["precision"]
    f["gold_precision_lo"] = g["precision_ci95"][0]
    f["gold_precision_hi"] = g["precision_ci95"][1]
    f["gold_recall_est"] = g["recall_estimated"]
    f["gold_correct_yes"] = g["correctly_stated_share"]["yes"]
    f["gold_correct_partly"] = g["correctly_stated_share"]["partly"]
    f["gold_testability_agree"] = g["testability"]["agreement"]
    f["gold_testability_kappa"] = g["testability"]["cohen_kappa"]
    f["gold_testability_n"] = g["testability"]["n"]
    f["gold_applicability_agree"] = g["applicability"]["agreement"]
    f["gold_applicability_kappa"] = g["applicability"]["cohen_kappa"]

    ext = load("results/evaluation/extraction_summary.json")
    f["ext_runs"] = ext["n_runs"]
    f["ext_per_run_mean"] = ext["requirements_per_run"]["mean"]
    f["ext_per_run_min"] = ext["requirements_per_run"]["min"]
    f["ext_per_run_max"] = ext["requirements_per_run"]["max"]
    f["ext_hallucination"] = ext["hallucination_rate"]["mean"]
    f["ext_unverifiable"] = ext["unverifiable_rate"]["mean"]
    f["ext_share_human"] = ext["testability_share"]["human"]
    f["ext_share_semi"] = ext["testability_share"]["semi_automatic"]
    f["ext_share_auto"] = ext["testability_share"]["automatic"]

    ret = load("results/evaluation/retrieval_summary.json")
    f["ret_questions"] = ret["n_questions"]
    f["ret_mrr"] = ret["mrr"]
    for k in (1, 3, 5, 10):
        f[f"ret_hit{k}"] = ret[f"hit@{k}"]
        f[f"ret_recall{k}"] = ret[f"recall@{k}"]

    risk = load("results/evaluation/risk_classifier_summary.json")
    f["risk_cases"] = risk["n_cases"]
    f["risk_runs"] = risk["n_runs"]
    f["risk_accuracy"] = risk["accuracy"]["mean"]
    f["risk_ungrounded"] = risk["ungrounded_rate"]
    f["risk_stable"] = risk["share_of_cases_stable_across_runs"]
    f["risk_evidence"] = risk["evidence_retrieved_rate"]
    f["risk_correct_cases"] = round(risk["accuracy"]["mean"] * risk["n_cases"])

    m = h["manual_audit_agreement"]
    f["manual_compared"] = m["n_compared"]
    f["manual_agreement"] = m["agreement"]
    f["manual_kappa"] = m["cohen_kappa"]
    r = h["manual_agrees_with_pipeline_reasoning"]
    f["manual_reason_yes"] = r["yes"]
    f["manual_reason_partly"] = r["partly"]
    f["manual_reason_no"] = r["no"]

    n = load("results/evaluation/narrative_summary.json")
    f["narr_runs"] = n["n_runs"]
    f["narr_rejection"] = n["sentence_rejection_rate"]["mean"]

    t = h["time"]
    f["time_automated_min"] = t["automated_minutes_total"]
    f["time_manual_min_not_audit"] = t["manual_minutes"]

    uk = load("results/uk_comparison.json")
    f["uk_principles"] = len(uk["principles"])
    f["uk_articles_mapped"] = len(uk["articles"])

    f.update(seeded_fault_facts())

    f.update(benchmarks.build())
    for bench, reported in (("risk", "risk_accuracy"), ("testability", "gold_testability_agree"), ("manual", "manual_agreement")):
        if abs(f[f"bench_{bench}_score"] - f[reported]) > 1e-9:      # recounted from the raw rows, not copied
            raise SystemExit(f"{bench}: the recount from the raw rows does not match the reported result")
    return f


def main() -> None:
    facts = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(facts)} facts to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
