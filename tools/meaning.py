# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""A screen for changed meaning: does the wording of a duty go further than the law text it cites?

A quotation can be genuine while the sentence built on it is wrong. This screen compares each duty the language model
wrote with the passage it cites and points at six kinds of warning signs. It uses fixed word lists and no language
model, so the same text always gives the same answer.

    python tools/meaning.py             # the warnings for the 120 duties

A warning means "a person should read this one", not "this is wrong". No warning does not mean the duty is right:
a word list cannot understand law. docs/ATTACKS.md shows how many planted changes it catches and misses.
"""
from __future__ import annotations

import re
import sys
from collections import Counter

from recheck import Files, letters

ROLES = {"provider": r"providers?", "deployer": r"deployers?", "importer": r"importers?", "distributor": r"distributors?",
         "notified body": r"notified bod(?:y|ies)", "market surveillance authority": r"market surveillance authorit(?:y|ies)",
         "Commission": r"commission"}
DUTY, CHOICE = r"\b(?:shall|must|(?:is|are) required to|(?:is|are) to be)\b", r"\b(?:may|can|should|could)\b"
CONDITIONS = [r"\bwhere(?:ver)? (?:appropriate|applicable|necessary|relevant|possible)\b", r"\bas (?:appropriate|applicable)\b",
              r"\bif (?:appropriate|applicable|necessary)\b", r"\bunless\b", r"\bexcept(?:ionally)?\b",
              r"\bwithout prejudice\b", r"\bto the (?:best )?extent\b", r"\b(?:as|in so) far as\b", r"\bstrictly necessary\b",
              r"\btechnically feasible\b", r"\breasonabl[ey]\b"]
ABSOLUTE = r"\b(?:all|every|each|any|always|never|only|at all times|in all cases|fully|completely)\b"
NOT = r"\b(?:not|no|never|cannot|without|neither|nor)\b"


def has(pattern: str, text: str) -> bool:
    return re.search(pattern, text, re.I) is not None


def around(quote: str, passage: str) -> str:
    """The sentence or list point of the passage that holds the quote, or the whole passage."""
    parts = re.split(r"(?<=[.;:])\s+", passage)
    return next((p for p in parts if letters(quote) in letters(p)), passage)


def warnings(text: str, quote: str, passages: list[str]) -> list[str]:
    whole = "\n".join(passages)
    near = next((around(quote, p) for p in passages if letters(quote) in letters(p)), whole)
    found = []
    if has(DUTY, text) and has(CHOICE, whole) and not has(DUTY, whole):
        found.append("strength: the law only says 'may', the duty says 'shall'")
    if has(CHOICE, text) and not has(DUTY, text) and has(DUTY, whole) and not has(CHOICE, near):
        found.append("strength: the law says 'shall', the duty only says 'may'")
    for role, pattern in ROLES.items():
        if has(rf"\b{pattern}\b", text) and not has(rf"\b{pattern}\b", whole):
            found.append(f"actor: '{role}' is not in the cited passage")
    numbers = set(re.findall(r"\d+(?:\.\d+)?", whole))
    found += [f"number: {n} is not in the cited passage" for n in re.findall(r"\d+(?:\.\d+)?", text) if n not in numbers]
    for pattern in CONDITIONS:
        if (m := re.search(pattern, near, re.I)) and not has(pattern, text):
            found.append(f"condition: '{m[0].lower()}' in the law is missing in the duty")
    for word in {w.lower() for w in re.findall(ABSOLUTE, text, re.I)}:
        if not has(rf"\b{word}\b", whole):
            found.append(f"scope: '{word}' is not in the cited passage")
    if has(NOT, text) and not has(NOT, near):
        found.append("negation: the duty says 'not', the law text does not")
    return found


def screen(d: Files | None = None) -> dict[str, list[str]]:
    d = d or Files()
    law = d.passages()
    return {q["requirement_id"]: warnings(q["text"], q["source_quote"], [law[i]["text"] for i in q["chunk_ids"]])
            for a in d.json("results/requirements.json") for q in a["requirements"]}


def main() -> int:
    found = screen()
    for name, notes in found.items():
        for note in notes:
            print(f"{name}  {note}")
    kinds = Counter(n.split(":")[0] for notes in found.values() for n in set(notes))
    print(f"{sum(map(bool, found.values()))} of {len(found)} duties have a warning: {dict(kinds)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
