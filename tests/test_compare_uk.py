"""Tests for the EU-UK comparison and the LLM spending cap, using a fake LLM."""

import pytest

from regulation_mapper.chunk import Chunk
from regulation_mapper.compare_uk import (
    compare_article,
    load_comparison,
    retrieve_uk_passages,
    save_comparison,
)
from regulation_mapper.llm import AnthropicLLM, LLMError


def chunk(chunk_id, text, source, jurisdiction):
    return Chunk(chunk_id, text, source, jurisdiction, "article", "10", "1")


# Placeholder wording, not real regulation or guidance text.
EU = [chunk("eu:a", "Sample providers shall examine sample data sets for possible sample biases before use.", "eu_ai_act", "EU")]
UK = [chunk("uk:a", "Sample organisations should consider whether sample outcomes are fair to all groups of people.", "ico_ai_guidance", "UK")]


class FakeLLM:
    model = "fake"

    def __init__(self, items):
        self.items, self.calls = items, []

    def complete_json(self, system, user, schema):
        self.calls.append(user)
        return {"status": "ok", "items": self.items}


def item(**overrides):
    base = {
        "topic": "bias examination",
        "relation": "partly_aligned",
        "eu_chunk_ids": ["eu:a"],
        "uk_chunk_ids": ["uk:a"],
        "eu_quote": "shall examine sample data sets for possible sample biases",
        "uk_quote": "consider whether sample outcomes are fair to all groups",
        "explanation": "The EU text is a specific duty; the UK text is a general expectation.",
    }
    base.update(overrides)
    return base


def test_grounded_item_gets_an_id_and_both_sides_are_checked():
    llm = FakeLLM([item()])
    result = compare_article("10", EU, UK, llm)
    assert result.status == "ok"
    assert result.items[0].item_id == "CMP-10-01"
    assert result.items[0].grounded
    assert "EU passages:" in llm.calls[0] and "UK passages:" in llm.calls[0]


def test_invented_uk_quote_or_id_is_flagged():
    result = compare_article("10", EU, UK, FakeLLM([
        item(uk_quote="UK law requires annual bias audits by an approved body"),
        item(uk_chunk_ids=["uk:zzz"]),
    ]))
    assert [i.grounded for i in result.items] == [False, False]
    assert "UK: source_quote does not occur" in result.items[0].grounding_problems[0]
    assert "not provided" in result.items[1].grounding_problems[0]


def test_absent_side_needs_no_citation():
    result = compare_article("10", EU, UK, FakeLLM([
        item(relation="eu_only", uk_chunk_ids=[], uk_quote=""),
        item(relation="uk_only", eu_chunk_ids=[], eu_quote=""),
    ]))
    assert [i.grounded for i in result.items] == [True, True]


def test_no_passages_means_no_call():
    llm = FakeLLM([item()])
    assert compare_article("10", EU, [], llm).status == "insufficient_context"
    assert llm.calls == []


def test_round_trip(tmp_path):
    results = [compare_article("10", EU, UK, FakeLLM([item()]))]
    save_comparison(results, tmp_path / "c.json")
    assert load_comparison(tmp_path / "c.json") == results


def test_uk_passages_are_merged_across_queries_without_repeats():
    class Hit:
        def __init__(self, c, score):
            self.chunk, self.score = c, score

    uk_b = chunk("uk:b", "Another sample passage.", "uk_ai_white_paper", "UK")

    class FakeRetriever:
        def search(self, query, k=5, source=None, **_):
            if source == "ico_ai_guidance":
                return [Hit(UK[0], 0.9 if "first" in query else 0.4)]
            return [Hit(uk_b, 0.5)]

    two_eu = [chunk("eu:1", "first sample", "eu_ai_act", "EU"), chunk("eu:2", "second sample", "eu_ai_act", "EU")]
    passages = retrieve_uk_passages(FakeRetriever(), two_eu)
    assert [c.chunk_id for c in passages] == ["uk:a", "uk:b"]     # best score first, each once


def test_spending_cap_stops_calls_before_they_are_made():
    llm = AnthropicLLM.__new__(AnthropicLLM)          # skip __init__: no client is needed here
    llm.model, llm.max_cost_usd = "claude-sonnet-5-5", 0.01
    llm._anthropic = None
    llm.usage_log = [{"model": "claude-sonnet-5-5", "input_tokens": 5000, "output_tokens": 0}]
    assert llm.cost_usd() == pytest.approx(0.01)       # 5,000 tokens at $2 per million
    with pytest.raises(LLMError, match="Spending cap"):
        llm.complete_json("s", "u", {})


def test_comparison_section_is_verified_in_the_report():
    """Report shows only grounded items; the verifier checks quotes and counts."""
    from reporting.report import ReportInputs, build_report
    from reporting.verify import verify_report

    audit = {
        "run": {"created_at": "2026-01-01T00:00:00+00:00", "models": {"m": "m-1"}},
        "dataset": {"train": {"name": "train", "n_rows": 8}, "test": {"name": "test", "n_rows": 2}},
        "results": [],
    }
    comparison = [compare_article("10", EU, UK, FakeLLM([
        item(),
        item(relation="eu_only", uk_chunk_ids=[], uk_quote=""),
        item(uk_quote="UK law requires annual bias audits by an approved body"),   # ungrounded
    ]))]
    markdown, _ = build_report(ReportInputs(audit_output=audit, chunks=EU + UK, uk_comparison=comparison))

    assert "| Article 10 | 0 | 1 | 1 | 0 |" in markdown          # aligned, partly, EU only, UK only
    assert "[CMP-10-01]" in markdown and "[CMP-10-02]" in markdown
    assert "CMP-10-03" not in markdown                          # the ungrounded item is left out
    outcome = verify_report(markdown, audit, EU + UK, uk_comparison=comparison)
    assert outcome["errors"] == []
    assert outcome["checked"]["comparison_quotes"] == 3
    assert outcome["checked"]["comparison_rows"] == 1

    def errors_after(old, new):
        return verify_report(markdown.replace(old, new, 1), audit, EU + UK, uk_comparison=comparison)["errors"]

    assert any("not in that passage" in e for e in errors_after(
        "consider whether sample outcomes are fair", "require that sample outcomes are fair"))
    assert any("recount" in e for e in errors_after("| Article 10 | 0 | 1 | 1 | 0 |", "| Article 10 | 1 | 1 | 1 | 0 |"))
    tampered = markdown + "\n- [CMP-10-03] (partly aligned) added by hand.\n"
    assert any("failed the grounding check" in e
               for e in verify_report(tampered, audit, EU + UK, uk_comparison=comparison)["errors"])
