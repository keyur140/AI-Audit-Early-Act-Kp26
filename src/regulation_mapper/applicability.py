"""Applicability filter: drop requirements that only apply to other kinds of system.

Some paragraphs open with a scope condition, for example

    "For high-risk AI systems referred to in point 1 (a), of Annex III, ..."
    "Where a high-risk AI system related to a product covered by the Union
     harmonisation legislation listed in Section A of Annex I is placed ..."

Such a paragraph applies only to the systems it names. This module reads that
opening condition from the passage text (by pattern matching, no LLM) and
compares it with the system profile in data/processed/system_profile.json,
which the analyst sets.

A requirement is judged NOT applicable when every passage it cites opens with
a scope condition that excludes this system. Anything else stays applicable,
so the filter can only remove requirements whose scope is stated explicitly.

Limitations:
- Only Annex III point references and Annex I product conditions are handled.
  Other conditions (for example a paragraph about systems that do not train
  models) are not detected and need human review.
- This is a reading of scope wording, not a legal opinion on applicability.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from .chunk import Chunk
from .extract import ExtractionResult

# "point 1 (a), of Annex III" / "point 1(a) of Annex III" / "points 1, 6 and 7 of Annex III"
ANNEX_III_SCOPE = re.compile(
    r"^(?:For|Where)\b[^.;:]*?\bpoints?\s+"
    r"(?P<points>\d+\s*(?:\(\s*[a-z]\s*\))?(?:\s*(?:,|and|or)\s*\d+\s*(?:\(\s*[a-z]\s*\))?)*)"
    r"\s*,?\s*of Annex III\b"
)
POINT = re.compile(r"(\d+)\s*(?:\(\s*([a-z])\s*\))?")
# A paragraph that opens by limiting itself to products covered by Annex I.
ANNEX_I_SCOPE = re.compile(r"^(?:For|Where)\b[^.;:]*?\bproducts?\b[^.;:]*?\bAnnex I\b(?!I)")


@dataclass
class SystemProfile:
    annex_iii_points: list[str]     # e.g. ["5(b)"]
    annex_i_product: bool           # is it a safety component of an Annex I product?


@dataclass
class Applicability:
    requirement_id: str
    applicable: bool
    reason: str                      # empty when applicable
    scope_chunk_id: str = ""         # the passage whose opening condition excludes it


def load_profile(path: str | Path) -> SystemProfile:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return SystemProfile(data["annex_iii_points"], bool(data["annex_i_product"]))


def _opening(chunk: Chunk) -> str:
    """The sentence that sets a paragraph's scope: its lead-in if it is a later part."""
    return (chunk.context or chunk.text).splitlines()[0]


def parse_points(text: str) -> list[str]:
    """ "1 (a), 6 and 7" -> ["1(a)", "6", "7"] """
    return [f"{number}({letter})" if letter else number for number, letter in POINT.findall(text)]


def _point_matches(referenced: str, system_point: str) -> bool:
    """Does a referenced point cover the system's point?

    A whole area ("5") covers every point in it ("5(b)"); a lettered point
    ("5(a)") covers only itself.
    """
    if "(" in referenced:
        return referenced == system_point
    return system_point.split("(")[0] == referenced


def scope_exclusion(chunk: Chunk, profile: SystemProfile) -> str:
    """Reason why this passage's opening condition excludes the system, or ""."""
    opening = _opening(chunk)
    match = ANNEX_III_SCOPE.search(opening)
    if match:
        points = parse_points(match.group("points"))
        if not any(_point_matches(p, s) for p in points for s in profile.annex_iii_points):
            return (
                f"applies only to systems in Annex III point {', '.join(points)}; "
                f"this system is in point {', '.join(profile.annex_iii_points)}"
            )
    if ANNEX_I_SCOPE.search(opening) and not profile.annex_i_product:
        return "applies only to systems related to products covered by Annex I; this system is not"
    return ""


def assess(
    extraction: list[ExtractionResult], chunks_by_id: dict[str, Chunk], profile: SystemProfile
) -> dict[str, Applicability]:
    """Applicability of every extracted requirement, keyed by requirement id."""
    out = {}
    for result in extraction:
        for requirement in result.requirements:
            reasons = [
                (cid, scope_exclusion(chunks_by_id[cid], profile))
                for cid in requirement.chunk_ids
                if cid in chunks_by_id
            ]
            excluded = bool(reasons) and all(reason for _, reason in reasons)
            out[requirement.requirement_id] = Applicability(
                requirement_id=requirement.requirement_id,
                applicable=not excluded,
                reason=reasons[0][1] if excluded else "",
                scope_chunk_id=reasons[0][0] if excluded else "",
            )
    return out


def save(assessment: dict[str, Applicability], path: str | Path) -> None:
    Path(path).write_text(
        json.dumps([asdict(a) for a in assessment.values()], indent=2), encoding="utf-8"
    )
