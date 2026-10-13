"""Requirement extractor: turn regulation passages into atomic, testable requirements.

Flow for one article:

    1. Code selects the passages (all chunks of the article, in order).
    2. The LLM reads ONLY those passages and returns requirements as JSON.
       Each requirement cites chunk ids and quotes its supporting words.
    3. Code checks every answer against the passages (the "grounding check"):
         - every cited chunk id must be one of the passages shown
         - the quote must occur word for word in a cited passage
       A requirement that fails is kept but marked grounded = False, so it can
       be counted as a hallucination in the evaluation and left out of reports.

The LLM never supplies article numbers or ids: those are filled in by code from
the metadata of the cited chunks.

A requirement produced here is a restatement of regulation text for testing
purposes. It is not legal advice, and whether a provision applies to a given
system is a legal question this code does not answer.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .chunk import Chunk
from .llm import LLMClient, format_passages, quote_is_in_chunks

# How a requirement can be checked.
TESTABILITY_CLASSES = ("automatic", "semi_automatic", "human")

SYSTEM_PROMPT = """You extract requirements from regulation text for a technical audit tool.

You will be given passages from an official document. Each passage has a chunk_id.

Rules:
1. Use ONLY the passages provided. Do not use any other knowledge of this or any other law.
2. Extract atomic requirements: one obligation per requirement, phrased so that a reviewer
   could decide whether it is met. Split a sentence that contains several obligations.
3. For every requirement give:
   - text: the requirement in plain words, faithful to the passage. Do not add conditions,
     thresholds or details that the passage does not state.
   - chunk_ids: the chunk_id of each passage that supports it. Only ids shown to you.
   - source_quote: a short phrase copied EXACTLY, word for word, from one of those passages.
   - testability: one of
       automatic       a program can check it from a model, dataset or log, with no human judgement
       semi_automatic  a program can produce evidence, but a person must judge whether it is enough
       human           it concerns an organisational process, document or judgement that only a
                       person can review
   - testability_rationale: one sentence explaining the testability class.
4. Skip passages that only define terms, grant powers to authorities, or set exceptions with no
   obligation on the provider or deployer.
5. If the passages do not contain enough information to state any requirement, return
   status "insufficient_context" and an empty list. Never guess.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "insufficient_context"]},
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "chunk_ids": {"type": "array", "items": {"type": "string"}},
                    "source_quote": {"type": "string"},
                    "testability": {"type": "string", "enum": list(TESTABILITY_CLASSES)},
                    "testability_rationale": {"type": "string"},
                },
                "required": [
                    "text",
                    "chunk_ids",
                    "source_quote",
                    "testability",
                    "testability_rationale",
                ],
                "additionalProperties": False,
            },
        },
    },
    "required": ["status", "requirements"],
    "additionalProperties": False,
}


@dataclass
class Requirement:
    """One atomic requirement with its citation and grounding status."""

    requirement_id: str            # assigned by code, e.g. "REQ-10-03"
    text: str
    source: str
    jurisdiction: str
    article: str
    paragraphs: list[str]          # from the metadata of the cited chunks
    chunk_ids: list[str]           # citations
    source_quote: str
    testability: str               # automatic | semi_automatic | human
    testability_rationale: str
    grounded: bool                 # did it pass the grounding check?
    grounding_problems: list[str] = field(default_factory=list)


@dataclass
class ExtractionResult:
    """Everything one extraction call produced."""

    status: str                    # "ok" or "insufficient_context"
    article: str
    model: str
    passage_chunk_ids: list[str]   # the passages the LLM was shown
    requirements: list[Requirement]

    def grounded(self) -> list[Requirement]:
        """Only the requirements that passed the grounding check."""
        return [r for r in self.requirements if r.grounded]


def chunks_for_article(chunks: list[Chunk], article: str, source: str = "eu_ai_act") -> list[Chunk]:
    """All chunks of one article, in document order."""
    return [
        c
        for c in chunks
        if c.source == source and c.section_type == "article" and c.article == str(article)
    ]


def extract_requirements(passages: list[Chunk], llm: LLMClient, label: str) -> ExtractionResult:
    """Ask the LLM for requirements from `passages`, then verify each one.

    Args:
        passages: The chunks the LLM may use. Nothing else is shown to it.
        llm: The LLM client.
        label: Used in requirement ids and stored as the article, e.g. "10".
    """
    passage_ids = [chunk.chunk_id for chunk in passages]
    if not passages:
        # Nothing was retrieved, so there is nothing to ground an answer in.
        return ExtractionResult("insufficient_context", label, llm.model, [], [])

    user_prompt = (
        "Extract the requirements from these passages.\n\n" + format_passages(passages)
    )
    reply = llm.complete_json(SYSTEM_PROMPT, user_prompt, OUTPUT_SCHEMA)

    by_id = {chunk.chunk_id: chunk for chunk in passages}
    requirements = []
    for number, item in enumerate(reply.get("requirements", []), start=1):
        problems = []
        cited = [cid for cid in item["chunk_ids"] if cid in by_id]
        unknown = [cid for cid in item["chunk_ids"] if cid not in by_id]
        if unknown:
            problems.append(f"cites chunk ids that were not provided: {unknown}")
        if not cited:
            problems.append("no valid citation")
        elif not quote_is_in_chunks(item["source_quote"], [by_id[cid] for cid in cited]):
            problems.append("source_quote does not occur in the cited passages")
        if item["testability"] not in TESTABILITY_CLASSES:
            problems.append(f"unknown testability class {item['testability']!r}")

        cited_chunks = [by_id[cid] for cid in cited]
        first = cited_chunks[0] if cited_chunks else passages[0]
        requirements.append(
            Requirement(
                requirement_id=f"REQ-{label}-{number:02d}",   # :02d pads to two digits
                text=item["text"],
                source=first.source,
                jurisdiction=first.jurisdiction,
                article=first.article,
                # dict.fromkeys removes duplicates while keeping the order.
                paragraphs=list(dict.fromkeys(c.paragraph for c in cited_chunks if c.paragraph)),
                chunk_ids=cited,
                source_quote=item["source_quote"],
                testability=item["testability"],
                testability_rationale=item["testability_rationale"],
                grounded=not problems,
                grounding_problems=problems,
            )
        )

    status = reply.get("status", "ok")
    if status == "ok" and not requirements:
        status = "insufficient_context"
    return ExtractionResult(status, label, llm.model, passage_ids, requirements)


def extract_for_articles(
    chunks: list[Chunk], llm: LLMClient, articles: list[str]
) -> list[ExtractionResult]:
    """Run the extractor once per article (for example Articles 9 to 15)."""
    return [
        extract_requirements(chunks_for_article(chunks, article), llm, str(article))
        for article in articles
    ]


def save_extraction(results: list[ExtractionResult], path: str | Path) -> None:
    """Save extraction results as JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False), encoding="utf-8"
    )


def load_extraction(path: str | Path) -> list[ExtractionResult]:
    """Load results saved by save_extraction."""
    results = []
    for item in json.loads(Path(path).read_text(encoding="utf-8")):
        requirements = [Requirement(**r) for r in item.pop("requirements")]
        results.append(ExtractionResult(requirements=requirements, **item))
    return results
