"""run_all: run every check on every model and save one results JSON.

Layout of the saved file (results/audit_results.json):

    {
      "run": {...when and with which library versions...},
      "config": {...every threshold and setting used...},
      "dataset": {...row counts...},
      "results": [ {one entry per check result}, ... ]
    }

Each entry in "results" is a CheckResult plus two extra keys:
    "scope"      "data" for dataset checks, otherwise the model name
    "result_id"  "<scope>:<check_id>", unique within the file.
                 Reports cite this id.
"""

from __future__ import annotations

import json
import platform
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import joblib

from . import checks
from .config import AuditConfig
from .cross_validation import combine, cross_validate
from .data import AuditDataset
from .model_card import build_model_card, check_model_card
from .prediction_logger import model_version_from_file
from .result import CheckResult, to_jsonable

RESULTS_FILE_NAME = "audit_results.json"


def load_models(model_dir: str | Path) -> tuple[dict, dict[str, str]]:
    """Load every *.joblib pipeline in a folder.

    Returns two dicts keyed by model name (the file name without extension):
    the fitted models, and a version label for each.
    """
    models = {}
    versions = {}
    for path in sorted(Path(model_dir).glob("*.joblib")):   # glob = find files by pattern
        models[path.stem] = joblib.load(path)
        versions[path.stem] = model_version_from_file(path)
    return models, versions


def run_data_checks(train: AuditDataset, config: AuditConfig) -> list[CheckResult]:
    """The checks that look only at the training data."""
    results = [
        checks.check_missing_values(train, config),
        checks.check_duplicates(train, config),
        checks.check_class_balance(train, config),
    ]
    for attribute in config.sensitive_attributes:
        results.append(checks.check_group_representation(train, config, attribute))
    return results


def run_model_checks(
    model_name: str,
    model,
    model_version: str,
    train: AuditDataset,
    test: AuditDataset,
    config: AuditConfig,
    project_root: Path,
    supplied_log: dict | None = None,
) -> tuple[list[CheckResult], str]:
    """All checks for one model. Returns (results, model card text).

    `supplied_log` describes the prediction log handed over by the system
    under audit: {"path": ..., "expected_records": ...}. See find_deployment_logs.
    """
    results: list[CheckResult] = []

    # One repeated cross-validation per model, shared by the accuracy and
    # fairness checks (25 refits of the pipeline on folds of all rows).
    cv = None
    if config.interval_method == "repeated_cv":
        cv = cross_validate(model, combine(train, test, "all_rows"), config)

    for metric in config.accuracy_metrics:
        results.append(checks.check_accuracy(model, test, config, metric, cv=cv))

    for attribute in config.sensitive_attributes:
        results.append(checks.check_selection_rate_ratio(model, test, config, attribute, cv=cv))
        results.append(
            checks.check_demographic_parity_difference(model, test, config, attribute, cv=cv)
        )
        results.append(
            checks.check_equalised_odds_difference(model, test, config, attribute, cv=cv)
        )

    results.append(checks.check_noise_robustness(model, test, config))
    results.append(checks.check_missing_value_robustness(model, test, config))
    results.append(checks.check_explainability(model, test, config, background=train))

    # Record-keeping. The audit only READS a log supplied by the system under
    # audit; it never writes the log it checks. Without a supplied log the
    # check returns "not measurable".
    supplied_log = supplied_log or {}
    results.append(
        checks.check_log_completeness(
            supplied_log.get("path"),
            config,
            expected_input_columns=list(test.X.columns),
            expected_records=supplied_log.get("expected_records"),
            expected_model_version=model_version,
        )
    )

    # The model card is built last because it quotes the results above.
    card = build_model_card(model_name, model, model_version, train, test, results, config)
    results.append(check_model_card(card, config))
    return results, card


def find_deployment_logs(log_dir: str | Path) -> dict[str, dict]:
    """Find prediction logs handed over by the system under audit.

    Looks for <model name>_predictions.jsonl in `log_dir`, and for an
    independent request count in <model name>_request_count.json
    ({"requests": N}), counted by the service, not by the logger.
    Returns {model name: {"path": ..., "expected_records": N or None}}.
    """
    log_dir = Path(log_dir)
    found = {}
    for path in sorted(log_dir.glob("*_predictions.jsonl")):
        model_name = path.name.removesuffix("_predictions.jsonl")
        count_file = log_dir / f"{model_name}_request_count.json"
        expected = None
        if count_file.exists():
            expected = json.loads(count_file.read_text(encoding="utf-8"))["requests"]
        found[model_name] = {"path": path, "expected_records": expected}
    return found


def _library_versions() -> dict[str, str]:
    """Versions of the libraries that affect the numbers."""
    names = ["scikit-learn", "pandas", "numpy", "fairlearn", "shap"]
    return {name: version(name) for name in names}


def run_all(
    models: dict,
    data: tuple[AuditDataset, AuditDataset],
    config: AuditConfig,
    model_versions: dict[str, str] | None = None,
    project_root: str | Path = ".",
    deployment_logs: dict[str, dict] | None = None,
) -> dict:
    """Run every check on every model and save the results.

    Args:
        models: {model name: fitted pipeline}.
        data: (train, test) as returned by load_audit_datasets().
        config: Settings and heuristic thresholds.
        model_versions: {model name: version label}. Optional.
        project_root: Folder that holds results/ and reports/.
        deployment_logs: Prediction logs supplied by the system under audit,
            as returned by find_deployment_logs. Optional; without one the
            record-keeping check is "not measurable".

    Returns:
        The same dict that is written to results/audit_results.json.
        Model cards are written to reports/model_cards/<model name>.md.
    """
    train, test = data
    project_root = Path(project_root)
    model_versions = model_versions or {}

    entries = []

    def add(scope: str, result: CheckResult) -> None:
        """Store one result with its scope and unique id."""
        entry = {"result_id": f"{scope}:{result.check_id}", "scope": scope}
        entry.update(result.to_dict())
        entries.append(entry)

    for result in run_data_checks(train, config):
        add("data", result)

    card_dir = project_root / "reports" / "model_cards"
    card_dir.mkdir(parents=True, exist_ok=True)
    for model_name, model in models.items():
        model_version = model_versions.get(model_name, f"{model_name}-unversioned")
        results, card = run_model_checks(
            model_name, model, model_version, train, test, config, project_root,
            supplied_log=(deployment_logs or {}).get(model_name),
        )
        for result in results:
            add(model_name, result)
        (card_dir / f"{model_name}.md").write_text(card, encoding="utf-8")

    output = {
        "run": {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "python_version": platform.python_version(),
            "library_versions": _library_versions(),
            "models": {
                name: model_versions.get(name, f"{name}-unversioned") for name in models
            },
            "disclaimer": (
                "Results are technical evidence. Thresholds are configurable "
                "heuristics, not legal limits. Nothing here is legal advice."
            ),
        },
        # to_jsonable turns tuples into lists, so this dict equals what is read back from the file.
        "config": to_jsonable(asdict(config)),
        "dataset": {
            "train": {"name": train.name, "n_rows": len(train.X)},
            "test": {"name": test.name, "n_rows": len(test.X)},
            "n_features": train.X.shape[1],
            "favourable_label": test.positive_label,
        },
        "results": entries,
    }

    results_dir = project_root / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    with (results_dir / RESULTS_FILE_NAME).open("w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)   # indent=2 makes the file readable

    return output
