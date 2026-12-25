# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Benchmarks: every headline score next to the simplest method that could have produced it.

The baselines were chosen on 2026-12-25, AFTER the results were frozen, so they are post hoc context and not a
preregistered test. They only read the frozen files and call no LLM:

- a rule that always gives the most common gold label (audited models, risk tiers, manual audit, testability);
- BM25 keyword search with its usual settings (k1 = 1.5, b = 0.75, not tuned) over the same passages as the retriever;
- the chance that a random order of those passages puts a right one in the top three.

The results of other papers are context as well. They are kept with their sources in docs/kp26/published_benchmarks.json.

`tools/kp26_facts.py` adds the numbers to docs/kp26/facts.json; `tools/make_docs.py` renders docs/BENCHMARKS.md.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K1, B, Z95 = 1.5, 0.75, 1.959963984540054


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows(rel: str) -> list[dict]:
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def wilson(successes: int, n: int) -> tuple[float, float]:
    """95% Wilson score interval for a proportion."""
    p, z2 = successes / n, Z95 ** 2
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 / (1 + z2 / n) * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return max(0.0, centre - half), min(1.0, centre + half)


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25_order(question: str, passages: dict[str, list[str]]) -> list[str]:
    """Passage ids from best to worst BM25 score; ties are broken by id so that the order never changes."""
    n = len(passages)
    mean_len = sum(map(len, passages.values())) / n
    df = Counter(t for words in passages.values() for t in set(words))
    score = {}
    for pid, words in passages.items():
        tf = Counter(words)
        score[pid] = sum(
            math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5)) * tf[t] * (K1 + 1)
            / (tf[t] + K1 * (1 - B + B * len(words) / mean_len))
            for t in set(tokens(question)) if t in tf)
    return sorted(passages, key=lambda pid: (-score[pid], pid))


def retrieval_facts() -> dict[str, float]:
    gold = load("data/gold/retrieval_questions.json")
    kinds = set(gold["filters"]["section_type"])
    with open(ROOT / "regulations/clean/eu_ai_act.jsonl", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f if line.strip()]
    passages = {c["chunk_id"]: tokens(c["text"]) for c in chunks if c["section_type"] in kinds}
    questions = [q for q in gold["questions"] if q["question"].strip() and q["expected_chunk_ids"]]
    reciprocal, first, top3, chance = [], 0, 0, []
    for q in questions:
        expected = set(q["expected_chunk_ids"])
        missing = expected - set(passages)
        if missing:
            raise SystemExit(f"{q['id']}: gold passages not in the searched set: {sorted(missing)}")
        order = bm25_order(q["question"], passages)
        rank = next(i for i, pid in enumerate(order, 1) if pid in expected)
        reciprocal.append(1 / rank if rank <= 10 else 0.0)     # the pipeline's MRR also looks at ten passages
        first += rank == 1
        top3 += rank <= 3
        chance.append(1 - math.comb(len(passages) - len(expected), 3) / math.comb(len(passages), 3))
    n = len(questions)
    return {"bench_ret_passages": len(passages), "bench_ret_questions": n,
            "bench_ret_bm25_mrr": sum(reciprocal) / n, "bench_ret_bm25_hit1": first / n,
            "bench_ret_bm25_hit3": top3 / n, "bench_ret_random_hit3": sum(chance) / n}


def label_facts(name: str, gold: list[str], correct: int) -> dict[str, float]:
    """The pipeline's share correct with its interval, and the share a constant answer would get."""
    lo, hi = wilson(correct, len(gold))
    top = Counter(gold).most_common(1)[0][1]
    return {f"bench_{name}_n": len(gold), f"bench_{name}_score": correct / len(gold), f"bench_{name}_lo": lo,
            f"bench_{name}_hi": hi, f"bench_{name}_majority": top / len(gold)}


def model_facts() -> dict[str, float]:
    f: dict[str, float] = {}
    results = {r["result_id"]: r for r in load("results/audit_results.json")["results"]}
    for short, scope in (("lr", "logistic_regression"), ("rf", "random_forest")):
        for metric in ("accuracy", "macro_f1", "recall_negative_class"):
            r = results[f"{scope}:ACC-01-{metric}"]
            f[f"bench_{short}_{metric}"] = r["value"]
            f[f"bench_{short}_{metric}_lo"] = r["evidence"]["ci_low"]
            f[f"bench_{short}_{metric}_hi"] = r["evidence"]["ci_high"]
        accuracy = results[f"{scope}:ACC-01-accuracy"]["evidence"]
        f[f"bench_{short}_accuracy_test"] = accuracy["held_out_test_value"]
    p = accuracy["majority_class_accuracy"]
    f["bench_const_accuracy"] = p
    f["bench_const_macro_f1"] = (2 * p / (1 + p)) / 2           # F1 of the majority class; the other class scores 0
    f["bench_const_recall_negative_class"] = 0.0
    return f


def build() -> dict[str, float]:
    f = model_facts() | retrieval_facts()

    risk = [r for r in rows("results/evaluation/risk_classifier_runs.csv") if r["run"] == "1"]   # all runs identical
    f |= label_facts("risk", [r["expected"] for r in risk], sum(r["correct"] == "True" for r in risk))

    req = [r for r in rows("results/evaluation/requirement_agreement.csv") if r["is_requirement"] == "yes"]
    f |= label_facts("testability", [r["gold_testability"] for r in req], sum(r["testability_agrees"] == "True" for r in req))

    status = {r["result_id"]: r["status"] for r in load("results/audit_results.json")["results"]}
    manual = [r for r in rows("data/gold/manual_audit_sample.csv") if r["manual_status"].strip()]
    f |= label_facts("manual", [r["manual_status"] for r in manual],
                     sum(status[r["result_id"]] == r["manual_status"] for r in manual))
    return f


def published() -> dict:
    """Numbers from other people's papers, typed once in docs/kp26/published_benchmarks.json with their source."""
    saved = json.loads((ROOT / "docs" / "kp26" / "published_benchmarks.json").read_text(encoding="utf-8"))
    return {f"pub_{s['id']}_{name}": value for s in saved["sources"] for name, value in s["numbers"].items()}


if __name__ == "__main__":
    for key, value in build().items():
        print(f"{key:40} {value}")
