# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""One command that checks the whole project: python verify.py

It needs Python 3.10 or newer and nothing else. Exit code 0 means every check passed.

    [1] every file has the fingerprint listed in SHA256SUMS.txt
    [2] the second checker works the results out again and finds the same numbers
    [3] every number on the pages comes from a named fact (needs kp26kit; skipped with a note if it is not installed)
"""
from __future__ import annotations

import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def fingerprints() -> bool:
    lines = [line for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines() if line]
    wrong = []
    for line in lines:
        digest, name = line[:64], line[66:]
        path = ROOT / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            wrong.append(name)
    print(f"[1] Fingerprints: {len(lines) - len(wrong)} of {len(lines)} files are as listed")
    for name in wrong[:20]:
        print("    CHANGED OR MISSING", name)
    return bool(lines) and not wrong


def program(number: int, title: str, *args: str) -> bool:
    print(f"[{number}] {title}", flush=True)
    return subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=False).returncode == 0


def main() -> int:
    ok = fingerprints()
    ok &= program(2, "The second checker", "tools/recheck.py")
    if importlib.util.find_spec("kp26kit"):
        ok &= program(3, "Numbers on the pages", "tools/make_docs.py", "--check")
    else:
        print('[3] Numbers on the pages: SKIPPED, because kp26kit is not installed. To run it:\n'
              '    pip install "git+https://github.com/keyur140/kp26-method@v1.2.3"')
    print("ALL CHECKS PASSED" if ok else "SOMETHING IS WRONG: see above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
