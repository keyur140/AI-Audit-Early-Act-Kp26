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
import importlib.util
import json
from collections import Counter
from pathlib import Path

import benchmarks
import law_check
import robustness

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


SCOPES = {"data": "data", "logistic_regression": "lr", "random_forest": "rf"}
GROUPS = {"25_or_under": "younger", "over_25": "older", "female": "women", "male": "men"}
WORDS = {"needs_review": "needs review", "prohibited_practice": "banned", "high_risk": "high risk",
         "transparency_obligations": "must tell people", "insufficient_context": "cannot tell",
         "not_covered_by_retrieved": "not covered"}


def key(result_id: str) -> str:
    """"random_forest:FAIR-02-sex" -> "rf_fair02_sex", the short name used in fact names."""
    scope, check = result_id.split(":")
    family, number, *rest = check.split("-")
    return "_".join([SCOPES[scope], family.lower() + number, *rest])


def check_facts(audit: dict) -> dict:
    """Value, interval, limit and status of every check result, and the counts by model and kind of check."""
    f: dict = {}
    for r in audit["results"]:
        name = f"chk_{key(r['result_id'])}"
        f[f"{name}_status"] = WORDS.get(r["status"], r["status"])
        parts = {"": r["value"], "_limit": r["threshold"], "_lo": r["evidence"].get("ci_low"), "_hi": r["evidence"].get("ci_high")}
        f.update({name + part: value for part, value in parts.items() if value is not None})
    for r in audit["results"]:                          # approval rate per group, on the held-out applicants
        if r["check_id"].startswith("FAIR-01"):
            for group, g in r["evidence"]["by_group"].items():
                name = f"grp_{SCOPES[r['scope']]}_{GROUPS[group]}"
                f[f"{name}_n"], f[f"{name}_approved"] = int(g["n"]), g["selection_rate"]
    for scope, short in SCOPES.items():
        found = Counter((r["check_id"].split("-")[0].lower(), r["status"]) for r in audit["results"] if r["scope"] == scope)
        for family in {fam for fam, _ in found}:
            for status in ("pass", "needs_review", "fail"):
                f[f"fam_{short}_{family}_{status}"] = found[family, status]
        for status in ("pass", "needs_review", "fail"):
            f[f"fam_{short}_all_{status}"] = sum(n for (_, s), n in found.items() if s == status)
    return f


def coverage_facts(reqs: list[dict]) -> dict:
    """How many duties have any automated evidence. The same rule as src/reporting/linking.py: a duty is linked to a
    check when both cite the same passage. Duties with an unverifiable quote or for other kinds of system are left out."""
    spec = importlib.util.spec_from_file_location("refs", ROOT / "src" / "audit_runner" / "requirement_refs.py")
    refs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(refs)
    checked = {passage for passages in refs.REQUIREMENT_CHUNKS.values() for passage in passages}
    applies = {a["requirement_id"]: a["applicable"] for a in load("results/applicability.json")}
    every = [r for a in reqs for r in a["requirements"]]
    grounded = [r for r in every if r["grounded"]]
    ours = [r for r in grounded if applies[r["requirement_id"]]]
    with_evidence = [r for r in ours if checked & set(r["chunk_ids"])]
    f = {"cov_quote_too_short": len(every) - len(grounded), "cov_other_systems": len(grounded) - len(ours),
         "cov_applicable": len(ours), "cov_with_evidence": len(with_evidence),
         "cov_no_evidence": len(ours) - len(with_evidence)}
    f["cov_share_with_evidence"] = f["cov_with_evidence"] / f["cov_applicable"]
    for a in reqs:
        f[f"cov_applicable_{a['article']}"] = sum(r["article"] == a["article"] for r in ours)
        f[f"cov_with_{a['article']}"] = sum(r["article"] == a["article"] for r in with_evidence)
        f[f"cov_without_{a['article']}"] = f[f"cov_applicable_{a['article']}"] - f[f"cov_with_{a['article']}"]
    return f


def uk_facts() -> dict:
    """The EU to UK map of the final run, and how far the labels move with the prompt wording and the model."""
    def labels(name: str) -> dict[str, str]:
        articles = load(f"results/{name}.json")["articles"]
        return {m["requirement_id"]: m["label"] for a in articles for m in a["mappings"] if m["grounded"]}

    final = load("results/uk_comparison.json")
    maps = [m for a in final["articles"] for m in a["mappings"]]
    count = Counter(m["label"] for m in maps)
    differ = [m["explanation"].lower() for m in maps if m["label"] == "differ"]
    f = {"uk_principles": len(final["principles"]), "uk_articles_mapped": len(final["articles"]), "uk_mapped": len(maps),
         "uk_grounded": sum(m["grounded"] for m in maps), "uk_quotes": sum(bool(m["uk_quote"]) for m in maps),
         "uk_align": count["align"], "uk_differ": count["differ"], "uk_none": count["no_counterpart"],
         "uk_flagged": sum(m["consistency_flag"] or m["weak_differ_flag"] for m in maps)}
    f.update({f"uk_{k}_share": f[f"uk_{k}"] / len(maps) for k in ("align", "differ", "none")})
    f.update({f"uk_differ_{word}": sum(word in text for text in differ) for word in ("scope", "mechanism", "strength")})
    for a in final["articles"]:
        n = Counter(m["label"] for m in a["mappings"])
        art = a["eu_article"]
        f.update({f"uk_align_{art}": n["align"], f"uk_differ_{art}": n["differ"], f"uk_none_{art}": n["no_counterpart"]})
    final_labels, shares = labels("uk_comparison"), []
    for run, name in (("a", "uk_comparison_haiku-5-5"), ("b", "uk_comparison_haiku-5-5_run2"), ("c", "uk_comparison_haiku-5-5_run3")):
        other = labels(name)
        n = Counter(other.values())
        both = final_labels.keys() & other.keys()
        shares.append(sum(final_labels[i] == other[i] for i in both) / len(both))
        f.update({f"uk_run_{run}_align": n["align"], f"uk_run_{run}_differ": n["differ"],
                  f"uk_run_{run}_none": n["no_counterpart"], f"uk_run_{run}_same_as_final": shares[-1]})
    f["uk_same_label_min"], f["uk_same_label_max"] = min(shares), max(shares)
    return f


def case_facts() -> dict:
    """The ten risk cases and the ten hand-made checks, one by one."""
    f: dict = {}
    runs = rows("results/evaluation/risk_classifier_runs.csv")
    for case in {r["id"] for r in runs}:
        mine = [r for r in runs if r["id"] == case]
        name = "case_" + case.split("-")[1]
        f[f"{name}_author"], f[f"{name}_program"] = WORDS[mine[0]["expected"]], WORDS[mine[0]["predicted"]]
        f[f"{name}_same"] = "yes" if all(r["correct"] == "True" for r in mine) else "no"
        if len({r["predicted"] for r in mine}) != 1:
            raise SystemExit(f"{case}: the runs differ, so one answer per case cannot be shown")
    supported = {c["id"] for c in load("data/gold/risk_cases.json")["cases"]
                 if c["expected_chunk_ids"] or c["expected_tier"] == "insufficient_context"}
    f["risk_supported_cases"] = len(supported)
    f["risk_supported_correct"] = sum(f["case_" + c.split("-")[1] + "_same"] == "yes" for c in supported)
    for r in rows("data/gold/manual_audit_sample.csv"):
        f[f"man_{key(r['result_id'])}"] = float(r["manual_value"])
        f[f"man_{key(r['result_id'])}_status"] = WORDS.get(r["manual_status"], r["manual_status"])
    for r in rows("results/evaluation/seeded_faults_model_summary.csv"):
        family, number, *rest = r["check_id"].split("-")
        cell = f"fd_{r['scenario']}_{float(r['severity']) * 100:.0f}_{family.lower()}{number}_" + "_".join(rest)
        f[cell], f[cell + "_flagged"] = float(r["detection_rate"]), float(r["flag_rate"])
    return f


def record_facts() -> dict:
    """What the report verifier checked, how much text was read and how many files are frozen."""
    seen = load("reports/audit_report_verification.json")
    f = {f"ver_{k}": n for k, n in seen["checked"].items()}
    f["ver_errors"] = len(seen["errors"])
    f["reg_passages"] = 0
    for source, short in (("eu_ai_act", "eu"), ("uk_ai_white_paper", "uk"), ("ico_ai_guidance", "ico")):
        lines = (ROOT / "regulations" / "clean" / f"{source}.jsonl").read_text(encoding="utf-8").splitlines()
        f[f"reg_passages_{short}"] = len(lines)
        f["reg_passages"] += len(lines)
        if short == "eu":
            chunks = [json.loads(line) for line in lines]
            f["reg_passages_in_scope"] = sum(c["section_type"] == "article" and c["article"] in {str(n) for n in range(9, 16)}
                                             for c in chunks)
    f["frozen_files"] = len(load("freeze/FREEZE.json")["files"])
    return f


def attack_facts() -> dict:
    """How many planted changes each guard noticed (docs/kp26/attacks.json, written by tools/attack_tests.py)."""
    saved = load("docs/kp26/attacks.json")
    f = {f"atk_{name}_{part}": x[part] for name, x in saved.items() for part in ("tried", "content", "meaning", "seal", "before_seal")}
    f |= {"atk_kinds": len(saved), "atk_tried": sum(x["tried"] for x in saved.values()),
          "atk_noticed": sum(x["any"] for x in saved.values()), "atk_before_seal": sum(x["before_seal"] for x in saved.values()),
          "atk_words_tried": sum(x["tried"] for x in saved.values() if x["group"] == "meaning"),
          "atk_words_before_seal": sum(x["before_seal"] for x in saved.values() if x["group"] == "meaning")}
    for group in ("numbers", "labels", "quotes"):
        f[f"atk_{group}_tried"] = sum(x["tried"] for x in saved.values() if x["group"] == group)
        f[f"atk_{group}_content"] = sum(x["content"] for x in saved.values() if x["group"] == group)
    return f


def build() -> dict:
    f: dict = {}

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

    # the same results as counts, for readers who prefer "37 of 40" to a percentage
    f["gold_right"] = round(g["precision"] * g["n_judged"])
    f["gold_not_right"] = g["n_judged"] - f["gold_right"]
    f["gold_stated_yes"], f["gold_stated_partly"] = (round(g["correctly_stated_share"][k] * f["gold_right"]) for k in ("yes", "partly"))
    f["gold_testability_right"] = round(g["testability"]["agreement"] * g["testability"]["n"])
    f["manual_right"] = round(m["agreement"] * m["n_compared"])
    f["ret_first_right"], f["ret_top3_right"] = (round(ret[f"hit@{k}"] * ret["n_questions"]) for k in (1, 3))
    f["data_rows"] = f["data_train_rows"] + f["data_test_rows"]
    f["cfg_folds"], f["cfg_repeats"] = audit["config"]["cv_folds"], audit["config"]["cv_repeats"]
    f["cfg_fits"] = f["cfg_folds"] * f["cfg_repeats"]
    f["cfg_noise"], f["cfg_missing"] = audit["config"]["reference_noise_level"], audit["config"]["reference_missing_fraction"]

    f.update(check_facts(audit))
    f.update(coverage_facts(reqs))
    f.update(uk_facts())
    f.update(case_facts())
    f.update(record_facts())
    f.update(seeded_fault_facts())

    f.update(robustness.build())
    f.update(law_check.build())
    f.update(attack_facts())

    f.update(benchmarks.build())
    f.update(benchmarks.published())
    for bench, reported in (("risk", "risk_accuracy"), ("testability", "gold_testability_agree"), ("manual", "manual_agreement")):
        if abs(f[f"bench_{bench}_score"] - f[reported]) > 1e-9:      # recounted from the raw rows, not copied
            raise SystemExit(f"{bench}: the recount from the raw rows does not match the reported result")
    f["bench_testability_majority_right"] = round(f["bench_testability_majority"] * f["bench_testability_n"])
    f["bench_risk_majority_right"] = round(f["bench_risk_majority"] * f["bench_risk_n"])
    f["bench_manual_majority_right"] = round(f["bench_manual_majority"] * f["bench_manual_n"])
    f["bench_bm25_top3_right"] = round(f["bench_ret_bm25_hit3"] * f["ret_questions"])
    return f


def main() -> None:
    facts = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(facts)} facts to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
