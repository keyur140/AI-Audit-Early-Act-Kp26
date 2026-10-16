"""Tests for the requirement extractor and risk classifier, using a fake LLM.

The fake returns whatever answer the test gives it and remembers the prompts it
was sent. No API key is needed and no real model is called, so these tests
check the code AROUND the LLM: prompt contents, id assignment and, most
importantly, the grounding checks that catch invented citations.
"""

from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import (
    chunks_for_article,
    extract_for_articles,
    extract_requirements,
    load_extraction,
    save_extraction,
)
from regulation_mapper.llm import format_passages, normalise_for_matching, quote_is_in_chunks
from regulation_mapper.risk import classify_risk


class FakeLLM:
    model = "fake-llm"

    def __init__(self, reply):
        self.reply = reply
        self.calls = []          # (system, user, schema) for each call

    def complete_json(self, system, user, schema):
        self.calls.append((system, user, schema))
        return self.reply


def chunk(chunk_id, text, article="7", paragraph="1"):
    return Chunk(
        chunk_id=chunk_id, text=text, source="eu_ai_act", jurisdiction="EU",
        section_type="article", article=article, paragraph=paragraph,
        title="Sample heading", url="http://x",
    )


# Made-up placeholder wording, not regulation text.
PASSAGES = [
    chunk("eu_ai_act:art_7:par_1", "Sample systems shall keep a written record of every sample event."),
    chunk("eu_ai_act:art_7:par_2", "The sample record shall be stored for the sample period.", paragraph="2"),
]


def requirement(**overrides):
    item = {
        "text": "Keep a written record of every event.",
        "chunk_ids": ["eu_ai_act:art_7:par_1"],
        "source_quote": "keep a written record of every sample event",
        "testability": "automatic",
        "testability_rationale": "A program can inspect the log.",
    }
    item.update(overrides)
    return item


def test_quote_matching_ignores_spacing_case_and_punctuation():
    assert normalise_for_matching("Keep  a\nRecord!") == "keeparecord"
    assert quote_is_in_chunks("KEEP a written   record of every sample event.", PASSAGES)
    assert not quote_is_in_chunks("keep an electronic record of every sample event", PASSAGES)
    assert not quote_is_in_chunks("shall", PASSAGES)          # too short to count as evidence


def test_quote_problem_separates_false_quotes_from_short_genuine_ones():
    from regulation_mapper.llm import QUOTE_NOT_FOUND, QUOTE_TOO_SHORT, quote_problem

    assert quote_problem("keep a written record of every sample event", PASSAGES) is None
    assert quote_problem("sample period", PASSAGES) == QUOTE_TOO_SHORT          # genuine but short
    assert quote_problem("an encrypted sample archive", PASSAGES) == QUOTE_NOT_FOUND
    assert quote_problem("zz", PASSAGES) == QUOTE_NOT_FOUND                     # absent beats short


def test_prompt_contains_only_the_passages_with_their_ids():
    llm = FakeLLM({"status": "ok", "requirements": [requirement()]})
    extract_requirements(PASSAGES, llm, "7")
    system, user, _ = llm.calls[0]
    assert 'chunk_id="eu_ai_act:art_7:par_1"' in user
    assert "Sample systems shall keep a written record" in user
    assert "ONLY the passages provided" in system
    assert "insufficient_context" in system
    assert format_passages(PASSAGES) in user


def test_grounded_requirement_gets_id_and_metadata_from_code():
    llm = FakeLLM({"status": "ok", "requirements": [requirement(), requirement(
        chunk_ids=["eu_ai_act:art_7:par_2"], source_quote="stored for the sample period")]})
    result = extract_requirements(PASSAGES, llm, "7")
    assert result.status == "ok"
    assert [r.requirement_id for r in result.requirements] == ["REQ-7-01", "REQ-7-02"]
    first, second = result.requirements
    assert first.grounded and second.grounded
    assert (first.article, first.paragraphs, first.jurisdiction) == ("7", ["1"], "EU")
    assert second.paragraphs == ["2"]                         # taken from the cited chunk
    assert result.passage_chunk_ids == [c.chunk_id for c in PASSAGES]


def test_invented_chunk_id_is_flagged_as_ungrounded():
    llm = FakeLLM({"status": "ok", "requirements": [requirement(chunk_ids=["eu_ai_act:art_99:par_9"])]})
    result = extract_requirements(PASSAGES, llm, "7")
    item = result.requirements[0]
    assert not item.grounded
    assert item.chunk_ids == []                               # the invented id is not kept
    assert any("not provided" in p for p in item.grounding_problems)
    assert result.grounded() == []


def test_quote_that_is_not_in_the_cited_passage_is_flagged():
    llm = FakeLLM({"status": "ok", "requirements": [
        requirement(source_quote="records must be encrypted at rest at all times"),
        # A real quote, but from a passage other than the one cited.
        requirement(chunk_ids=["eu_ai_act:art_7:par_2"]),
    ]})
    result = extract_requirements(PASSAGES, llm, "7")
    assert [r.grounded for r in result.requirements] == [False, False]
    assert "source_quote does not occur" in result.requirements[0].grounding_problems[0]


def test_insufficient_context_paths():
    # No passages: the LLM is not even called.
    llm = FakeLLM({"status": "ok", "requirements": [requirement()]})
    assert extract_requirements([], llm, "7").status == "insufficient_context"
    assert llm.calls == []
    # The LLM itself reports insufficient context.
    llm = FakeLLM({"status": "insufficient_context", "requirements": []})
    assert extract_requirements(PASSAGES, llm, "7").status == "insufficient_context"
    # "ok" with nothing extracted is treated the same way.
    llm = FakeLLM({"status": "ok", "requirements": []})
    assert extract_requirements(PASSAGES, llm, "7").status == "insufficient_context"


def test_extract_for_articles_selects_chunks_by_article_and_round_trips(tmp_path):
    chunks = PASSAGES + [chunk("eu_ai_act:art_8:par_1", "Another sample obligation applies here.", article="8")]
    assert [c.chunk_id for c in chunks_for_article(chunks, "8")] == ["eu_ai_act:art_8:par_1"]
    llm = FakeLLM({"status": "ok", "requirements": [requirement()]})
    results = extract_for_articles(chunks, llm, ["7", "8"])
    assert [r.article for r in results] == ["7", "8"]
    assert results[0].requirements[0].grounded
    assert not results[1].requirements[0].grounded            # cites an article 7 chunk not shown
    save_extraction(results, tmp_path / "requirements.json")
    assert load_extraction(tmp_path / "requirements.json") == results


RISK_PASSAGES = [
    chunk("eu_ai_act:anx_III:p4", "Sample systems intended to be used to evaluate the sample score of persons.", article="Annex III", paragraph=""),
    chunk("eu_ai_act:art_6:par_2", "Sample systems referred to in the sample annex shall be considered high-risk.", article="6", paragraph="2"),
]


def risk_reply(**overrides):
    reply = {
        "tier": "high_risk",
        "rationale": "The description matches the listed use.",
        "chunk_ids": ["eu_ai_act:anx_III:p4", "eu_ai_act:art_6:par_2"],
        "source_quote": "intended to be used to evaluate the sample score of persons",
        "caveats": ["Whether an exception applies is not settled by the description."],
    }
    reply.update(overrides)
    return reply


def test_grounded_risk_classification_is_kept():
    llm = FakeLLM(risk_reply())
    result = classify_risk("A model that scores loan applicants.", RISK_PASSAGES, llm)
    assert (result.tier, result.llm_tier, result.grounded) == ("high_risk", "high_risk", True)
    assert result.chunk_ids == ["eu_ai_act:anx_III:p4", "eu_ai_act:art_6:par_2"]
    assert "<system_description>" in llm.calls[0][1]
    assert "A model that scores loan applicants." in llm.calls[0][1]


def test_ungrounded_risk_answer_is_downgraded_to_insufficient_context():
    llm = FakeLLM(risk_reply(source_quote="all scoring systems are always high-risk without exception"))
    result = classify_risk("A model that scores loan applicants.", RISK_PASSAGES, llm)
    assert result.tier == "insufficient_context"              # the safe answer
    assert result.llm_tier == "high_risk"                     # what the LLM claimed is kept for analysis
    assert not result.grounded

    llm = FakeLLM(risk_reply(chunk_ids=["eu_ai_act:art_99:par_1"]))
    assert classify_risk("A model.", RISK_PASSAGES, llm).tier == "insufficient_context"


def test_no_decision_tiers_do_not_need_a_citation():
    llm = FakeLLM(risk_reply(tier="not_covered_by_retrieved", chunk_ids=[], source_quote=""))
    result = classify_risk("A spam filter.", RISK_PASSAGES, llm)
    assert result.tier == "not_covered_by_retrieved"
    assert result.grounded


def test_risk_classifier_without_passages_or_description_does_not_call_the_llm():
    llm = FakeLLM(risk_reply())
    assert classify_risk("A model.", [], llm).tier == "insufficient_context"
    assert classify_risk("   ", RISK_PASSAGES, llm).tier == "insufficient_context"
    assert llm.calls == []
