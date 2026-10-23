"""docs/phase_j/CONCLUSION.md: a plain-English verdict on each claim, generated from the results.

Each verdict follows the rule fixed in the preregistration (version 1). C5 had
no numeric criterion there; its rule below was written after one J3 run (a
leaky-feature run) had been seen, so it is labelled post hoc in the output.
Every sentence that contains a number comes from a fixed template here.

Verdicts: "supported", "partly supported", "not supported", or "pending"
(the experiment has not been run).
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import settings

FIXED_DEVIATIONS = [
    "Opus J1 repeats 3 to 1: the first preregistered degrade step, needed because the full design was estimated "
    "at more than the cap. Opus J1 stability therefore rests on wordings, not on repeats.",
    "J2 'reworded' test quotes (one meaning-preserving word swap) were added after the first J2 results had been "
    "seen: a preregistration version 2 addition, reported separately; every version 1 measurement is unchanged.",
    "C5 had no preregistered success criterion. The rule used here was written after one J3 leaky-feature run "
    "had been seen, so the C5 verdict is post hoc. After the J3 results were seen, the rule was tightened once: a "
    "fault counts as caught only by a check that is not already flagged on the clean model (the unfavourable-class "
    "recall check fails on the clean model too, so it cannot show a fault). The verdict did not change.",
]

LIMITATIONS = [
    "L28: J4 German Credit truth is design-based (no separate reference pool), and the clean German Credit models "
    "already exceed some thresholds, so its 'false alarms' can be real problems.",
    "L29: J4 recomputes the metrics with vectorised bootstrap replicates on a fixed test sample, not the v2 "
    "cross-validation intervals; v2 itself uses repeated CV, so J4 tests the status rules, not the full v2 pipeline.",
    "L30: J4 and J3 use logistic regression for the fault runs; the random forest is audited clean only (J3).",
    "L31: The J2 verifier is a verbatim match: it calls every faithful rewording 'not found', so 'not found' means "
    "'not verbatim', not 'hallucinated'. Code-built fakes may be easier to catch than an LLM's near-verbatim errors.",
    "L32: J1 measures agreement and stability, not correctness; correctness needs Keyur's blind labels.",
    "L33: The human labelling pairs show the EU passage and the top-3 UK candidates; the models also saw the white "
    "paper principles and every UK passage for the article, so the two rest on slightly different evidence.",
    "L34: Only Anthropic models were tested; other providers were 'not tested: no key'. Claude models run with default "
    "sampling (temperature cannot be set), so repeat variation includes sampling noise by design.",
    "L35: The cost estimate uses token assumptions from v2 usage logs; the spend ledger records actual cost.",
    "L36: Default of Credit Card Clients is one bank in one country in 2005; its groups are binary.",
    "L37: No check in the audit detects label leakage; a leaky feature raises accuracy and passes the checks (J3).",
    "L38: C5 had no preregistered success criterion; its rule was written after one J3 run had been seen and "
    "tightened once after the J3 results (verdict unchanged), so the C5 verdict is post hoc.",
]

HUMAN_TASKS = [
    "Blind labels for the EU-UK pairs (data/phase_j/eu_uk_pairs_for_labelling.csv; see data/phase_j/README.md).",
    "Optionally, a second annotator for the 20 marked pairs.",
    "A timed manual audit (a timer session labelled as audit work) for SQ4.",
    "Supervisor and AI-policy approval of the use of LLMs in this work.",
    "Approval of the Phase J LLM run and its cost (python -m phase_j --all --confirm-spend).",
]


def _read_csv(path: Path) -> pd.DataFrame | None:
    return pd.read_csv(path) if path.exists() else None


def c1(root: Path) -> tuple[str, list[str]]:
    split = _read_csv(root / settings.RESULTS_DIR / "j1" / "analysis" / "disagreement_split.csv")
    if split is None:
        return "pending", ["J1 has not been run (it needs the approved API run)."]
    rows = {r.quantity: r for r in split.itertuples()}
    lines = []
    verdict = "not supported"
    for kind in ("wording_only", "model_only"):
        r = rows.get(f"excess {kind} over repeat_only")
        if r is None or r.estimate != r.estimate:
            continue
        lines.append(f"Disagreement when only the {kind.split('_')[0]} differs exceeds repeat-only disagreement by "
                     f"{r.estimate:.3f} (95% interval {r.ci_low:.3f} to {r.ci_high:.3f}).")
        if r.ci_low > 0 and r.estimate >= 0.10:
            verdict = "supported"
        elif r.ci_low > 0 and verdict != "supported":
            verdict = "partly supported"
    repeat = rows.get("disagreement repeat_only")
    if repeat is not None:
        lines.append(f"Repeat-only disagreement (same model and wording, different repeat): {repeat.estimate:.3f}.")
    return verdict, lines


def c2(root: Path) -> tuple[str, list[str]]:
    summary = _read_csv(root / settings.RESULTS_DIR / "j2" / "summary.csv")
    if summary is None:
        return "pending", ["J2 has not been run."]
    at20 = summary[summary["cutoff"] == 20]
    fakes = at20[at20["kind"].isin(["one_word", "swapped", "invented"])]
    genuine = summary[summary["kind"].isin(["original", "shortened"])]
    detection_min = float(fakes["not_found"].min())
    genuine_called_fake = int((genuine["not_found"] > 0).sum())
    verdict = "supported" if detection_min >= 0.95 and genuine_called_fake == 0 else "not supported"
    lines = [f"Lowest detection rate of altered, swapped or invented quotes at the cut-off of 20: {detection_min:.3f} "
             f"(over {fakes['source'].nunique()} extraction source(s)).",
             f"Genuine or honestly shortened quotes ever called not found: {genuine_called_fake} kind-cut-off cells."]
    generic = at20[at20["kind"] == "generic"]
    generic10 = summary[(summary["cutoff"] == 10) & (summary["kind"] == "generic")]
    if len(generic) and len(generic10):
        lines.append(f"Stock phrases accepted as evidence: {generic10['accepted'].mean():.3f} at a cut-off of 10, "
                     f"{generic['accepted'].mean():.3f} at 20.")
    original30 = summary[(summary["cutoff"] == 30) & (summary["kind"] == "original")]
    if len(original30):
        lines.append(f"Genuine quotes rejected as too short at a cut-off of 30: {original30['too_short'].mean():.3f}.")
    reworded = at20[at20["kind"] == "reworded"]
    if len(reworded):
        lines.append(f"Version 2 addition: faithful one-word rewordings called not found: {reworded['not_found'].mean():.3f} "
                     "(the check tests verbatim quoting, not truth).")
    return verdict, lines


def _pooled(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    known = runs[runs["truth_beyond"].notna()]
    for size, part in known.groupby("size"):
        within = part[part["truth_beyond"] == False]   # noqa: E712
        over = part[part["truth_beyond"] == True]      # noqa: E712
        for rule in ("v1", "v2", "v2g", "v3"):
            column = f"status_{rule}"
            rows.append({"size": size, "rule": rule,
                         "false_alarm": float((within[column] == "fail").mean()),
                         "miss": float((over[column] == "pass").mean()) if len(over) else float("nan"),
                         "needs_review": float((part[column] == "needs_review").mean())})
    return pd.DataFrame(rows)


def c3(root: Path) -> tuple[str, list[str]]:
    path = root / settings.RESULTS_DIR / "j4" / "runs.csv"
    if not path.exists():
        return "pending", ["J4 has not been run."]
    runs = pd.read_csv(path)
    pooled = _pooled(runs[runs["dataset"] == "default_credit"])
    table = pooled.pivot(index="size", columns="rule")
    lines, verdict = [], "not supported"
    for candidate in ("v2", "v2g"):
        lower_everywhere = all(table.loc[s, ("false_alarm", candidate)] < table.loc[s, ("false_alarm", "v1")]
                               for s in table.index)
        misses_ok = all(table.loc[s, ("miss", candidate)] <= table.loc[s, ("miss", "v1")] + 0.05
                        for s in table.index if s >= 500)
        if lower_everywhere and misses_ok:
            verdict = "supported"
    for size in table.index:
        lines.append(f"n = {size}: false alarms v1 {table.loc[size, ('false_alarm', 'v1')]:.3f}, "
                     f"v2 {table.loc[size, ('false_alarm', 'v2')]:.3f}, v3 {table.loc[size, ('false_alarm', 'v3')]:.3f}; "
                     f"misses v1 {table.loc[size, ('miss', 'v1')]:.3f}, v2 {table.loc[size, ('miss', 'v2')]:.3f}, "
                     f"v3 {table.loc[size, ('miss', 'v3')]:.3f}; needs_review v2 {table.loc[size, ('needs_review', 'v2')]:.3f}, "
                     f"v3 {table.loc[size, ('needs_review', 'v3')]:.3f}.")
    v3_fewer = all(table.loc[s, ("needs_review", "v3")] < table.loc[s, ("needs_review", "v2")] for s in table.index)
    v3_no_more_alarms = all(table.loc[s, ("false_alarm", "v3")] <= table.loc[s, ("false_alarm", "v2")] + 0.01
                            for s in table.index)
    lines.append("v3 leaves fewer checks at needs_review than v2 at every size."
                 if v3_fewer else "v3 does not leave fewer checks at needs_review than v2 at every size.")
    lines.append("v3's false alarm rate is within 0.01 of v2's at every size."
                 if v3_no_more_alarms else "v3's false alarm rate exceeds v2's by more than 0.01 at some size.")
    return verdict, lines


def c4(root: Path) -> tuple[str, list[str]]:
    metrics_file = root / settings.RESULTS_DIR / "j5" / "comparison_metrics.json"
    if not metrics_file.exists():
        return "pending", ["J5 has not been run (it needs the approved API run)."]
    data = json.loads(metrics_file.read_text(encoding="utf-8"))
    report_check = root / settings.REPORTS_DIR / "llm_comparison_report_verification.json"
    comparison_ok = json.loads(report_check.read_text(encoding="utf-8"))["ok"] if report_check.exists() else False
    completed = {m: v for m, v in data["models"].items() if v}
    verified = [m for m, v in completed.items() if v.get("verifier_ok")]
    lines = [f"Models with complete J5 results: {len(completed)} of {len(data['models'])}; reports passing the "
             f"verifier: {len(verified)}; comparison report verified: {'yes' if comparison_ok else 'no'}."]
    for model, v in completed.items():
        lines.append(f"{model}: {v['decision']}.")
    if completed and len(verified) == len(data["models"]) and comparison_ok:
        verdict = "supported"
    elif verified:
        verdict = "partly supported"
    else:
        verdict = "not supported"
    return verdict, lines


def c5(root: Path) -> tuple[str, list[str]]:
    base = root / settings.RESULTS_DIR / "j3"
    comparison = _read_csv(base / "needs_review_comparison.csv")
    faults = _read_csv(base / "fault_summary.csv")
    if comparison is None or faults is None:
        return "pending", ["J3 has not finished."]
    shares = comparison.set_index("dataset")["share_needs_review"]
    fewer_review = shares["default_credit"] < shares["german_credit"]

    clean = faults[faults["scenario"] == "clean"].set_index("check_id")
    already_flagged = set(clean.index[(clean["fail"] + clean["needs_review"]) > 0])

    def flagged(scenario, severity, prefixes):
        """Best share of seeds flagged, among target checks NOT already flagged on the clean model."""
        part = faults[(faults["scenario"] == scenario) & (faults["severity"] == severity)
                      & faults["check_id"].str.startswith(prefixes) & ~faults["check_id"].isin(already_flagged)]
        return float((part["fail"] + part["needs_review"]).max()) if len(part) else 0.0

    bias = flagged("biased_sample", 0.9, ("FAIR-01-age", "FAIR-02-age", "FAIR-03-age"))
    noise = flagged("degraded_labels", settings.J3_NOISE_SEVERITY, ("ACC-01",))
    # ROB-02 is left out: it is needs_review in every scenario, because it cannot be measured on this pipeline.
    leak_part = faults[(faults["scenario"] == "leaky_feature") & ~faults["check_id"].str.startswith("ROB-02")]
    leak_flagged = float((leak_part["fail"] + leak_part["needs_review"]).max()) if len(leak_part) else 0.0
    parts = [fewer_review, bias >= 2 / 3, noise >= 2 / 3]
    verdict = "supported" if all(parts) else ("partly supported" if any(parts) else "not supported")
    lines = [
        f"Share of fairness checks with needs_review: German Credit {shares['german_credit']:.3f}, "
        f"Default of Credit Card Clients {shares['default_credit']:.3f}.",
        f"Best share of seeds in which a target check was flagged: biased sample (0.9) {bias:.3f}, "
        f"degraded labels {noise:.3f}.",
        f"Leaky feature: highest share of seeds in which any check except ROB-02 was flagged: {leak_flagged:.3f}.",
        "(C5 verdict rule written after one J3 run had been seen: post hoc.)",
    ]
    return verdict, lines


def write_conclusion(root=".") -> Path:
    root = Path(root)
    claims = {
        "C1. Mapping labels depend strongly on prompt wording and model": c1(root),
        "C2. Quote grounding is a valid, measurable check": c2(root),
        "C3. The uncertainty-aware rule controls false alarms and misses better": c3(root),
        "C4. The pipeline runs unchanged on several LLMs with verified reports": c4(root),
        "C5. The findings hold on a second dataset with larger groups": c5(root),
    }
    dry = root / settings.RESULTS_DIR / "dry_run_estimate.json"
    deviations = list(FIXED_DEVIATIONS)
    if dry.exists():
        steps = json.loads(dry.read_text(encoding="utf-8"))["applied_degrade_steps"]
        deviations.append(f"Degrade steps applied by the cost rule at the last dry run: {', '.join(steps) or 'none'}.")
    md = ["# Phase J: conclusion", "",
          "Generated by `python -m phase_j --tables` from the Phase J results; rerun it after any new result. "
          "Verdicts follow the preregistered success criteria (docs/preregistration_phase_j.md). Thresholds are "
          "heuristics, not legal limits, and findings are technical evidence, not legal advice.", "",
          "| Claim | Verdict |", "|---|---|"]
    md += [f"| {claim} | {verdict} |" for claim, (verdict, _) in claims.items()]
    md.append("")
    for claim, (verdict, lines) in claims.items():
        md += [f"## {claim}: {verdict}", ""] + [f"- {line}" for line in lines] + [""]
    md += ["## Deviations from the preregistration", ""] + [f"- {d}" for d in deviations] + [""]
    md += ["## Limitations", ""] + [f"- {item}" for item in LIMITATIONS] + [""]
    md += ["## What remains for a person", ""] + [f"- {task}" for task in HUMAN_TASKS] + [""]
    path = root / settings.DOCS_DIR / "CONCLUSION.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(md), encoding="utf-8")
    return path
