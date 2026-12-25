# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""How much do the conclusions depend on small samples and on the chosen limits?

Everything here was decided on 2026-12-25, after the results were known. It is post hoc: it shows how far the frozen
results can be trusted, and it changes none of them. Standard library only; the formulas come from tools/recheck.py.

    python tools/robustness.py          # prints the numbers; tools/kp26_facts.py puts them into docs/kp26/facts.json
"""
from __future__ import annotations

import math

from meaning import screen
from recheck import AUDIT, Files, verdict

MORE_IS_BETTER = ("ACC", "FAIR-01", "DQ-03", "DQ-04", "EXP", "LOG", "DOC")
SHIFTS = (0.10, 0.20)                                   # limits moved by a tenth and by a fifth, both ways


def tail(k: int, n: int, p: float) -> float:
    """Probability of k or more successes in n tries."""
    return math.fsum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def sign_test(better: int, worse: int) -> float:
    """Exact two-sided McNemar test: could the cases that only one side got right be coin flips?"""
    n = better + worse
    return 1.0 if n == 0 else min(1.0, 2 * tail(max(better, worse), n, 0.5))


def holm(p: dict[str, float]) -> dict[str, float]:
    adjusted, worst = {}, 0.0
    for i, (name, value) in enumerate(sorted(p.items(), key=lambda item: item[1])):
        worst = max(worst, min(1.0, (len(p) - i) * value))
        adjusted[name] = worst
    return adjusted


def cases_needed(true: float, baseline: float, power: float = 0.8, level: float = 0.025) -> int:
    """Smallest number of cases from which an exact test finds this difference at least 80% of the time."""
    enough = 0
    for n in range(5, 1000):
        k = next(k for k in range(n + 2) if tail(k, n, baseline) <= level)
        if tail(k, n, true) < power:
            enough = 0
        elif not enough:
            enough = n
        elif n - enough >= 30:                          # power moves in steps; wait until it stays above the line
            return enough
    raise ValueError("more than a thousand cases")


def span(x: dict) -> tuple[float, float]:
    return x["evidence"].get("ci_low", x["value"]), x["evidence"].get("ci_high", x["value"])


def build() -> dict:
    d, f = Files(), {}
    results = {x["result_id"]: x for x in d.json(AUDIT)["results"]}

    # 1. the author's own limits, applied to the program's own numbers
    limits = {i: c["pass_if"].split() for i, c in d.json("data/gold/manual_audit_criteria.json")["criteria"].items()}
    by_hand = {x["result_id"]: x["manual_status"] for x in d.csv("data/gold/manual_audit_sample.csv")}
    same = compared = 0
    for i, status in by_hand.items():
        sign, limit = limits[i][0], limits[i][1]
        if sign not in (">=", "<="):                    # the log rule is written in words: every prediction must be logged
            sign, limit = ">=", "1.0"
        compared += 1
        same += verdict(*span(results[i]), float(limit), sign == ">=") == status
    f |= {"rob_limits_same": same, "rob_limits_n": compared,
          "rob_limits_before": sum(results[i]["status"] == s for i, s in by_hand.items())}

    # 2. all limits a little stricter or looser
    measured = [x for x in results.values() if x["value"] is not None and x["threshold"] is not None]
    for shift in SHIFTS:
        for word, direction in (("stricter", 1), ("looser", -1)):
            now = []
            for x in measured:
                more = x["check_id"].startswith(MORE_IS_BETTER)
                limit = x["threshold"] * (1 + direction * shift * (1 if more else -1))
                limit = min(limit, 1.0) if more else limit
                now.append(verdict(*span(x), limit, more) != x["status"])
            f[f"rob_{word}_{shift * 100:.0f}"] = sum(now)
    f["rob_measured"] = len(measured)

    # 3. leave one case out: how far does each score move?
    gold = d.csv("data/gold/requirement_gold_sample.csv")
    out = {q["requirement_id"]: q for a in d.json("results/requirements.json") for q in a["requirements"]}
    real = [x for x in gold if x["is_requirement"] == "yes"]
    risk = [x for x in d.csv("results/evaluation/risk_classifier_runs.csv") if x["run"] == "1"]
    ranks = [float(x["reciprocal_rank"]) for x in d.csv("results/evaluation/retrieval_per_question.csv")]
    scores = {"precision": [x["is_requirement"] == "yes" for x in gold],
              "testability": [out[x["requirement_id"]]["testability"] == x["gold_testability"] for x in real],
              "risk": [x["correct"] == "True" for x in risk],
              "manual": [results[i]["status"] == s for i, s in by_hand.items()], "mrr": ranks}
    for name, values in scores.items():
        without = [(sum(values) - v) / (len(values) - 1) for v in values]
        f[f"rob_loo_{name}_lo"], f[f"rob_loo_{name}_hi"] = min(without), max(without)

    # 4. the program against always giving the most common label, case by case
    truth = {"testability": [x["gold_testability"] for x in real], "risk": [x["expected"] for x in risk],
             "manual": list(by_hand.values())}
    p = {}
    for name, labels in truth.items():
        top = max(sorted(set(labels)), key=labels.count)
        simple = [label == top for label in labels]
        better = sum(a and not b for a, b in zip(scores[name], simple, strict=True))
        worse = sum(b and not a for a, b in zip(scores[name], simple, strict=True))
        p[name] = sign_test(better, worse)
        f |= {f"rob_{name}_only_program": better, f"rob_{name}_only_simple": worse, f"rob_{name}_p": p[name]}
    f |= {f"rob_{name}_p_holm": value for name, value in holm(p).items()}

    # 5. how many cases a next study needs
    f["rob_need_10_points"], f["rob_need_5_points"] = (math.ceil(0.25 * (1.959963984540054 / w) ** 2) for w in (0.10, 0.05))
    f["rob_need_risk"] = cases_needed(sum(scores["risk"]) / len(risk), truth["risk"].count(max(set(truth["risk"]), key=truth["risk"].count)) / len(risk))

    # 6. the meaning screen beside the author's labels
    marks = screen(d)
    good = [x for x in gold if x["is_requirement"] == "yes" and x["correctly_stated"] == "yes"]
    f |= {"mean_duties": len(marks), "mean_warned": sum(map(bool, marks.values())), "mean_good": len(good),
          "mean_good_warned": sum(bool(marks[x["requirement_id"]]) for x in good), "mean_other": len(gold) - len(good),
          "mean_other_warned": sum(bool(marks[x["requirement_id"]]) for x in gold if x not in good)}
    return f


if __name__ == "__main__":
    for key, value in build().items():
        print(f"{key:32} {value}")
