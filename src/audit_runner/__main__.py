"""Command-line entry point. A package's __main__.py runs when you type:

    python -m audit_runner

Run it from the project root with src on the path, for example in PowerShell:

    $env:PYTHONPATH = "src"; python -m audit_runner

To give the record-keeping check a log to inspect, first run
    python -m audit_runner.simulate_deployment
"""

import json
import time
from pathlib import Path

from evaluation.timings import record_timing

from .config import AuditConfig
from .data import load_audit_datasets
from .runner import RESULTS_FILE_NAME, find_deployment_logs, load_models, run_all


def main() -> None:
    project_root = Path.cwd()
    models, versions = load_models(project_root / "results" / "models")
    if not models:
        raise SystemExit(
            "No models found in results/models/. Run notebooks/01_baseline_model.ipynb first."
        )

    started = time.perf_counter()   # a clock for measuring durations
    config = AuditConfig()
    # Facts for the model card that only the system owner can give (see model_card.py).
    card_file = project_root / "data" / "processed" / "model_card_info.json"
    if card_file.exists():
        info = json.loads(card_file.read_text(encoding="utf-8"))
        config.model_card_info = {k: v for k, v in info.items() if k != "source"}
    # Logs handed over by the system under audit (see simulate_deployment.py).
    logs = find_deployment_logs(project_root / "results" / "deployment_logs")
    if not logs:
        print("No prediction logs in results/deployment_logs/: record-keeping will be 'not measurable'.")
    output = run_all(
        models, load_audit_datasets(config), config, versions, project_root, deployment_logs=logs
    )

    # Print a compact table. The :<28 style codes pad text to a fixed width.
    print(f"{'result_id':<52} {'value':>8} {'threshold':>9}  status")
    for entry in output["results"]:
        value = "n/a" if entry["value"] is None else f"{entry['value']:.3f}"
        threshold = "n/a" if entry["threshold"] is None else f"{entry['threshold']:.2f}"
        print(f"{entry['result_id']:<52} {value:>8} {threshold:>9}  {entry['status']}")
    record_timing("audit_runner", time.perf_counter() - started, project_root)
    print(f"\nSaved results/{RESULTS_FILE_NAME} and reports/model_cards/*.md")


# This guard is true only when the file is run directly, not when it is imported.
if __name__ == "__main__":
    main()
