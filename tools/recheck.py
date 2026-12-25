# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The second checker: recomputes the results of this study without using any of the study's own code.

It uses the Python standard library only and imports nothing from src/, tools/ or kp26kit. Every formula is written
again here from its definition, so a mistake in the first program is not simply repeated. It reads the most detailed
rows that are saved, works the results out again and compares them with every place that reports them.

    python tools/recheck.py             # exit 0 when everything agrees, 1 when something does not
    python tools/recheck.py --json      # the same as JSON

What it can and cannot show. It shows that the reported numbers follow from the saved rows, that every quotation is
in the saved law text, and that no frozen file changed. It does not rerun the language model or retrain the audited
models, it cannot tell whether a duty was understood correctly, and it was written in the same lab, so it is a
separate check and not an outside validation.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIT = "results/audit_results.json"
MERKLE_ROOT = "3c5d85166bcbd9f130dbc319afa9c19f7365fbbcc7ff5b9dd2bccd2454a221c2"   # the frozen study, 2026-10-23
TINY = 1e-9
Z = 1.959963984540054                                   # two-sided 95% point of the normal distribution


class Report:
    """Counts single comparisons per section and keeps the ones that fail."""

    def __init__(self) -> None:
        self.done: Counter = Counter()
        self.problems: list[str] = []
        self.section = ""

    def same(self, what: str, mine, reported, tolerance: float = TINY) -> None:
        self.done[self.section] += 1
        if isinstance(mine, bool) or not isinstance(mine, (int, float)) or not isinstance(reported, (int, float)):
            ok = mine == reported
        else:
            ok = math.isclose(mine, reported, rel_tol=0, abs_tol=tolerance)
        if not ok:
            self.problems.append(f"{self.section}: {what}: recomputed {mine!r}, reported {reported!r}")

    def true(self, what: str, ok: bool) -> None:
        self.done[self.section] += 1
        if not ok:
            self.problems.append(f"{self.section}: {what}")


class Files:
    """Reads the project. `changed` holds other content for some files: the attack tests use it to plant a change."""

    def __init__(self, root: Path = ROOT, changed: dict[str, bytes] | None = None) -> None:
        self.root, self.changed = root, changed or {}

    def bytes(self, rel: str) -> bytes:
        return self.changed[rel] if rel in self.changed else (self.root / rel).read_bytes()

    def text(self, rel: str) -> str:
        return self.bytes(rel).decode("utf-8")

    def json(self, rel: str):
        return json.loads(self.text(rel))

    def csv(self, rel: str) -> list[dict]:
        return list(csv.DictReader(io.StringIO(self.text(rel), newline="")))

    def passages(self) -> dict[str, dict]:
        chunks = [json.loads(line) for name in ("eu_ai_act", "uk_ai_white_paper", "ico_ai_guidance")
                  for line in self.text(f"regulations/clean/{name}.jsonl").splitlines()]
        return {c["chunk_id"]: c for c in chunks}


# ---- formulas, written from their definitions ----------------------------------------------------------------

def kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    seen = sum(x == y for x, y in zip(a, b, strict=True)) / n
    chance = sum(a.count(label) * b.count(label) for label in set(a) | set(b)) / n ** 2
    return 1.0 if chance == 1 else (seen - chance) / (1 - chance)


def wilson(k: int, n: int, z: float) -> tuple[float, float]:
    """The two values of p that solve (k/n - p)^2 = z^2 p(1-p)/n."""
    a, b, c = n + z * z, -(2 * k + z * z), k * k / n
    d = math.sqrt(b * b - 4 * a * c)
    return max(0.0, (-b - d) / (2 * a)), min(1.0, (-b + d) / (2 * a))


def t_point(df: int, tail: float) -> float:
    """The t value with `tail` probability above it, by Simpson's rule on the density and bisection."""
    scale = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def between_zero_and(x: float, steps: int = 2000) -> float:
        h = x / steps
        y = [scale * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(steps + 1)]
        return h / 3 * (y[0] + y[-1] + 4 * sum(y[1:-1:2]) + 2 * sum(y[2:-1:2]))

    low, high = 0.0, 50.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if between_zero_and(mid) < 0.5 - tail else (low, mid)
    return (low + high) / 2


def corrected_interval(scores: list[float], folds: int, t: float) -> tuple[float, float, float]:
    """Nadeau and Bengio (2003): the variance of the mean is (1/n + test/train) times the sample variance."""
    n = len(scores)
    mean = math.fsum(scores) / n
    variance = math.fsum((s - mean) ** 2 for s in scores) / (n - 1)
    half = t * math.sqrt((1 / n + 1 / (folds - 1)) * variance)
    return mean, mean - half, mean + half


def verdict(low: float, high: float, limit: float, more_is_better: bool) -> str:
    if not more_is_better:
        low, high, limit = -high, -low, -limit
    return "fail" if high < limit else "pass" if low >= limit else "needs_review"


@lru_cache(maxsize=None)
def letters(text: str) -> str:
    return "".join(c for c in text.lower() if c.isalnum())


def merkle(leaves: list[bytes]) -> bytes:
    """RFC 6962 tree: split at the largest power of two below the number of leaves."""
    if len(leaves) == 1:
        return leaves[0]
    split = 1 << (len(leaves) - 1).bit_length() - 1
    return hashlib.sha256(b"\x01" + merkle(leaves[:split]) + merkle(leaves[split:])).digest()


# ---- the sections ---------------------------------------------------------------------------------------------

def fingerprints(r: Report, d: Files) -> None:
    """Every frozen file still has its fingerprint, and all of them together give the published root."""
    lock = d.json("freeze/FREEZE.json")
    leaves = []
    for name, digest in sorted(lock["files"].items()):
        exists = name in d.changed or (d.root / name).is_file()
        now = hashlib.sha256(d.bytes(name)).hexdigest() if exists else "missing"
        r.same(name, now, digest)
        leaves.append(hashlib.sha256(b"\x00" + name.encode() + b"\x00" + bytes.fromhex(digest)).digest())
    r.same("root of the lock", merkle(leaves).hex(), MERKLE_ROOT)
    for item in d.json("regulations/raw/manifest.json"):
        raw = d.bytes("regulations/" + item["file"])
        r.same(f"downloaded {item['file']}", hashlib.sha256(raw).hexdigest(), item["sha256"])


def quotations(r: Report, d: Files, passages: dict) -> None:
    """Every quotation is in the passage it names, word for word, and the passage is in the article it names."""
    def in_text(quote: str, ids: list[str]) -> bool:
        return any(i in passages and letters(quote) in letters(passages[i]["text"]) for i in ids)

    for article in d.json("results/requirements.json"):
        for q in article["requirements"]:
            name, long_enough = q["requirement_id"], len(letters(q["source_quote"])) >= 20
            r.true(f"{name}: the quote is not in the cited passage", in_text(q["source_quote"], q["chunk_ids"]))
            r.same(f"{name}: accepted as evidence", long_enough, q["grounded"])
            r.true(f"{name}: cites a passage of another article",
                   all(i in passages and passages[i]["article"] == q["article"] == article["article"] for i in q["chunk_ids"]))
            r.true(f"{name}: cites a paragraph it does not quote from",
                   {passages[i]["paragraph"] for i in q["chunk_ids"] if i in passages} == set(q["paragraphs"]))
    uk = d.json("results/uk_comparison.json")
    for p in uk["principles"]:
        r.true(f"{p['principle_id']}: the quote is not in the cited passage", in_text(p["quote"], p["chunk_ids"]))
    for article in uk["articles"]:
        for m in article["mappings"]:
            name = f"{m['requirement_id']} (UK)"
            if m["uk_quote"]:
                r.true(f"{name}: the quote is not in the cited passage", in_text(m["uk_quote"], m["uk_chunk_ids"]))
            r.true(f"{name}: '{m['label']}' does not fit having or not having a UK quote",
                   bool(m["uk_quote"]) == (m["label"] != "no_counterpart"))
    risk = d.json("results/risk_classification.json")
    r.true("risk tier: the quote is not in the cited passage", in_text(risk["source_quote"], risk["chunk_ids"]))


def audit(r: Report, d: Files) -> None:
    """Averages, intervals and verdicts from the 25 saved fold scores; group results from whole applicants."""
    saved = d.json("results/audit_results.json")
    cfg = saved["config"]
    limits = {"FAIR-01": cfg["min_selection_rate_ratio"], "FAIR-02": cfg["max_demographic_parity_difference"],
              "FAIR-03": cfg["max_equalised_odds_difference"], "DQ-01": cfg["max_missing_fraction"],
              "DQ-02": cfg["max_duplicate_fraction"], "DQ-03": cfg["min_minority_class_fraction"],
              "DQ-04": cfg["min_group_fraction"], "ROB-01": cfg["max_performance_drop"], "ROB-02": cfg["max_performance_drop"],
              "EXP-01": cfg["min_shap_rank_correlation"], "LOG-01": cfg["min_log_completeness"], "DOC-01": 1.0}
    limits |= {f"ACC-01-{m}": v for m, v in cfg["min_performance"].items()}
    less_is_better = ("DQ-01", "DQ-02", "FAIR-02", "FAIR-03", "ROB")
    t = t_point(cfg["cv_folds"] * cfg["cv_repeats"] - 1, (1 - cfg["confidence_level"]) / 2)
    for x in saved["results"]:
        name, check, e = x["result_id"], x["check_id"], x["evidence"]
        more = not check.startswith(less_is_better)
        limit = limits.get(check, limits.get("-".join(check.split("-")[:2])))
        r.same(f"{name}: limit", limit, x["threshold"])
        scores = e.get("cv_fold_scores") or e.get("cv_fold_values")
        if scores:
            mean, low, high = corrected_interval(scores, cfg["cv_folds"], t)
            r.same(f"{name}: number of fold scores", len(scores), cfg["cv_folds"] * cfg["cv_repeats"])
            r.same(f"{name}: average", mean, x["value"])
            r.same(f"{name}: lower end", low, e["ci_low"], 1e-7)
            r.same(f"{name}: upper end", high, e["ci_high"], 1e-7)
            r.same(f"{name}: verdict", verdict(low, high, limit, more), x["status"])
        elif x["value"] is None:
            r.same(f"{name}: verdict without a value", "needs_review", x["status"])
        else:
            r.same(f"{name}: verdict", verdict(x["value"], x["value"], limit, more), x["status"])
        if check == "DQ-01":
            r.same(f"{name}: value", e["total_missing_cells"] / (e["n_rows"] * e["n_columns"]), x["value"])
        if check == "DQ-02":
            r.same(f"{name}: value", e["n_duplicate_rows"] / e["n_rows"], x["value"])
        if check == "DQ-03":
            r.same(f"{name}: value", min(e["class_counts"].values()) / sum(e["class_counts"].values()), x["value"])
        if check.startswith("DQ-04"):
            r.same(f"{name}: value", min(e["group_counts"].values()) / sum(e["group_counts"].values()), x["value"])
        if check == "LOG-01":
            r.same(f"{name}: value", e["n_complete_records"] / e["n_expected_records"], x["value"])
        if check.startswith("FAIR"):
            groups = list(e["by_group"].values())
            for g in groups:                            # a share of n people times n must be a whole number of people
                for share, n in (("selection_rate", g["n"]), ("true_positive_rate", g["n_actual_positive"]),
                                 ("false_positive_rate", g["n_actual_negative"])):
                    r.true(f"{name}: {share} is not a whole number of people", abs(g[share] * n - round(g[share] * n)) < 1e-6)
                r.same(f"{name}: approved = right + wrong approvals", g["selection_rate"] * g["n"],
                       g["true_positive_rate"] * g["n_actual_positive"] + g["false_positive_rate"] * g["n_actual_negative"], 1e-6)
            rate, tpr, fpr = ([g[k] for g in groups] for k in ("selection_rate", "true_positive_rate", "false_positive_rate"))
            mine = {"FAIR-01": min(rate) / max(rate), "FAIR-02": max(rate) - min(rate),
                    "FAIR-03": max(max(tpr) - min(tpr), max(fpr) - min(fpr))}[check[:7]]
            r.same(f"{name}: held-out value", mine, e["held_out_test_value"])


def exam(r: Report, d: Files) -> None:
    """The scores against the author's own labels, from the label rows."""
    h = d.json("results/evaluation/harness_summary.json")
    g = h["requirements_vs_gold"]
    labels = {x["requirement_id"]: x for x in d.csv("data/gold/requirement_gold_sample.csv")}
    out = {q["requirement_id"]: q for a in d.json("results/requirements.json") for q in a["requirements"]}
    applies = {a["requirement_id"]: "yes" if a["applicable"] else "no" for a in d.json("results/applicability.json")}
    real = [i for i, x in labels.items() if x["is_requirement"] == "yes"]
    r.same("duties judged", len(labels), g["n_judged"])
    r.same("duties found", len(out), g["n_extracted"])
    r.true("a judged duty is not among the found ones", set(labels) <= set(out))
    for i, x in labels.items():
        r.same(f"{i}: text that was judged", x["extracted_text"], out[i]["text"])
    r.same("share that are real duties", len(real) / len(labels), g["precision"])
    for end, mine in zip(("lower", "upper"), wilson(len(real), len(labels), Z), strict=True):
        r.same(f"precision, {end} end", mine, g["precision_ci95"][end == "upper"], 1e-5)     # the study rounds z to 1.96
    for word, share in g["correctly_stated_share"].items():
        r.same(f"stated: {word}", sum(labels[i]["correctly_stated"] == word for i in real) / len(real), share)
    for what, mine, theirs in (("testability", [out[i]["testability"] for i in real], [labels[i]["gold_testability"] for i in real]),
                               ("applicability", [applies[i] for i in real], [labels[i]["applies_to_system"] for i in real])):
        r.same(f"{what}: agreement", sum(a == b for a, b in zip(mine, theirs, strict=True)) / len(real), g[what]["agreement"])
        r.same(f"{what}: kappa", kappa(mine, theirs), g[what]["cohen_kappa"])

    status = {x["result_id"]: x["status"] for x in d.json("results/audit_results.json")["results"]}
    by_hand = {x["result_id"]: x["manual_status"] for x in d.csv("data/gold/manual_audit_sample.csv")}
    m = h["manual_audit_agreement"]
    r.same("hand-made checks", len(by_hand), m["n_compared"])
    r.same("hand-made checks: agreement", sum(status[i] == s for i, s in by_hand.items()) / len(by_hand), m["agreement"])
    r.same("hand-made checks: kappa", kappa([status[i] for i in by_hand], list(by_hand.values())), m["cohen_kappa"])

    s = d.json("results/evaluation/retrieval_summary.json")
    q = d.csv("results/evaluation/retrieval_per_question.csv")
    wanted = {x["id"]: x["expected_chunk_ids"] for x in d.json("data/gold/retrieval_questions.json")["questions"]}
    r.same("questions", len(q), s["n_questions"])
    r.same("MRR", sum(float(x["reciprocal_rank"]) for x in q) / len(q), s["mrr"])
    for x in q:
        rank = round(1 / float(x["reciprocal_rank"])) if float(x["reciprocal_rank"]) else math.inf
        r.same(f"{x['id']}: first answer is right", x["top_hit"] in wanted[x["id"]], rank == 1)
        for k in (1, 3, 5, 10):
            r.same(f"{x['id']}: hit in the first {k}", rank <= k, x[f"hit@{k}"] == "True")
    for k in (1, 3, 5, 10):
        r.same(f"hit@{k}", sum(x[f"hit@{k}"] == "True" for x in q) / len(q), s[f"hit@{k}"])
        r.same(f"recall@{k}", sum(float(x[f"recall@{k}"]) for x in q) / len(q), s[f"recall@{k}"])

    s = d.json("results/evaluation/risk_classifier_summary.json")
    runs = d.csv("results/evaluation/risk_classifier_runs.csv")
    author = {c["id"]: c["expected_tier"] for c in d.json("data/gold/risk_cases.json")["cases"]}
    answers: dict[str, set] = {}
    for x in runs:
        r.same(f"{x['id']} run {x['run']}: author's tier", author.get(x["id"]), x["expected"])
        r.same(f"{x['id']} run {x['run']}: right or wrong", x["predicted"] == x["expected"], x["correct"] == "True")
        answers.setdefault(x["id"], set()).add(x["predicted"])
    r.same("risk cases", len(answers), s["n_cases"])
    r.same("risk accuracy", sum(x["predicted"] == author.get(x["id"]) for x in runs) / len(runs), s["accuracy"]["mean"])
    r.same("same answer in every run", sum(len(a) == 1 for a in answers.values()) / len(answers), s["share_of_cases_stable_across_runs"])


def stability(r: Report, d: Files) -> None:
    """Five extraction runs, and the planted faults."""
    s = d.json("results/evaluation/extraction_summary.json")
    rows = d.csv("results/evaluation/extraction_runs.csv")
    runs = sorted({x["run"] for x in rows})
    per_run = [[x for x in rows if x["run"] == run] for run in runs]
    r.same("runs", len(runs), s["n_runs"])
    r.same("duties per run", sum(map(len, per_run)) / len(runs), s["requirements_per_run"]["mean"])
    for column, key in (("hallucinated", "hallucination_rate"), ("only_too_short", "unverifiable_rate")):
        r.same(key, sum(sum(x[column] == "True" for x in run) / len(run) for run in per_run) / len(runs), s[key]["mean"])
    for label, share in s["testability_share"].items():
        r.same(f"share labelled {label}", sum(x["testability"] == label for x in rows) / len(rows), share)
    for kind in ("model", "logging"):
        cells: dict[tuple, list] = {}
        for x in d.csv(f"results/evaluation/seeded_faults_{kind}_runs.csv"):
            r.same(f"{x['scenario']} {x['severity']} seed {x['seed']} {x['model']} {x['check_id']}: caught",
                   x["status"] == "fail", x["detected"] == "True")
            cells.setdefault((x["scenario"], float(x["severity"]), x["check_id"]), []).append(x)
        summary = d.csv(f"results/evaluation/seeded_faults_{kind}_summary.csv")
        r.same(f"{kind} faults: rows", len(cells), len(summary))
        for x in summary:
            mine = cells.get((x["scenario"], float(x["severity"]), x["check_id"]), [])
            name = f"{x['scenario']} {x['severity']} {x['check_id']}"
            r.same(f"{name}: runs", len(mine), int(x["runs"]))
            if mine:
                r.same(f"{name}: caught", sum(y["status"] == "fail" for y in mine) / len(mine), float(x["detection_rate"]))
                r.same(f"{name}: not passed", sum(y["status"] != "pass" for y in mine) / len(mine), float(x["flag_rate"]))


def report(r: Report, d: Files, passages: dict) -> None:
    """The printed audit report shows the saved results and only quotes text that is in the sources."""
    saved = {x["result_id"]: x for x in d.json("results/audit_results.json")["results"]}
    text = d.text("reports/audit_report.md")
    seen = set()
    for m in re.finditer(r"^\| \[([a-z_]+:[A-Z]+-\d+[-\w]*)\] \| [^|]+ \| ([^|]+) \| ([^|]+) \| ([^|]+) \| (\w+) \|$", text, re.M):
        name, value, interval, limit, status = (v.strip() for v in m.groups())
        x = saved.get(name)
        r.true(f"{name}: printed but not in the results", x is not None)
        if x is None:
            continue
        seen.add(name)
        if x["value"] is not None:
            r.same(f"{name}: printed value", abs(float(value) - x["value"]) <= 0.00051, True)
        if " to " in interval:
            low, high = map(float, interval.split(" to "))
            r.same(f"{name}: printed interval", abs(low - x["evidence"]["ci_low"]) <= 0.00051 and abs(high - x["evidence"]["ci_high"]) <= 0.00051, True)
        r.same(f"{name}: printed limit", abs(float(limit) - x["threshold"]) <= 0.00051, True)
        r.same(f"{name}: printed verdict", status, x["status"])
    r.same("results printed", len(seen), len(saved))
    count = Counter(x["status"] for x in saved.values())
    for word in ("pass", "fail", "needs_review"):
        m = re.search(rf"^\| Status {word} \| (\d+) \|$", text, re.M)
        r.same(f"printed number of '{word}'", int(m[1]) if m else None, count[word])


def facts(r: Report, d: Files) -> None:
    """The facts file, which every number on the front page, the pages and the pictures comes from."""
    f = d.json("docs/kp26/facts.json")
    status = Counter(x["status"] for x in d.json("results/audit_results.json")["results"])
    out = {q["requirement_id"]: q for a in d.json("results/requirements.json") for q in a["requirements"]}
    applies = {a["requirement_id"] for a in d.json("results/applicability.json") if a["applicable"]}
    ours = [q for i, q in out.items() if q["grounded"] and i in applies]
    source = d.text("src/audit_runner/requirement_refs.py")
    checked = set(re.findall(r"eu_ai_act:art_\d+:[\w:]+", source))       # read as text; the study's code is not run
    backed = [q for q in ours if checked & set(q["chunk_ids"])]
    labels = Counter(m["label"] for a in d.json("results/uk_comparison.json")["articles"] for m in a["mappings"])
    gold = d.csv("data/gold/requirement_gold_sample.csv")
    real = sum(x["is_requirement"] == "yes" for x in gold)
    by_hand = {x["result_id"]: x["manual_status"] for x in d.csv("data/gold/manual_audit_sample.csv")}
    machine = {x["result_id"]: x["status"] for x in d.json("results/audit_results.json")["results"]}
    risk = [x for x in d.csv("results/evaluation/risk_classifier_runs.csv") if x["run"] == "1"]
    ranks = [float(x["reciprocal_rank"]) for x in d.csv("results/evaluation/retrieval_per_question.csv")]
    mine = {"audit_checks": sum(status.values()), "audit_pass": status["pass"], "audit_fail": status["fail"],
            "audit_needs_review": status["needs_review"], "req_extracted": len(out), "cov_applicable": len(ours),
            "cov_with_evidence": len(backed), "cov_no_evidence": len(ours) - len(backed),
            "cov_quote_too_short": sum(not q["grounded"] for q in out.values()),
            "uk_mapped": sum(labels.values()), "uk_align": labels["align"], "uk_differ": labels["differ"],
            "uk_none": labels["no_counterpart"], "gold_right": real, "gold_req_judged": len(gold),
            "gold_precision": real / len(gold), "manual_right": sum(machine[i] == s for i, s in by_hand.items()),
            "risk_correct_cases": sum(x["predicted"] == x["expected"] for x in risk), "risk_cases": len(risk),
            "ret_mrr": sum(ranks) / len(ranks), "ret_first_right": sum(x == 1 for x in ranks),
            "ret_top3_right": sum(x >= 1 / 3 for x in ranks),
            "frozen_files": len(d.json("freeze/FREEZE.json")["files"])}
    for name, value in mine.items():
        r.same(name, value, f.get(name))
    short = {"data": "data", "logistic_regression": "lr", "random_forest": "rf"}
    plain = {"needs_review": "needs review", "prohibited_practice": "banned", "high_risk": "high risk",
             "transparency_obligations": "must tell people", "insufficient_context": "cannot tell",
             "not_covered_by_retrieved": "not covered"}
    who = {"25_or_under": "younger", "over_25": "older", "female": "women", "male": "men"}
    seen: dict = {}

    def tag(result_id: str) -> str:
        scope, check = result_id.split(":")
        family, number, *rest = check.split("-")
        return "_".join([short[scope], family.lower() + number, *rest])

    # every check, every group, and the counts per model and kind of check
    results = d.json(AUDIT)["results"]
    for x in results:
        name, e = "chk_" + tag(x["result_id"]), x["evidence"]
        for part, value in (("", x["value"]), ("_lo", e.get("ci_low")), ("_hi", e.get("ci_high")),
                            ("_limit", x["threshold"]), ("_status", x["status"].replace("_", " "))):
            if value is not None:
                seen[name + part] = value
        if x["check_id"].startswith("FAIR-01"):
            for group, g in e["by_group"].items():
                seen[f"grp_{short[x['scope']]}_{who[group]}_n"] = g["n"]
                seen[f"grp_{short[x['scope']]}_{who[group]}_approved"] = g["selection_rate"]
        for family in ("all", x["check_id"].split("-")[0].lower()):
            for word in ("pass", "needs_review", "fail"):
                name = f"fam_{short[x['scope']]}_{family}_{word}"
                seen[name] = seen.get(name, 0) + (x["status"] == word)
        if x["check_id"].startswith("ACC-01"):
            name = f"bench_{short[x['scope']]}_" + x["check_id"][7:]
            seen |= {name: x["value"], name + "_lo": e["ci_low"], name + "_hi": e["ci_high"]}

    # duties and the comparison with the UK, per article
    articles = d.json("results/requirements.json")
    uk = {a["eu_article"]: a["mappings"] for a in d.json("results/uk_comparison.json")["articles"]}
    maps = [m for a in uk.values() for m in a]
    seen |= {"req_articles": len(articles), "uk_articles_mapped": len(uk), "cov_share_with_evidence": len(backed) / len(ours),
             "cov_other_systems": sum(q["grounded"] and i not in applies for i, q in out.items()),
             "uk_grounded": sum(m["grounded"] for m in maps), "uk_quotes": sum(bool(m["uk_quote"]) for m in maps)}
    for a in articles:
        n = a["article"]
        mine_here, backed_here = (sum(q["article"] == n for q in group) for group in (ours, backed))
        seen |= {f"req_art_{n}": len(a["requirements"]), f"cov_applicable_{n}": mine_here, f"cov_with_{n}": backed_here,
                 f"cov_without_{n}": mine_here - backed_here}
        for word, label in (("align", "align"), ("differ", "differ"), ("none", "no_counterpart")):
            seen[f"uk_{word}_{n}"] = sum(m["label"] == label for m in uk[n])
            seen[f"uk_{word}_share"] = labels[label] / len(maps)
    for word in ("scope", "mechanism", "strength"):
        seen[f"uk_differ_{word}"] = sum(m["label"] == "differ" and word in m["explanation"].lower() for m in maps)
    final = {m["requirement_id"]: m["label"] for m in maps if m["grounded"]}
    alike = []
    for run_name, end in (("a", ""), ("b", "_run2"), ("c", "_run3")):
        other = {m["requirement_id"]: m["label"] for a in d.json(f"results/uk_comparison_haiku-5-5{end}.json")["articles"]
                 for m in a["mappings"] if m["grounded"]}
        both = [i for i in final if i in other]
        alike.append(sum(final[i] == other[i] for i in both) / len(both))
        seen[f"uk_run_{run_name}_same_as_final"] = alike[-1]
        for word, label in (("align", "align"), ("differ", "differ"), ("none", "no_counterpart")):
            seen[f"uk_run_{run_name}_{word}"] = list(other.values()).count(label)
    seen |= {"uk_same_label_min": min(alike), "uk_same_label_max": max(alike)}

    # the author's labels, the ten risk cases and the ten hand-made checks
    kept = [x for x in gold if x["is_requirement"] == "yes"]
    test = sum(out[x["requirement_id"]]["testability"] == x["gold_testability"] for x in kept)
    seen |= {"gold_not_right": len(gold) - real, "gold_testability_n": len(kept), "gold_testability_right": test,
             "gold_testability_agree": test / len(kept), "gold_req_extracted": len(out),
             "gold_stated_yes": sum(x["correctly_stated"] == "yes" for x in kept),
             "gold_stated_partly": sum(x["correctly_stated"] == "partly" for x in kept),
             "gold_correct_yes": sum(x["correctly_stated"] == "yes" for x in kept) / len(kept),
             "gold_correct_partly": sum(x["correctly_stated"] == "partly" for x in kept) / len(kept),
             "gold_testability_kappa": kappa([out[x["requirement_id"]]["testability"] for x in kept], [x["gold_testability"] for x in kept]),
             "manual_compared": len(by_hand), "manual_agreement": sum(machine[i] == s for i, s in by_hand.items()) / len(by_hand),
             "manual_kappa": kappa([machine[i] for i in by_hand], list(by_hand.values()))}
    for x in d.csv("data/gold/manual_audit_sample.csv"):
        seen |= {"man_" + tag(x["result_id"]): float(x["manual_value"]),
                 "man_" + tag(x["result_id"]) + "_status": x["manual_status"].replace("_", " ")}
    for word in ("yes", "partly", "no"):
        seen[f"manual_reason_{word}"] = sum(x["agrees_with_reasoning"] == word for x in d.csv("data/gold/manual_audit_sample.csv"))
    cases = {c["id"]: c for c in d.json("data/gold/risk_cases.json")["cases"]}
    for x in risk:
        name = "case_" + x["id"].split("-")[1]
        seen |= {name + "_author": plain[cases[x["id"]]["expected_tier"]], name + "_program": plain[x["predicted"]],
                 name + "_same": "yes" if x["predicted"] == cases[x["id"]]["expected_tier"] else "no"}
    backed_cases = [x for x in risk if cases[x["id"]]["expected_chunk_ids"] or cases[x["id"]]["expected_tier"] == "insufficient_context"]
    seen |= {"risk_supported_cases": len(backed_cases), "risk_accuracy": mine["risk_correct_cases"] / len(risk),
             "risk_supported_correct": sum(x["predicted"] == x["expected"] for x in backed_cases)}

    # each score beside the score of always giving the most common label
    for name, truth, right in (("risk", [x["expected"] for x in risk], mine["risk_correct_cases"]),
                               ("testability", [x["gold_testability"] for x in kept], test),
                               ("manual", list(by_hand.values()), mine["manual_right"])):
        low, high = wilson(right, len(truth), Z)
        top = max(truth.count(label) for label in truth)
        seen |= {f"bench_{name}_n": len(truth), f"bench_{name}_score": right / len(truth), f"bench_{name}_lo": low,
                 f"bench_{name}_hi": high, f"bench_{name}_majority": top / len(truth), f"bench_{name}_majority_right": top}

    # the five runs, the planted faults and the text that was read
    rows = d.csv("results/evaluation/extraction_runs.csv")
    sizes = Counter(x["run"] for x in rows)
    seen |= {"ext_runs": len(sizes), "ext_per_run_mean": len(rows) / len(sizes), "ext_per_run_min": min(sizes.values()),
             "ext_per_run_max": max(sizes.values()), "ext_hallucination": sum(x["hallucinated"] == "True" for x in rows) / len(rows)}
    for word, label in (("human", "human"), ("semi", "semi_automatic"), ("auto", "automatic")):
        seen[f"ext_share_{word}"] = sum(x["testability"] == label for x in rows) / len(rows)
    cells: dict[str, list] = {}
    for x in d.csv("results/evaluation/seeded_faults_model_runs.csv"):
        cells.setdefault(f"fd_{x['scenario']}_{float(x['severity']) * 100:.0f}_{tag('data:' + x['check_id'])[5:]}", []).append(x["status"])
    for name, found in cells.items():
        seen |= {name: found.count("fail") / len(found), name + "_flagged": 1 - found.count("pass") / len(found)}
    ask = d.csv("results/evaluation/retrieval_per_question.csv")
    seen["ret_questions"] = len(ask)
    for k in (1, 3, 5, 10):
        seen |= {f"ret_hit{k}": sum(x[f"hit@{k}"] == "True" for x in ask) / len(ask),
                 f"ret_recall{k}": sum(float(x[f"recall@{k}"]) for x in ask) / len(ask)}
    size = {name: len(d.text(f"regulations/clean/{file}.jsonl").splitlines())
            for name, file in (("eu", "eu_ai_act"), ("uk", "uk_ai_white_paper"), ("ico", "ico_ai_guidance"))}
    seen |= {f"reg_passages_{name}": n for name, n in size.items()} | {"reg_passages": sum(size.values())}
    for name, value in seen.items():
        r.same(name, value, f.get(name))


SECTIONS = {
    "fingerprints": "Every frozen file is unchanged, and together they give the published root",
    "quotations": "Every quotation is in the law or guidance passage it names",
    "audit": "Averages, 95% intervals and verdicts, from the saved fold scores",
    "exam": "Scores against the author's own labels, from the label rows",
    "stability": "Five repeated runs and the planted faults, from the run rows",
    "report": "The printed audit report shows the saved results",
    "facts": "The facts behind the front page, the pages and the pictures",
}


def run(d: Files | None = None, skip: tuple[str, ...] = ()) -> Report:
    r, d = Report(), d or Files()
    for name in SECTIONS:
        if name in skip:
            continue
        r.section = name
        try:
            passages = (d.passages(),) if name in ("quotations", "report") else ()
            globals()[name](r, d, *passages)
        except (OSError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as e:
            r.problems.append(f"{name}: a file is missing or cannot be read ({type(e).__name__}: {e})")
    return r


def main() -> int:
    r = run()
    if "--json" in sys.argv[1:]:
        print(json.dumps({"ok": not r.problems, "comparisons": dict(r.done), "problems": r.problems}, indent=2))
        return bool(r.problems)
    for name, meaning in SECTIONS.items():
        bad = sum(p.startswith(name + ":") for p in r.problems)
        print(f"{'OK ' if not bad else 'BAD'}  {r.done[name]:5}  {meaning}")
    for p in r.problems:
        print("PROBLEM", p)
    print(f"{sum(r.done.values())} comparisons, {len(r.problems)} problems")
    return bool(r.problems)


if __name__ == "__main__":
    sys.exit(main())
