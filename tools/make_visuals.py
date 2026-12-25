# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Draw the overview charts for the README, docs/RESULTS.md and the wiki from the frozen results files.

Every value on every chart is read from results/ by this script; nothing is typed in. The charts use the KP26
colour set and are drawn the same way every run (fixed size, fixed order, no timestamps in the files).

    python tools/make_visuals.py          # writes docs/img/*.png
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

import benchmarks  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "img"

# KP26 colour set (the same as the KP26 Method header): blue, purple, orange, green, grey.
BLUE, PURPLE, ORANGE, GREEN, GREY, RED, AMBER = "#257DE0", "#6C5CE7", "#F47230", "#00B894", "#5F6B7A", "#D63031", "#F2A600"
STATUS_COLOURS = {"pass": GREEN, "needs_review": AMBER, "fail": RED}
STATUS_ORDER = ("pass", "needs_review", "fail")

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 160, "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY, "axes.labelcolor": "#123",
    "xtick.color": "#123", "ytick.color": "#123", "axes.grid": True, "grid.color": "#E3E8EF", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "svg.hashsalt": "kp26", "path.simplify": False,
})


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows(rel: str) -> list[dict]:
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT / name, metadata={"Software": None})
    plt.close(fig)
    print(f"  docs/img/{name}")


def audit_status() -> None:
    results = load("results/audit_results.json")["results"]
    scopes = ["data", "logistic_regression", "random_forest"]
    labels = {"data": "Data checks", "logistic_regression": "Logistic regression", "random_forest": "Random forest"}
    counts = {s: Counter(r["status"] for r in results if r["scope"] == s) for s in scopes}
    fig, ax = plt.subplots(figsize=(8, 3.4))
    left = [0] * len(scopes)
    for status in STATUS_ORDER:
        vals = [counts[s].get(status, 0) for s in scopes]
        bars = ax.barh([labels[s] for s in scopes], vals, left=left, color=STATUS_COLOURS[status],
                       label=status.replace("_", " "), edgecolor="white")
        for b, v in zip(bars, vals, strict=True):
            if v:
                ax.text(b.get_x() + b.get_width() / 2, b.get_y() + b.get_height() / 2, str(v),
                        ha="center", va="center", color="white", fontweight="bold")
        left = [a + b for a, b in zip(left, vals, strict=True)]
    ax.invert_yaxis()
    ax.set_xlabel("number of check results")
    ax.set_title("Technical audit of the German Credit models: check results by status")
    ax.legend(ncol=3, loc="lower right", frameon=False)
    ax.grid(axis="y", visible=False)
    save(fig, "audit_status.png")


def requirements_by_article() -> None:
    reqs = load("results/requirements.json")
    arts = [a["article"] for a in reqs]
    vals = [len(a["requirements"]) for a in reqs]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    colours = [BLUE, PURPLE, ORANGE, GREEN, BLUE, PURPLE, ORANGE][: len(arts)]
    bars = ax.bar([f"Art. {a}" for a in arts], vals, color=colours)
    ax.bar_label(bars, padding=2, fontweight="bold")
    ax.set_ylabel("requirements extracted")
    ax.set_title("EU AI Act requirements extracted per article (Articles 9 to 15)")
    ax.grid(axis="x", visible=False)
    save(fig, "requirements_by_article.png")


def retrieval() -> None:
    r = load("results/evaluation/retrieval_summary.json")
    ks = [1, 3, 5, 10]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(ks, [r[f"hit@{k}"] for k in ks], marker="o", lw=2.5, color=BLUE, label="hit@k (any expected passage)")
    ax.plot(ks, [r[f"recall@{k}"] for k in ks], marker="s", lw=2.5, color=ORANGE,
            label="recall@k (share of expected passages)")
    ax.axhline(r["mrr"], ls="--", color=PURPLE, lw=1.5, label=f"MRR = {r['mrr']:.2f}")
    ax.set_xticks(ks)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("k (passages returned)")
    ax.set_ylabel("score")
    ax.set_title(f"Retrieval over the EU AI Act on {r['n_questions']} gold questions")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "retrieval.png")


def scoreboard() -> None:
    h = load("results/evaluation/harness_summary.json")
    g = h["requirements_vs_gold"]
    risk = load("results/evaluation/risk_classifier_summary.json")
    ret = load("results/evaluation/retrieval_summary.json")
    ext = load("results/evaluation/extraction_summary.json")
    items = [
        ("Extractor precision (40 judged)", g["precision"], g["precision_ci95"], BLUE),
        ("Extractor hallucination rate (5 runs)", ext["hallucination_rate"]["mean"], None, GREEN),
        ("Risk tier accuracy (10 cases x 3 runs)", risk["accuracy"]["mean"], None, PURPLE),
        ("Retrieval MRR (7 questions)", ret["mrr"], None, ORANGE),
        ("Agreement with manual audit (10 checks)", h["manual_audit_agreement"]["agreement"], None, BLUE),
        ("Testability label agreement (37)", g["testability"]["agreement"], None, RED),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 3.9))
    y = list(range(len(items)))
    for i, (_name, val, ci, col) in enumerate(items):
        ax.barh(i, val, color=col, height=0.6)
        if ci:
            ax.errorbar(val, i, xerr=[[val - ci[0]], [ci[1] - val]], color="#123", capsize=4, lw=1.4)
        ax.text(min(val, 1) + 0.015 if not ci else ci[1] + 0.015, i, f"{val:.2f}", va="center", fontweight="bold")
    ax.set_yticks(y, [x[0] for x in items])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.12)
    ax.set_xlabel("score (0 to 1); the black bar is the 95% Wilson interval")
    ax.set_title("Headline results of the LLM stages, against Keyur's own gold labels")
    ax.grid(axis="y", visible=False)
    save(fig, "scoreboard.png")


def agreement_vs_kappa() -> None:
    h = load("results/evaluation/harness_summary.json")
    g = h["requirements_vs_gold"]
    m = h["manual_audit_agreement"]
    labels = ["Testability labels", "Applicability labels", "Manual audit statuses"]
    agree = [g["testability"]["agreement"], g["applicability"]["agreement"], m["agreement"]]
    kappa = [g["testability"]["cohen_kappa"], g["applicability"]["cohen_kappa"], m["cohen_kappa"]]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = range(len(labels))
    b1 = ax.bar([i - 0.18 for i in x], agree, width=0.36, color=BLUE, label="raw agreement")
    b2 = ax.bar([i + 0.18 for i in x], kappa, width=0.36, color=ORANGE, label="Cohen's kappa")
    ax.bar_label(b1, fmt="%.2f", padding=2)
    ax.bar_label(b2, fmt="%.2f", padding=2)
    ax.set_xticks(list(x), labels)
    ax.set_ylim(0, 1.08)
    ax.set_title("Agreement with Keyur's labels: raw share and chance-corrected kappa")
    ax.legend(frameon=False)
    ax.grid(axis="x", visible=False)
    save(fig, "agreement_kappa.png")


def seeded_faults() -> None:
    data = [r for r in rows("results/evaluation/seeded_faults_model_summary.csv")]
    cols = sorted({(r["scenario"], float(r["severity"])) for r in data}, key=lambda t: (t[0] != "clean", t))
    checks = list(dict.fromkeys(r["check_id"] for r in data))
    grid = [[next((float(r["detection_rate"]) for r in data if r["check_id"] == c and
                   (r["scenario"], float(r["severity"])) == col), float("nan")) for col in cols] for c in checks]
    target = {(r["check_id"], (r["scenario"], float(r["severity"]))) for r in data if r["is_target_check"] == "True"}
    fig, ax = plt.subplots(figsize=(8.8, 4.1))
    im = ax.imshow(grid, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i, line in enumerate(grid):
        for j, v in enumerate(line):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9,
                    color="white" if v > 0.6 else "#123", fontweight="bold" if (checks[i], cols[j]) in target else None)
            if (checks[i], cols[j]) in target:
                ax.add_patch(plt.Rectangle((j - 0.48, i - 0.46), 0.96, 0.92, fill=False, ec=ORANGE, lw=2.2))
    ax.set_xticks(range(len(cols)), [f"{s.replace('_', ' ')}\nseverity {sev:g}" for s, sev in cols], fontsize=8.5)
    ax.set_yticks(range(len(checks)), checks, fontsize=8.5)
    ax.grid(False)
    fig.colorbar(im, ax=ax, fraction=0.03, label="share of runs with status fail")
    ax.set_title("Planted faults: share of 20 runs in which each check fails\n(orange boxes: the checks meant to catch that fault; elsewhere 0 is the right answer)", fontsize=10.5)
    save(fig, "seeded_faults.png")


def risk_cases() -> None:
    data = [r for r in rows("results/evaluation/risk_classifier_runs.csv") if r["run"] == "1"]
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.axis("off")
    cell = [[r["id"], r["expected"].replace("_", " "), r["predicted"].replace("_", " "),
             "correct" if r["correct"] == "True" else "miss"] for r in data]
    t = ax.table(cellText=cell, colLabels=["case", "Keyur's tier", "classifier (all 3 runs)", "result"],
                 loc="center", cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.25)
    for (i, j), c in t.get_celld().items():
        c.set_edgecolor("#E3E8EF")
        if i == 0:
            c.set_facecolor(BLUE)
            c.get_text().set_color("white")
            c.get_text().set_fontweight("bold")
        elif j == 3:
            ok = cell[i - 1][3] == "correct"
            c.set_facecolor("#D5F5EC" if ok else "#FDE2DF")
    ax.set_title("Risk-tier classification of Keyur's 10 cases (identical in all 3 runs)", fontweight="bold")
    save(fig, "risk_cases.png")


def benchmark_chart() -> None:
    f = benchmarks.build()
    ret = load("results/evaluation/retrieval_summary.json")
    n_ret = ret["n_questions"]
    items = [      # label, pipeline score, 95% interval, baseline score
        (f"Risk tier accuracy ({f['bench_risk_n']} cases)", f["bench_risk_score"],
         (f["bench_risk_lo"], f["bench_risk_hi"]), f["bench_risk_majority"]),
        (f"Right passage in top three ({n_ret} questions)", ret["hit@3"],
         benchmarks.wilson(round(ret["hit@3"] * n_ret), n_ret), f["bench_ret_bm25_hit3"]),
        (f"Agreement with manual audit ({f['bench_manual_n']} checks)", f["bench_manual_score"],
         (f["bench_manual_lo"], f["bench_manual_hi"]), f["bench_manual_majority"]),
        (f"Testability agreement ({f['bench_testability_n']} items)", f["bench_testability_score"],
         (f["bench_testability_lo"], f["bench_testability_hi"]), f["bench_testability_majority"]),
    ]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for y, (_, score, (lo, hi), base) in enumerate(items):
        ax.plot([lo, hi], [y, y], color=BLUE, lw=3, alpha=0.35, solid_capstyle="round", label="95% Wilson interval" if y == 0 else None)
        ax.plot(score, y, "o", color=BLUE, ms=10, label="this pipeline" if y == 0 else None)
        ax.plot(base, y, "D", color=ORANGE, ms=8, label="simple baseline" if y == 0 else None)
        ax.text(score, y - 0.2, f"{score:.0%}", ha="center", va="bottom", color=BLUE, fontweight="bold")
        ax.text(base, y + 0.2, f"{base:.0%}", ha="center", va="top", color="#B4500F", fontweight="bold")
    ax.set_yticks(range(len(items)), [i[0] for i in items])
    ax.set_ylim(len(items) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_title("Each stage against a simple baseline", loc="left")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.12), frameon=False)
    ax.grid(axis="y", visible=False)
    save(fig, "benchmarks.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("drawing charts:")
    for draw in (audit_status, requirements_by_article, retrieval, scoreboard, agreement_vs_kappa, seeded_faults,
                 risk_cases, benchmark_chart):
        draw()


if __name__ == "__main__":
    main()
