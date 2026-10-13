"""Command-line entry point. A package's __main__.py runs when you type:

    python -m audit_runner

Run it from the project root with src on the path, for example in PowerShell:

    $env:PYTHONPATH = "src"; python -m audit_runner
"""

from pathlib import Path

from .config import AuditConfig
from .data import load_audit_datasets
from .runner import RESULTS_FILE_NAME, load_models, run_all


def main() -> None:
    project_root = Path.cwd()
    models, versions = load_models(project_root / "results" / "models")
    if not models:
        raise SystemExit(
            "No models found in results/models/. Run notebooks/01_baseline_model.ipynb first."
        )

    config = AuditConfig()
    output = run_all(models, load_audit_datasets(config), config, versions, project_root)

    # Print a compact table. The :<28 style codes pad text to a fixed width.
    print(f"{'result_id':<52} {'value':>8} {'threshold':>9}  status")
    for entry in output["results"]:
        value = "n/a" if entry["value"] is None else f"{entry['value']:.3f}"
        threshold = "n/a" if entry["threshold"] is None else f"{entry['threshold']:.2f}"
        print(f"{entry['result_id']:<52} {value:>8} {threshold:>9}  {entry['status']}")
    print(f"\nSaved results/{RESULTS_FILE_NAME} and reports/model_cards/*.md")


# This guard is true only when the file is run directly, not when it is imported.
if __name__ == "__main__":
    main()
