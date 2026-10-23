"""The Phase J LLM layer: one provider interface, a response cache, call logs and a spend ledger.

RecordingLLM wraps any client from regulation_mapper.llm.make_llm and keeps
the same one-method interface (complete_json), so the existing pipeline code
runs on it unchanged.

For every call it:
- computes a key: the SHA-256 of the provider, model, settings, prompts,
  schema and repeat number;
- returns the cached response if that key was answered before (so rerunning
  an experiment skips finished cells);
- otherwise checks the spend ledger against the cap, makes the call, and
  stores the model id, prompt hash, full response, token usage, timestamp and
  sampling setting.

Nothing here reads, prints or stores an API key. Which providers can be used
is decided only by whether their key variable NAME is set.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from regulation_mapper.llm import LLMError

from . import settings


class MissingResponse(LLMError):
    """Raised in offline mode when a response is not cached yet (used to collect batch requests)."""

    def __init__(self, key: str, params: dict):
        super().__init__(f"no cached response for {key[:12]}")
        self.key = key
        self.params = params


def provider_of(model: str) -> str:
    return "anthropic" if model.startswith("claude-") else model.split("/", 1)[0]


def available_models() -> tuple[list[str], dict[str, str]]:
    """(models that can be run, {provider: why not tested}). Checks key NAMES only."""
    from dotenv import load_dotenv

    load_dotenv()
    models, not_tested = [], {}
    if os.environ.get("ANTHROPIC_API_KEY"):
        models += list(settings.CLAUDE_MODELS)
    else:
        not_tested["anthropic"] = "not tested: no key"
    for provider, (variable, provider_models) in settings.OTHER_PROVIDERS.items():
        if not os.environ.get(variable):
            not_tested[provider] = "not tested: no key"
        elif not provider_models:
            not_tested[provider] = "not tested: key set but no model named in the preregistration"
        else:
            models += [f"{provider}/{m}" for m in provider_models]
    return models, not_tested


def request_key(model: str, system: str, user: str, schema: dict, repeat: int) -> str:
    """Hash of everything that defines one call. 64 hex characters (also a valid batch custom_id)."""
    payload = {
        "provider": provider_of(model),
        "model": model,
        "effort": settings.EFFORT,
        "max_tokens": settings.MAX_TOKENS,
        "system": system,
        "user": user,
        "schema": schema,
        "repeat": repeat,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


def prompt_hash(system: str, user: str) -> str:
    return hashlib.sha256((system + "\n\n" + user).encode("utf-8")).hexdigest()[:16]


class CallStore:
    """Cached responses (one JSON file per key) and an append-only call log per experiment."""

    def __init__(self, cache_dir: Path = settings.CACHE_DIR, log_dir: Path = settings.CALL_LOG_DIR):
        self.cache_dir = Path(cache_dir)
        self.log_dir = Path(log_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"     # two-level folders keep directories small

    def get(self, key: str) -> dict | None:
        path = self._path(key)
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    def put(self, entry: dict) -> None:
        path = self._path(entry["key"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(entry, indent=1, ensure_ascii=False), encoding="utf-8")

    _lock = threading.Lock()   # parallel calls append to the same log

    def log(self, experiment: str, event: dict) -> None:
        with self._lock, (self.log_dir / f"{experiment}.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")


def call_cost_usd(model: str, input_tokens: int, output_tokens: int, batch: bool) -> float:
    input_price, output_price = settings.PRICES_USD_PER_MTOK.get(
        model, settings.PRICES_USD_PER_MTOK[settings.REFERENCE_MODEL]   # unknown model: priced as Opus
    )
    factor = settings.BATCH_DISCOUNT if batch else 1.0
    return (input_tokens * input_price + output_tokens * output_price) * factor / 1e6


class SpendLedger:
    """Running total of what Phase J has spent, kept in a file so it survives restarts."""

    def __init__(self, path: Path = settings.RESULTS_DIR / "spend_ledger.json", cap_gbp: float = settings.COST_CAP_GBP):
        self.path = Path(path)
        self.cap_gbp = cap_gbp
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {"usd": 0.0, "by": {}}
        self._lock = threading.Lock()   # parallel calls update the same ledger

    @property
    def spent_gbp(self) -> float:
        return self.data["usd"] * settings.GBP_PER_USD

    def provider_usd(self, provider: str) -> float:
        return sum(v for k, v in self.data["by"].items() if provider_of(k.split("|", 1)[1]) == provider)

    def check(self, planned_usd: float = 0.0, provider: str = "anthropic") -> None:
        if provider == "openrouter" and self.provider_usd("openrouter") + planned_usd > settings.OPENROUTER_CAP_USD:
            raise LLMError(
                f"OpenRouter cap: ${self.provider_usd('openrouter'):.2f} spent, cap ${settings.OPENROUTER_CAP_USD:.2f}."
            )
        if self.spent_gbp + planned_usd * settings.GBP_PER_USD > self.cap_gbp:
            raise LLMError(
                f"Phase J cost cap: {self.spent_gbp:.2f} GBP spent, {planned_usd * settings.GBP_PER_USD:.2f} GBP "
                f"planned, cap {self.cap_gbp:.2f} GBP."
            )

    def add(self, experiment: str, model: str, usd: float) -> None:
        with self._lock:
            self.data["usd"] += usd
            key = f"{experiment}|{model}"
            self.data["by"][key] = self.data["by"].get(key, 0.0) + usd
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")


@dataclass
class RecordingLLM:
    """Wraps a real client; caches, logs and budgets every call."""

    model: str
    experiment: str
    store: CallStore
    ledger: SpendLedger
    make_inner: Callable[[], object] | None = None   # builds the real client only when a call is needed
    repeat: int = 0
    offline: bool = False                              # True: never call; raise MissingResponse on a miss

    def __post_init__(self):
        self._inner = None
        self.usage_log: list[dict] = []
        self.provider = provider_of(self.model)

    def with_repeat(self, repeat: int) -> "RecordingLLM":
        copy = RecordingLLM(self.model, self.experiment, self.store, self.ledger, self.make_inner, repeat, self.offline)
        copy._inner = self._inner
        return copy

    def inner(self):
        if self._inner is None:
            if self.make_inner is None:
                from regulation_mapper.llm import make_llm

                if self.provider == "openrouter":
                    model_id = self.model.removeprefix("openrouter/")
                    temperature = None if model_id in settings.NO_TEMPERATURE else settings.TEMPERATURE_WHERE_SUPPORTED
                    self._inner = make_llm(self.model, max_tokens=settings.MAX_TOKENS, temperature=temperature)
                else:
                    self._inner = make_llm(self.model, effort=settings.EFFORT, max_tokens=settings.MAX_TOKENS)
            else:
                self._inner = self.make_inner()
        return self._inner

    def cost_usd(self) -> float:
        return sum(call.get("usd", 0.0) for call in self.usage_log)

    def complete_json(self, system: str, user: str, schema: dict) -> dict:
        key = request_key(self.model, system, user, schema, self.repeat)
        cached = self.store.get(key)
        if cached is not None and cached.get("parsed") is not None:
            self.store.log(self.experiment, {"event": "cache_hit", "key": key, "model": self.model,
                                             "repeat": self.repeat, "timestamp": _now()})
            self.usage_log.append({**cached["usage"], "usd": 0.0, "cached": True})
            return cached["parsed"]
        if self.offline:
            raise MissingResponse(key, {"system": system, "user": user, "schema": schema})

        self.ledger.check(provider=self.provider)
        client = self.inner()
        started = time.perf_counter()
        calls_before = len(getattr(client, "usage_log", []))
        try:
            parsed = client.complete_json(system, user, schema)
        except LLMError as error:
            self.store.log(self.experiment, {"event": "error", "key": key, "model": self.model,
                                             "repeat": self.repeat, "error": str(error), "timestamp": _now()})
            # Only a reply that came back (refused or cut off) is billed, and it is the newest usage entry.
            usage = client.usage_log[-1] if len(getattr(client, "usage_log", [])) > calls_before else None
            if usage:
                self.ledger.add(self.experiment, self.model,
                                call_cost_usd(self.model, usage["input_tokens"], usage["output_tokens"], False))
            raise
        elapsed = time.perf_counter() - started
        usage = dict(client.usage_log[-1])
        usd = usage.get("cost_usd") or call_cost_usd(self.model, usage["input_tokens"], usage["output_tokens"], False)
        entry = {
            "key": key,
            "experiment": self.experiment,
            "provider": self.provider,
            "model": self.model,
            "model_reported": usage.get("model"),
            "repeat": self.repeat,
            "prompt_hash": prompt_hash(system, user),
            "sampling": getattr(client, "sampling", "unknown"),
            "batch": False,
            "timestamp": _now(),
            "seconds": round(elapsed, 2),
            "usage": usage,
            "usd": usd,
            "raw_response": getattr(client, "last_raw", None),
            "parsed": parsed,
        }
        self.store.put(entry)
        self.ledger.add(self.experiment, self.model, usd)
        self.store.log(self.experiment, {k: entry[k] for k in ("key", "model", "repeat", "prompt_hash", "timestamp",
                                                               "seconds", "usage", "usd", "sampling")}
                       | {"event": "call"})
        self.usage_log.append({**usage, "usd": usd, "cached": False})
        return parsed


class RepeatCountingLLM(RecordingLLM):
    """A RecordingLLM whose k-th identical call (same prompts and schema) is repeat k.

    The existing evaluation code runs a step several times with one client
    (for example evaluate_risk_classifier(..., n_runs=3)). Counting repeats
    per prompt makes each run a separate cached call, and a rerun in the same
    order finds the same cache entries.
    """

    def __post_init__(self):
        super().__post_init__()
        self._seen: dict[str, int] = {}

    def complete_json(self, system: str, user: str, schema: dict) -> dict:
        base = request_key(self.model, system, user, schema, 0)
        self._seen[base] = self._seen.get(base, 0) + 1
        self.repeat = self._seen[base]
        return super().complete_json(system, user, schema)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Message Batches (Anthropic): half price, results written into the same cache
# ---------------------------------------------------------------------------

def submit_batch(
    model: str,
    experiment: str,
    requests: list[tuple[str, dict]],
    store: CallStore,
    ledger: SpendLedger,
    planned_usd: float,
    state_file: Path = settings.RESULTS_DIR / "batches.json",
    poll_seconds: int = 60,
    client=None,
) -> dict:
    """Send (key, {"system","user","schema"}) requests as one message batch and cache the results.

    Resumable: the batch id is saved before waiting, so a rerun after an
    interruption collects the same batch instead of paying for it twice.
    Returns {"succeeded": n, "failed": n, "batch_id": id}.
    """
    from regulation_mapper.llm import AnthropicLLM, make_llm

    pending = [(key, params) for key, params in requests if store.get(key) is None]
    if not pending:
        return {"succeeded": 0, "failed": 0, "batch_id": None}
    llm = client or make_llm(model, effort=settings.EFFORT, max_tokens=settings.MAX_TOKENS)
    if not isinstance(llm, AnthropicLLM) and client is None:
        raise LLMError("Message batches are only used for Anthropic models.")
    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    batch_key = hashlib.sha256("".join(sorted(k for k, _ in pending)).encode()).hexdigest()[:16]
    batch_id = state.get(batch_key)
    if batch_id is None:
        ledger.check(planned_usd)
        batch = llm._client.messages.batches.create(requests=[
            {"custom_id": key, "params": llm.request_params(p["system"], p["user"], p["schema"])}
            for key, p in pending
        ])
        batch_id = batch.id
        state[batch_key] = batch_id
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
        store.log(experiment, {"event": "batch_submitted", "batch_id": batch_id, "model": model,
                               "n_requests": len(pending), "timestamp": _now()})
    while llm._client.messages.batches.retrieve(batch_id).processing_status != "ended":
        time.sleep(poll_seconds)

    by_key = dict(pending)
    succeeded = failed = 0
    for item in llm._client.messages.batches.results(batch_id):
        key = item.custom_id
        if key not in by_key:
            continue
        if item.result.type != "succeeded":
            failed += 1
            store.log(experiment, {"event": "batch_error", "key": key, "type": item.result.type, "timestamp": _now()})
            continue
        message = item.result.message
        try:
            parsed = llm.parse_response(message)
        except LLMError as error:
            failed += 1
            store.log(experiment, {"event": "batch_error", "key": key, "error": str(error), "timestamp": _now()})
            ledger.add(experiment, model, call_cost_usd(model, message.usage.input_tokens, message.usage.output_tokens, True))
            continue
        usage = dict(llm.usage_log[-1])
        usd = call_cost_usd(model, usage["input_tokens"], usage["output_tokens"], True)
        params = by_key[key]
        store.put({
            "key": key, "experiment": experiment, "provider": "anthropic", "model": model,
            "model_reported": usage.get("model"), "repeat": None,
            "prompt_hash": prompt_hash(params["system"], params["user"]), "sampling": llm.sampling,
            "batch": True, "batch_id": batch_id, "timestamp": _now(), "seconds": None,
            "usage": usage, "usd": usd, "raw_response": llm.last_raw, "parsed": parsed,
        })
        ledger.add(experiment, model, usd)
        succeeded += 1
    store.log(experiment, {"event": "batch_collected", "batch_id": batch_id, "succeeded": succeeded,
                           "failed": failed, "timestamp": _now()})
    return {"succeeded": succeeded, "failed": failed, "batch_id": batch_id}
