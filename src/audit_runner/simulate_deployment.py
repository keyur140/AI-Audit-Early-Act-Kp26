"""Simulate the lender's deployed scoring service, to produce a prediction log.

In a real audit the operator of the system hands over its prediction log.
The case-study models are not deployed, so this script plays the operator:
it scores the test applicants in small batches (one batch = one "request"),
logs every prediction with PredictionLogger, and counts the requests itself.

It is deliberately separate from the audit runner. The audit only reads what
this script leaves in results/deployment_logs/, exactly as it would read a
log from a real operator, so the record-keeping check never inspects a log the
audit wrote for itself.

Run from the project root with src on the path:

    python -m audit_runner.simulate_deployment
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import AuditConfig
from .data import load_audit_datasets
from .prediction_logger import PredictionLogger
from .runner import load_models

BATCH_SIZE = 20   # applicants scored per request


def simulate(project_root: str | Path = ".") -> dict[str, int]:
    """Write a log and a request count per model. Returns {model: rows logged}."""
    root = Path(project_root)
    log_dir = root / "results" / "deployment_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    models, versions = load_models(root / "results" / "models")
    _, test = load_audit_datasets(AuditConfig())

    logged = {}
    for name, model in models.items():
        log_path = log_dir / f"{name}_predictions.jsonl"
        log_path.unlink(missing_ok=True)   # start a fresh log
        service = PredictionLogger(model, versions[name], log_path)

        rows_scored = 0
        for start in range(0, len(test.X), BATCH_SIZE):
            batch = test.X.iloc[start : start + BATCH_SIZE]
            service.predict(batch)
            rows_scored += len(batch)   # counted by the service, not read from the log

        (log_dir / f"{name}_request_count.json").write_text(
            json.dumps({"requests": rows_scored, "note": "one record expected per scored applicant"}),
            encoding="utf-8",
        )
        logged[name] = rows_scored
    return logged


if __name__ == "__main__":
    for model_name, count in simulate().items():
        print(f"{model_name}: {count} predictions logged to results/deployment_logs/")
