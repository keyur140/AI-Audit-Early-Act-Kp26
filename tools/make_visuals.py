# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Draw every picture and chart in the guide, the README, docs/RESULTS.md, the wiki and the PDFs.

Every value on every picture is read from the frozen results files, or from docs/kp26/facts.json, which
tools/kp26_facts.py computes from them; nothing is typed in. The pictures use the KP26 colour set and the font that
ships with matplotlib, and are drawn the same way every run (fixed size, fixed order, no timestamps in the files).

    python tools/make_visuals.py          # writes docs/img/*.png
"""
from __future__ import annotations

import csv
import json
import textwrap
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
INK, INK2, FAINT = "#112233", "#4A5764", "#DDE3EA"          # main text, second text, empty marks
STATUS_COLOURS = {"pass": GREEN, "needs_review": AMBER, "needs review": AMBER, "fail": RED}
STATUS_ORDER = ("pass", "needs_review", "fail")
WHO = {"code": (BLUE, "ordinary code"), "model": (ORANGE, "a language model"), "person": (GREEN, "a person")}
ARTICLES = {9: "Risk management", 10: "Data and data governance", 11: "Technical documentation", 12: "Record-keeping",
            13: "Transparency", 14: "Human oversight", 15: "Accuracy, robustness, security"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "text.color": INK, "axes.titlecolor": INK,
    "figure.dpi": 110, "savefig.dpi": 160, "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlepad": 12, "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.grid": True, "grid.color": "#E3E8EF", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "svg.hashsalt": "kp26", "path.simplify": False,
})


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows(rel: str) -> list[dict]:
    with open(ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


FACTS = load("docs/kp26/facts.json")


def headline(fig, text: str) -> None:
    """Every chart has its message at the top left."""
    fig.suptitle(text, x=0.012, ha="left", fontsize=12.5, fontweight="bold")


def save(fig, name: str, tight: bool = True) -> None:
    if tight:
        fig.tight_layout()
    fig.savefig(OUT / name, metadata={"Software": None})
    plt.close(fig)
    print(f"  docs/img/{name}")


def audit_status() -> None:
    scopes = {"data": "The data", "lr": "Logistic regression", "rf": "Random forest"}
    fig, ax = plt.subplots(figsize=(8.4, 3))
    left = [0] * len(scopes)
    for status in STATUS_ORDER:
        vals = [FACTS[f"fam_{s}_all_{status}"] for s in scopes]
        ax.barh(range(len(scopes)), vals, left=left, color=STATUS_COLOURS[status], height=0.58, edgecolor="white",
                linewidth=1.5, label=f"{status.replace('_', ' ')} ({sum(vals)})")
        for y, (v, x) in enumerate(zip(vals, left, strict=True)):
            if v:
                ax.text(x + v / 2, y, str(v), ha="center", va="center", fontweight="bold", color="white" if status == "fail" else INK)
        left = [a + b for a, b in zip(left, vals, strict=True)]
    ax.set_yticks(range(len(scopes)), scopes.values())
    ax.invert_yaxis()
    ax.set_xlabel("number of checks")
    ax.grid(axis="y", visible=False)
    fig.legend(ncol=3, loc="upper left", bbox_to_anchor=(0.0, 0.905), frameon=False, handlelength=1, columnspacing=1.6)
    headline(fig, f"The verdicts of the {FACTS['audit_checks']} checks")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "audit_status.png", tight=False)


def requirements_by_article() -> None:
    reqs = load("results/requirements.json")
    vals = [len(a["requirements"]) for a in reqs]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    bars = ax.barh([f"Art. {a['article']}  {ARTICLES[int(a['article'])]}" for a in reqs], vals, color=BLUE, height=0.62)
    ax.bar_label(bars, padding=4, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("duties written by the language model")
    headline(fig, f"The checklist: {sum(vals)} duties from Articles 9 to 15 of the EU AI Act")
    ax.grid(axis="y", visible=False)
    save(fig, "requirements_by_article.png")


def retrieval() -> None:
    ks = [1, 3, 5, 10]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    for prefix, colour, marker, text in (("ret_hit", BLUE, "o", "at least one right passage found"),
                                         ("ret_recall", ORANGE, "s", "share of all right passages found")):
        vals = [FACTS[f"{prefix}{k}"] for k in ks]
        ax.plot(range(len(ks)), vals, marker=marker, ms=8, lw=2.2, color=colour, label=text)
        for x, v in enumerate(vals):
            ax.text(x, v + 0.045, f"{v:.0%}", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_xticks(range(len(ks)), [f"first {k}" if k > 1 else "the first" for k in ks])
    ax.set_xlim(-0.3, len(ks) - 0.7)
    ax.set_ylim(0, 1.08)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("how many of the passages found we look at")
    ax.grid(axis="x", visible=False)
    fig.legend(ncol=2, loc="upper left", bbox_to_anchor=(0.0, 0.925), frameon=False)
    headline(fig, f"Searching the law with {FACTS['ret_questions']} plain questions (mean reciprocal rank {FACTS['ret_mrr']:.2f})")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    save(fig, "retrieval.png", tight=False)


def scoreboard() -> None:
    f = FACTS
    items = [      # name, score, 95% interval where there is one; a longer bar is always better
        (f"Quotes found word for word in the law ({f['ext_runs']} runs)", 1 - f["ext_hallucination"] - f["ext_unverifiable"], None),
        (f"Checklist items that are real duties ({f['gold_req_judged']} judged)", f["gold_precision"],
         (f["gold_precision_lo"], f["gold_precision_hi"])),
        (f"Right passage among the first three ({f['ret_questions']} questions)", f["ret_hit3"],
         benchmarks.wilson(f["ret_top3_right"], f["ret_questions"])),
        (f"Risk level ({f['risk_cases']} cases)", f["risk_accuracy"], (f["bench_risk_lo"], f["bench_risk_hi"])),
        (f"Same verdict as the hand-made audit ({f['manual_compared']} checks)", f["manual_agreement"],
         (f["bench_manual_lo"], f["bench_manual_hi"])),
        (f"Who can check a duty ({f['gold_testability_n']} items)", f["gold_testability_agree"],
         (f["bench_testability_lo"], f["bench_testability_hi"])),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 4))
    for y, (_, score, ci) in enumerate(items):
        ax.barh(y, score, color=BLUE, height=0.55)
        if ci:
            ax.errorbar(score, y, xerr=[[score - ci[0]], [ci[1] - score]], color=INK, capsize=4, lw=1.4)
        ax.text((ci[1] if ci else score) + 0.015, y, f"{score:.1%}", va="center", fontweight="bold")
    ax.set_yticks(range(len(items)), [i[0] for i in items])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.14)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("longer is better; the black line is the 95% Wilson interval")
    headline(fig, "How well each stage did, against the author's own answers")
    ax.grid(axis="y", visible=False)
    save(fig, "scoreboard.png")


def agreement_vs_kappa() -> None:
    f = FACTS
    items = [("Does the duty apply here?", f["gold_applicability_agree"], f["gold_applicability_kappa"]),
             ("Verdict of a check", f["manual_agreement"], f["manual_kappa"]),
             ("Who can check the duty?", f["gold_testability_agree"], f["gold_testability_kappa"])]
    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    for shift, colour, col, text in ((-0.19, BLUE, 1, "same answer"), (0.19, ORANGE, 2, "agreement beyond chance (Cohen's kappa)")):
        bars = ax.barh([y + shift for y in range(len(items))], [i[col] for i in items], height=0.34, color=colour, label=text)
        ax.bar_label(bars, fmt=lambda v: f"{v:.2f}", padding=4, fontweight="bold")
    ax.set_yticks(range(len(items)), [i[0] for i in items])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("1 is perfect; for kappa, 0 is no better than guessing")
    ax.grid(axis="y", visible=False)
    fig.legend(ncol=2, loc="upper left", bbox_to_anchor=(0.0, 0.92), frameon=False, handlelength=1)
    headline(fig, "Program and author: the same answer can still be luck")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, "agreement_kappa.png", tight=False)


def seeded_faults() -> None:
    data = rows("results/evaluation/seeded_faults_model_summary.csv")
    cols = [("clean", 0.0, "no fault\nplanted"), ("biased_sample", 0.5, "50% of young\ngood payers\nremoved"),
            ("biased_sample", 0.9, "90% of young\ngood payers\nremoved"), ("degraded_accuracy", 0.3, "30% of\nanswers\nflipped"),
            ("degraded_accuracy", 0.5, "50% of\nanswers\nflipped")]
    names = {"ACC-01-accuracy": "Accuracy", "ACC-01-macro_f1": "Macro F1", "ACC-01-recall_negative_class": "Bad payers caught",
             "FAIR-01-age_group": "Approval ratio, age", "FAIR-02-age_group": "Approval gap, age", "FAIR-03-age_group": "Mistake gap, age"}
    cell = {(r["check_id"], r["scenario"], float(r["severity"])): r for r in data}
    if len(cell) != len(cols) * len(names) or {k[0] for k in cell} != set(names):
        raise SystemExit("seeded_faults: the results hold a check or a fault that the chart does not name")
    fig, ax = plt.subplots(figsize=(8.8, 4.7))
    grid = [[float(cell[check, scenario, severity]["detection_rate"]) for scenario, severity, _ in cols] for check in names]
    ax.imshow(grid, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i, check in enumerate(names):
        for j, (scenario, severity, _) in enumerate(cols):
            meant = cell[check, scenario, severity]["is_target_check"] == "True"
            ax.text(j, i, f"{grid[i][j]:.0%}", ha="center", va="center", color="white" if grid[i][j] > 0.6 else INK,
                    fontweight="bold" if meant else None)
            if meant:
                ax.add_patch(plt.Rectangle((j - 0.47, i - 0.45), 0.94, 0.9, fill=False, ec=ORANGE, lw=2.2))
    ax.set_xticks(range(len(cols)), [c[2] for c in cols], fontsize=9.5)
    ax.set_yticks(range(len(names)), names.values())
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    ax.grid(False)
    headline(fig, f"Planted faults: how often each check fails, in {FACTS['fault_biased_sample_runs']} runs")
    fig.text(0.012, 0.9, "Orange boxes: the checks that should catch this fault. Everywhere else a low number is good.", fontsize=9.5, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "seeded_faults.png", tight=False)


def risk_cases() -> None:
    """The ten cases in plain words, the author's answer and the program's."""
    cases = ["Sorting job applications", "Chatbot of a clothes shop", "Social scoring by a government", "Enemies in a video game",
             "Emotion cameras in a classroom", "App that makes fake videos", "Who gets the ambulance first", "Spam filter",
             "Credit scoring for a loan", "\u201cAn AI tool a company uses\u201d"]
    row, top = 0.36, 1.12
    fig, ax = canvas(8.4, top + row * len(cases) + 0.12)
    ax.text(0.25, 0.32, f"Risk level: {FACTS['risk_correct_cases']} of {FACTS['risk_cases']} cases like the author", fontsize=15, fontweight="bold", va="center")
    for x, text in ((0.25, "The AI system"), (3.45, "The author says"), (5.45, "The program says")):
        ax.text(x, 0.84, text, fontsize=10.5, color=INK2, va="center")
    for i, name in enumerate(cases):
        y, k = top + row * i, f"case_{i + 1:02d}"
        ok = FACTS[f"{k}_same"] == "yes"
        ax.add_patch(plt.Rectangle((0.15, y - 0.07), 8.1, row - 0.05, fc="#F6F8FB" if ok else "#FDEBE8", ec="none"))
        for x, text in ((0.25, name), (3.45, FACTS[f"{k}_author"]), (5.45, FACTS[f"{k}_program"])):
            ax.text(x, y + 0.09, text, fontsize=10.5, va="center")
        ax.plot(7.2, y + 0.09, "o" if ok else "X", ms=8, color=GREEN if ok else RED)
        ax.text(7.35, y + 0.09, "same" if ok else "different", fontsize=10, va="center")
    save(fig, "risk_cases.png", tight=False)


def benchmark_chart() -> None:
    f = FACTS
    items = [      # question, program, 95% interval, simple rule
        (f"Risk level ({f['risk_cases']} cases)", f["bench_risk_score"], (f["bench_risk_lo"], f["bench_risk_hi"]), f["bench_risk_majority"]),
        (f"Right passage in the first three ({f['ret_questions']} questions)", f["ret_hit3"],
         benchmarks.wilson(f["ret_top3_right"], f["ret_questions"]), f["bench_ret_bm25_hit3"]),
        (f"Same verdict as the hand-made audit ({f['manual_compared']} checks)", f["bench_manual_score"],
         (f["bench_manual_lo"], f["bench_manual_hi"]), f["bench_manual_majority"]),
        (f"Who can check a duty ({f['gold_testability_n']} items)", f["bench_testability_score"],
         (f["bench_testability_lo"], f["bench_testability_hi"]), f["bench_testability_majority"])]
    fig, ax = plt.subplots(figsize=(8.8, 4))
    for y, (_, score, (lo, hi), base) in enumerate(items):
        ax.plot([lo, hi], [y, y], color=BLUE, lw=6, alpha=0.3, solid_capstyle="butt", label=None if y else "its 95% interval")
        ax.plot(score, y, "o", color=BLUE, ms=11, mec="white", label=None if y else "this program")
        ax.plot(base, y, "D", color=ORANGE, ms=9, mec="white", label=None if y else "a very simple method")
        ax.text(score, y - 0.19, f"{score:.0%}", ha="center", va="bottom", fontweight="bold")
        ax.text(base, y + 0.19, f"{base:.0%}", ha="center", va="top", color=INK2)
    ax.set_yticks(range(len(items)), [i[0] for i in items])
    ax.set_ylim(len(items) - 0.45, -0.6)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("share of right answers")
    handles, names = ax.get_legend_handles_labels()
    order = [1, 0, 2]
    fig.legend([handles[i] for i in order], [names[i] for i in order], ncol=3, loc="upper left", bbox_to_anchor=(0.0, 0.925), frameon=False)
    headline(fig, "Is the program better than a very simple method?")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, "benchmarks.png", tight=False)


def attacks() -> None:
    """Share of planted changes in the evidence that were noticed before looking at any fingerprint."""
    saved = load("docs/kp26/attacks.json")
    groups = [("numbers", "Numbers and verdicts"), ("labels", "Labels and answers"), ("quotes", "Quotes and law text"),
              ("meaning", "Wording of a duty"), ("hidden", "The same change in two files")]
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    for y, (group, _) in enumerate(groups):
        mine = [x for x in saved.values() if x["group"] == group]
        tried, seen = sum(x["tried"] for x in mine), sum(x["before_seal"] for x in mine)
        ax.barh(y, 1, color=FAINT, height=0.55, label=None if y else "not noticed")
        ax.barh(y, seen / tried, color=BLUE, height=0.55, label=None if y else "noticed by the content checks")
        ax.text(1.02, y, f"{seen} of {tried}", va="center", fontweight="bold")
    ax.set_yticks(range(len(groups)), [g[1] for g in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.2)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("the last row is only caught by the fingerprints and the published root")
    handles, names = ax.get_legend_handles_labels()
    fig.legend(handles[::-1], names[::-1], ncol=2, loc="upper left", bbox_to_anchor=(0.0, 0.92), frameon=False, handlelength=1)
    headline(fig, f"We changed the evidence {FACTS['atk_tried']:,} times: what was noticed?")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    save(fig, "attacks.png", tight=False)


# ------------------------------------------------------------------ pictures for the guide, in plain words
def canvas(width: float, height: float):
    """A blank picture measured in inches, with (0, 0) at the top left."""
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def card(ax, x: float, y: float, w: float, h: float, colour: str) -> None:
    """A pale panel with a coloured edge on the left."""
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="#F6F8FB", ec="none"))
    ax.add_patch(plt.Rectangle((x, y), 0.07, h, fc=colour, ec="none"))


def who_key(ax, x: float, y: float) -> None:
    """The three "who does it" colours, always with their names."""
    for colour, name in WHO.values():
        ax.plot(x, y, "o", ms=9, color=colour)
        ax.text(x + 0.16, y, name, va="center", fontsize=10, color=INK2)
        x += 0.55 + 0.082 * len(name)


def how_it_works() -> None:
    f = FACTS
    steps = [
        ("Read the law", "Download the official texts: the EU AI Act, the UK white\n"
                         "paper and the UK data protection regulator's guidance.", "code"),
        ("Turn it into a checklist", f"Write {f['req_extracted']} short duties from Articles {f['req_first_article']} to "
                                     f"{f['req_last_article']}, each with a quote.\nCode looks the quote up, word for word.", "model"),
        ("Work out the risk level", "Banned, high risk, must tell people, or cannot tell.\nThe answer has to quote the law too.", "model"),
        ("Test the AI system", f"Run {f['audit_checks']} checks on the data and on {f['audit_models']} credit-scoring models:\n"
                               "is it accurate, fair, steady, explainable, logged?", "code"),
        ("Compare Europe with Britain", "For every EU duty, look for the closest UK expectation\n"
                                        "and say whether the two agree.", "model"),
        ("Write the report", "Code puts in every number. A checker then reads the whole\nreport again and refuses any claim "
                             "without a source.", "code"),
        ("Mark the work", "Compare it with the author's own answers and hand-made\naudit, and plant faults to see if they are "
                          "caught.", "person"),
    ]
    gap, top = 1.0, 0.98
    fig, ax = canvas(7.6, top + gap * len(steps) + 0.1)
    ax.text(0.25, 0.32, "How it works: seven steps", fontsize=15, fontweight="bold", va="center")
    ax.text(0.25, 0.68, "Who does it:", fontsize=10, color=INK2, va="center")
    who_key(ax, 1.45, 0.68)
    ax.plot([0.6, 0.6], [top + 0.44, top + gap * (len(steps) - 1) + 0.44], color=FAINT, lw=3, zorder=0)
    for i, (title, text, who) in enumerate(steps):
        y = top + gap * i
        colour, name = WHO[who]
        card(ax, 1.05, y, 6.3, gap - 0.12, colour)
        ax.plot(0.6, y + 0.44, "o", ms=27, color="white", mec=colour, mew=3)
        ax.text(0.6, y + 0.45, str(i + 1), ha="center", va="center", fontsize=13, fontweight="bold")
        ax.text(1.3, y + 0.2, title, va="center", fontsize=12, fontweight="bold")
        ax.text(7.22, y + 0.2, name, va="center", ha="right", fontsize=9.3, color=INK2)
        ax.text(1.3, y + 0.38, text, va="top", fontsize=10, color=INK2, linespacing=1.35)
    save(fig, "how_it_works.png", tight=False)


def pass_review_fail() -> None:
    """Three real checks, one of each verdict, drawn as a range against a limit."""
    items = [("rf_acc01_accuracy", "Random forest:\napplicants judged correctly", "PASS", "the whole range is above it"),
             ("lr_acc01_recall_negative_class", "Logistic regression:\nbad payers caught", "NEEDS REVIEW", "the range crosses the limit"),
             ("rf_acc01_recall_negative_class", "Random forest:\nbad payers caught", "FAIL", "the whole range is below it")]
    fig, ax = plt.subplots(figsize=(8.4, 4))
    for y, (name, _, verdict, why) in enumerate(items):
        v, lo, hi, limit = (FACTS[f"chk_{name}{part}"] for part in ("", "_lo", "_hi", "_limit"))
        colour = STATUS_COLOURS[FACTS[f"chk_{name}_status"]]
        ax.plot([limit, limit], [y - 0.3, y + 0.14], color=INK, lw=1.6, ls=(0, (3, 2)))
        ax.text(limit, y - 0.34, f"limit {limit:.0%}", ha="center", va="bottom", fontsize=9, color=INK2)
        ax.plot([lo, hi], [y, y], color=colour, lw=9, solid_capstyle="butt", alpha=0.45)
        ax.plot(v, y, "o", ms=11, color=colour, mec="white", mew=1.5)
        ax.text(v, y + 0.2, f"{v:.0%}  (range {lo:.0%} to {hi:.0%})", ha="center", va="top", fontsize=9)
        ax.plot(0.905, y - 0.09, "s", ms=9, color=colour)
        ax.text(0.925, y - 0.09, verdict, fontsize=10.5, fontweight="bold", va="center")
        ax.text(0.925, y + 0.14, why, fontsize=9, color=INK2, va="center")
    ax.set_yticks(range(len(items)), [i[1] for i in items])
    ax.set_ylim(len(items) - 0.45, -0.6)
    ax.set_xlim(0.25, 1.2)
    ax.set_xticks([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.spines["bottom"].set_bounds(0.25, 0.86)
    ax.set_xlabel("further right is better; the coloured bar is the 95% interval", loc="left")
    ax.grid(axis="y", visible=False)
    headline(fig, "What pass, needs review and fail mean: three real checks")
    save(fig, "pass_review_fail.png")


def exam_results() -> None:
    """One dot per answer, so a small test looks small."""
    f = FACTS
    simple = "Always giving the most common answer gets {} right."
    items = [("Is each checklist item a real duty in the law?", f["gold_right"], f["gold_req_judged"],
              f"Of these {f['gold_right']}, {f['gold_stated_yes']} are stated exactly right and {f['gold_stated_partly']} only partly."),
             ("Is the right passage among the first three found?", f["ret_top3_right"], f["ret_questions"],
              f"A plain keyword search gets {f['bench_bm25_top3_right']} right."),
             ("Is the risk level right?", f["risk_correct_cases"], f["risk_cases"], simple.format(f["bench_risk_majority_right"])),
             ("Is the verdict the same as in the hand-made audit?", f["manual_right"], f["manual_compared"],
              simple.format(f["bench_manual_majority_right"])),
             ("Can a machine check this duty, or only a person?", f["gold_testability_right"], f["gold_testability_n"],
              simple.format(f["bench_testability_majority_right"]) + " The program does worse than that.")]
    step, top, gap = 0.148, 1.02, 0.98
    fig, ax = canvas(7.6, top + gap * len(items))
    ax.text(0.25, 0.32, "Exam results: one dot is one answer", fontsize=15, fontweight="bold", va="center")
    ax.plot(0.33, 0.68, "o", ms=8, color=BLUE)
    ax.text(0.48, 0.68, "right", fontsize=10, color=INK2, va="center")
    ax.plot(1.13, 0.68, "o", ms=8, color="white", mec="#9AA6B2", mew=1.2)
    ax.text(1.28, 0.68, "wrong, judged against the author's own answers", fontsize=10, color=INK2, va="center")
    for i, (question, right, total, note) in enumerate(items):
        y = top + gap * i
        ax.text(0.25, y + 0.12, question, fontsize=11, fontweight="bold", va="center")
        for k in range(total):
            ax.plot(0.33 + k * step, y + 0.39, "o", ms=8, color=BLUE if k < right else "white", mec=BLUE if k < right else "#9AA6B2", mew=1.2)
        ax.text(0.33 + total * step + 0.08, y + 0.39, f"{right} of {total}", fontsize=12.5, fontweight="bold", va="center")
        ax.text(0.25, y + 0.65, note, fontsize=9.5, color=INK2, va="center")
    save(fig, "exam_results.png", tight=False)


def stacked(name: str, title: str, series: list[tuple[str, str, str]], xlabel: str) -> None:
    """Duties per article, split into parts. series holds (fact prefix, legend, colour)."""
    fig, ax = plt.subplots(figsize=(8.4, 4.1))
    left = [0] * len(ARTICLES)
    for prefix, legend, colour in series:
        vals = [FACTS[f"{prefix}_{a}"] for a in ARTICLES]
        ax.barh(range(len(vals)), vals, left=left, color=colour, height=0.62, edgecolor="white", linewidth=1.5, label=legend)
        for y, (v, x) in enumerate(zip(vals, left, strict=True)):
            if v:
                ax.text(x + v / 2, y, str(v), ha="center", va="center", fontsize=9, fontweight="bold",
                        color=INK if colour in (FAINT, ORANGE) else "white")
        left = [a + b for a, b in zip(left, vals, strict=True)]
    ax.set_yticks(range(len(ARTICLES)), [f"Art. {a}  {t}" for a, t in ARTICLES.items()])
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)
    fig.legend(ncol=len(series), loc="upper left", bbox_to_anchor=(0.0, 0.925), frameon=False, handlelength=1, columnspacing=1.6)
    headline(fig, title)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, name, tight=False)


def coverage() -> None:
    f = FACTS
    stacked("coverage.png", f"Tests give some evidence for {f['cov_with_evidence']} of the {f['cov_applicable']} duties that apply",
            [("cov_with", "a test gives some evidence", BLUE), ("cov_without", "no test: a person has to look", FAINT)],
            "duties that apply to this system")


def uk_comparison() -> None:
    f = FACTS
    stacked("uk_comparison.png", f"The {f['uk_mapped']} EU duties beside UK expectations",
            [("uk_align", f"agree ({f['uk_align']})", BLUE), ("uk_differ", f"related, but different ({f['uk_differ']})", ORANGE),
             ("uk_none", f"nothing similar found ({f['uk_none']})", FAINT)], "duties that apply to this system")


def law_to_report() -> None:
    """One duty, from the sentence in the law to the line in the report."""
    duty = next(r for a in load("results/requirements.json") for r in a["requirements"] if r["requirement_id"] == "REQ-10-15")
    law = next(json.loads(line)["text"] for line in (ROOT / "regulations/clean/eu_ai_act.jsonl").read_text(encoding="utf-8").splitlines()
               if '"eu_ai_act:art_10:par_3"' in line).split(". ")[0] + "."
    line = next(x for x in (ROOT / "reports/audit_report.md").read_text(encoding="utf-8").splitlines() if x.startswith("Missing values: measured"))
    check = next(r for r in load("results/audit_results.json")["results"] if r["result_id"] == "data:DQ-01")
    if duty["source_quote"] not in law:
        raise SystemExit("law_to_report: the quote is not in the sentence shown")
    steps = [("The law says", f"\u201c{law}\u201d", "EU AI Act, Article 10(3)", "code"),
             ("The checklist says", duty["text"],
              f"{duty['requirement_id']}, quoting \u201c{duty['source_quote']}\u201d: found in the law, word for word", "model"),
             ("The test measures", f"Share of missing values in the training data: {check['value']:.3f}. The limit chosen for "
                                   f"this study is {check['threshold']:.3f}, so the verdict is {check['status']}.", "check DQ-01", "code"),
             ("The report says", line, "every number carries the label of the check it came from", "code"),
             ("A person still decides", duty["testability_rationale"], "that is why the checklist marks this duty as only partly testable", "person")]
    top, y = 0.98, 0.98
    wrapped = [(t, textwrap.wrap(x, 82), n, w) for t, x, n, w in steps]
    height = top + sum(0.64 + 0.215 * len(x) + 0.16 for _, x, _, _ in wrapped)
    fig, ax = canvas(7.6, height)
    ax.text(0.25, 0.32, "One duty, followed from the law to the report", fontsize=15, fontweight="bold", va="center")
    ax.text(0.25, 0.68, "Who does it:", fontsize=10, color=INK2, va="center")
    who_key(ax, 1.45, 0.68)
    for i, (title, lines, note, who) in enumerate(wrapped):
        h = 0.64 + 0.215 * len(lines)
        card(ax, 0.25, y, 7.1, h, WHO[who][0])
        ax.text(0.5, y + 0.2, title, fontsize=11.5, fontweight="bold", va="center")
        ax.text(0.5, y + 0.38, "\n".join(lines), fontsize=10, va="top", linespacing=1.4)
        ax.text(0.5, y + h - 0.13, note, fontsize=9, color=INK2, va="center")
        y += h + 0.16
        if i < len(wrapped) - 1:
            ax.annotate("", xy=(3.8, y + 0.01), xytext=(3.8, y - 0.17), arrowprops={"arrowstyle": "-|>", "color": GREY, "lw": 1.4})
    save(fig, "law_to_report.png", tight=False)


def fairness() -> None:
    """Every fairness value with its interval from repeated cross-validation, against its limit."""
    panels = [("fair01", "Approval ratio\n(good: 0.80 or more)", (0.6, 1.0)), ("fair02", "Approval gap\n(good: 0.10 or less)", (0, 0.32)),
              ("fair03", "Mistake gap\n(good: 0.10 or less)", (0, 0.32))]
    lines = [("lr", "age_group", "Logistic regression, age"), ("lr", "sex", "Logistic regression, sex"),
             ("rf", "age_group", "Random forest, age"), ("rf", "sex", "Random forest, sex")]
    fig, axes = plt.subplots(1, 3, figsize=(8.8, 3.9), sharey=True)
    seen = set()
    for ax, (check, title, span) in zip(axes, panels, strict=True):
        for y, (model, group, _) in enumerate(lines):
            name = f"chk_{model}_{check}_{group}"
            v, lo, hi, limit, status = (FACTS[name + part] for part in ("", "_lo", "_hi", "_limit", "_status"))
            colour = STATUS_COLOURS[status]
            ax.plot([lo, hi], [y, y], color=colour, lw=7, solid_capstyle="butt", alpha=0.45)
            ax.plot(v, y, "o", ms=8, color=colour, mec="white", mew=1.2, label=None if status in seen else status)
            seen.add(status)
            ax.text(v, y - 0.2, f"{v:.3f}", ha="center", va="bottom", fontsize=9, zorder=5,
                    bbox={"fc": "white", "ec": "none", "pad": 1})
        ax.axvline(limit, color=INK, lw=1.3, ls=(0, (3, 2)))
        ax.set_title(title, fontsize=9.8)
        ax.set_xlim(*span)
        ax.set_ylim(3.5, -0.6)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(range(len(lines)), [x[2] for x in lines])
    fig.legend(loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.supxlabel("dot: average over 25 rounds of cross-validation; bar: 95% interval; dashed line: the limit chosen for this study",
                  fontsize=8.3, color=INK2, y=0.085)
    headline(fig, "Fairness between groups: the ranges are wide, so most checks stay open")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    save(fig, "fairness.png", tight=False)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("drawing the pictures:")
    for draw in (how_it_works, pass_review_fail, exam_results, law_to_report, coverage, uk_comparison, fairness,
                 audit_status, requirements_by_article, retrieval, scoreboard, agreement_vs_kappa, seeded_faults,
                 risk_cases, benchmark_chart, attacks):
        draw()


if __name__ == "__main__":
    main()
