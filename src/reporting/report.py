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
    # EU-UK comparison per article (see regulation_mapper/compare_uk.py), if run.
    uk_comparison: list = field(default_factory=list)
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


RELATION_LABELS = {
    "aligned": "aligned",
    "partly_aligned": "partly aligned",
    "eu_only": "EU only",
    "uk_only": "UK only",
}


def comparison_counts(article_comparison) -> list[int]:
    """Grounded items per relation, in RELATION_LABELS order."""
    grounded = [item for item in article_comparison.items if item.grounded]
    return [sum(item.relation == relation for item in grounded) for relation in RELATION_LABELS]


def comparison_section(comparisons, chunks_by_id: dict[str, Chunk]) -> list[str]:
    """The EU-UK comparison: a count table, then each grounded item with both quotes."""
    md = [
        "## EU and UK expectations compared",
        "",
        "For each article, an LLM compared the article's applicable passages with the most "
        "similar passages from the UK white paper and the ICO guidance, using only those "
        "passages. Each item quotes both sides, and code checked that every quote occurs word "
        "for word in the passage it cites. Items that failed the check are left out.",
        "",
        "How to read this: EU only means the UK passages that were retrieved do not address "
        "the point; it does not mean UK law or guidance is silent on it. The UK white paper "
        "proposes principles that are not statutory duties. This is a textual comparison, "
        "not a legal analysis.",
        "",
        "| Article | " + " | ".join(label[0].upper() + label[1:] for label in RELATION_LABELS.values()) + " |",
        "|---|" + "---|" * len(RELATION_LABELS),
    ]
    for comparison in comparisons:
        md.append(
            f"| Article {comparison.eu_article} | "
            + " | ".join(str(n) for n in comparison_counts(comparison)) + " |"
        )
    md.append("")

    for comparison in comparisons:
        first = next((chunks_by_id[c] for c in comparison.eu_passage_ids if c in chunks_by_id), None)
        title = f": {first.title}" if first and first.title else ""
        md += [f"### Article {comparison.eu_article}{title}", ""]
        grounded = [item for item in comparison.items if item.grounded]
        if not grounded:
            md += ["No grounded comparison items.", ""]
            continue
        for item in grounded:
            md.append(
                f"- {cite(item.item_id)} ({RELATION_LABELS[item.relation]}) {item.topic}. {item.explanation}"
            )
            if item.eu_chunk_ids:
                md.append(f'  - EU quote: "{item.eu_quote}" {cite(item.eu_chunk_ids[0])}')
            if item.uk_chunk_ids:
                md.append(f'  - UK quote: "{item.uk_quote}" {cite(item.uk_chunk_ids[0])}')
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
