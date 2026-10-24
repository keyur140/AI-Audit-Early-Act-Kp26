"""Command-line entry point. From the project root with src on the path:

    python -m phase_j --dry-run                 # cost estimate per experiment and model; no API call
    python -m phase_j --all                     # every experiment that needs no API, the estimate, the tables
    python -m phase_j --all --confirm-spend     # ...and the LLM experiments (J1, J5), within the 20 GBP cap
    python -m phase_j --j4 / --j3 / --j2 / --j1 / --j1b / --j5 / --labelling / --tables

No API call is made unless --confirm-spend is given. Every LLM response is
cached by hash, so an interrupted run can simply be started again.
--commit makes a git commit of the Phase J outputs after each experiment.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

from . import settings


def closest_paraphrases(root: Path) -> tuple[str, str]:
    """The two paraphrases whose label blocks are closest to the reference (cosine, project embedder)."""
    import numpy as np

    from regulation_mapper.index import SentenceTransformerEmbedder

    from .wordings import label_block

    names = list(settings.J1_WORDINGS)
    vectors = SentenceTransformerEmbedder().encode([label_block(n) for n in names])
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    distance = {n: float(1 - vectors[0] @ vectors[i]) for i, n in enumerate(names) if i > 0}
    ordered = sorted(distance, key=distance.get)
    return ordered[0], ordered[1]


def select_models(models: list[str], selection: str | None) -> list[str]:
    """--models: "openrouter", "claude", or a comma-separated list of model ids."""
    if not selection:
        return models
    if selection in ("openrouter", "claude"):
        prefix = "openrouter/" if selection == "openrouter" else "claude-"
        return [m for m in models if m.startswith(prefix)]
    wanted = [m.strip() for m in selection.split(",")]
    return [m for m in models if m in wanted]


def dry_run(root: Path, selection: str | None = None) -> tuple[object, list[dict]]:
    from .costs import choose_plan, estimate, full_plan, total_gbp
    from .llm_layer import available_models

    models, not_tested = available_models()
    llm_models = tuple(select_models(models, selection)) or settings.CLAUDE_MODELS
    closest = closest_paraphrases(root)
    full_rows = estimate(full_plan(llm_models))
    plan, rows = choose_plan(llm_models, closest)
    report = {
        "models": list(llm_models), "not_tested": not_tested,
        "full_design_gbp": round(total_gbp(full_rows), 2), "chosen_plan_gbp": round(total_gbp(rows), 2),
        "cap_gbp": settings.COST_CAP_GBP, "applied_degrade_steps": plan.applied_steps,
        "closest_paraphrases": list(closest), "plan": {
            "j1_wordings": list(plan.j1_wordings), "j1_repeats": plan.j1_repeats,
            "j5_extraction_runs": plan.j5_extraction_runs, "j5_risk_runs": plan.j5_risk_runs,
            "haiku_only_fallback": plan.haiku_only_fallback},
        "rows": rows, "safety_factor": settings.ESTIMATE_SAFETY_FACTOR, "gbp_per_usd": settings.GBP_PER_USD,
        "price_source": settings.PRICE_SOURCE,
    }
    out = root / settings.RESULTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    (out / "dry_run_estimate.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Dry-run estimate (USD before the safety factor):")
    for row in rows:
        print(f"  {row['experiment']} {row['model']:<20} {row['calls']:>4} calls  ${row['usd']:.2f}"
              f"{'  (batch)' if row['batch_api'] else ''}")
    print(f"Full design: {report['full_design_gbp']} GBP; chosen plan: {report['chosen_plan_gbp']} GBP "
          f"(cap {settings.COST_CAP_GBP} GBP, safety factor {settings.ESTIMATE_SAFETY_FACTOR}).")
    print(f"Degrade steps applied: {plan.applied_steps or 'none'}. Not tested: {not_tested or 'none'}")
    return plan, rows


def commit(message: str) -> None:
    paths = [str(p) for p in (settings.RESULTS_DIR, settings.REPORTS_DIR, settings.DOCS_DIR, settings.DATA_DIR)
             if Path(p).exists()]
    subprocess.run(["git", "add", *paths], check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0:
        subprocess.run(["git", "commit", "-q", "-m",
                        f"{message}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], check=True)


def j2_sources(root: Path) -> dict[str, Path]:
    """Run 1 extraction of EVERY model that has J5 results (J2 always covers them all)."""
    from .j5_pipeline import safe_name
    from .llm_layer import available_models

    models = dict.fromkeys(list(settings.CLAUDE_MODELS) + list(available_models()[0]))
    return {f"j5_{m}": root / settings.RESULTS_DIR / "j5" / safe_name(m) / "requirements_run1.json" for m in models}


def main() -> None:
    parser = argparse.ArgumentParser(prog="phase_j")
    for flag in ("all", "j1", "j1b", "j2", "j3", "j4", "j5", "labelling", "tables", "dry_run"):
        parser.add_argument(f"--{flag.replace('_', '-')}", action="store_true")
    parser.add_argument("--confirm-spend", action="store_true", help="allow API calls (within the cap)")
    parser.add_argument("--commit", action="store_true", help="git commit the outputs after each experiment")
    parser.add_argument("--models", help='"openrouter", "claude", or a comma-separated list of model ids')
    args = parser.parse_args()
    root = Path(".")

    def step(name: str, function) -> None:
        started = time.perf_counter()
        print(f"--- {name}")
        print(function())
        print(f"    ({time.perf_counter() - started:.0f} s)")
        if args.commit:
            commit(f"Phase J {name}")

    plan = None
    if args.all or args.dry_run or args.j1 or args.j5:
        plan, _ = dry_run(root, args.models)
    if args.all or args.j4:
        from . import j4_status_rules

        if args.all and (root / settings.RESULTS_DIR / "j4" / "summary.csv").exists():
            print("--- J4: already done (results/phase_j/j4/summary.csv)")
        else:
            step("J4 status rules", lambda: j4_status_rules.run(root))
    if args.all or args.j3:
        from . import j3_second_dataset

        step("J3 second dataset", lambda: j3_second_dataset.run(root))
    if args.all or args.labelling:
        from . import labelling

        step("labelling sample", lambda: labelling.write(root))
    if args.all or args.j2:
        from . import j2_quote_verifier
        from .j5_pipeline import safe_name

        extra = j2_sources(root)
        step("J2 quote verifier", lambda: j2_quote_verifier.run(root, extra))

    llm_wanted = args.all or args.j1 or args.j5
    if llm_wanted and not args.confirm_spend:
        print("LLM experiments (J1, J5) not run: add --confirm-spend to allow API calls within the cap.")
    if llm_wanted and args.confirm_spend:
        from . import j1_mapping, j5_pipeline, j5_report

        if args.all or args.j1:
            step("J1 mapping reliability", lambda: j1_mapping.run(root, plan))
        if (args.all or args.j5) and not plan.haiku_only_fallback:
            step("J5 multi-LLM pipeline", lambda: j5_pipeline.run(root, plan))
            step("J5 comparison report", lambda: j5_report.write(root))
            from . import j2_quote_verifier
            from .j5_pipeline import safe_name

            extra = j2_sources(root)
            step("J2 quote verifier on the J5 extractions", lambda: j2_quote_verifier.run(root, extra))
        if plan.haiku_only_fallback:
            print("Cost cap: Haiku-only fallback. J5 was not run. Stopping, as preregistered.")
    if args.all or args.j1b or args.j1:
        from . import j1_analysis

        step("J1/J1b analysis", lambda: j1_analysis.run(root))
    if args.all or args.tables or args.j1b:
        from . import tables

        step("tables, figures and conclusion", lambda: tables.write_all(root))


if __name__ == "__main__":
    main()
