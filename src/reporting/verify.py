"""Automatic verification of a generated report.

The verifier reads the finished Markdown and checks it against the results
file and the downloaded chunks. It does not trust the generator: it re-derives
everything from the report text.

Checks:
    1. Every citation [id] refers to an existing result, chunk or requirement.
    2. Every results-table row shows the same value, interval, threshold and
       status as the results file.
    3. Every summary-table row shows counts that match a recount.
    4. Every "number [result_id]" pair in the text shows a number that the
       named result really has.
    5. Every blockquote is followed by a Source line, and its text is
       identical to the cited chunk (so regulation text cannot be altered).
    6. Inside narrative zones: every sentence cites a result, and no free-
       standing number appears that is not part of a verified pair.
    7. Every extracted-requirement bullet matches the requirements file.

`verify_report` returns a dict with "ok" (True when there are no errors),
the list of errors, and counts of what was checked.
"""

from __future__ import annotations

import re

from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import ExtractionResult

from .narrative import format_number, value_text
from .report import NARRATIVE_END, NARRATIVE_START

# A citation: [scope:CHECK-ID], [source:part:part] or [REQ-10-03].
CITATION = re.compile(r"\[((?:[A-Za-z0-9_\-]+:[^\]\s]+)|(?:(?:REQ|UKP)-[^\]\s]+))\]")
# A quoted line in the EU-UK comparison:  - EU quote: "..." [chunk_id]
COMPARISON_QUOTE = re.compile(r'^  - (EU|UK) quote: "(.*)" \[([^\]\s]+)\]$')
# "0.129 [result_id]" or "pass [result_id]": a rendered placeholder.
NUMBER_PAIR = re.compile(r"(-?\d+\.\d+|n/a|pass|fail|needs_review) \[([^\]\s]+)\]")
# A free-standing number: digits not glued to a letter or underscore (so "macro_f1" is ignored).
FREE_NUMBER = re.compile(r"(?<![A-Za-z_\d.])-?\d+(?:\.\d+)?(?![A-Za-z_\d])")


def _numbers_of(entry: dict) -> set[str]:
    """Every string a placeholder for this result may legitimately render as."""
    evidence = entry["evidence"]
    return {
        format_number(entry["value"]),
        value_text(entry),
        format_number(entry["threshold"]),
        format_number(evidence.get("ci_low")),
        format_number(evidence.get("ci_high")),
        entry["status"],
    }


def _cells(row: str) -> list[str]:
    """Split a Markdown table row into its cell texts."""
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def _letters_and_digits(text: str) -> str:
    return "".join(character for character in text.lower() if character.isalnum())


def verify_report(
    markdown: str,
    audit_output: dict,
    chunks: list[Chunk],
    extraction: list[ExtractionResult] | None = None,
    uk_comparison=None,
    applicability: dict | None = None,
) -> dict:
    results = {entry["result_id"]: entry for entry in audit_output["results"]}
    chunks_by_id = {chunk.chunk_id: chunk for chunk in chunks}
    requirements = {
        r.requirement_id: r for result in (extraction or []) for r in result.requirements
    }
    scopes = {entry["scope"] for entry in audit_output["results"]}
    principles = {p.principle_id: p for p in (uk_comparison.principles if uk_comparison else [])}
    mappings = {
        m.requirement_id: m for a in (uk_comparison.articles if uk_comparison else []) for m in a.mappings
    }
    comparison_by_article = {
        f"Article {a.eu_article}": a for a in (uk_comparison.articles if uk_comparison else [])
    }

    errors: list[str] = []
    counts = {
        "citations": 0,
        "table_rows": 0,
        "summary_rows": 0,
        "number_pairs": 0,
        "quotes": 0,
        "narrative_sentences": 0,
        "requirement_lines": 0,
        "comparison_quotes": 0,
        "comparison_rows": 0,
        "summary_counts": 0,
    }
    lines = markdown.splitlines()

    # --- 1. Every citation exists ---
    for identifier in CITATION.findall(markdown):
        counts["citations"] += 1
        if (
            identifier not in results
            and identifier not in chunks_by_id
            and identifier not in requirements
            and identifier not in principles
        ):
            errors.append(f"citation [{identifier}] does not exist")

    # --- 2 and 3. Table rows ---
    for line in lines:
        if not line.startswith("|"):
            continue
        cells = _cells(line)
        first = CITATION.fullmatch(cells[0])
        if first and first.group(1) in results:
            counts["table_rows"] += 1
            entry = results[first.group(1)]
            low, high = entry["evidence"].get("ci_low"), entry["evidence"].get("ci_high")
            expected = [
                entry["name"],
                value_text(entry),
                f"{format_number(low)} to {format_number(high)}" if low is not None else "n/a",
                format_number(entry["threshold"]),
                entry["status"],
            ]
            if cells[1:] != expected:
                errors.append(
                    f"table row for [{entry['result_id']}] shows {cells[1:]} but the results file gives {expected}"
                )
        elif cells[0] in scopes and len(cells) == 5:
            counts["summary_rows"] += 1
            statuses = [e["status"] for e in audit_output["results"] if e["scope"] == cells[0]]
            expected = [
                str(statuses.count("pass")),
                str(statuses.count("fail")),
                str(statuses.count("needs_review")),
                str(len(statuses)),
            ]
            if cells[1:] != expected:
                errors.append(f"summary row for {cells[0]} shows {cells[1:]} but a recount gives {expected}")

    # --- 4. Number pairs anywhere in the text ---
    for line in lines:
        if line.startswith("|"):
            continue
        for shown, identifier in NUMBER_PAIR.findall(line):
            if identifier not in results:
                continue   # a citation of a chunk after an ordinary word; covered by check 1
            counts["number_pairs"] += 1
            if shown not in _numbers_of(results[identifier]):
                errors.append(f"'{shown} [{identifier}]' does not match any number of that result")

    # --- 5. Blockquotes are verbatim chunk text with a Source line ---
    index = 0
    while index < len(lines):
        if not lines[index].startswith(">"):
            index += 1
            continue
        quoted = []
        while index < len(lines) and lines[index].startswith(">"):
            quoted.append(lines[index][1:].strip())   # drop the ">" marker
            index += 1
        # Skip blank lines, then expect the Source line.
        while index < len(lines) and not lines[index].strip():
            index += 1
        source_line = lines[index] if index < len(lines) else ""
        counts["quotes"] += 1
        cited = CITATION.findall(source_line)
        if not source_line.startswith("Source:") or len(cited) != 1:
            errors.append(f"quote starting '{quoted[0][:40]}' has no Source line with one chunk id")
            continue
        chunk = chunks_by_id.get(cited[0])
        if chunk is None:
            continue   # already reported by check 1
        if quoted != [line.strip() for line in chunk.text.splitlines()]:
            errors.append(f"quote cited as [{chunk.chunk_id}] differs from the downloaded text")
        if source_line != f"Source: {chunk.citation()} [{chunk.chunk_id}]":
            errors.append(f"Source label for [{chunk.chunk_id}] does not match the chunk's metadata")

    # --- 6. Narrative zones ---
    in_zone = False
    for line in lines:
        if line.strip() == NARRATIVE_START:
            in_zone = True
            continue
        if line.strip() == NARRATIVE_END:
            in_zone = False
            continue
        if not in_zone or not line.strip():
            continue
        counts["narrative_sentences"] += 1
        if not any(identifier in results for identifier in CITATION.findall(line)):
            errors.append(f"narrative sentence cites no result: '{line[:60]}'")
        # Remove verified pairs and remaining citations, then look for stray numbers.
        remainder = CITATION.sub("", NUMBER_PAIR.sub("", line))
        stray = FREE_NUMBER.findall(remainder)
        if stray:
            errors.append(f"narrative sentence contains unverified number(s) {stray}: '{line[:60]}'")

    # --- 7. Extracted-requirement bullets ---
    for line in lines:
        match = re.match(r"- \[(REQ-[^\]\s]+)\] \((automatic|semi_automatic|human)\) (.*)$", line)
        if not match:
            continue
        counts["requirement_lines"] += 1
        requirement = requirements.get(match.group(1))
        if requirement is None:
            continue   # already reported by check 1
        expected = (
            f"{requirement.text} " + " ".join(f"[{cid}]" for cid in requirement.chunk_ids)
        ).strip()
        if match.group(2) != requirement.testability or match.group(3).strip() != expected:
            errors.append(f"requirement line [{requirement.requirement_id}] differs from the requirements file")
        if not requirement.grounded:
            errors.append(f"requirement [{requirement.requirement_id}] failed the grounding check and must not be reported")

    # --- 9. Executive summary counts match a recount ---
    from reporting.report import SUMMARY_LABELS, summary_counts

    expected_counts = summary_counts(audit_output, extraction, applicability or {})
    for line in lines:
        if not line.startswith("| "):
            continue
        cells = _cells(line)
        if len(cells) == 2 and cells[0] in SUMMARY_LABELS:
            counts["summary_counts"] += 1
            if cells[1] != str(expected_counts[cells[0]]):
                errors.append(
                    f"summary count '{cells[0]}' shows {cells[1]} but a recount gives {expected_counts[cells[0]]}"
                )

    # --- 8. EU-UK comparison: quotes are verbatim, counts match, only grounded items ---
    from reporting.report import comparison_counts   # imported here to avoid a circular import

    for line in lines:
        match = COMPARISON_QUOTE.match(line)
        if match:
            counts["comparison_quotes"] += 1
            chunk = chunks_by_id.get(match.group(3))
            if chunk is None:
                continue   # reported by check 1
            if _letters_and_digits(match.group(2)) not in _letters_and_digits(chunk.text):
                errors.append(f"{match.group(1)} quote cited as [{chunk.chunk_id}] is not in that passage")
        bullet = re.match(r"- \[((?:REQ|UKP)-[^\]\s]+)\] \((align|differ|no counterpart)\)", line)
        if bullet and bullet.group(1) in mappings and not mappings[bullet.group(1)].grounded:
            errors.append(f"mapping for [{bullet.group(1)}] failed the grounding check and must not be reported")
        principle_line = re.match(r"- \[(UKP-[^\]\s]+)\] ", line)
        if principle_line and principle_line.group(1) in principles and not principles[principle_line.group(1)].grounded:
            errors.append(f"principle [{principle_line.group(1)}] failed the grounding check and must not be reported")
        if line.startswith("| Article ") and comparison_by_article:
            cells = _cells(line)
            article = comparison_by_article.get(cells[0])
            if article is not None:
                counts["comparison_rows"] += 1
                expected = [str(n) for n in comparison_counts(article)]
                if cells[1:] != expected:
                    errors.append(f"comparison counts for {cells[0]} show {cells[1:]} but a recount gives {expected}")

    return {"ok": not errors, "errors": errors, "checked": counts}
