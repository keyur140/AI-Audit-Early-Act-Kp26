"""Builds the audit report as Markdown.

Design rules (checked afterwards by verify.py):

- Every number shown comes from the results file and is inserted by code.
- Every finding cites a result id in square brackets, e.g.
  [random_forest:FAIR-02-sex], and every quoted passage cites its chunk id,
  e.g. [eu_ai_act:art_10:par_3].
- Regulation and guidance text appears only as verbatim quotes of downloaded
  chunks, in blockquotes followed by a "Source:" line.
- Prose about findings sits between the markers <!-- narrative:start --> and
  <!-- narrative:end -->, where the verifier applies its strictest checks.

The report presents technical evidence. It does not state whether any legal
requirement is met, and it is not legal advice.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import ExtractionResult, Requirement
from regulation_mapper.llm import LLMClient

from .linking import RequirementGroup, group_results, uncovered_articles, unlinked_requirements
from .narrative import format_number, llm_narrative, template_narrative, value_text

NARRATIVE_START = "<!-- narrative:start -->"
NARRATIVE_END = "<!-- narrative:end -->"
IN_SCOPE_ARTICLES = [str(n) for n in range(9, 16)]   # Articles 9 to 15

DISCLAIMER = (
    "**Read this first.** This report presents technical evidence produced by an automated "
    "prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show "
    "that a legal requirement is met and a fail does not show that one is breached. Nothing "
    "here is legal advice. Links between checks and provisions show relevance only and were "
    "chosen by an analyst."
)

METHOD_TEXT = """Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person."""


@dataclass
class ReportInputs:
    """Everything the report is built from."""

    audit_output: dict                                  # content of audit_results.json
    chunks: list[Chunk]                                 # all downloaded chunks
    extraction: list[ExtractionResult] | None = None    # Phase 3 requirements, if available
    risk: dict | None = None                            # Phase 3 risk classification, if available
    uk_related: dict[str, list[Chunk]] = field(default_factory=dict)   # requirement_ref -> UK chunks
    figures: dict[str, str] = field(default_factory=dict)              # caption -> image path
    llm: LLMClient | None = None                        # set to use LLM-written narrative
    # requirement id -> Applicability (see regulation_mapper/applicability.py).
    # Requirements judged not applicable are listed separately, not as evidence or gaps.
    applicability: dict = field(default_factory=dict)
    # EU-UK comparison (a compare_uk.UKComparison), if run.
    uk_comparison: object = None
    title: str = "Audit report: German Credit loan approval models"


def cite(identifier: str) -> str:
    """A citation in the report's format."""
    return f"[{identifier}]"


def quote_block(chunk: Chunk) -> list[str]:
    """A verbatim quote of one chunk, followed by its Source line."""
    lines = [f"> {line}" for line in chunk.text.splitlines()]
    lines += ["", f"Source: {chunk.citation()} {cite(chunk.chunk_id)}", ""]
    return lines


def results_table(entries: list[dict]) -> list[str]:
    """Markdown table of check results. One row per result, id in the first cell."""
    lines = [
        "| Result | Check | Value | Interval | Heuristic threshold | Status |",
        "|---|---|---|---|---|---|",
    ]
    for e in entries:
        low, high = e["evidence"].get("ci_low"), e["evidence"].get("ci_high")
        interval = f"{format_number(low)} to {format_number(high)}" if low is not None else "n/a"
        lines.append(
            f"| {cite(e['result_id'])} | {e['name']} | {value_text(e)} | {interval} "
            f"| {format_number(e['threshold'])} | {e['status']} |"
        )
    return lines


def summary_table(audit_output: dict) -> list[str]:
    """Counts of pass / fail / needs_review per scope."""
    scopes = list(dict.fromkeys(e["scope"] for e in audit_output["results"]))   # unique, in order
    lines = ["| Scope | Pass | Fail | Needs review | Total |", "|---|---|---|---|---|"]
    for scope in scopes:
        statuses = [e["status"] for e in audit_output["results"] if e["scope"] == scope]
        lines.append(
            f"| {scope} | {statuses.count('pass')} | {statuses.count('fail')} "
            f"| {statuses.count('needs_review')} | {len(statuses)} |"
        )
    return lines


def requirement_line(requirement: Requirement) -> str:
    """One bullet for an extracted requirement, with its citations."""
    citations = " ".join(cite(cid) for cid in requirement.chunk_ids)
    return (
        f"- {cite(requirement.requirement_id)} ({requirement.testability}) "
        f"{requirement.text} {citations}"
    )


HOW_TO_READ = """- **pass**: the measured value, and its whole confidence interval where there is one, is on the acceptable side of the threshold.
- **fail**: the whole confidence interval is on the wrong side of the threshold. A value beyond the threshold whose interval still crosses it is not a fail.
- **needs_review**: the evidence is inconclusive (the interval crosses the threshold), the groups are too small to judge, the value could not be measured, or the check needs human input. A person should look at it.
- **not measurable**: the check could not produce a value, for example because the model raised an error or no prediction log was supplied. It is reported as needs_review.
- **Heuristic threshold**: a configurable rule of thumb chosen for this project. It is not a legal limit and does not come from the regulation.
- **Interval**: a 95% confidence interval. For accuracy and fairness it comes from repeated cross-validation (five folds, repeated five times, with the pipeline retrained each time) and a correction for the overlap between training sets. Elsewhere it comes from bootstrapping the test set. A wide interval means the data cannot pin the value down.
- **Negative values**: a robustness drop below zero means the score went up slightly under disturbance. That is run-to-run noise, not an improvement.
- **The plus-minus sign**: where it appears (in the charts and the research log) it means mean plus or minus one standard deviation over repeated runs or folds. It is a spread, not a confidence interval.
- **Testability** (automatic, semi_automatic, human): the extractor's judgement of how a requirement could be checked. It does not mean this audit checked it.
- **Not applicable**: the requirement comes from a paragraph limited to other kinds of system, judged from its opening wording and the system profile set by the analyst."""

SUMMARY_LABELS = (
    "Checks run",
    "Status pass",
    "Status fail",
    "Status needs_review",
    "Not measurable",
    "Grounded requirements extracted",
    "Requirements judged not applicable",
    "Applicable requirements with no automated evidence",
)


def summary_counts(audit_output: dict, extraction, applicability: dict) -> dict[str, int]:
    """The numbers in the executive summary. The verifier recomputes them with this function."""
    results = audit_output["results"]
    grounded = [r for result in (extraction or []) for r in result.grounded()]

    def applicable(requirement) -> bool:
        decision = applicability.get(requirement.requirement_id)
        return decision is None or decision.applicable

    linked = set()
    if extraction:
        from .linking import group_results

        chunks_needed = {}
        for group in group_results(audit_output, chunks_needed, extraction):
            linked |= {r.requirement_id for r in group.requirements}
    return {
        "Checks run": len(results),
        "Status pass": sum(e["status"] == "pass" for e in results),
        "Status fail": sum(e["status"] == "fail" for e in results),
        "Status needs_review": sum(e["status"] == "needs_review" for e in results),
        "Not measurable": sum(e["evidence"].get("measurable") is False for e in results),
        "Grounded requirements extracted": len(grounded),
        "Requirements judged not applicable": sum(not applicable(r) for r in grounded),
        "Applicable requirements with no automated evidence": sum(
            applicable(r) and r.requirement_id not in linked for r in grounded
        ),
    }


def executive_summary(inputs, results_by_id: dict) -> list[str]:
    """Counts (verified by recount) and the result ids that need attention."""
    counts = summary_counts(inputs.audit_output, inputs.extraction, inputs.applicability)
    md = ["## Executive summary", "", "| Summary item | Count |", "|---|---|"]
    md += [f"| {label} | {counts[label]} |" for label in SUMMARY_LABELS]
    md.append("")

    entries = inputs.audit_output["results"]
    failed = [e for e in entries if e["status"] == "fail"]
    not_measurable = [e for e in entries if e["evidence"].get("measurable") is False]
    review = [e for e in entries if e["status"] == "needs_review" and e not in not_measurable]
    md.append("Results with status fail: " + (", ".join(cite(e["result_id"]) for e in failed) or "none") + ".")
    md.append("")
    md.append("Results that could not be measured: " + (", ".join(cite(e["result_id"]) for e in not_measurable) or "none") + ".")
    md.append("")
    md.append("Results needing review: " + (", ".join(cite(e["result_id"]) for e in review) or "none") + ".")
    md.append("")
    if inputs.risk:
        md += [
            f"Risk tier screening: **{inputs.risk['tier']}** (a screening aid to be confirmed by a person "
            "with legal expertise; see the risk tier section).",
            "",
        ]
    md += [
        "Every count above is recomputed from the results files by the verifier. Nothing in this "
        "summary states that a legal requirement is met or breached.",
        "",
    ]
    return md


MAPPING_LABELS = {"align": "align", "differ": "differ", "no_counterpart": "no counterpart"}
COMPARISON_COLUMNS = ("Align", "Differ", "No counterpart", "Not mapped", "Align flagged", "Differ flagged")


def comparison_counts(article_mapping) -> list[int]:
    """Grounded mappings per label, then requirements with no usable mapping."""
    grounded = [m for m in article_mapping.mappings if m.grounded]
    counts = [sum(m.label == label for m in grounded) for label in MAPPING_LABELS]
    not_mapped = len(article_mapping.requirement_ids) - len(grounded)
    align_flagged = sum(getattr(m, "consistency_flag", False) for m in grounded)
    differ_flagged = sum(getattr(m, "weak_differ_flag", False) for m in grounded)
    return counts + [not_mapped, align_flagged, differ_flagged]


def quote_source(quote: str, chunk_ids: list[str], chunks_by_id: dict[str, Chunk]) -> str:
    """The cited chunk that actually contains the quote.

    An item may cite several passages, and the grounding check accepts a quote
    from any of them, so the report must name the one the quote comes from.
    """
    needle = "".join(ch for ch in quote.lower() if ch.isalnum())
    for chunk_id in chunk_ids:
        chunk = chunks_by_id.get(chunk_id)
        if chunk and needle in "".join(ch for ch in chunk.text.lower() if ch.isalnum()):
            return chunk_id
    return chunk_ids[0]


def comparison_section(comparison, chunks_by_id: dict[str, Chunk]) -> list[str]:
    """EU requirements mapped to UK principles and ICO guidance."""
    md = [
        "## EU requirements compared with UK expectations",
        "",
        "First, the principles set out in section 3.2.3 of the UK white paper were extracted. Then "
        "each applicable EU requirement was mapped to those principles and to the most similar "
        "passages of the ICO guidance, using only those passages. Every UK quote below was checked "
        "by code to occur word for word in the passage it cites; mappings that failed are counted "
        "as not mapped.",
        "",
        "How to read this: align means the UK passages shown set substantially the same "
        "expectation; differ means they address the same matter differently; no counterpart means "
        "the UK passages that were retrieved do not address it, not that UK law or guidance is "
        "silent. The white paper's principles are not statutory duties. This is a textual "
        "comparison, not a legal analysis. Align flagged counts align labels whose explanation "
        "names a difference not called minor; differ flagged counts differ labels whose explanation "
        "says the UK text sets no expectation, or that cite only a glossary definition. Code flags "
        "these by wording, and they need a person's check.",
        "",
        f"Comparison made by {comparison.model}.",
        "",
        "### UK principles extracted",
        "",
    ]
    grounded_principles = [p for p in comparison.principles if p.grounded]
    if not grounded_principles:
        md += ["No grounded principles.", ""]
    for principle in grounded_principles:
        md.append(f"- {cite(principle.principle_id)} {principle.name}: {principle.description}")
        md.append(f'  - UK quote: "{principle.quote}" {cite(quote_source(principle.quote, principle.chunk_ids, chunks_by_id))}')
    md += ["", "| Article | " + " | ".join(COMPARISON_COLUMNS) + " |", "|---|" + "---|" * len(COMPARISON_COLUMNS)]
    for article in comparison.articles:
        md.append(f"| Article {article.eu_article} | " + " | ".join(str(n) for n in comparison_counts(article)) + " |")
    md.append("")

    for article in comparison.articles:
        first = next(
            (c for c in chunks_by_id.values() if c.source == "eu_ai_act" and c.section_type == "article"
             and c.article == article.eu_article), None,
        )
        title = f": {first.title}" if first and first.title else ""
        md += [f"### Article {article.eu_article}{title}", ""]
        grounded = [m for m in article.mappings if m.grounded]
        if not grounded:
            md += ["No grounded mappings.", ""]
            continue
        for mapping in grounded:
            principles = " ".join(cite(p) for p in mapping.principle_ids)
            line = f"- {cite(mapping.requirement_id)} ({MAPPING_LABELS[mapping.label]}) {mapping.explanation}"
            md.append(line + (f" Principles: {principles}" if principles else ""))
            if getattr(mapping, "consistency_flag", False):
                md.append("  - Consistency flag: labelled align, but the explanation names a difference not called minor.")
            if getattr(mapping, "weak_differ_flag", False):
                md.append("  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.")
            if mapping.uk_chunk_ids:
                md.append(f'  - UK quote: "{mapping.uk_quote}" {cite(quote_source(mapping.uk_quote, mapping.uk_chunk_ids, chunks_by_id))}')
        md.append("")
    return md


def build_report(inputs: ReportInputs) -> tuple[str, dict]:
    """Return (markdown text, build info).

    Build info records how the narrative was produced and any LLM sentences
    that were rejected, for the evaluation.
    """
    output = inputs.audit_output
    chunks_by_id = {chunk.chunk_id: chunk for chunk in inputs.chunks}
    results_by_id = {entry["result_id"]: entry for entry in output["results"]}
    groups = group_results(output, chunks_by_id, inputs.extraction)

    def is_applicable(requirement: Requirement) -> bool:
        """Requirements with no applicability decision count as applicable."""
        decision = inputs.applicability.get(requirement.requirement_id)
        return decision is None or decision.applicable
    info = {"narrative": "llm" if inputs.llm else "template", "rejected_sentences": []}

    md: list[str] = [f"# {inputs.title}", "", DISCLAIMER, ""]
    md += executive_summary(inputs, results_by_id)
    md += ["## How to read this report", "", HOW_TO_READ, ""]

    # --- Run details ---
    md += ["## Run details", "", "| Item | Detail |", "|---|---|"]
    md.append(f"| Results created | {output['run']['created_at']} |")
    for name, version in output["run"]["models"].items():
        md.append(f"| Model | {name} (version {version}) |")
    md.append(
        f"| Data | {output['dataset']['train']['name']} ({output['dataset']['train']['n_rows']} rows), "
        f"{output['dataset']['test']['name']} ({output['dataset']['test']['n_rows']} rows) |"
    )
    narrative_label = f"written by {inputs.llm.model}" if inputs.llm else "fixed templates (no LLM)"
    md += [f"| Narrative | {narrative_label} |", ""]

    # --- Risk tier ---
    md += ["## Risk tier screening", ""]
    risk = inputs.risk
    if not risk:
        md += ["The risk-tier classifier has not been run for this report.", ""]
    else:
        md += [
            f"Screening result: **{risk['tier']}** (grounding check passed: "
            f"{'yes' if risk['grounded'] else 'no'}). This is a screening aid and must be "
            "confirmed by a person with legal expertise.",
            "",
        ]
        cited = [chunks_by_id[cid] for cid in risk["chunk_ids"] if cid in chunks_by_id]
        if cited:
            md += ["Passages the classifier relied on:", ""]
            for chunk in cited:
                md += quote_block(chunk)

    # --- Summary ---
    md += ["## Summary of results", ""] + summary_table(output) + [""]
    for caption, path in inputs.figures.items():
        md += [f"![{caption}]({path})", ""]

    # --- Findings by requirement ---
    md += ["## Findings by requirement", ""]
    for group in groups:
        md += [f"### {group.requirement_ref}", ""]
        md += ["Regulation text (verbatim):", ""]
        for chunk in group.chunks:
            md += quote_block(chunk)

        md += results_table(group.results) + [""]

        if inputs.llm:
            sentences, rejected = llm_narrative(group.results, results_by_id, inputs.llm)
            info["rejected_sentences"] += rejected
            if not sentences:   # nothing usable from the LLM: fall back to templates
                sentences = template_narrative(group.results, results_by_id)
        else:
            sentences = template_narrative(group.results, results_by_id)
        md += [NARRATIVE_START] + sentences + [NARRATIVE_END, ""]

        relevant = [r for r in group.requirements if is_applicable(r)]
        if relevant:
            md += ["Extracted requirements this evidence is relevant to:", ""]
            md += [requirement_line(r) for r in relevant] + [""]

        related = inputs.uk_related.get(group.requirement_ref, [])
        if related:
            md += [
                "Related UK material (found by text similarity; not a statement of legal equivalence):",
                "",
            ]
            for chunk in related:
                md += quote_block(chunk)

    # --- Coverage gaps ---
    md += ["## Provisions with no automated evidence", ""]
    gaps = [r for r in unlinked_requirements(groups, inputs.extraction) if is_applicable(r)]
    if gaps:
        md += [
            "No check in this audit gives evidence for these extracted requirements. "
            "The class in brackets is the extractor's judgement of how the requirement "
            "could be checked, not a statement that this audit checked it.",
            "",
        ]
        for requirement in gaps:
            md.append(requirement_line(requirement))
            if requirement.testability == "automatic":
                md.append(
                    "  - Why there is no evidence: a program could check this, given the right "
                    "records, but no check in this audit cites the same passage, and the records "
                    "it would need (for example the provider's own test or release records) were "
                    "not available to the audit."
                )
        md.append("")

        excluded = [
            r for result in (inputs.extraction or []) for r in result.grounded() if not is_applicable(r)
        ]
        if excluded:
            md += [
                "## Requirements judged not applicable to this system",
                "",
                "These requirements come from paragraphs that open by limiting themselves to "
                "other kinds of system. The judgement is read from that opening wording and the "
                "system profile set by the analyst; it is not a legal opinion.",
                "",
            ]
            for requirement in excluded:
                decision = inputs.applicability[requirement.requirement_id]
                md.append(requirement_line(requirement))
                md.append(f"  - Not applicable: {decision.reason}.")
            md.append("")
    else:
        articles = uncovered_articles(groups, inputs.chunks, IN_SCOPE_ARTICLES)
        if articles:
            md += [
                "No check in this audit refers to the articles that start as follows. "
                "They need review by a person.",
                "",
            ]
            for chunk in articles:
                md += quote_block(chunk)
        else:
            md += ["Every in-scope article is referred to by at least one check.", ""]

    # --- EU-UK comparison ---
    if inputs.uk_comparison:
        md += comparison_section(inputs.uk_comparison, chunks_by_id)

    # --- Method ---
    md += ["## Method and limitations", "", METHOD_TEXT, ""]
    return "\n".join(md), info
