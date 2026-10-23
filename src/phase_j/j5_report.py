"""J5 comparison report: one table per metric by model, a report-ready decision per model,
and conclusions built only from fixed sentence templates with numbers inserted by code.

collect_metrics reads the result files; build_comparison_report turns the
metrics into markdown; verify_comparison_report recomputes the metrics from
the files and checks that every number in the markdown is one of them (or a
preregistered constant). No LLM writes any of this text.

Report-ready criteria (preregistration version 1, heuristics):
    hallucination rate 0.000 on requirements over the extraction runs
    the verifier passes every number and citation in the model's report
    mean extraction count within 10% of the Opus mean
    UK-label stability >= 0.8 on at least 70% of pairs (J1)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from . import settings
from .j5_pipeline import safe_name

CRITERIA = ("hallucination", "verifier", "extraction_count", "uk_label_stability")
CRITERION_NAMES = {
    "hallucination": "hallucination rate above 0.000",
    "verifier": "report verification failed",
    "extraction_count": "extraction count more than 10% from the Opus mean",
    "uk_label_stability": "UK-label stability below the preregistered level",
}
NOT_MEASURED = {
    "hallucination": "no extraction runs",
    "verifier": "no verified report",
    "extraction_count": "no Opus mean to compare with",
    "uk_label_stability": "no J1 runs for this model",
}

TEMPLATES = {
    "ready": "{model} meets all four report-ready criteria.",
    "review": "{model} needs human review: {reasons}.",
    "extraction": "Across {runs} extraction runs, {model} produced on average {mean_count} requirements, "
                  "with a hallucination rate of {hallucination} and an unverifiable rate of {unverifiable}.",
    "deviation": "Its mean count differs from the Opus mean by a share of {deviation}.",
    "risk": "On the risk cases its mean accuracy over {risk_runs} runs was {accuracy}, "
            "and {stable} of the cases got the same tier in every run.",
    "stability": "In J1, a share of {share} of the pairs had a modal-label share of at least {threshold}.",
    "verify_ok": "The verifier passed its report ({checked} items checked, {errors} errors).",
    "verify_fail": "The verifier rejected its report ({checked} items checked, {errors} errors).",
    "cost": "Its Phase J calls cost about {gbp} GBP, and the J5 calls took {seconds} seconds.",
    "not_run": "{model} has no J5 results yet.",
    "not_tested": "Provider {provider}: {reason}.",
}


def _read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def model_metrics(root: Path, model: str) -> dict | None:
    out = root / settings.RESULTS_DIR / "j5" / safe_name(model)
    runs_file = out / "extraction_runs.csv"
    if not runs_file.exists():
        return None
    runs = pd.read_csv(runs_file)
    total = runs["requirements"].sum()
    metrics = {
        "model": model,
        "extraction_runs": int(len(runs)),
        "mean_count": float(runs["requirements"].mean()),
        "hallucination": float((runs["hallucination_rate"] * runs["requirements"]).sum() / total) if total else None,
        "unverifiable": float((runs["unverifiable_rate"] * runs["requirements"]).sum() / total) if total else None,
    }
    risk = _read_json(out / "risk_classifier_summary.json")
    if risk:
        metrics.update({"risk_runs": risk["n_runs"], "risk_accuracy": risk["accuracy"]["mean"],
                        "risk_stable": risk["share_of_cases_stable_across_runs"],
                        "risk_ungrounded": risk["ungrounded_rate"]})
    system = _read_json(out / "risk_classification.json")
    if system:
        metrics["system_tier"] = system["tier"]
    applicability = _read_json(out / "applicability.json")
    if applicability:
        metrics["not_applicable"] = sum(not a["applicable"] for a in applicability)
    comparison = _read_json(out / "uk_comparison.json")
    if comparison:
        mappings = [m for a in comparison["articles"] for m in a["mappings"]]
        grounded = [m for m in mappings if m["grounded"]]
        metrics.update({
            "uk_mapped": len(mappings), "uk_grounded": len(grounded),
            "uk_align": sum(m["label"] == "align" for m in grounded),
            "uk_differ": sum(m["label"] == "differ" for m in grounded),
            "uk_no_counterpart": sum(m["label"] == "no_counterpart" for m in grounded),
            "uk_flagged": sum(m["consistency_flag"] or m["weak_differ_flag"] for m in grounded),
        })
    verification = _read_json(root / settings.REPORTS_DIR / f"audit_report_{safe_name(model)}_verification.json")
    if verification:
        metrics.update({"verifier_ok": verification["ok"], "verifier_errors": len(verification["errors"]),
                        "verifier_checked": sum(verification["checked"].values())})
    stability_file = root / settings.RESULTS_DIR / "j1" / "analysis" / "model_stability.csv"
    if stability_file.exists():
        stability = pd.read_csv(stability_file)
        row = stability[stability["model"] == model]
        if len(row):
            metrics["uk_stability_share"] = float(row["share_pairs_stable_0_8"].iloc[0])
    ledger = _read_json(root / settings.RESULTS_DIR / "spend_ledger.json") or {"by": {}}
    usd = sum(v for k, v in ledger["by"].items() if k.split("|", 1)[1] == model)
    metrics["gbp"] = usd * settings.GBP_PER_USD
    status = _read_json(out / "status.json")
    metrics["seconds"] = float(status["seconds"]) if status and "seconds" in status else None
    return metrics


def decide(metrics: dict, opus_mean: float | None) -> dict:
    """{criterion: True (met) / False (not met) / None (not measured)} and the decision."""
    met = {
        "hallucination": None if metrics.get("hallucination") is None
        else metrics["hallucination"] <= settings.READY_MAX_HALLUCINATION,
        "verifier": metrics.get("verifier_ok"),
        "extraction_count": None if not opus_mean
        else abs(metrics["mean_count"] - opus_mean) / opus_mean <= settings.READY_MAX_COUNT_DEVIATION,
        "uk_label_stability": None if metrics.get("uk_stability_share") is None
        else metrics["uk_stability_share"] >= settings.READY_MIN_SHARE_STABLE,
    }
    ready = all(value is True for value in met.values())
    return {"criteria": met, "decision": "report-ready" if ready else "needs human review"}


def collect_metrics(root=".") -> dict:
    from .llm_layer import available_models

    root = Path(root)
    models, not_tested = available_models()
    models = models or list(settings.CLAUDE_MODELS)
    per_model = {m: model_metrics(root, m) for m in models}
    opus = per_model.get(settings.REFERENCE_MODEL)
    opus_mean = opus["mean_count"] if opus else None
    for model, metrics in per_model.items():
        if metrics:
            metrics.update(decide(metrics, opus_mean))
            if opus_mean:
                metrics["count_deviation"] = abs(metrics["mean_count"] - opus_mean) / opus_mean
    return {"models": per_model, "not_tested": not_tested, "opus_mean_count": opus_mean}


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def fmt(value, digits: int = 3) -> str:
    if value is None or (isinstance(value, float) and value != value):
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, str)):   # counts and text (such as a risk tier) are shown as they are
        return str(value)
    return f"{value:.{digits}f}"


def _table(title: str, columns: list[tuple[str, str, int]], models: dict) -> list[str]:
    """columns: (heading, metric key, digits)."""
    lines = [f"## {title}", "", "| Model | " + " | ".join(c[0] for c in columns) + " |",
             "|---|" + "---|" * len(columns)]
    for model, metrics in models.items():
        if not metrics:
            lines.append(f"| {model} | " + " | ".join("not run" for _ in columns) + " |")
            continue
        lines.append(f"| {model} | " + " | ".join(fmt(metrics.get(key), digits) for _, key, digits in columns) + " |")
    return lines + [""]


def conclusions(collected: dict) -> list[str]:
    lines = ["## Conclusions", ""]
    for model, m in collected["models"].items():
        if not m:
            lines.append("- " + TEMPLATES["not_run"].format(model=model))
            continue
        if m["decision"] == "report-ready":
            lines.append("- " + TEMPLATES["ready"].format(model=model))
        else:
            reasons = [CRITERION_NAMES[c] if v is False else f"not measured ({NOT_MEASURED[c]})"
                       for c, v in m["criteria"].items() if v is not True]
            lines.append("- " + TEMPLATES["review"].format(model=model, reasons="; ".join(reasons)))
        lines.append("  " + TEMPLATES["extraction"].format(
            runs=fmt(m["extraction_runs"]), model=model, mean_count=fmt(m["mean_count"], 1),
            hallucination=fmt(m["hallucination"]), unverifiable=fmt(m["unverifiable"])))
        if m.get("count_deviation") is not None:
            lines.append("  " + TEMPLATES["deviation"].format(deviation=fmt(m["count_deviation"])))
        if m.get("risk_accuracy") is not None:
            lines.append("  " + TEMPLATES["risk"].format(risk_runs=fmt(m["risk_runs"]), accuracy=fmt(m["risk_accuracy"]),
                                                         stable=fmt(m["risk_stable"])))
        if m.get("uk_stability_share") is not None:
            lines.append("  " + TEMPLATES["stability"].format(share=fmt(m["uk_stability_share"]),
                                                              threshold=fmt(settings.READY_MIN_STABILITY, 1)))
        if m.get("verifier_ok") is not None:
            key = "verify_ok" if m["verifier_ok"] else "verify_fail"
            lines.append("  " + TEMPLATES[key].format(checked=fmt(m["verifier_checked"]), errors=fmt(m["verifier_errors"])))
        lines.append("  " + TEMPLATES["cost"].format(gbp=fmt(m["gbp"], 2), seconds=fmt(m["seconds"], 1)))
    for provider, reason in collected["not_tested"].items():
        lines.append("- " + TEMPLATES["not_tested"].format(provider=provider, reason=reason))
    return lines + [""]


def build_comparison_report(collected: dict) -> str:
    models = collected["models"]
    md = ["# LLM comparison report (Phase J, J5)", "",
          "Generated by code from the Phase J result files. Every number is inserted by code and checked by "
          "`verify_comparison_report`; every sentence comes from a fixed template. Thresholds are heuristics "
          "from the preregistration, not legal limits. Findings are technical evidence, not legal advice.", ""]
    md += _table("Extraction", [("Runs", "extraction_runs", 0), ("Mean requirements", "mean_count", 1),
                                ("Hallucination rate", "hallucination", 3), ("Unverifiable rate", "unverifiable", 3),
                                ("Share from Opus mean", "count_deviation", 3)], models)
    md += _table("Risk classifier (scored against Keyur's risk cases)", [
        ("Runs", "risk_runs", 0), ("Mean accuracy", "risk_accuracy", 3), ("Cases stable", "risk_stable", 3),
        ("Ungrounded rate", "risk_ungrounded", 3)], models)
    md += _table("System description and applicability", [("Tier", "system_tier", 0),
                                                           ("Requirements not applicable", "not_applicable", 0)], models)
    md += _table("UK mapping (wording W0, one run)", [
        ("Mapped", "uk_mapped", 0), ("Grounded", "uk_grounded", 0), ("Align", "uk_align", 0),
        ("Differ", "uk_differ", 0), ("No counterpart", "uk_no_counterpart", 0), ("Flagged", "uk_flagged", 0)], models)
    md += _table("UK-label stability (J1)", [("Share of pairs stable", "uk_stability_share", 3)], models)
    md += _table("Report verification", [("Passed", "verifier_ok", 0), ("Items checked", "verifier_checked", 0),
                                         ("Errors", "verifier_errors", 0)], models)
    md += _table("Cost and run time", [("Cost (GBP)", "gbp", 2), ("J5 time (s)", "seconds", 1)], models)
    md += ["## Report-ready decision", "", "| Model | " + " | ".join(CRITERIA) + " | Decision |",
           "|---|" + "---|" * (len(CRITERIA) + 1)]
    for model, m in models.items():
        if not m:
            md.append(f"| {model} | " + " | ".join("not run" for _ in CRITERIA) + " | not run |")
            continue
        cells = ["met" if m["criteria"][c] is True else ("not met" if m["criteria"][c] is False else "not measured")
                 for c in CRITERIA]
        md.append(f"| {model} | " + " | ".join(cells) + f" | {m['decision']} |")
    md += [""] + conclusions(collected)
    return "\n".join(md) + "\n"


# A number not inside a word; a full stop after it is allowed (end of a sentence), a digit after a dot is not.
NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?!\w|\.\d)")


def _allowed_numbers(collected: dict) -> set[str]:
    allowed = {fmt(settings.READY_MIN_STABILITY, 1), "0.000", "10", "70"}
    for metrics in collected["models"].values():
        for value in (metrics or {}).values():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                allowed |= {fmt(value, d) for d in (0, 1, 2, 3)} | {str(value)}
    return allowed


def verify_comparison_report(markdown: str, collected: dict) -> dict:
    """Every number in the report must be one of the recomputed metrics (or a preregistered constant)."""
    # Model ids (claude-..., openrouter/vendor/model-3.3-70b) and wording ids carry digits that are not results.
    text = re.sub(r"openrouter/[\w.\-/]+|claude-[a-z]+-\d+-\d+|[A-Za-z_]+/[\w.\-]+|W\d_\w+", " ", markdown)
    text = re.sub(r"\b(?:Article|Articles|J)\s?\d+", " ", text)
    allowed = _allowed_numbers(collected)
    numbers = NUMBER.findall(text)
    bad = sorted({n for n in numbers if n not in allowed})
    return {"ok": not bad, "numbers_checked": len(numbers), "unmatched": bad}


def write(root=".") -> dict:
    from reporting.render import write_all

    root = Path(root)
    collected = collect_metrics(root)
    markdown = build_comparison_report(collected)
    paths = write_all(markdown, root / settings.REPORTS_DIR, stem="llm_comparison_report")
    # Verify against metrics recomputed from the files, not the ones used to write the report.
    verification = verify_comparison_report(paths["md"].read_text(encoding="utf-8"), collect_metrics(root))
    out = root / settings.RESULTS_DIR / "j5"
    out.mkdir(parents=True, exist_ok=True)
    (out / "comparison_metrics.json").write_text(json.dumps(collected, indent=2, default=str), encoding="utf-8")
    (root / settings.REPORTS_DIR / "llm_comparison_report_verification.json").write_text(
        json.dumps(verification, indent=2), encoding="utf-8")
    return verification
