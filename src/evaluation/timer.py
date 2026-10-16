"""A simple timer for recording how long your manual audit takes.

    python -m evaluation.timer start "manual audit: fairness checks"
    python -m evaluation.timer stop
    python -m evaluation.timer status
    python -m evaluation.timer summary

Each finished session is appended to data/gold/manual_audit_time.csv with its
start, end, minutes and label. The evaluation harness reads the total time.
A running session is kept in data/gold/.timer_running.json until you stop it.
Pauses are just separate sessions: stop when you take a break, start again after.
"""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

LOG_COLUMNS = ["started", "ended", "minutes", "label"]


def _paths(root: Path) -> tuple[Path, Path]:
    gold = root / "data" / "gold"
    return gold / "manual_audit_time.csv", gold / ".timer_running.json"


def start(label: str, root: Path = Path("."), now: datetime | None = None) -> str:
    _, running = _paths(root)
    if running.exists():
        return "A session is already running. Stop it first."
    now = now or datetime.now()
    running.parent.mkdir(parents=True, exist_ok=True)
    running.write_text(json.dumps({"started": now.isoformat(timespec="seconds"), "label": label}), encoding="utf-8")
    return f"Started '{label}' at {now:%H:%M}."


def stop(root: Path = Path("."), now: datetime | None = None) -> str:
    log, running = _paths(root)
    if not running.exists():
        return "No session is running."
    session = json.loads(running.read_text(encoding="utf-8"))
    started = datetime.fromisoformat(session["started"])
    now = now or datetime.now()
    minutes = round((now - started).total_seconds() / 60, 1)
    is_new = not log.exists()
    with log.open("a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(LOG_COLUMNS)
        writer.writerow([session["started"], now.isoformat(timespec="seconds"), minutes, session["label"]])
    running.unlink()
    return f"Stopped '{session['label']}' after {minutes} minutes."


def status(root: Path = Path("."), now: datetime | None = None) -> str:
    _, running = _paths(root)
    if not running.exists():
        return "No session is running."
    session = json.loads(running.read_text(encoding="utf-8"))
    elapsed = ((now or datetime.now()) - datetime.fromisoformat(session["started"])).total_seconds() / 60
    return f"'{session['label']}' running for {elapsed:.1f} minutes."


def total_minutes(root: Path = Path(".")) -> tuple[float, int]:
    """(total minutes, number of sessions) recorded so far."""
    log, _ = _paths(root)
    if not log.exists():
        return 0.0, 0
    with log.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return sum(float(r["minutes"]) for r in rows), len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(prog="evaluation.timer")
    commands = parser.add_subparsers(dest="command", required=True)
    start_parser = commands.add_parser("start")
    start_parser.add_argument("label", nargs="?", default="manual audit")
    commands.add_parser("stop")
    commands.add_parser("status")
    commands.add_parser("summary")
    args = parser.parse_args()

    if args.command == "start":
        print(start(args.label))
    elif args.command == "stop":
        print(stop())
    elif args.command == "status":
        print(status())
    else:
        minutes, sessions = total_minutes()
        print(f"{sessions} session(s), {minutes:.1f} minutes ({minutes / 60:.2f} hours) in total.")


if __name__ == "__main__":
    main()
