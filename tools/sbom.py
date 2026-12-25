# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Write sbom.cdx.json: the list of every software package of the last full test run, in the CycloneDX format.

    python tools/sbom.py            # write it from requirements-lock.txt
    python tools/sbom.py --check    # exit 1 if it is stale (CI runs this)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sbom.cdx.json"


def build() -> str:
    parts = []
    for line in (ROOT / "requirements-lock.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if not line or line.startswith("-"):
            continue
        m = re.fullmatch(r"([A-Za-z0-9_.-]+)(?:\[[^\]]*\])?==([^\s;]+)(?:\s*;.*)?", line)
        if not m:
            raise SystemExit(f"requirements-lock.txt: cannot read {line!r}")
        name = re.sub(r"[-_.]+", "-", m[1]).lower()
        purl = f"pkg:pypi/{name}@{m[2].replace('+', '%2B')}"
        parts.append({"type": "library", "bom-ref": purl, "name": name, "version": m[2], "purl": purl})
    bom = {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
           "metadata": {"component": {"type": "application", "name": "AI AUDIT ACT KP26",
                                      "licenses": [{"license": {"id": "AGPL-3.0-only"}}]}},
           "components": sorted(parts, key=lambda x: x["purl"])}
    return json.dumps(bom, indent=1) + "\n"


if __name__ == "__main__":
    text = build()
    if "--check" in sys.argv[1:]:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("OK: sbom.cdx.json matches requirements-lock.txt" if same else "PROBLEM sbom.cdx.json is stale: run python tools/sbom.py")
        sys.exit(not same)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.name} ({text.count('bom-ref')} packages)")
