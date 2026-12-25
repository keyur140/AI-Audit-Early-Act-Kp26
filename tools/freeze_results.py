# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write freeze/FREEZE.json: the fingerprint of the frozen dissertation state (tag dissertation-results-v1).

Run it ONLY on a clean checkout of that tag. It is kept so that anyone can see exactly what the lock covers and
rebuild it byte for byte; rerunning it on the tag must give the identical file (the lock holds no clock time).

    git checkout dissertation-results-v1 -- . && python tools/freeze_results.py

The watch patterns cover every kind of file the project tracks in the frozen folders, so a file added there later
is reported as ADDED by `python -m kp26kit status freeze/FREEZE.json`. Generated files that git ignores (saved
models *.joblib, prediction logs *.jsonl outside regulations/, the Chroma index) are left out on purpose: they
are rebuilt by the pipeline and are not results.
"""
from __future__ import annotations

from pathlib import Path

from kp26kit import freeze

ROOT = Path(__file__).resolve().parent.parent
LABEL = "dissertation-results-v1"
FROZEN_ON = "2026-10-23"          # date of the results freeze in docs/research_log.md
MASTER_SEED = 42                  # AuditConfig.random_state (see DEVIATIONS.md, K2)
FOLDERS = ["src", "tests", "data/gold", "data/processed", "regulations", "results", "reports",
           "docs/results_chapter", "notebooks"]
KINDS = ["py", "csv", "json", "md", "png", "html", "pdf", "ipynb", "txt", "xhtml"]
FILES = ["requirements.txt", "pyproject.toml", "docs/gold_standard_guide.md"]


def watch_patterns() -> list[str]:
    pats = [f"{d}/*.{k}" for d in FOLDERS for k in KINDS]
    return pats + ["regulations/*.jsonl"]


def main() -> None:
    data = freeze(ROOT, FILES, "freeze/FREEZE.json", LABEL, FROZEN_ON, MASTER_SEED, watch_patterns())
    print(f"froze {len(data['files'])} files, Merkle root {data['merkle_root']}")


if __name__ == "__main__":
    main()
