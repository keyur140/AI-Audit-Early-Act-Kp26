"""Command-line entry point. From the project root with src on the path:

    python -m evaluation           # seeded faults, retrieval, manual-audit comparison (no LLM)
    python -m evaluation --llm     # also the LLM evaluations, five runs each (needs the API key)

Results are saved in results/evaluation/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from audit_runner import AuditConfig, load_audit_datasets, load_models
from regulation_mapper.build import load_all_chunks
from regulation_mapper.index import SentenceTransformerEmbedder, open_index
from regulation_mapper.retrieval import Retriever

from .pipeline_eval import (
    compare_with_manual_audit,
    evaluate_extraction,
    evaluate_report_narrative,
    evaluate_retrieval,
    evaluate_risk_classifier,
    load_gold_checklist,
    load_json,
)
from .seeded_faults import (
    run_logging_fault_experiment,
    run_model_fault_experiment,
    summarise_detection,
)

N_SEEDS = 10
N_LLM_RUNS = 5
IN_SCOPE_ARTICLES = [str(n) for n in range(9, 16)]


def save_json(data: dict, path: Path) -> None:
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(prog="evaluation")
    parser.add_argument("--llm", action="store_true", help="also run the LLM evaluations")
    parser.add_argument("--skip-faults", action="store_true", help="skip the seeded-fault runs")
    args = parser.parse_args()

    root = Path.cwd()
    gold_dir = root / "data" / "gold"
    out_dir = root / "results" / "evaluation"
    out_dir.mkdir(parents=True, exist_ok=True)

    audit_output = load_json(root / "results" / "audit_results.json")

    # --- Seeded faults ---
    if not args.skip_faults:
        # A smaller bootstrap keeps the 100 model runs to a few minutes. It
        # affects only the intervals, not the values or statuses of these checks.
        config = AuditConfig(n_bootstrap=200)
        train, test = load_audit_datasets(config)
        model_faults = run_model_fault_experiment(train, test, config, n_seeds=N_SEEDS)
        models, _ = load_models(root / "results" / "models")
        log_faults = run_logging_fault_experiment(
            models["logistic_regression"], test, config, out_dir / "fault_logs", n_seeds=N_SEEDS
        )
        model_faults.to_csv(out_dir / "seeded_faults_model_runs.csv", index=False)
        log_faults.to_csv(out_dir / "seeded_faults_logging_runs.csv", index=False)
        summarise_detection(model_faults).to_csv(out_dir / "seeded_faults_model_summary.csv", index=False)
        summarise_detection(log_faults).to_csv(out_dir / "seeded_faults_logging_summary.csv", index=False)
        print("Seeded faults:", len(model_faults), "model rows,", len(log_faults), "logging rows")

    # --- Retrieval ---
    retriever = Retriever(open_index(root / "data" / "processed" / "chroma"), SentenceTransformerEmbedder())
    table, summary = evaluate_retrieval(retriever, load_json(gold_dir / "retrieval_questions.json"))
    if summary["n_questions"]:
        table.to_csv(out_dir / "retrieval_per_question.csv", index=False)
        save_json(summary, out_dir / "retrieval_summary.json")
        print("Retrieval:", summary)
    else:
        print("Retrieval: skipped, no gold questions written yet in data/gold/retrieval_questions.json")

    # --- Manual audit comparison ---
    manual = compare_with_manual_audit(
        audit_output, [gold_dir / "manual_audit.csv", gold_dir / "manual_audit_sample.csv"]
    )
    save_json(manual, out_dir / "manual_audit_comparison.json")
    print("Manual audit comparison:", manual)

    # --- LLM evaluations ---
    if args.llm:
        from regulation_mapper.llm import AnthropicLLM

        llm = AnthropicLLM()
        risk_table, risk_summary = evaluate_risk_classifier(
            retriever, llm, load_json(gold_dir / "risk_cases.json"), n_runs=N_LLM_RUNS
        )
        if risk_summary["n_cases"]:
            risk_table.to_csv(out_dir / "risk_classifier_runs.csv", index=False)
            save_json(risk_summary, out_dir / "risk_classifier_summary.json")
            print("Risk classifier:", risk_summary)
        else:
            print("Risk classifier: skipped, no gold cases written yet in data/gold/risk_cases.json")

        extraction_table, extraction_summary = evaluate_extraction(
            load_all_chunks(root / "regulations"),
            llm,
            IN_SCOPE_ARTICLES,
            load_gold_checklist(gold_dir),
            n_runs=N_LLM_RUNS,
        )
        extraction_table.to_csv(out_dir / "extraction_runs.csv", index=False)
        save_json(extraction_summary, out_dir / "extraction_summary.json")
        print("Extraction:", extraction_summary)

        narrative_summary = evaluate_report_narrative(audit_output, llm, n_runs=N_LLM_RUNS)
        save_json(narrative_summary, out_dir / "narrative_summary.json")
        print("Narrative:", narrative_summary)

        save_json({"calls": llm.usage_log}, out_dir / "llm_usage.json")
    else:
        print("LLM evaluations skipped. Run with --llm once ANTHROPIC_API_KEY is in .env.")


if __name__ == "__main__":
    main()
