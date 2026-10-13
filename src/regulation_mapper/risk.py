"""Risk-tier classifier: which part of the AI Act's classification rules a system falls under.

Flow:
    1. Code retrieves passages from the provisions that set the classification:
       Article 5 (Prohibited AI practices), Article 6 (Classification rules for
       high-risk AI systems), Annex III (the list Article 6(2) refers to) and
       Article 50 (Transparency obligations for certain AI systems).
    2. The LLM reads ONLY those passages plus the system description and picks a tier.
    3. Code checks that the cited chunk ids were provided and that the quote
       occurs in them. An ungrounded answer is downgraded to "insufficient_context".

The tier labels are this project's shorthand:

    prohibited_practice        matches a practice described in the Article 5 passages
    high_risk                  matches the Article 6 / Annex III passages
    transparency_obligations   matches the Article 50 passages only
    not_covered_by_retrieved   none of the retrieved passages applies
    insufficient_context       the passages or the description are not enough to decide

IMPORTANT: this is a screening aid, not a legal classification. Article 6(3)
contains exceptions that depend on facts about how a system is used, and the
description given to the classifier may be incomplete. A person with legal
expertise must confirm the tier.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .chunk import Chunk
from .llm import LLMClient, format_passages, quote_is_in_chunks
from .retrieval import Retriever

TIERS = (
    "prohibited_practice",
    "high_risk",
    "transparency_obligations",
    "not_covered_by_retrieved",
    "insufficient_context",
)
# Where the classification rules live, as `article` metadata values.
CLASSIFICATION_PROVISIONS = ["5", "6", "50", "Annex III"]

SYSTEM_PROMPT = """You help screen an AI system against the classification rules of a regulation.

You will be given a description of an AI system and passages from the regulation, each with a
chunk_id.

Rules:
1. Use ONLY the passages provided. Do not use any other knowledge of this or any other law.
2. Choose exactly one tier:
   - prohibited_practice: the system matches a practice that the passages say is prohibited.
   - high_risk: the system matches a passage that classifies systems as high-risk, including
     a use listed in an annex that the passages refer to.
   - transparency_obligations: the system matches only passages that set transparency duties.
   - not_covered_by_retrieved: the passages are relevant but none of them applies to this system.
   - insufficient_context: the passages or the description do not give enough to decide.
3. If more than one tier matches, choose the first that applies in the order listed above.
4. Give chunk_ids for every passage your decision relies on, and source_quote: a short phrase
   copied EXACTLY, word for word, from one of those passages.
5. In `caveats`, list facts you would need to be sure, such as exceptions in the passages whose
   conditions the description does not settle.
6. Never guess. When unsure, answer insufficient_context.
"""

OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "tier": {"type": "string", "enum": list(TIERS)},
        "rationale": {"type": "string"},
        "chunk_ids": {"type": "array", "items": {"type": "string"}},
        "source_quote": {"type": "string"},
        "caveats": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["tier", "rationale", "chunk_ids", "source_quote", "caveats"],
    "additionalProperties": False,
}


@dataclass
class RiskClassification:
    """The classifier's answer plus the grounding check."""

    tier: str
    llm_tier: str                  # what the LLM said, before the grounding check
    rationale: str
    chunk_ids: list[str]
    source_quote: str
    caveats: list[str]
    grounded: bool
    grounding_problems: list[str] = field(default_factory=list)
    passage_chunk_ids: list[str] = field(default_factory=list)
    model: str = ""


def retrieve_classification_passages(
    retriever: Retriever, system_description: str, k: int = 10
) -> list[Chunk]:
    """The k passages from the classification provisions closest to the description."""
    hits = retriever.search(
        system_description, k=k, source="eu_ai_act", article=CLASSIFICATION_PROVISIONS
    )
    return [hit.chunk for hit in hits]


def classify_risk(
    system_description: str, passages: list[Chunk], llm: LLMClient
) -> RiskClassification:
    """Classify one system description against the given passages."""
    passage_ids = [chunk.chunk_id for chunk in passages]
    if not passages or not system_description.strip():
        return RiskClassification(
            tier="insufficient_context",
            llm_tier="",
            rationale="No passages or no system description were available.",
            chunk_ids=[],
            source_quote="",
            caveats=[],
            grounded=False,
            grounding_problems=["nothing to ground an answer in"],
            passage_chunk_ids=passage_ids,
            model=llm.model,
        )

    user_prompt = (
        f"<system_description>\n{system_description.strip()}\n</system_description>\n\n"
        + format_passages(passages)
    )
    reply = llm.complete_json(SYSTEM_PROMPT, user_prompt, OUTPUT_SCHEMA)

    by_id = {chunk.chunk_id: chunk for chunk in passages}
    llm_tier = reply["tier"]
    cited = [cid for cid in reply["chunk_ids"] if cid in by_id]
    unknown = [cid for cid in reply["chunk_ids"] if cid not in by_id]

    problems = []
    if llm_tier not in TIERS:
        problems.append(f"unknown tier {llm_tier!r}")
    # A decision that points at a provision must cite it; "no decision" answers need not.
    needs_citation = llm_tier in ("prohibited_practice", "high_risk", "transparency_obligations")
    if unknown:
        problems.append(f"cites chunk ids that were not provided: {unknown}")
    if needs_citation:
        if not cited:
            problems.append("no valid citation")
        elif not quote_is_in_chunks(reply["source_quote"], [by_id[cid] for cid in cited]):
            problems.append("source_quote does not occur in the cited passages")

    return RiskClassification(
        tier=llm_tier if not problems else "insufficient_context",
        llm_tier=llm_tier,
        rationale=reply["rationale"],
        chunk_ids=cited,
        source_quote=reply["source_quote"],
        caveats=list(reply["caveats"]),
        grounded=not problems,
        grounding_problems=problems,
        passage_chunk_ids=passage_ids,
        model=llm.model,
    )
