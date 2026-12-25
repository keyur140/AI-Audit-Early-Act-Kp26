# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build the same zip of every tracked file each time, byte for byte, and print its SHA-256.

    python tools/package.py OUT_DIR --label v1.0.0      # writes ai-audit-act-kp26-v1.0.0.zip and its .sha256

The zip has fixed times and a fixed order, so one commit always gives one fingerprint. It holds real files only: a
symbolic link, or a file that seems to hold a key or a token, stops the build.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

from kp26kit import sha256_file
from kp26kit.hashing import real_files, tracked_files
from kp26kit.wizard.privacy import find_secrets

ROOT = Path(__file__).resolve().parent.parent


def build(out_dir: Path, label: str) -> Path:
    if not re.fullmatch(r"[\w.-]+", label):
        raise SystemExit("the label may hold letters, digits, dots and hyphens only")
    files = real_files(ROOT, tracked_files(ROOT, include_links=True))
    hits = []
    for name, path in files:
        hits += [f"{name}: {kind}" for kind, _ in find_secrets(path.read_bytes().decode("utf-8", "ignore"))]
    if hits:
        raise SystemExit("NOT PACKAGED, this looks like a secret:\n  " + "\n  ".join(hits))
    out_dir.mkdir(parents=True, exist_ok=True)
    folder = f"ai-audit-act-kp26-{label}"
    out = out_dir / f"{folder}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, path in files:
            info = zipfile.ZipInfo(f"{folder}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr, info.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes(), compresslevel=9)
    digest = sha256_file(out)
    (out_dir / f"{out.name}.sha256").write_text(f"{digest}  {out.name}\n", encoding="utf-8", newline="\n")
    print(f"{digest}  {out} ({len(files)} files)")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("out_dir", type=Path)
    p.add_argument("--label", required=True)
    a = p.parse_args()
    sys.exit(0 if build(a.out_dir, a.label) else 1)
