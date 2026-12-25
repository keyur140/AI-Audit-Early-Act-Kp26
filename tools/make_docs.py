# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Render every results number in the README, docs/RESULTS.md and the wiki from docs/kp26/facts.json.

Each template in tools/templates/ holds the text with named placeholders such as {{ret_mrr:.2f}}. kp26kit.render
fills them and writes a trace (which fact, value and format made each number). A block can fill a whole file or
only the part of a file between two markers:

    <!-- kp26:results:start -->   ...rendered text...   <!-- kp26:results:end -->

so the hand-written parts of the README stay hand-written and hold no results numbers.

    python tools/make_docs.py           # render
    python tools/make_docs.py --check   # exit 1 if a rendered block was edited by hand, is stale, or holds
                                        # a number that no fact produced (CI runs this)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from kp26kit import check_report, render

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "docs" / "kp26" / "facts.json"
TRACES = ROOT / "docs" / "kp26" / "traces"
START, END = "<!-- kp26:results:start -->", "<!-- kp26:results:end -->"

# (template, target, whole file?) ; numbers that are labels, not results, are allowed by name only.
BLOCKS = [
    ("README.results.md", "README.md", False),
    ("RESULTS.md", "docs/RESULTS.md", True),
    ("wiki-Results.md", "wiki/Results.md", True),
    ("BENCHMARKS.md", "docs/BENCHMARKS.md", True),
    ("wiki-Benchmarks.md", "wiki/Benchmarks.md", True),
    ("GUIDE.md", "docs/GUIDE.md", True),
    ("wiki-Guided-tour.md", "wiki/Guided-tour.md", True),
    ("CLAIMS.md", "docs/CLAIMS.md", True),
    ("ROBUSTNESS.md", "docs/ROBUSTNESS.md", True),
    ("ATTACKS.md", "docs/ATTACKS.md", True),
    ("LAW_VERSION.md", "docs/LAW_VERSION.md", True),
    ("LABELS.md", "docs/LABELS.md", True),
    ("OSF_REGISTRATION.md", "osf/OSF_REGISTRATION.md", True),
]
ALLOWED = ["95%"]   # the confidence level written in labels ("95% Wilson interval")

# Numbers that are names, not results: papers and their tables, articles, laws, dates, years of cited papers, versions, model names, ids, web addresses and hashes.
# They are hidden before the check, so that every other number still has to come from a fact.
MONTH = "(?:January|February|March|April|May|June|July|August|September|October|November|December)"
POINT = r"\d+[a-z]?(?:\(\w+\))*"
LABELS = re.compile("|".join([
    rf"\b(?:Articles?|Arts?\.) {POINT}(?:(?:, | to | and | or ){POINT})*", r"\(EU\) \d{4}/\d+",
    rf"\b(?:\d{{1,2}} )?{MONTH} \d{{4}}\b", r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", r"\b\d{4}-\d{2}-\d{2}\b", r"\bSHA-256\b", r"\bv\d+(?:\.\d+)+\b", r"\bPython \d\.\d+",
    r"\b(?:REQ|RQ|RC|UKP)-[\d-]+\b", r"https?://[^\s)>\]]+", r"\b(?=[0-9]*[a-f])[0-9a-f]{7,64}\b", r"\barXiv:\d{4}\.\d{4,5}", r"\bdoi:10\.\S+", r"\bTable \d+\b", r"\bVol-\d+\b", r"\bversion \d\b", r"\bAGPL-3\.0", r"\b\d\d_\w+\.ipynb", r"\bCC BY 4\.0", r"\b\d_[A-Z]\w+\.pdf", r"\bclaude-[a-z]+-[\d-]+\b", r"\(\d{4}\)", r"\bof 20\d\d\b", r"\bin 20\d\d\b"]))


def hide_labels(text: str, trace: list[dict]) -> str:
    """The same text with every label number replaced by as many letters. Rendered numbers stay as they are."""
    traced = {i for t in trace for i in range(t["start"], t["end"])}
    return LABELS.sub(lambda m: "".join(c if m.start() + i in traced else "x" for i, c in enumerate(m[0])), text)


def block_of(text: str, target: str) -> tuple[str, str, str]:
    """(before, block, after) around the markers."""
    if START not in text or END not in text:
        raise SystemExit(f"{target}: markers {START} ... {END} are missing")
    head, rest = text.split(START, 1)
    body, tail = rest.split(END, 1)
    return head + START, body, END + tail


def main(check: bool) -> int:
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    if check:                                           # the facts file itself must match the results files
        sys.path.insert(0, str(ROOT / "tools"))
        from kp26_facts import build
        if build() != facts:
            print("PROBLEM docs/kp26/facts.json differs from the results files: run python tools/kp26_facts.py")
            return 1
    TRACES.mkdir(parents=True, exist_ok=True)
    problems: list[str] = []
    for template, target, whole in BLOCKS:
        tmpl = (ROOT / "tools" / "templates" / template).read_text(encoding="utf-8")
        if not whole:                                   # a block sits on its own lines between the markers
            tmpl = "\n" + tmpl.strip("\n") + "\n"
        rendered, trace = render(tmpl, facts)           # trace spans are relative to the rendered block
        path = ROOT / target
        trace_path = TRACES / (Path(target).name.replace(".md", "") + ("" if whole else ".results")
                               + (".wiki" if target.startswith("wiki/") else "") + ".trace.json")
        if check:
            current = path.read_text(encoding="utf-8")
            block = current if whole else block_of(current, target)[1]
            saved = json.loads(trace_path.read_text(encoding="utf-8"))
            found = check_report(hide_labels(block, saved), saved, facts, allowed=ALLOWED)
            if block != rendered:
                found.append("block differs from a fresh render (edited by hand or stale): run python tools/make_docs.py")
            problems += [f"{target}: {p}" for p in found]
            continue
        bad = check_report(hide_labels(rendered, trace), trace, facts, allowed=ALLOWED)
        if bad:
            problems += [f"{template}: {p}" for p in bad]
            continue
        if whole:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rendered, encoding="utf-8", newline="\n")
        else:
            head, _, tail = block_of(path.read_text(encoding="utf-8"), target)
            path.write_text(head + rendered + tail, encoding="utf-8", newline="\n")
        trace_path.write_text(json.dumps(trace, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"rendered {target} ({len(trace)} numbers, all traced)")
    for p in problems:
        print("PROBLEM", p)
    if check and not problems:
        print(f"OK: every number in {len(BLOCKS)} rendered blocks comes from a named fact")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
