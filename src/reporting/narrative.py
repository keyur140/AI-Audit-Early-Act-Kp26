"""The prose sentences of the report ("narrative").

Rule: numbers are inserted by code, never written by the LLM.

How that is enforced. Sentences are written with PLACEHOLDERS instead of
numbers. A placeholder names a result and one of its fields:

    {{random_forest:ACC-01-macro_f1.value}}

Code replaces each placeholder with the number from the results file followed
by the result id as a citation:

    0.675 [random_forest:ACC-01-macro_f1]

Two ways to produce the sentences:

    template_narrative   fixed sentence patterns, no LLM (the default)
    llm_narrative        the LLM writes the sentences, using placeholders

For LLM output, every sentence is checked before it is used. A sentence is
dropped if it contains a digit outside a placeholder, has no placeholder (so no
citation), or uses a placeholder that does not exist. The count of dropped
sentences is reported.
"""

from __future__ import annotations

import re

from regulation_mapper.llm import LLMClient

# The fields of a result a placeholder may refer to.
PLACEHOLDER_FIELDS = ("value", "threshold", "ci_low", "ci_high", "status")
PLACEHOLDER = re.compile(r"\{\{([^{}]+?)\.(\w+)\}\}")


def format_number(value) -> str:
    """Three decimals, or "n/a" when there is no number."""
    return "n/a" if value is None else f"{value:.3f}"


NOT_MEASURABLE = "not measurable"


def value_text(entry: dict) -> str:
    """How a result's value is shown: a number, "not measurable", or "n/a"."""
    if entry["value"] is None and entry["evidence"].get("measurable") is False:
        return NOT_MEASURABLE
    return format_number(entry["value"])


def field_text(entry: dict, field_name: str) -> str:
    """The text a placeholder is replaced with (without the citation)."""
    if field_name == "status":
        return entry["status"]
    if field_name in ("ci_low", "ci_high"):
        return format_number(entry["evidence"].get(field_name))
    return format_number(entry[field_name])


def fill_placeholders(sentence: str, results_by_id: dict[str, dict]) -> str | None:
    """Replace every placeholder with "<number> [result_id]".

    Returns None if any placeholder is unknown, so the caller can drop the sentence.
    """
    unknown = False

    def replace(match: re.Match) -> str:
        nonlocal unknown   # lets this inner function change the outer variable
        result_id, field_name = match.group(1), match.group(2)
        entry = results_by_id.get(result_id)
        if entry is None or field_name not in PLACEHOLDER_FIELDS:
            unknown = True
            return ""
        return f"{field_text(entry, field_name)} [{result_id}]"

    filled = PLACEHOLDER.sub(replace, sentence)
    return None if unknown else filled


def template_sentence(entry: dict) -> str:
    """One fixed-pattern sentence for a check result, written with placeholders."""
    rid = entry["result_id"]
    name = entry["name"]
    if entry["value"] is None:
        return f"{name} was not measurable; status {{{{{rid}.status}}}}."
    sentence = f"{name}: measured {{{{{rid}.value}}}}"
    if entry["threshold"] is not None:
        sentence += f" against a heuristic threshold of {{{{{rid}.threshold}}}}"
    if entry["evidence"].get("ci_low") is not None:
        sentence += (
            f", with an interval from {{{{{rid}.ci_low}}}} to {{{{{rid}.ci_high}}}}"
        )
    return sentence + f"; status {{{{{rid}.status}}}}."


def template_narrative(entries: list[dict], results_by_id: dict[str, dict]) -> list[str]:
    """Deterministic sentences for a list of results, with numbers filled in."""
    return [fill_placeholders(template_sentence(entry), results_by_id) for entry in entries]


# ---------------------------------------------------------------------------
# Optional LLM narrative
# ---------------------------------------------------------------------------

LLM_SYSTEM_PROMPT = """You write short, neutral findings for a technical audit report.

You will be given check results. Each has a result_id, a name, a status and notes.
Numbers are NOT shown to you. To mention a number, write a placeholder:

    {{RESULT_ID.value}}  {{RESULT_ID.threshold}}  {{RESULT_ID.ci_low}}  {{RESULT_ID.ci_high}}  {{RESULT_ID.status}}

using the exact result_id you were given. Software replaces each placeholder with the real number.

Rules:
1. Never write a digit yourself. No numbers, percentages, dates or article numbers.
2. Every sentence must contain at least one placeholder, so every claim is tied to a result.
3. Describe only what the results show. Thresholds are heuristics, not legal limits.
   Do not say that any law or requirement is met, breached, complied with or violated.
4. Use only the results provided. If they are not enough to say something, say nothing.
5. Write two to four sentences in total. Plain words, no headings, no lists.
"""

LLM_SCHEMA = {
    "type": "object",
    "properties": {"sentences": {"type": "array", "items": {"type": "string"}}},
    "required": ["sentences"],
    "additionalProperties": False,
}


def check_llm_sentence(sentence: str, allowed_ids: set[str]) -> str | None:
    """Return a reason to reject the sentence, or None if it is acceptable."""
    placeholders = PLACEHOLDER.findall(sentence)
    if not placeholders:
        return "no placeholder, so the claim cites no result"
    for result_id, field_name in placeholders:
        if result_id not in allowed_ids or field_name not in PLACEHOLDER_FIELDS:
            return f"unknown placeholder {result_id}.{field_name}"
    # Remove the placeholders, then look for any digit the model wrote itself.
    if re.search(r"\d", PLACEHOLDER.sub("", sentence)):
        return "contains a number written by the model"
    return None


def llm_narrative(
    entries: list[dict], results_by_id: dict[str, dict], llm: LLMClient
) -> tuple[list[str], list[dict]]:
    """Ask the LLM for sentences about `entries`.

    Returns (accepted sentences with numbers filled in, rejected sentences with reasons).
    """
    lines = []
    for entry in entries:
        lines.append(
            f"result_id: {entry['result_id']}\n"
            f"name: {entry['name']}\n"
            f"metric: {entry['metric']}\n"
            f"status: {entry['status']}\n"
            f"has_interval: {entry['evidence'].get('ci_low') is not None}\n"
            # Notes can contain digits; the model is told not to copy any.
            f"notes: {entry['notes']}"
        )
    reply = llm.complete_json(LLM_SYSTEM_PROMPT, "\n\n".join(lines), LLM_SCHEMA)

    allowed = {entry["result_id"] for entry in entries}
    accepted, rejected = [], []
    for sentence in reply.get("sentences", []):
        reason = check_llm_sentence(sentence, allowed)
        if reason is None:
            accepted.append(fill_placeholders(sentence, results_by_id))
        else:
            rejected.append({"sentence": sentence, "reason": reason})
    return accepted, rejected
