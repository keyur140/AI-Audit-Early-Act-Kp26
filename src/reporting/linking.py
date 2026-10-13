"""Linking check results to regulation text and extracted requirements.

Three kinds of link, all made by code (no LLM involved):

1. Check result -> regulation passages. Every check carries a requirement_ref
   such as "EU AI Act Art. 10(3)". REQUIREMENT_CHUNKS maps that reference to
   the ids of the downloaded passages.
2. Check result -> extracted requirements. A requirement (from the Phase 3
   extractor) is linked to a group of checks when they cite at least one
   passage in common. Only requirements that passed the grounding check are used.
3. Coverage gaps: in-scope requirements with no linked check. These are the
   things the automated audit says nothing about and a person must review.

A link means "this evidence is relevant to this provision". It does not mean
the provision is met.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from audit_runner.requirement_refs import REQUIREMENT_CHUNKS
from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import ExtractionResult, Requirement


@dataclass
class RequirementGroup:
    """All evidence for one requirement reference."""

    requirement_ref: str                 # e.g. "EU AI Act Art. 10(3)"
    chunks: list[Chunk]                  # the regulation passages behind it
    results: list[dict]                  # check results (entries from audit_results.json)
    requirements: list[Requirement] = field(default_factory=list)   # linked extracted requirements


def group_results(
    audit_output: dict,
    chunks_by_id: dict[str, Chunk],
    extraction: list[ExtractionResult] | None = None,
) -> list[RequirementGroup]:
    """Group check results by requirement reference and attach passages and requirements."""
    grounded = [r for result in (extraction or []) for r in result.grounded()]

    groups: dict[str, RequirementGroup] = {}
    for entry in audit_output["results"]:
        reference = entry["requirement_ref"]
        if reference not in groups:
            chunk_ids = REQUIREMENT_CHUNKS.get(reference, [])
            groups[reference] = RequirementGroup(
                requirement_ref=reference,
                chunks=[chunks_by_id[cid] for cid in chunk_ids if cid in chunks_by_id],
                results=[],
                # A requirement belongs here if it cites any of this group's passages.
                requirements=[r for r in grounded if set(r.chunk_ids) & set(chunk_ids)],
            )
        groups[reference].results.append(entry)

    # Sort by article number so the report follows the order of the regulation.
    def article_number(group: RequirementGroup) -> int:
        return int(group.chunks[0].article) if group.chunks and group.chunks[0].article.isdigit() else 999

    return sorted(groups.values(), key=article_number)


def unlinked_requirements(
    groups: list[RequirementGroup], extraction: list[ExtractionResult] | None
) -> list[Requirement]:
    """Grounded requirements that no check gives evidence for (coverage gaps)."""
    linked = {r.requirement_id for group in groups for r in group.requirements}
    return [
        r
        for result in (extraction or [])
        for r in result.grounded()
        if r.requirement_id not in linked
    ]


def uncovered_articles(
    groups: list[RequirementGroup], all_chunks: list[Chunk], in_scope: list[str]
) -> list[Chunk]:
    """First chunk of each in-scope article that no check refers to.

    Used when no extracted requirements are available, so the report can still
    name the articles the automated audit does not touch.
    """
    covered = {chunk.article for group in groups for chunk in group.chunks}
    first_chunks = []
    for article in in_scope:
        if article in covered:
            continue
        for chunk in all_chunks:
            if chunk.source == "eu_ai_act" and chunk.section_type == "article" and chunk.article == article:
                first_chunks.append(chunk)
                break   # only the first chunk of the article
    return first_chunks
