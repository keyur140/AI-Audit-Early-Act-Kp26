# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The law check: which version of the AI Act did the study read, and which of its duties has a later law touched?

docs/kp26/law_changes.json lists the changes, with the sources they were read in. This program finds the duties, the
author's labels and the automated evidence that rest on a changed passage. A person still has to review the list.

    python tools/law_check.py                     # which duties are touched
    python tools/law_check.py --date 2027-01-15   # and what a claim about that day may say
"""
from __future__ import annotations

import datetime
import re
import sys

from recheck import Files

CHANGES = "docs/kp26/law_changes.json"


def touched(d: Files) -> dict[str, dict]:
    """The change behind every duty that cites a changed passage. Stops if the list and the results disagree."""
    law, found = d.json(CHANGES), {}
    duties = {q["requirement_id"]: q for a in d.json("results/requirements.json") for q in a["requirements"]}
    for change in law["changes"]:
        for i in change["requirements"]:
            if i not in duties or not any(c.startswith(change["passage"]) for c in duties[i]["chunk_ids"]):
                raise SystemExit(f"{CHANGES}: {i} does not cite {change['passage']}")
            found[i] = change
    for i, q in duties.items():                         # nothing that rests on a changed passage only may be left out
        if i not in found and all(any(c.startswith(x["passage"]) for x in law["changes"]) for c in q["chunk_ids"]):
            raise SystemExit(f"{CHANGES}: {i} cites a changed passage and is not listed")
    return found


def build(d: Files | None = None) -> dict:
    d = d or Files()
    changed, law = touched(d), d.json(CHANGES)
    checked = set(re.findall(r"eu_ai_act:art_\d+:[\w:]+", d.text("src/audit_runner/requirement_refs.py")))
    prefixes = tuple(c["passage"] for c in law["changes"])
    judged = [x["requirement_id"] for x in d.csv("data/gold/requirement_gold_sample.csv")]
    duties = sum(len(a["requirements"]) for a in d.json("results/requirements.json"))
    return {"law_touched": len(changed), "law_untouched": duties - len(changed),
            "law_moved": sum(c["kind"] == "moved" for c in changed.values()),
            "law_replaced": sum(c["kind"] == "replaced" for c in changed.values()),
            "law_touched_judged": sum(i in changed for i in judged),
            "law_checks_touched": sum(c.startswith(prefixes) for c in checked),
            "law_passages_changed": len(law["changes"])}


def on(day: datetime.date, law: dict) -> list[str]:
    """What may be said about the law on this day."""
    read, changed = datetime.date.fromisoformat(law["read_on"]), datetime.date.fromisoformat(law["amending"]["in_force"])
    lines = ["The studied text is the law as it stood." if day < changed else
             "STALE for the touched duties: a later law was in force. Do not state them as current law."]
    for x in law["dates"]:
        starts = datetime.date.fromisoformat(x["original" if day < changed else "now"])
        lines.append(f"{x['rule']}: {'apply' if day >= starts else 'do not apply yet'} (from {starts}).")
    if day > read:
        lines.append(f"UNKNOWN after {read}: the law was last looked at on that day.")
    return lines


def main() -> int:
    d = Files()
    law = d.json(CHANGES)
    for i, change in touched(d).items():
        print(f"{i}  {change['kind']:8}  {change['what']}")
    for name, value in build(d).items():
        print(f"{name:24} {value}")
    print("review:", law["review_status"])
    if "--date" in sys.argv[1:]:
        day = datetime.date.fromisoformat(sys.argv[sys.argv.index("--date") + 1])
        print(*on(day, law), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
