"""The LLM client: one small interface, one real implementation (Claude).

The rest of the code depends only on the LLMClient interface, which has a
single method. That keeps LLM calls in one place, and lets the tests use a fake
client with canned answers, so they need no API key and cost nothing.

The API key is read from the environment. Put it in a file named `.env` in the
project root (the file is git-ignored):

    ANTHROPIC_API_KEY=sk-ant-...

Never paste the key into code or a notebook.

Notes on reproducibility for the dissertation:
- Current Claude models do not accept a `temperature` setting, so output cannot
  be pinned to be identical across runs. Phase 5 therefore runs each pipeline
  several times and reports the variation.
- Every call records the model name and token counts in `usage_log`.
- Automatic fallback to a different model is deliberately NOT enabled: results
  from two models must not be mixed silently. A refusal raises LLMError.
"""

from __future__ import annotations

import json
from typing import Protocol

DEFAULT_MODEL = "claude-opus-5-5"

# List prices in US dollars per million tokens (input, output), from the
# Anthropic price list in October 2026. Used only to estimate spending and to
# enforce a spending cap; check current prices before quoting them.
PRICES_PER_MILLION = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


class LLMError(RuntimeError):
    """Raised when the LLM call fails or returns something unusable."""


# A Protocol is a structural interface: any class with this method fits.
class LLMClient(Protocol):
    model: str

    def complete_json(self, system: str, user: str, schema: dict) -> dict:
        """Send one prompt and return the reply parsed as JSON matching `schema`."""
        ...


class AnthropicLLM:
    """LLMClient backed by the Anthropic API (official `anthropic` SDK)."""

    provider = "anthropic"
    # Recorded with every call: current Claude models do not accept `temperature`.
    sampling = "provider default (temperature not supported by current Claude models)"

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        effort: str = "medium",
        max_tokens: int = 16000,
        max_cost_usd: float | None = None,
    ):
        # Imported here so the package can be used (and tested) without these installed.
        import anthropic
        from dotenv import load_dotenv

        load_dotenv()   # copies the variables from .env into the environment
        self.model = model
        self.effort = effort
        self.max_tokens = max_tokens
        self._anthropic = anthropic
        self._client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from the environment
        self.usage_log: list[dict] = []        # one entry per call, for the methodology chapter
        # Stop making calls once the estimated spend reaches this many dollars.
        self.max_cost_usd = max_cost_usd
        # The full response of the last call, as plain JSON, for call logs.
        self.last_raw: dict | None = None

    def request_params(self, system: str, user: str, schema: dict) -> dict:
        """The exact parameters of one Messages API request.

        Used for normal calls and for message batches, so both send the same request.
        """
        return {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "output_config": {
                # How much reasoning effort the model spends: low | medium | high | xhigh | max.
                "effort": self.effort,
                # Structured output: the reply is guaranteed to be JSON matching the schema.
                "format": {"type": "json_schema", "schema": schema},
            },
        }

    def cost_usd(self) -> float:
        """Estimated spend so far, from the token counts and PRICES_PER_MILLION."""
        total = 0.0
        for call in self.usage_log:
            input_price, output_price = PRICES_PER_MILLION.get(call["model"], PRICES_PER_MILLION[DEFAULT_MODEL])
            total += call["input_tokens"] * input_price / 1e6 + call["output_tokens"] * output_price / 1e6
        return total

    def complete_json(self, system: str, user: str, schema: dict) -> dict:
        anthropic = self._anthropic
        if self.max_cost_usd is not None and self.cost_usd() >= self.max_cost_usd:
            raise LLMError(
                f"Spending cap reached: about ${self.cost_usd():.2f} of ${self.max_cost_usd:.2f} used."
            )
        try:
            response = self._client.messages.create(**self.request_params(system, user, schema))
        # Most specific errors first, so each gets a useful message.
        except anthropic.AuthenticationError as error:
            raise LLMError(
                "The API key was rejected. Check ANTHROPIC_API_KEY in your .env file."
            ) from error
        except anthropic.RateLimitError as error:
            raise LLMError("Rate limit reached. Wait a minute and run again.") from error
        except anthropic.APIStatusError as error:
            raise LLMError(f"API error {error.status_code}: {error.message}") from error
        except anthropic.APIConnectionError as error:
            raise LLMError("Could not reach the API. Check the internet connection.") from error
        except TypeError as error:
            # The SDK raises this when no credentials are found at all.
            raise LLMError(
                "No API key found. Create a .env file with ANTHROPIC_API_KEY=..."
            ) from error
        return self.parse_response(response)

    def parse_response(self, response) -> dict:
        """Record usage, check the stop reason and return the JSON reply.

        Separate from complete_json so a message batch result goes through the same checks.
        """
        # model_dump turns the SDK object into plain JSON types (a no-op for test fakes without it).
        self.last_raw = response.model_dump(mode="json") if hasattr(response, "model_dump") else None
        self.usage_log.append(
            {
                "model": response.model,
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "stop_reason": response.stop_reason,
            }
        )

        if response.stop_reason == "refusal":
            raise LLMError("The model declined to answer this request.")
        if response.stop_reason == "max_tokens":
            raise LLMError("The reply was cut off. Increase max_tokens.")

        # The reply is a list of blocks (thinking, text, ...). The JSON is in the text block.
        text = next((block.text for block in response.content if block.type == "text"), None)
        if text is None:
            raise LLMError("The reply contained no text block.")
        try:
            return json.loads(text)
        except json.JSONDecodeError as error:
            raise LLMError("The reply was not valid JSON.") from error


def make_llm(model: str = DEFAULT_MODEL, **settings) -> LLMClient:
    """The client for one model id, chosen by provider.

    "claude-..."          the Anthropic API (AnthropicLLM)
    "openrouter/<id>"     OpenRouter (regulation_mapper.llm_openrouter), only if
                          OPENROUTER_API_KEY is set in the environment

    There is no fallback: an unknown model id raises LLMError.
    """
    if model.startswith("claude-"):
        return AnthropicLLM(model=model, **settings)
    if model.startswith("openrouter/"):
        from .llm_openrouter import OpenRouterLLM

        return OpenRouterLLM(model=model.removeprefix("openrouter/"), **settings)
    raise LLMError(f"No provider for model {model!r}.")


def format_passages(chunks) -> str:
    """Lay retrieved chunks out for a prompt, each labelled with its chunk id.

    The model is told to cite these ids, and the code later checks that every
    cited id is one of the ids shown here.
    """
    blocks = []
    for chunk in chunks:
        blocks.append(
            f'<passage chunk_id="{chunk.chunk_id}">\n{chunk.text_for_embedding()}\n</passage>'
        )
    return "\n\n".join(blocks)


def normalise_for_matching(text: str) -> str:
    """Lower-case and strip everything except letters and digits.

    Used to test whether a quote really occurs in a passage, while ignoring
    differences in spacing, line breaks, punctuation and quote-mark style.
    """
    return "".join(character for character in text.lower() if character.isalnum())


# A quote shorter than this (counting letters and digits only) is too short to
# show which part of a passage a claim rests on, so it is not accepted as evidence.
MIN_QUOTE_CHARS = 20

# The two ways a quote can fail. They are kept apart because only the first is
# a hallucination: a short quote may be perfectly genuine.
QUOTE_NOT_FOUND = "source_quote does not occur in the cited passages"
QUOTE_TOO_SHORT = "source_quote too short to verify"


def quote_problem(quote: str, chunks) -> str | None:
    """Why the quote fails as evidence, or None if it is acceptable."""
    needle = normalise_for_matching(quote)
    if not any(needle in normalise_for_matching(chunk.text) for chunk in chunks):
        return QUOTE_NOT_FOUND
    if len(needle) < MIN_QUOTE_CHARS:
        return QUOTE_TOO_SHORT
    return None


def quote_is_in_chunks(quote: str, chunks) -> bool:
    """True if `quote` occurs word for word in a chunk and is long enough to count."""
    return quote_problem(quote, chunks) is None
