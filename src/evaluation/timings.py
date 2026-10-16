"""Record how long each automated pipeline step takes, for the time comparison.

Each command-line step calls record_timing(step, seconds) when it finishes.
The latest time per step is kept in results/timings.json. The harness adds
them up and sets the total against the manual audit time from timer.py.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

TIMINGS_FILE = Path("results") / "timings.json"


def record_timing(step: str, seconds: float, project_root: str | Path = ".") -> None:
    path = Path(project_root) / TIMINGS_FILE
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data[step] = {
        "seconds": round(seconds, 1),
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_timings(project_root: str | Path = ".") -> dict:
    path = Path(project_root) / TIMINGS_FILE
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
