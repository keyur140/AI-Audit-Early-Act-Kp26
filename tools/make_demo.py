# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write docs/demo/data.js: the saved results the live demo shows. The page itself is docs/demo/index.html.

    python tools/make_demo.py            # write it
    python tools/make_demo.py --check    # is it exactly what the saved results give?

The demo runs in the reader's browser. It calls no language model and sends nothing anywhere. Its two rules are copies
of the study's own: the status rule (src/audit_runner/result.py) and the quote rule (src/regulation_mapper/llm.py). This
script applies the status rule to every saved check and stops if one comes out differently. Standard library only.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "demo" / "data.js"
ARTICLES = [str(n) for n in range(9, 16)]

# The name a visitor reads, whether a high number is good, the ends of the scale, and one sentence on what is measured.
GROUP = {"sex": "men and women", "age_group": "people up to 25 and over 25"}
CHECKS = {
    "DQ-01": ("Empty cells in the data", False, 0, 0.2, "The largest share of empty cells in one column."),
    "DQ-02": ("Rows that appear twice", False, 0, 0.05, "The share of rows that are exact copies of another row."),
    "DQ-03": ("Enough examples of both outcomes", True, 0, 0.5, "The share of the rarer outcome, here bad credit."),
    "DQ-04": ("Enough people in each group: {g}", True, 0, 0.5, "The share of the smallest group in the data."),
    "ACC-01-accuracy": ("Right answers overall", True, 0.5, 1, "The share of applicants the model sorts correctly."),
    "ACC-01-macro_f1": ("Right answers, both outcomes counted equally", True, 0.4, 1, "Macro F1: good at one outcome only is not enough."),
    "ACC-01-recall_negative_class": ("Bad-credit applicants found", True, 0, 1, "Of all applicants with bad credit, the share the model finds."),
    "FAIR-01": ("Equal chance of approval: {g}", True, 0.4, 1, "The lower approval rate divided by the higher one. 1 means equal."),
    "FAIR-02": ("Gap in approvals: {g}", False, 0, 0.4, "The difference between the two approval rates. 0 means no gap."),
    "FAIR-03": ("Gap in mistakes: {g}", False, 0, 0.4, "How differently the model errs for the two groups. 0 means no gap."),
    "ROB-01": ("Holds up when numbers are blurred", False, -0.05, 0.2, "How much the score drops when random noise is added."),
    "ROB-02": ("Holds up when answers are missing", False, -0.05, 0.2, "How much the score drops when some cells are blank."),
    "EXP-01": ("Explanations stay the same", True, 0.5, 1, "How alike the reasons are when they are computed again."),
    "LOG-01": ("Every decision is logged", True, 0, 1, "The share of complete records in the log."),
    "DOC-01": ("The model card is complete", True, 0, 1, "The share of required sections that are filled in."),
}


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows(rel: str) -> list[dict]:
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def status(low: float | None, high: float | None, limit: float, up: bool) -> str:
    """The study's rule. A check without an interval has low = high = the measured value."""
    if low is None:
        return "needs_review"
    if (high < limit) if up else (low > limit):
        return "fail"
    return "pass" if ((low >= limit) if up else (high <= limit)) else "needs_review"


def checks() -> list[dict]:
    out = []
    for r in load("results/audit_results.json")["results"]:
        cid = r["check_id"]
        group = next((g for g in GROUP if cid.endswith("-" + g)), None)
        name, up, left, right, what = CHECKS[cid if cid in CHECKS else cid.removesuffix(f"-{group}")]
        low, high = r["evidence"].get("ci_low", r["value"]), r["evidence"].get("ci_high", r["value"])
        if status(low, high, r["threshold"], up) != r["status"]:
            raise SystemExit(f"{r['result_id']}: the rule of the demo gives another status than the study saved")
        out.append({"id": r["result_id"], "scope": r["scope"], "name": name.format(g=GROUP.get(group, "")), "what": what,
                    "law": r["requirement_ref"].removeprefix("EU AI Act "), "up": up, "from": left, "to": right,
                    "value": r["value"], "low": low, "high": high, "limit": r["threshold"], "status": r["status"], "note": r["notes"]})
    return out


def duties() -> list[dict]:
    uk = {m["requirement_id"]: m for a in load("results/uk_comparison.json")["articles"] for m in a["mappings"]}
    applies = {a["requirement_id"]: a for a in load("results/applicability.json")}
    changed = {i: c["what"] for c in load("docs/kp26/law_changes.json")["changes"] for i in c["requirements"]}
    author = {g["requirement_id"]: g for g in rows("data/gold/requirement_gold_sample.csv")}
    out = []
    for article in load("results/requirements.json"):
        for q in article["requirements"]:
            i, m = q["requirement_id"], uk.get(q["requirement_id"])
            d = {"id": i, "article": q["article"], "paragraphs": q["paragraphs"], "text": q["text"], "quote": q["source_quote"],
                 "who": q["testability"], "why": q["testability_rationale"], "applies": applies[i]["applicable"]}
            if m:
                d["uk"] = {"label": m["label"], "quote": m["uk_quote"], "why": m["explanation"]}
            if i in changed:
                d["changed"] = changed[i]
            if author.get(i, {}).get("is_requirement") == "yes":
                d["author"] = author[i]["gold_testability"]
            out.append(d)
    return out


def cases() -> list[dict]:
    first = {r["id"]: r["predicted"] for r in rows("results/evaluation/risk_classifier_runs.csv") if r["run"] == "1"}
    return [{"id": c["id"], "text": c["description"], "author": c["expected_tier"], "program": first[c["id"]]}
            for c in load("data/gold/risk_cases.json")["cases"]]


def law() -> list[dict]:
    lines = (ROOT / "regulations/clean/eu_ai_act.jsonl").read_text(encoding="utf-8").splitlines()
    chunks = [json.loads(x) for x in lines]
    return [{"id": c["chunk_id"], "article": c["article"], "paragraph": c["paragraph"], "title": c["title"], "text": c["text"]}
            for c in chunks if c["section_type"] == "article" and c["article"] in ARTICLES]


def facts() -> dict:
    f = load("docs/kp26/facts.json")
    names = ("gold_right", "gold_req_judged", "gold_testability_right", "gold_testability_n", "manual_right", "manual_compared",
             "risk_accuracy", "risk_cases", "audit_pass", "audit_needs_review", "audit_fail", "gold_req_extracted", "law_touched")
    return {n: f[n] for n in names}


def build() -> str:
    data = {"checks": checks(), "duties": duties(), "cases": cases(), "law": law(), "facts": facts()}
    f, d = data["facts"], data["duties"]
    asked = [x for x in d if "author" in x]
    same = {"right answers on who can check": (sum(x["who"] == x["author"] for x in asked), f["gold_testability_right"]),
            "duties with the author's answer": (len(asked), f["gold_testability_n"]), "duties": (len(d), f["gold_req_extracted"]),
            "changed duties": (sum("changed" in x for x in d), f["law_touched"]), "risk cases": (len(data["cases"]), f["risk_cases"]),
            "right risk levels": (sum(c["author"] == c["program"] for c in data["cases"]), round(f["risk_accuracy"] * f["risk_cases"]))}
    wrong = [f"{k}: {a} here, {b} in the facts" for k, (a, b) in same.items() if a != b]
    if wrong:
        raise SystemExit("The demo and the facts differ: " + "; ".join(wrong))
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return "// Made by tools/make_demo.py from the saved results. Do not edit by hand.\nwindow.DEMO = " + body + ";\n"


if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv[1:]:
        good = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("OK: the demo shows the saved results" if good else "PROBLEM: docs/demo/data.js is stale, run python tools/make_demo.py")
        sys.exit(0 if good else 1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text) // 1024} KB)")
