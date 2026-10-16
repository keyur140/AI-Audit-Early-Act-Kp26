"""EU-UK comparison: how does each EU AI Act article compare with UK expectations?

The EU AI Act (Articles 9 to 15) sets binding obligations. The UK white paper
sets out a principles-based approach, and the ICO guidance explains data
protection expectations for AI. This module compares them article by article.

Flow for one EU article:
    1. Code selects the article's applicable passages (requirements judged not
       applicable to this system are left out; see applicability.py).
    2. Code retrieves the most similar UK passages (white paper and ICO) by
       searching with each EU passage.
    3. The LLM, given ONLY those passages, lists comparison items. Each item
       names a relation, cites EU and UK chunk ids, and quotes both sides.
    4. Code checks each item: cited ids must be among the passages shown and
       each quote must occur word for word in a cited passage. Items that fail
       are kept with grounded = False and left out of the report.

Relations:
    aligned          the UK passages express substantially the same expectation
    partly_aligned   related, but differing in substance, specificity or who it applies to
    eu_only          the EU passage has an obligation the UK passages shown do not address
    uk_only          a UK passage sets an expectation the EU passages shown do not address

Important limits, also stated in the report:
- "eu_only" means only that the RETRIEVED UK passages do not address the point.
  It does not mean UK law or guidance is silent on it.
- UK white paper principles are not statutory duties. Nothing here says what
  is legally required in the UK or the EU.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .chunk import Chunk
from .llm import LLMClient, format_passages, quote_problem
from .retrieval import Retriever

RELATIONS = ("aligned", "partly_aligned", "eu_only", "uk_only")
UK_SOURCES = ("uk_ai_white_paper", "ico_ai_guidance")

SYSTEM_PROMPT = """You compare two sets of regulatory text for an academic audit study.

EU passages come from a binding regulation. UK passages come from a government policy paper that
proposes non-statutory principles, and from a regulator's guidance. Each passage has a chunk_id.

Rules:
1. Use ONLY the passages provided. Do not use any other knowledge of EU or UK law or policy.
2. List comparison items. Each item covers one expectation and has:
   - topic: a few plain words naming the expectation.
   - relation: one of
       aligned          the UK passages express substantially the same expectation
       partly_aligned   related, but different in substance, specificity, strength or the party it applies to
       eu_only          an EU obligation that none of the UK passages shown addresses
       uk_only          a UK expectation that none of the EU passages shown addresses
   - eu_chunk_ids and uk_chunk_ids: ids of the passages the item relies on (empty list for the
     side that is absent in eu_only or uk_only).
   - eu_quote and uk_quote: a phrase of at least six words copied EXACTLY, word for word, from one
     of the cited passages on that side ("" for an absent side).
   - explanation: one or two sentences on the similarity or difference. Do not judge which
     approach is better. Do not state what the law requires in either jurisdiction.
3. Cover every distinct obligation in the EU passages. Add uk_only items only for clearly
   relevant UK expectations.
4. eu_only means only that the UK passages SHOWN do not address the point. Say nothing about UK law beyond them.
5. If the passages do not allow a comparison, return status "insufficient_context" and no items.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "insufficient_context"]},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "relation": {"type": "string", "enum": list(RELATIONS)},
                    "eu_chunk_ids": {"type": "array", "items": {"type": "string"}},
                    "uk_chunk_ids": {"type": "array", "items": {"type": "string"}},
                    "eu_quote": {"type": "string"},
                    "uk_quote": {"type": "string"},
                    "explanation": {"type": "string"},
                },
                "required": ["topic", "relation", "eu_chunk_ids", "uk_chunk_ids",
                             "eu_quote", "uk_quote", "explanation"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["status", "items"],
    "additionalProperties": False,
}


@dataclass
class ComparisonItem:
    item_id: str                    # assigned by code, e.g. "CMP-10-03"
    eu_article: str
    topic: str
    relation: str
    eu_chunk_ids: list[str]
    uk_chunk_ids: list[str]
    eu_quote: str
    uk_quote: str
    explanation: str
    grounded: bool
    grounding_problems: list[str] = field(default_factory=list)


@dataclass
class ArticleComparison:
    eu_article: str
    status: str
    model: str
    eu_passage_ids: list[str]
    uk_passage_ids: list[str]
    items: list[ComparisonItem]


def retrieve_uk_passages(
    retriever: Retriever, eu_passages: list[Chunk], per_query: int = 3, limit: int = 10
) -> list[Chunk]:
    """UK passages most similar to any of the EU passages, best first, without repeats."""
    best: dict[str, tuple[float, Chunk]] = {}
    for eu in eu_passages:
        for source in UK_SOURCES:
            for hit in retriever.search(eu.text, k=per_query, source=source):
                current = best.get(hit.chunk.chunk_id)
                if current is None or hit.score > current[0]:
                    best[hit.chunk.chunk_id] = (hit.score, hit.chunk)
    ranked = sorted(best.values(), key=lambda pair: pair[0], reverse=True)   # highest score first
    return [chunk for _, chunk in ranked[:limit]]


def _check_side(ids: list[str], quote: str, by_id: dict[str, Chunk], side: str) -> list[str]:
    """Grounding problems for one side (EU or UK) of an item."""
    unknown = [cid for cid in ids if cid not in by_id]
    problems = [f"{side}: cites chunk ids that were not provided: {unknown}"] if unknown else []
    cited = [by_id[cid] for cid in ids if cid in by_id]
    if not cited:
        problems.append(f"{side}: no valid citation")
    else:
        problem = quote_problem(quote, cited)
        if problem:
            problems.append(f"{side}: {problem}")
    return problems


def compare_article(
    article: str, eu_passages: list[Chunk], uk_passages: list[Chunk], llm: LLMClient
) -> ArticleComparison:
    """Compare one EU article with the given UK passages, then verify every item."""
    eu_ids = [c.chunk_id for c in eu_passages]
    uk_ids = [c.chunk_id for c in uk_passages]
    if not eu_passages or not uk_passages:
        return ArticleComparison(article, "insufficient_context", llm.model, eu_ids, uk_ids, [])

    user_prompt = (
        "EU passages:\n\n" + format_passages(eu_passages)
        + "\n\nUK passages:\n\n" + format_passages(uk_passages)
    )
    reply = llm.complete_json(SYSTEM_PROMPT, user_prompt, OUTPUT_SCHEMA)

    eu_by_id = {c.chunk_id: c for c in eu_passages}
    uk_by_id = {c.chunk_id: c for c in uk_passages}
    items = []
    for number, raw in enumerate(reply.get("items", []), start=1):
        problems = []
        relation = raw["relation"]
        if relation not in RELATIONS:
            problems.append(f"unknown relation {relation!r}")
        # Each side must be grounded unless the relation says it is absent.
        if relation != "uk_only":
            problems += _check_side(raw["eu_chunk_ids"], raw["eu_quote"], eu_by_id, "EU")
        if relation != "eu_only":
            problems += _check_side(raw["uk_chunk_ids"], raw["uk_quote"], uk_by_id, "UK")
        items.append(
            ComparisonItem(
                item_id=f"CMP-{article}-{number:02d}",
                eu_article=article,
                topic=raw["topic"],
                relation=relation,
                eu_chunk_ids=[cid for cid in raw["eu_chunk_ids"] if cid in eu_by_id],
                uk_chunk_ids=[cid for cid in raw["uk_chunk_ids"] if cid in uk_by_id],
                eu_quote=raw["eu_quote"],
                uk_quote=raw["uk_quote"],
                explanation=raw["explanation"],
                grounded=not problems,
                grounding_problems=problems,
            )
        )
    status = reply.get("status", "ok")
    if status == "ok" and not items:
        status = "insufficient_context"
    return ArticleComparison(article, status, llm.model, eu_ids, uk_ids, items)


def save_comparison(results: list[ArticleComparison], path: str | Path) -> None:
    Path(path).write_text(
        json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False), encoding="utf-8"
    )


def load_comparison(path: str | Path) -> list[ArticleComparison]:
    results = []
    for raw in json.loads(Path(path).read_text(encoding="utf-8")):
        items = [ComparisonItem(**item) for item in raw.pop("items")]
        results.append(ArticleComparison(items=items, **raw))
    return results
