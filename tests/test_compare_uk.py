"""Tests for the EU-UK comparison (principles + per-requirement mapping) and the spending cap.

All LLM answers come from a fake; the passages are placeholder wording.
"""

import pytest

from regulation_mapper.chunk import Chunk
from regulation_mapper.compare_uk import (
    UKComparison,
    extract_principles,
    load_comparison,
    map_article,
    principle_passages,
    explanation_mentions_difference,
    retrieve_ico_candidates,
    save_comparison,
)
from regulation_mapper.extract import Requirement
from regulation_mapper.llm import AnthropicLLM, LLMError


def chunk(chunk_id, text, source="uk_ai_white_paper", title="3.2.3 A principles-based approach"):
    return Chunk(chunk_id, text, source, "UK", "section", "Part 3", "", title=title)


WP = [chunk("wp:1", "Sample fairness: sample systems should not undermine the legal rights of sample individuals.")]
ICO = [chunk("ico:1", "Sample organisations must make sure sample processing is fair to sample people.", "ico_ai_guidance", "Fairness")]


def requirement(rid, text="Sample data sets shall be examined for possible sample biases."):
    return Requirement(rid, text, "eu_ai_act", "EU", "10", ["2"], ["eu:a"], "q", "human", "r", True)


class FakeLLM:
    model = "fake"

    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def complete_json(self, system, user, schema):
        self.calls.append(user)
        return self.reply


def principle(**overrides):
    base = {"name": "Sample fairness", "description": "Be fair.", "chunk_ids": ["wp:1"],
            "quote": "should not undermine the legal rights of sample individuals"}
    base.update(overrides)
    return base


def test_principles_are_grounded_by_name_and_quote():
    principles = extract_principles(WP, FakeLLM({"status": "ok", "principles": [
        principle(),
        principle(name="Sample accountability"),                       # name not in the passage
        principle(quote="regulators must audit every sample system each year"),   # invented quote
        principle(chunk_ids=["wp:99"]),                                # unknown id
    ]}))
    assert [p.principle_id for p in principles] == ["UKP-01", "UKP-02", "UKP-03", "UKP-04"]
    assert [p.grounded for p in principles] == [True, False, False, False]
    assert "name does not occur" in principles[1].grounding_problems[0]


def test_principle_passages_are_the_principles_subsection():
    other = chunk("wp:2", "x", title="3.3.1 New central functions")
    assert [c.chunk_id for c in principle_passages(WP + [other] + ICO)] == ["wp:1"]


def mapping(**overrides):
    base = {"requirement_id": "REQ-10-01", "label": "differ", "principle_ids": ["UKP-01"],
            "uk_chunk_ids": ["ico:1"], "uk_quote": "make sure sample processing is fair to sample people",
            "explanation": "The EU text is a specific duty on data sets; the UK text is a general fairness expectation."}
    base.update(overrides)
    return base


@pytest.fixture
def principles():
    return extract_principles(WP, FakeLLM({"status": "ok", "principles": [principle()]}))


def test_mapping_is_verified_and_unmapped_requirements_are_recorded(principles):
    reqs = [requirement("REQ-10-01"), requirement("REQ-10-02"), requirement("REQ-10-03")]
    llm = FakeLLM({"mappings": [
        mapping(),
        mapping(requirement_id="REQ-10-02", label="no_counterpart", principle_ids=[], uk_chunk_ids=[], uk_quote=""),
        mapping(requirement_id="REQ-99-99"),                                  # not a requirement we sent
        mapping(requirement_id="REQ-10-01", label="align"),                    # repeat: ignored
    ]})
    result = map_article("10", reqs, principles, WP + ICO, llm)
    assert [m.requirement_id for m in result.mappings] == ["REQ-10-01", "REQ-10-02"]
    assert [m.grounded for m in result.mappings] == [True, True]
    assert result.unmapped == ["REQ-10-03"]
    prompt = llm.calls[0]
    assert 'requirement_id="REQ-10-01"' in prompt and 'principle_id="UKP-01"' in prompt and 'chunk_id="ico:1"' in prompt


def test_mapping_with_invented_quote_principle_or_chunk_is_ungrounded(principles):
    result = map_article("10", [requirement("REQ-10-01"), requirement("REQ-10-02"), requirement("REQ-10-03")],
                         principles, WP + ICO, FakeLLM({"mappings": [
                             mapping(uk_quote="UK law requires annual bias audits by a sample regulator"),
                             mapping(requirement_id="REQ-10-02", principle_ids=["UKP-09"]),
                             mapping(requirement_id="REQ-10-03", label="align", uk_chunk_ids=[]),
                         ]}))
    assert [m.grounded for m in result.mappings] == [False, False, False]
    assert "does not occur" in result.mappings[0].grounding_problems[0]
    assert "principle ids that were not provided" in result.mappings[1].grounding_problems[0]
    assert "no valid UK citation" in result.mappings[2].grounding_problems[0]


def test_no_requirements_means_no_call(principles):
    llm = FakeLLM({"mappings": []})
    assert map_article("10", [], principles, WP, llm).mappings == []
    assert llm.calls == []


def test_round_trip(tmp_path, principles):
    article = map_article("10", [requirement("REQ-10-01")], principles, WP + ICO, FakeLLM({"mappings": [mapping()]}))
    comparison = UKComparison("fake", principles, [article])
    save_comparison(comparison, tmp_path / "c.json")
    assert load_comparison(tmp_path / "c.json") == comparison


def test_ico_candidates_are_retrieved_per_requirement_and_merged():
    class Hit:
        def __init__(self, c, score):
            self.chunk, self.score = c, score

    other = chunk("ico:2", "Another sample passage.", "ico_ai_guidance", "x")

    class FakeRetriever:
        def __init__(self):
            self.ks = []

        def search(self, query, k=5, source=None, **_):
            assert source == "ico_ai_guidance"
            self.ks.append(k)
            return [Hit(ICO[0], 0.9 if "first" in query else 0.3), Hit(other, 0.5)]

    retriever = FakeRetriever()
    passages, candidates = retrieve_ico_candidates(retriever, [requirement("R1", "first"), requirement("R2", "second")])
    assert retriever.ks == [3, 3]                                  # three per requirement by default
    assert [c.chunk_id for c in passages] == ["ico:1", "ico:2"]    # merged, best score first, no repeats
    assert candidates == {"R1": ["ico:1", "ico:2"], "R2": ["ico:1", "ico:2"]}


def test_candidates_appear_next_to_each_requirement_in_the_prompt(principles):
    llm = FakeLLM({"mappings": [mapping()]})
    map_article("10", [requirement("REQ-10-01")], principles, WP + ICO, llm, {"REQ-10-01": ["ico:1"]})
    assert 'requirement_id="REQ-10-01" candidate_chunk_ids="ico:1"' in llm.calls[0]


def test_consistency_flag_for_align_with_a_stated_difference(principles):
    assert explanation_mentions_difference("Both expect review, though the UK text does not mention health.")
    assert not explanation_mentions_difference("Both require logs to be kept for traceability.")
    result = map_article("10", [requirement("REQ-10-01"), requirement("REQ-10-02"), requirement("REQ-10-03")],
                         principles, WP + ICO, FakeLLM({"mappings": [
                             mapping(label="align", explanation="Both expect fair processing."),
                             mapping(requirement_id="REQ-10-02", label="align",
                                     explanation="Both expect fairness, but the UK text is not tied to data sets."),
                             mapping(requirement_id="REQ-10-03", label="differ",
                                     explanation="The UK text is general rather than specific."),
                         ]}))
    assert [m.consistency_flag for m in result.mappings] == [False, True, False]   # only align is flagged
    assert [m.weak_differ_flag for m in result.mappings] == [False, False, False]


def test_minor_differences_are_allowed_in_align_and_weak_differ_is_flagged(principles):
    from regulation_mapper.compare_uk import align_flag, weak_differ_flag

    assert not align_flag("align", "Both expect fairness; minor difference: the UK wording is broader.")
    assert align_flag("align", "Both expect fairness, but the UK text is not tied to data sets.")
    assert weak_differ_flag("differ", "The ICO glossary defines precision but imposes no duty.", ["ico:1"])
    assert weak_differ_flag("differ", "Related topic.", ["ico_ai_guidance:glossary:c10"])
    assert not weak_differ_flag("differ", "The UK expectation is general rather than specific.", ["ico:1"])
    assert not weak_differ_flag("no_counterpart", "Nothing sets an expectation; it only defines a term.", [])
    result = map_article("10", [requirement("REQ-10-01")], principles, WP + ICO, FakeLLM({"mappings": [
        mapping(explanation="The ICO passage only describes the topic and imposes no duty.")]}))
    assert result.mappings[0].weak_differ_flag and result.mappings[0].grounded
    assert all(m.grounded for m in result.mappings)                                # a flag does not make it ungrounded


def test_report_section_is_verified(principles):
    from reporting.report import ReportInputs, build_report
    from reporting.verify import verify_report

    reqs = [requirement("REQ-10-01"), requirement("REQ-10-02"), requirement("REQ-10-03")]
    article = map_article("10", reqs, principles, WP + ICO, FakeLLM({"mappings": [
        mapping(),
        mapping(requirement_id="REQ-10-02", label="no_counterpart", principle_ids=[], uk_chunk_ids=[], uk_quote=""),
        mapping(requirement_id="REQ-10-03", uk_quote="UK law requires annual bias audits by a sample regulator"),
    ]}))
    comparison = UKComparison("fake", principles, [article])
    audit = {"run": {"created_at": "2026-01-01T00:00:00+00:00", "models": {"m": "m-1"}},
             "dataset": {"train": {"name": "train", "n_rows": 8}, "test": {"name": "test", "n_rows": 2}},
             "results": []}
    eu = [Chunk("eu:a", "Sample text.", "eu_ai_act", "EU", "article", "10", "2", title="Data and data governance")]
    from regulation_mapper.extract import ExtractionResult

    extraction = [ExtractionResult("ok", "10", "fake", [], reqs)]
    markdown, _ = build_report(ReportInputs(audit_output=audit, chunks=WP + ICO + eu, extraction=extraction,
                                            uk_comparison=comparison))

    assert "| Article 10 | 0 | 1 | 1 | 1 | 0 | 0 |" in markdown   # align, differ, none, not mapped, 2 flags
    assert "- [UKP-01] Sample fairness: Be fair." in markdown
    assert "- [REQ-10-01] (differ)" in markdown and "Principles: [UKP-01]" in markdown
    assert "[REQ-10-03] (differ)" not in markdown              # ungrounded mapping left out
    outcome = verify_report(markdown, audit, WP + ICO + eu, extraction, uk_comparison=comparison)
    assert outcome["errors"] == []
    assert outcome["checked"]["comparison_quotes"] == 2       # principle quote + one mapping quote
    assert outcome["checked"]["comparison_rows"] == 1

    def errors_after(old, new):
        return verify_report(markdown.replace(old, new, 1), audit, WP + ICO + eu, extraction,
                             uk_comparison=comparison)["errors"]

    assert any("not in that passage" in e for e in errors_after(
        "make sure sample processing is fair", "make sure sample processing is lawful"))
    assert any("recount" in e for e in errors_after("| Article 10 | 0 | 1 | 1 | 1 | 0 | 0 |", "| Article 10 | 1 | 1 | 1 | 0 | 0 | 0 |"))
    tampered = markdown + "\n- [REQ-10-03] (differ) added by hand.\n"
    assert any("failed the grounding check" in e
               for e in verify_report(tampered, audit, WP + ICO + eu, extraction, uk_comparison=comparison)["errors"])


def test_spending_cap_stops_calls_before_they_are_made():
    llm = AnthropicLLM.__new__(AnthropicLLM)          # skip __init__: no client is needed here
    llm.model, llm.max_cost_usd = "claude-sonnet-5-5", 0.01
    llm._anthropic = None
    llm.usage_log = [{"model": "claude-sonnet-5-5", "input_tokens": 5000, "output_tokens": 0}]
    assert llm.cost_usd() == pytest.approx(0.01)       # 5,000 tokens at $2 per million
    with pytest.raises(LLMError, match="Spending cap"):
        llm.complete_json("s", "u", {})



def test_report_cites_the_passage_that_contains_the_quote():
    from reporting.report import quote_source

    first = chunk("wp:a", "Sample text without the phrase.")
    second = chunk("wp:b", "Here the sample quoted phrase does appear in full.")
    by_id = {"wp:a": first, "wp:b": second}
    assert quote_source("the sample quoted phrase does appear", ["wp:a", "wp:b"], by_id) == "wp:b"
    assert quote_source("not anywhere", ["wp:a", "wp:b"], by_id) == "wp:a"   # falls back to the first
