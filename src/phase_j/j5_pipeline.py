"""J5: the whole LLM pipeline on each model, unchanged, with a verified report per model.

For each model:
  1. extraction of Articles 9 to 15, settings.J5_EXTRACTION_RUNS runs;
  2. the risk classifier on Keyur's risk cases, settings.J5_RISK_RUNS runs,
     scored by the existing evaluation code against his tiers (his labels are
     never printed, and the per-run table is saved without them);
  3. the classification of the German Credit system description;
  4. the applicability filter on extraction run 1;
  5. UK principles and the UK mapping (wording W0) on extraction run 1;
  6. the full audit report from the existing generator, with template
     narrative (numbers inserted by code) and the verifier on.

Outputs: results/phase_j/j5/<model>/ and reports/phase_j/audit_report_<model>.md / .pdf.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from audit_runner import plotting  # noqa: F401  (imported so matplotlib is set up the same way as v2)
from regulation_mapper import applicability as applicability_module
from regulation_mapper.build import load_all_chunks
from regulation_mapper.compare_uk import (
    UKComparison,
    extract_principles,
    map_article,
    principle_passages,
    retrieve_ico_candidates,
    save_comparison,
)
from regulation_mapper.extract import extract_for_articles, load_extraction, save_extraction
from regulation_mapper.llm import QUOTE_TOO_SHORT, LLMError
from regulation_mapper.risk import classify_risk, retrieve_classification_passages

from . import settings
from .llm_layer import CallStore, RecordingLLM, RepeatCountingLLM, SpendLedger
from .wordings import prompt_for

ARTICLES = [str(n) for n in range(9, 16)]


def safe_name(model: str) -> str:
    return model.replace("/", "_")


def extraction_metrics(results) -> dict:
    """Count, hallucination rate and unverifiable rate of one extraction run (as evaluate_extraction defines them)."""
    requirements = [r for res in results for r in res.requirements]
    n = len(requirements)
    only_short = [bool(r.grounding_problems) and set(r.grounding_problems) == {QUOTE_TOO_SHORT} for r in requirements]
    hallucinated = [not r.grounded and not s for r, s in zip(requirements, only_short)]
    return {"requirements": n, "grounded": sum(r.grounded for r in requirements),
            "hallucination_rate": sum(hallucinated) / n if n else float("nan"),
            "unverifiable_rate": sum(only_short) / n if n else float("nan")}


def run_model(model: str, root: Path, retriever, extraction_runs: int, risk_runs: int,
              store: CallStore, ledger: SpendLedger) -> dict:
    """Every J5 step for one model. Each step is skipped if its output file already exists."""
    from evaluation.pipeline_eval import evaluate_risk_classifier, load_json

    out = root / settings.RESULTS_DIR / "j5" / safe_name(model)
    out.mkdir(parents=True, exist_ok=True)
    llm = RecordingLLM(model, "J5", store, ledger, repeat=1)   # single calls: repeat 1
    chunks = load_all_chunks(root / "regulations")
    by_id = {c.chunk_id: c for c in chunks}
    status = {"model": model, "steps": {}}
    started = time.perf_counter()

    # 1. Extraction runs: run k is repeat k, so the runs are separate cached calls.
    runs = []
    for run in range(1, extraction_runs + 1):
        path = out / f"requirements_run{run}.json"
        if not path.exists():
            save_extraction(extract_for_articles(chunks, llm.with_repeat(run), ARTICLES), path)
        runs.append({"run": run, **extraction_metrics(load_extraction(path))})
    pd.DataFrame(runs).to_csv(out / "extraction_runs.csv", index=False)
    status["steps"]["extraction"] = "done"
    extraction = load_extraction(out / "requirements_run1.json")

    # 2. Risk classifier on Keyur's cases, scored by the existing evaluation code.
    risk_summary_file = out / "risk_classifier_summary.json"
    if not risk_summary_file.exists():
        # The evaluation code loops over the runs itself, so the k-th identical call must be repeat k.
        counting = RepeatCountingLLM(model, "J5", store, ledger)
        table, summary = evaluate_risk_classifier(
            retriever, counting, load_json(root / "data" / "gold" / "risk_cases.json"), n_runs=risk_runs
        )
        table.drop(columns=["expected"]).to_csv(out / "risk_classifier_runs.csv", index=False)   # no labels saved
        risk_summary_file.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    status["steps"]["risk_classifier"] = "done"

    # 3. The system description.
    system_file = out / "risk_classification.json"
    if not system_file.exists():
        description = (root / "data" / "processed" / "system_description.txt").read_text(encoding="utf-8")
        result = classify_risk(description, retrieve_classification_passages(retriever, description), llm)
        system_file.write_text(json.dumps(asdict(result), indent=2, ensure_ascii=False), encoding="utf-8")

    # 4. Applicability.
    decisions = applicability_module.assess(
        extraction, by_id, applicability_module.load_profile(root / "data" / "processed" / "system_profile.json")
    )
    applicability_module.save(decisions, out / "applicability.json")

    # 5. UK principles and mapping on extraction run 1.
    comparison_file = out / "uk_comparison.json"
    if not comparison_file.exists():
        white_paper = principle_passages(chunks)
        principles = extract_principles(white_paper, llm)
        grounded_principles = [p for p in principles if p.grounded]
        articles = []
        for result in extraction:
            requirements = [r for r in result.requirements if r.grounded and decisions[r.requirement_id].applicable]
            ico, candidates = retrieve_ico_candidates(retriever, requirements)
            articles.append(map_article(result.article, requirements, grounded_principles, white_paper + ico, llm,
                                        candidates, system_prompt=prompt_for(settings.J1_FINAL_WORDING)))
        save_comparison(UKComparison(model, principles, articles), comparison_file)
    status["steps"]["uk_mapping"] = "done"
    status["seconds"] = round(time.perf_counter() - started, 1)

    # 6. The report.
    status["verification"] = generate_model_report(root, model, retriever)
    (out / "status.json").write_text(json.dumps(status, indent=2, default=str), encoding="utf-8")
    return status


def generate_model_report(root: Path, model: str, retriever) -> dict:
    """Build, write and verify the full audit report for one model's LLM outputs."""
    from regulation_mapper.compare_uk import load_comparison
    from reporting.pipeline import find_uk_related, save_figures
    from reporting.render import write_all
    from reporting.report import ReportInputs, build_report
    from reporting.verify import verify_report

    out = root / settings.RESULTS_DIR / "j5" / safe_name(model)
    report_dir = root / settings.REPORTS_DIR
    audit_output = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))
    chunks = load_all_chunks(root / "regulations")
    extraction = load_extraction(out / "requirements_run1.json")
    decisions = applicability_module.assess(
        extraction, {c.chunk_id: c for c in chunks},
        applicability_module.load_profile(root / "data" / "processed" / "system_profile.json"),
    )
    comparison = load_comparison(out / "uk_comparison.json")
    inputs = ReportInputs(
        audit_output=audit_output, chunks=chunks, extraction=extraction,
        risk=json.loads((out / "risk_classification.json").read_text(encoding="utf-8")),
        uk_related=find_uk_related(audit_output, chunks, retriever) if retriever else {},
        figures=save_figures(audit_output, report_dir / "figures"),
        llm=None, applicability=decisions, uk_comparison=comparison,
        title=f"Audit report: German Credit loan approval models (LLM stages: {model})",
    )
    markdown, info = build_report(inputs)
    paths = write_all(markdown, report_dir, stem=f"audit_report_{safe_name(model)}")
    verification = verify_report(paths["md"].read_text(encoding="utf-8"), audit_output, chunks, extraction,
                                 comparison, decisions)
    verification["build"] = info
    (report_dir / f"audit_report_{safe_name(model)}_verification.json").write_text(
        json.dumps(verification, indent=2), encoding="utf-8")
    return {"ok": verification["ok"], "errors": len(verification["errors"]), "checked": verification["checked"]}


def run(root=".", plan=None, models=None) -> dict:
    from regulation_mapper.index import SentenceTransformerEmbedder, open_index
    from regulation_mapper.retrieval import Retriever

    from .costs import full_plan

    root = Path(root)
    plan = plan or full_plan()
    store = CallStore(root / settings.CACHE_DIR, root / settings.CALL_LOG_DIR)
    ledger = SpendLedger(root / settings.RESULTS_DIR / "spend_ledger.json")
    retriever = Retriever(open_index(root / "data" / "processed" / "chroma"), SentenceTransformerEmbedder())
    results = {}
    for model in (models or plan.models):
        try:
            results[model] = run_model(model, root, retriever, plan.j5_extraction_runs, plan.j5_risk_runs,
                                       store, ledger)
        except LLMError as error:
            results[model] = {"model": model, "stopped": str(error)}
            print(f"J5 {model}: stopped: {error}")
    return results
