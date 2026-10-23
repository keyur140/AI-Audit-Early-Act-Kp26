"""Phase J step 1: the provider interface, the response cache and v2 reproduction.

No test makes a network call or needs a real API key: clients are fakes or
use a mock HTTP transport, and the fake key below is not a real key.
"""

import json
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from regulation_mapper.llm import AnthropicLLM, LLMError, make_llm

ROOT = Path(__file__).resolve().parents[1]
FAKE_KEY = "test-key-not-real"


# ---------------------------------------------------------------------------
# Anthropic client: the request is exactly the v2 request
# ---------------------------------------------------------------------------

class FakeMessages:
    def __init__(self, reply_text='{"ok": true}', stop_reason="end_turn"):
        self.kwargs = None
        self.reply_text = reply_text
        self.stop_reason = stop_reason

    def create(self, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(
            model=kwargs["model"],
            usage=SimpleNamespace(input_tokens=11, output_tokens=7),
            stop_reason=self.stop_reason,
            content=[SimpleNamespace(type="text", text=self.reply_text)],
        )


@pytest.fixture
def anthropic_llm(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    llm = AnthropicLLM(model="claude-opus-5-5")
    llm._client = SimpleNamespace(messages=FakeMessages())
    return llm


def test_anthropic_request_is_identical_to_the_v2_request(anthropic_llm):
    schema = {"type": "object"}
    assert anthropic_llm.complete_json("SYS", "USER", schema) == {"ok": True}
    # The literal request v2 sent (copied from the v2 code before the refactor).
    assert anthropic_llm._client.messages.kwargs == {
        "model": "claude-opus-5-5",
        "max_tokens": 16000,
        "system": "SYS",
        "messages": [{"role": "user", "content": "USER"}],
        "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": schema}},
    }
    assert anthropic_llm.usage_log == [
        {"model": "claude-opus-5-5", "input_tokens": 11, "output_tokens": 7, "stop_reason": "end_turn"}
    ]


def test_refusal_still_raises(anthropic_llm):
    anthropic_llm._client.messages.stop_reason = "refusal"
    with pytest.raises(LLMError):
        anthropic_llm.complete_json("SYS", "USER", {})


def test_make_llm_routes_by_model_id_without_fallback(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    assert isinstance(make_llm("claude-haiku-5-5"), AnthropicLLM)
    with pytest.raises(LLMError):
        make_llm("gpt-something")


# ---------------------------------------------------------------------------
# OpenRouter adapter, with a mock HTTP transport
# ---------------------------------------------------------------------------

def test_openrouter_needs_its_key(monkeypatch):
    from regulation_mapper.llm_openrouter import OpenRouterLLM

    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: None)
    with pytest.raises(LLMError):
        OpenRouterLLM(model="vendor/model")


def test_openrouter_request_and_reply(monkeypatch):
    import httpx

    from regulation_mapper.llm_openrouter import OpenRouterLLM

    monkeypatch.setenv("OPENROUTER_API_KEY", FAKE_KEY)
    seen = {}

    def handler(request):
        seen["auth"] = request.headers["Authorization"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={
            "model": "vendor/model",
            "choices": [{"finish_reason": "stop", "message": {"content": '{"label": "align"}'}}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 3, "cost": 0.001},
        })

    llm = OpenRouterLLM(model="vendor/model", transport=httpx.MockTransport(handler))
    assert llm.complete_json("SYS", "USER", {"type": "object"}) == {"label": "align"}
    assert seen["auth"] == f"Bearer {FAKE_KEY}"
    assert seen["body"]["temperature"] == 0.0
    assert seen["body"]["response_format"]["type"] == "json_schema"
    assert seen["body"]["messages"][0] == {"role": "system", "content": "SYS"}
    assert llm.usage_log[-1]["input_tokens"] == 5 and llm.cost_usd() == pytest.approx(0.001)
    assert FAKE_KEY not in json.dumps(llm.last_raw)   # the key is never part of what is stored


def test_openrouter_error_status_raises(monkeypatch):
    import httpx

    from regulation_mapper.llm_openrouter import OpenRouterLLM

    monkeypatch.setenv("OPENROUTER_API_KEY", FAKE_KEY)
    llm = OpenRouterLLM(model="m", transport=httpx.MockTransport(lambda r: httpx.Response(429, text="slow down")))
    with pytest.raises(LLMError):
        llm.complete_json("S", "U", {})


# ---------------------------------------------------------------------------
# RecordingLLM: cache, logs, offline mode, spending cap
# ---------------------------------------------------------------------------

class CountingClient:
    model = "claude-haiku-5-5"
    sampling = "default"

    def __init__(self):
        self.calls = 0
        self.usage_log = []
        self.last_raw = None

    def complete_json(self, system, user, schema):
        self.calls += 1
        self.usage_log.append({"model": self.model, "input_tokens": 1000, "output_tokens": 100, "stop_reason": "end_turn"})
        self.last_raw = {"id": f"msg_{self.calls}"}
        return {"answer": self.calls}


def recording(tmp_path, client, **kwargs):
    from phase_j.llm_layer import CallStore, RecordingLLM, SpendLedger

    store = CallStore(tmp_path / "cache", tmp_path / "logs")
    ledger = SpendLedger(tmp_path / "ledger.json", cap_gbp=kwargs.pop("cap_gbp", 20.0))
    return RecordingLLM("claude-haiku-5-5", "test", store, ledger, make_inner=lambda: client, **kwargs)


def test_second_identical_call_is_served_from_the_cache(tmp_path):
    client = CountingClient()
    llm = recording(tmp_path, client)
    first = llm.complete_json("S", "U", {})
    second = llm.complete_json("S", "U", {})
    assert first == second == {"answer": 1}
    assert client.calls == 1
    entry = json.loads(next((tmp_path / "cache").rglob("*.json")).read_text(encoding="utf-8"))
    for field_name in ("model", "prompt_hash", "raw_response", "usage", "timestamp", "sampling"):
        assert entry[field_name] is not None
    events = [json.loads(line)["event"] for line in (tmp_path / "logs" / "test.jsonl").read_text().splitlines()]
    assert events == ["call", "cache_hit"]


def test_repeats_are_separate_calls(tmp_path):
    client = CountingClient()
    llm = recording(tmp_path, client)
    assert llm.with_repeat(1).complete_json("S", "U", {}) != llm.with_repeat(2).complete_json("S", "U", {})
    assert client.calls == 2


def test_offline_mode_collects_instead_of_calling(tmp_path):
    from phase_j.llm_layer import MissingResponse

    client = CountingClient()
    llm = recording(tmp_path, client, offline=True)
    with pytest.raises(MissingResponse) as caught:
        llm.complete_json("S", "U", {"type": "object"})
    assert caught.value.params == {"system": "S", "user": "U", "schema": {"type": "object"}}
    assert client.calls == 0


def test_spending_cap_stops_calls(tmp_path):
    client = CountingClient()
    llm = recording(tmp_path, client, cap_gbp=0.0)
    llm.ledger.data["usd"] = 0.01
    with pytest.raises(LLMError):
        llm.complete_json("S", "U", {})
    assert client.calls == 0


def test_available_models_checks_key_names_only(monkeypatch):
    from phase_j import llm_layer

    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: None)
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE_KEY)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    models, not_tested = llm_layer.available_models()
    assert models == ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
    assert not_tested == {"openrouter": "not tested: no key"}


def test_batch_results_land_in_the_cache_at_half_price(tmp_path):
    from phase_j.llm_layer import CallStore, SpendLedger, request_key, submit_batch

    created = {}

    def message(text):
        return SimpleNamespace(model="claude-haiku-5-5", stop_reason="end_turn",
                               usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=0),
                               content=[SimpleNamespace(type="text", text=text)])

    class Batches:
        def create(self, requests):
            created["requests"] = list(requests)
            return SimpleNamespace(id="batch_1")

        def retrieve(self, batch_id):
            return SimpleNamespace(processing_status="ended")

        def results(self, batch_id):
            return [SimpleNamespace(custom_id=r["custom_id"],
                                    result=SimpleNamespace(type="succeeded", message=message('{"n": 1}')))
                    for r in created["requests"]]

    fake = AnthropicLLM.__new__(AnthropicLLM)
    fake.model, fake.effort, fake.max_tokens, fake.usage_log = "claude-haiku-5-5", "medium", 16000, []
    fake._client = SimpleNamespace(messages=SimpleNamespace(batches=Batches()))
    store = CallStore(tmp_path / "cache", tmp_path / "logs")
    ledger = SpendLedger(tmp_path / "ledger.json")
    key = request_key("claude-haiku-5-5", "S", "U", {}, 1)
    out = submit_batch("claude-haiku-5-5", "J1", [(key, {"system": "S", "user": "U", "schema": {}})],
                       store, ledger, planned_usd=0.1, state_file=tmp_path / "batches.json", client=fake)
    assert out["succeeded"] == 1
    assert created["requests"][0]["params"]["output_config"]["effort"] == "medium"
    assert store.get(key)["parsed"] == {"n": 1}
    assert ledger.data["usd"] == pytest.approx(0.05)   # 1M input tokens at half the 0.10 price
    # A second call finds everything cached and submits nothing.
    assert submit_batch("claude-haiku-5-5", "J1", [(key, {})], store, ledger, 0.1,
                        tmp_path / "batches.json", client=fake)["batch_id"] is None


# ---------------------------------------------------------------------------
# v2 reproduction: the stored Opus responses give back the stored results
# ---------------------------------------------------------------------------

class ReplayLLM:
    """Answers each call with the stored v2 response for it."""

    model = "claude-opus-5-5"

    def __init__(self, replies):
        self.replies = list(replies)

    def complete_json(self, system, user, schema):
        return self.replies.pop(0)


def test_v2_comparison_reproduces_from_its_stored_responses():
    from regulation_mapper.build import load_all_chunks
    from regulation_mapper.compare_uk import extract_principles, load_comparison, map_article, principle_passages
    from regulation_mapper.extract import load_extraction

    stored = load_comparison(ROOT / "results" / "uk_comparison.json")
    chunks = load_all_chunks(ROOT / "regulations")
    by_id = {c.chunk_id: c for c in chunks}
    requirements = {r.requirement_id: r for res in load_extraction(ROOT / "results" / "requirements.json")
                    for r in res.requirements}

    principles = extract_principles(principle_passages(chunks), ReplayLLM([{
        "status": "ok",
        "principles": [{"name": p.name, "description": p.description, "chunk_ids": p.chunk_ids, "quote": p.quote}
                       for p in stored.principles],
    }]))
    assert [asdict(p) for p in principles] == [asdict(p) for p in stored.principles]

    grounded = [p for p in principles if p.grounded]
    for article in stored.articles:
        reply = {"mappings": [
            {"requirement_id": m.requirement_id, "label": m.label, "principle_ids": m.principle_ids,
             "uk_chunk_ids": m.uk_chunk_ids, "uk_quote": m.uk_quote, "explanation": m.explanation}
            for m in article.mappings
        ]}
        again = map_article(
            article.eu_article,
            [requirements[rid] for rid in article.requirement_ids],
            grounded,
            [by_id[cid] for cid in article.uk_passage_ids],
            ReplayLLM([reply]),
        )
        assert asdict(again) == asdict(article), article.eu_article
