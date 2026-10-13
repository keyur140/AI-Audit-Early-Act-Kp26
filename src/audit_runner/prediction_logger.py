"""A wrapper that records every prediction a model makes.

Each prediction becomes one line of JSON in a log file (the "JSON Lines"
format: one complete JSON object per line, easy to append to and to read back).

Each record holds:
    record_id      a unique id for this prediction
    timestamp      when it was made, in UTC, ISO 8601 format
    model_version  which model produced it
    inputs         the feature values the model received
    prediction     the label the model returned
    probability    the model's probability for that label, when available

The inputs contain personal data in a real system, so a real deployment would
need access control and a retention period. This prototype has neither.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .result import to_jsonable


def file_sha256(path: str | Path) -> str:
    """SHA-256 hash of a file's bytes, as hexadecimal text."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def model_version_from_file(path: str | Path) -> str:
    """A version label that changes whenever the saved model file changes.

    Example: "random_forest-3fa9c1d2e4b7". The suffix is the start of the
    file's SHA-256 hash, so two different model files never share a version.
    """
    path = Path(path)
    return f"{path.stem}-{file_sha256(path)[:12]}"   # .stem = file name without extension


class PredictionLogger:
    """Wraps a model: `.predict()` works as before and also writes a log.

    Because the checks only need an object with a .predict() method (duck
    typing), this wrapper can be used anywhere the bare model can.
    """

    def __init__(self, model, model_version: str, log_path: str | Path):
        # In Python, instance fields are created by assigning to self.<name>
        # in the constructor. __init__ is the constructor.
        self.model = model
        self.model_version = model_version
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def predict(self, X: pd.DataFrame):
        """Predict and append one log record per row. Returns the predictions."""
        predictions = self.model.predict(X)

        # Probability of the predicted label, if the model can give one.
        probabilities = None
        if hasattr(self.model, "predict_proba"):
            probabilities = self.model.predict_proba(X).max(axis=1)   # max over the classes

        # One timestamp per call: all rows in a batch were scored together.
        timestamp = datetime.now(timezone.utc).isoformat()
        rows = X.to_dict(orient="records")   # a list with one {column: value} dict per row

        # `with` closes the file automatically, like Java's try-with-resources.
        # Mode "a" appends, so earlier records are never overwritten.
        with self.log_path.open("a", encoding="utf-8") as log_file:
            for position, row in enumerate(rows):   # enumerate gives (0, row0), (1, row1), ...
                record = {
                    "record_id": str(uuid.uuid4()),
                    "timestamp": timestamp,
                    "model_version": self.model_version,
                    "inputs": to_jsonable(row),
                    "prediction": str(predictions[position]),
                    "probability": (
                        float(probabilities[position]) if probabilities is not None else None
                    ),
                }
                # default=str turns anything json cannot handle into text.
                log_file.write(json.dumps(record, default=str) + "\n")

        return predictions


def read_log(log_path: str | Path) -> tuple[list[dict], int]:
    """Read a JSON Lines log.

    Returns (records, n_unreadable_lines). A line that is not valid JSON is
    counted and skipped, so one corrupt line does not hide the rest.
    """
    records = []
    unreadable = 0
    for line in Path(log_path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue   # skip blank lines
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            unreadable += 1
    return records, unreadable
