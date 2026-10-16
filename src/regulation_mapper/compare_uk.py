"""EU-UK comparison: map each EU requirement to UK principles and ICO guidance.

Two LLM steps, both grounded like the requirement extractor:

1. UK principle extraction. From section 3.2.3 of the UK white paper ("A
   principles-based approach"), the LLM lists the principles it sets out. Each
   principle cites chunk ids, and its name and a quote must occur word for
   word in a cited passage.

2. Requirement mapping. For each EU article, every applicable grounded
   requirement is mapped to the UK side, given ONLY the extracted principles,
   the white paper passages they come from, and the ICO passages most similar
   to the article's requirements. Each mapping gets one label:

       align           the UK passages set substantially the same expectation
       differ          the UK passages address the same matter but differ in
                       substance, specificity, strength or who it applies to
       no_counterpart  none of the UK passages shown addresses it

   align and differ must cite a UK passage and quote it word for word.

Code checks every answer: ids must be among those provided and quotes must
occur in the cited passages. Failing items are kept with grounded = False and
left out of reports.

Limits (also stated in the report): "no_counterpart" means only that the UK
passages SHOWN do not address the point, not that UK law or guidance is silent.
The white paper's principles are not statutory duties. This is a textual
comparison, not a legal analysis.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .chunk import Chunk
from .extract import Requirement
from .llm import LLMClient, format_passages, normalise_for_matching, quote_problem
from .retrieval import Retriever

LABELS = ("align", "differ", "no_counterpart")
PRINCIPLES_SECTION = "3.2.3 A principles-based approach"   # the white paper sub-heading

# ---------------------------------------------------------------------------
# Step 1: UK principles
# ---------------------------------------------------------------------------

PRINCIPLES_PROMPT = """You extract principles from a UK government policy paper for an academic study.

You will be given passages, each with a chunk_id. Use ONLY these passages.

List each principle that the passages say regulators should apply. For each give:
- name: the principle's name copied EXACTLY as it appears in the passages.
- description: one sentence in plain words, faithful to the passages.
- chunk_ids: the passages that set it out.
- quote: a phrase of at least six words copied EXACTLY, word for word, from one of those passages.

If the passages do not set out principles, return status "insufficient_context" and an empty list.
"""

PRINCIPLES_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"type": "string", "enum": ["ok", "insufficient_context"]},
        "principles": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "chunk_ids": {"type": "array", "items": {"type": "string"}},
                    "quote": {"type": "string"},
                },
                "required": ["name", "description", "chunk_ids", "quote"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["status", "principles"],
    "additionalProperties": False,
}


@dataclass
class UKPrinciple:
    principle_id: str                # assigned by code, e.g. "UKP-01"
    name: str
    description: str
    chunk_ids: list[str]
    quote: str
    grounded: bool
    grounding_problems: list[str] = field(default_factory=list)


def principle_passages(chunks: list[Chunk]) -> list[Chunk]:
    """The white paper passages under the principles sub-heading."""
    return [c for c in chunks if c.source == "uk_ai_white_paper" and c.title.startswith("3.2.3")]


def extract_principles(passages: list[Chunk], llm: LLMClient) -> list[UKPrinciple]:
    if not passages:
        return []
    reply = llm.complete_json(PRINCIPLES_PROMPT, format_passages(passages), PRINCIPLES_SCHEMA)
    by_id = {c.chunk_id: c for c in passages}
    principles = []
    for number, raw in enumerate(reply.get("principles", []), start=1):
        cited = [by_id[cid] for cid in raw["chunk_ids"] if cid in by_id]
        problems = []
        if len(cited) != len(raw["chunk_ids"]):
            problems.append("cites chunk ids that were not provided")
        if not cited:
            problems.append("no valid citation")
        else:
            problem = quote_problem(raw["quote"], cited)
            if problem:
                problems.append(problem)
            # The name must appear in a cited passage (short names are allowed here).
            name = normalise_for_matching(raw["name"])
            if not name or not any(name in normalise_for_matching(c.text) for c in cited):
                problems.append("principle name does not occur in the cited passages")
        principles.append(
            UKPrinciple(
                principle_id=f"UKP-{number:02d}",
                name=raw["name"],
                description=raw["description"],
                chunk_ids=[c.chunk_id for c in cited],
                quote=raw["quote"],
                grounded=not problems,
                grounding_problems=problems,
            )
        )
    return principles


# ---------------------------------------------------------------------------
# Step 2: requirement mapping
# ---------------------------------------------------------------------------

MAPPING_PROMPT = """You compare EU requirements with UK expectations for an academic audit study.

You will be given:
- EU requirements, each with a requirement_id and a list of candidate_chunk_ids: the UK regulator
  guidance passages retrieved as most similar to that requirement. They come from a binding EU regulation.
- UK principles, each with a principle_id. They come from a UK government policy paper that
  proposes non-statutory principles.
- UK passages, each with a chunk_id: the policy paper passages the principles come from, and
  passages from the UK data protection regulator's guidance on AI.

Use ONLY what you are given. Do not use any other knowledge of EU or UK law or policy.

For EVERY EU requirement, give exactly one mapping:
- requirement_id: as given.
- label: one of the following. The label MUST follow from your explanation.
    align           the UK text imposes a comparable obligation, with NO stated difference in
                    scope or force. If your explanation mentions any difference, do not use align.
    differ          the UK text covers the topic but with a different scope, strength or mechanism.
    no_counterpart  ONLY if nothing relevant was retrieved or found in the UK passages shown.
                    Check the requirement's candidate passages and the principles before using it.
- principle_ids: the UK principles involved (empty if none).
- uk_chunk_ids: the UK passages your label relies on (empty only for no_counterpart). Any passage
  shown may be used, not only the candidates.
- uk_quote: for align or differ, a phrase of at least six words copied EXACTLY, word for word,
  from one of those passages; "" for no_counterpart.
- explanation: one sentence on the similarity or difference. For differ, name the difference
  (scope, strength or mechanism). Do not judge which approach is better. Do not state what the
  law requires in either jurisdiction.

no_counterpart means only that the UK passages SHOWN do not address the point.
"""

MAPPING_SCHEMA = {
    "type": "object",
    "properties": {
        "mappings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "requirement_id": {"type": "string"},
                    "label": {"type": "string", "enum": list(LABELS)},
                    "principle_ids": {"type": "array", "items": {"type": "string"}},
                    "uk_chunk_ids": {"type": "array", "items": {"type": "string"}},
                    "uk_quote": {"type": "string"},
                    "explanation": {"type": "string"},
                },
                "required": ["requirement_id", "label", "principle_ids", "uk_chunk_ids", "uk_quote", "explanation"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["mappings"],
    "additionalProperties": False,
}


@dataclass
class RequirementMapping:
    requirement_id: str
    eu_article: str
    label: str
    principle_ids: list[str]
    uk_chunk_ids: list[str]
    uk_quote: str
    explanation: str
    grounded: bool
    grounding_problems: list[str] = field(default_factory=list)
    # True if labelled align while the explanation mentions a difference.
    consistency_flag: bool = False


@dataclass
class ArticleMapping:
    eu_article: str
    model: str
    requirement_ids: list[str]        # requirements sent to the LLM
    uk_passage_ids: list[str]         # UK passages shown to the LLM
    mappings: list[RequirementMapping]
    unmapped: list[str]               # requirement ids the LLM gave no mapping for


def retrieve_ico_candidates(
    retriever: Retriever, requirements: list[Requirement], per_requirement: int = 3
) -> tuple[list[Chunk], dict[str, list[str]]]:
    """The top ICO passages for EACH requirement.

    Returns (all distinct passages, best first; {requirement id: its candidate chunk ids}).
    Retrieving per requirement, instead of sharing a few passages across a
    whole article, stops one topic crowding out another (version 1 of this
    step gave each article only 10 shared passages).
    """
    best: dict[str, tuple[float, Chunk]] = {}
    candidates: dict[str, list[str]] = {}
    for requirement in requirements:
        hits = retriever.search(requirement.text, k=per_requirement, source="ico_ai_guidance")
        candidates[requirement.requirement_id] = [hit.chunk.chunk_id for hit in hits]
        for hit in hits:
            current = best.get(hit.chunk.chunk_id)
            if current is None or hit.score > current[0]:
                best[hit.chunk.chunk_id] = (hit.score, hit.chunk)
    ranked = sorted(best.values(), key=lambda pair: pair[0], reverse=True)   # highest score first
    return [chunk for _, chunk in ranked], candidates


# Words that signal the explanation describes a difference. Used to flag an
# "align" label that contradicts its own explanation.
DIFFERENCE_MARKERS = re.compile(
    r"\b(but|though|although|however|whereas|while|rather than|instead|unlike|differ\w*|"
    r"does not|do not|doesn't|don't|not mention\w*|not address\w*|not specif\w*|not require\w*|"
    r"without|only|narrower|broader|less|more specific|more general|general(ly)?|weaker|stronger|"
    r"not tied|no mention|silent|lacks?|omits?)\b",
    re.IGNORECASE,
)


def explanation_mentions_difference(explanation: str) -> bool:
    """True if the explanation contains wording that signals a difference."""
    return bool(DIFFERENCE_MARKERS.search(explanation))


def _format_requirements(requirements: list[Requirement], candidates: dict[str, list[str]] | None = None) -> str:
    candidates = candidates or {}
    return "\n".join(
        f'<requirement requirement_id="{r.requirement_id}" '
        f'candidate_chunk_ids="{" ".join(candidates.get(r.requirement_id, []))}">{r.text}</requirement>'
        for r in requirements
    )


def _format_principles(principles: list[UKPrinciple]) -> str:
    return "\n".join(
        f'<principle principle_id="{p.principle_id}" chunk_ids="{" ".join(p.chunk_ids)}">'
        f"{p.name}: {p.description}</principle>"
        for p in principles
    )


def map_article(
    article: str,
    requirements: list[Requirement],
    principles: list[UKPrinciple],
    uk_passages: list[Chunk],
    llm: LLMClient,
    candidates: dict[str, list[str]] | None = None,
) -> ArticleMapping:
    """Map one article's requirements to the UK side, then verify every mapping.

    `candidates` gives each requirement's own retrieved ICO passages, which the
    prompt lists next to the requirement.
    """
    requirement_ids = [r.requirement_id for r in requirements]
    passage_ids = [c.chunk_id for c in uk_passages]
    if not requirements:
        return ArticleMapping(article, llm.model, [], passage_ids, [], [])

    prompt = (
        "EU requirements:\n" + _format_requirements(requirements, candidates)
        + "\n\nUK principles:\n" + _format_principles(principles)
        + "\n\nUK passages:\n\n" + format_passages(uk_passages)
    )
    reply = llm.complete_json(MAPPING_PROMPT, prompt, MAPPING_SCHEMA)

    by_chunk = {c.chunk_id: c for c in uk_passages}
    principle_ids = {p.principle_id for p in principles}
    wanted = set(requirement_ids)
    mappings, seen = [], set()
    for raw in reply.get("mappings", []):
        rid = raw["requirement_id"]
        if rid not in wanted or rid in seen:
            continue   # unknown or repeated requirement ids are ignored
        seen.add(rid)
        problems = []
        label = raw["label"]
        if label not in LABELS:
            problems.append(f"unknown label {label!r}")
        unknown_principles = [p for p in raw["principle_ids"] if p not in principle_ids]
        if unknown_principles:
            problems.append(f"cites principle ids that were not provided: {unknown_principles}")
        unknown_chunks = [c for c in raw["uk_chunk_ids"] if c not in by_chunk]
        if unknown_chunks:
            problems.append(f"cites chunk ids that were not provided: {unknown_chunks}")
        cited = [by_chunk[c] for c in raw["uk_chunk_ids"] if c in by_chunk]
        if label in ("align", "differ"):
            if not cited:
                problems.append("no valid UK citation")
            else:
                problem = quote_problem(raw["uk_quote"], cited)
                if problem:
                    problems.append(problem)
        mappings.append(
            RequirementMapping(
                requirement_id=rid,
                eu_article=article,
                label=label,
                principle_ids=[p for p in raw["principle_ids"] if p in principle_ids],
                uk_chunk_ids=[c.chunk_id for c in cited],
                uk_quote=raw["uk_quote"],
                explanation=raw["explanation"],
                grounded=not problems,
                grounding_problems=problems,
                consistency_flag=label == "align" and explanation_mentions_difference(raw["explanation"]),
            )
        )
    unmapped = [rid for rid in requirement_ids if rid not in seen]
    return ArticleMapping(article, llm.model, requirement_ids, passage_ids, mappings, unmapped)


# ---------------------------------------------------------------------------
# Saving and loading
# ---------------------------------------------------------------------------

@dataclass
class UKComparison:
    model: str
    principles: list[UKPrinciple]
    articles: list[ArticleMapping]


def save_comparison(comparison: UKComparison, path: str | Path) -> None:
    Path(path).write_text(json.dumps(asdict(comparison), indent=2, ensure_ascii=False), encoding="utf-8")


def load_comparison(path: str | Path) -> UKComparison:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return UKComparison(
        model=raw["model"],
        principles=[UKPrinciple(**p) for p in raw["principles"]],
        articles=[
            ArticleMapping(**{**a, "mappings": [RequirementMapping(**m) for m in a["mappings"]]})
            for a in raw["articles"]
        ],
    )
