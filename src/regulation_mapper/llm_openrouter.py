"""LLMClient for OpenRouter, so the pipeline can run on models from other providers.

Used only when OPENROUTER_API_KEY is set in the environment (put it in .env,
which is git-ignored). The key is read from the environment and sent only in
the Authorization header; it is never logged or stored.

OpenRouter accepts the OpenAI-style chat request over plain HTTP. The reply
is asked for as JSON matching the schema ("json_schema" response format).
Not every model on OpenRouter supports that; a model that ignores it and
returns invalid JSON raises LLMError, so a failure is never silent. There is
no automatic fallback to another model.

Unlike current Claude models, these APIs accept `temperature`, so it is set
(settings.TEMPERATURE_WHERE_SUPPORTED in Phase J) and recorded with each call.
"""

from __future__ import annotations

import json
import os

from .llm import LLMError

API_URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_VARIABLE = "OPENROUTER_API_KEY"


class OpenRouterLLM:
    provider = "openrouter"

    def __init__(
        self,
        model: str,
        temperature: float | None = 0.0,   # None: not sent (for models that do not accept it)
        max_tokens: int = 16000,
        max_cost_usd: float | None = None,
        effort: str | None = None,        # accepted for a common signature; not sent
        transport=None,                    # an httpx transport, used by the tests
    ):
        import httpx
        from dotenv import load_dotenv

        load_dotenv()
        if not os.environ.get(KEY_VARIABLE):
            raise LLMError(f"{KEY_VARIABLE} is not set, so OpenRouter models cannot be used.")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_cost_usd = max_cost_usd
        self.sampling = "provider default (temperature not supported)" if temperature is None else f"temperature {temperature}"
        self.usage_log: list[dict] = []
        self.last_raw: dict | None = None
        self._client = httpx.Client(timeout=600, transport=transport)

    def request_params(self, system: str, user: str, schema: dict) -> dict:
        params = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "output", "strict": True, "schema": schema},
            },
            # Route only to hosts that support every parameter sent (so the JSON format is enforced).
            "provider": {"require_parameters": True},
        }
        if self.temperature is not None:
            params["temperature"] = self.temperature
        return params

    def cost_usd(self) -> float:
        # OpenRouter reports the charged cost per call when asked; without it, 0 is not assumed.
        return sum(call.get("cost_usd", 0.0) for call in self.usage_log)

    def complete_json(self, system: str, user: str, schema: dict) -> dict:
        if self.max_cost_usd is not None and self.cost_usd() >= self.max_cost_usd:
            raise LLMError(f"Spending cap reached: about ${self.cost_usd():.2f} of ${self.max_cost_usd:.2f} used.")
        params = self.request_params(system, user, schema)
        params["usage"] = {"include": True}   # ask OpenRouter to report the cost of the call
        try:
            response = self._client.post(
                API_URL,
                headers={"Authorization": f"Bearer {os.environ[KEY_VARIABLE]}"},
                json=params,
            )
        except Exception as error:   # network failures of any kind
            raise LLMError("Could not reach OpenRouter. Check the internet connection.") from error
        if response.status_code != 200:
            raise LLMError(f"OpenRouter error {response.status_code}: {response.text[:300]}")
        data = response.json()
        self.last_raw = data
        usage = data.get("usage") or {}
        choice = (data.get("choices") or [{}])[0]
        self.usage_log.append({
            "model": data.get("model", self.model),
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "stop_reason": choice.get("finish_reason"),
            "cost_usd": float(usage.get("cost") or 0.0),
        })
        if choice.get("finish_reason") == "length":
            raise LLMError("The reply was cut off. Increase max_tokens.")
        text = (choice.get("message") or {}).get("content")
        if not text:
            raise LLMError("The reply contained no text.")
        try:
            return json.loads(text)
        except json.JSONDecodeError as error:
            raise LLMError("The reply was not valid JSON.") from error
