"""Tests for the report generator and, above all, its verifier.

The key tests tamper with a correct report in one way at a time (change a
number, alter a quote, invent a citation) and assert that the verifier notices.
"""

import json
from pathlib import Path

import pytest

from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import ExtractionResult, Requirement
from reporting.linking import group_results, uncovered_articles, unlinked_requirements
from reporting.narrative import (
    check_llm_sentence,
    fill_placeholders,
    llm_narrative,
    template_sentence,
)
from reporting.render import to_html, to_pdf
from reporting.report import ReportInputs, build_report
from reporting.verify import verify_report

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def result(result_id, name, value, threshold, status, requirement_ref, ci=None):
    scope, check_id = result_id.split(":")
    evidence = {"ci_low": ci[0], "ci_high": ci[1]} if ci else {}
    return {
        "result_id": result_id, "scope": scope, "check_id": check_id, "name": name,
        "metric": "m", "value": value, "threshold": threshold, "status": status,
        "requirement_ref": requirement_ref, "evidence": evidence, "notes": "A note.",
    }


def chunk(chunk_id, text, article, paragraph="1", source="eu_ai_act", jurisdiction="EU"):
    return Chunk(
        chunk_id=chunk_id, text=text, source=source, jurisdiction=jurisdiction,
        section_type="article" if source == "eu_ai_act" else "section",
        article=article, paragraph=paragraph, title="Sample heading", url="http://x",
    )


# Chunk ids match the real ones the audit runner cites; the wording is placeholder text.
CHUNKS = [
    chunk("eu_ai_act:art_9:par_1", "Sample text of the first uncovered article.", "9"),
    chunk("eu_ai_act:art_10:par_3", "Sample data sets shall be sample-relevant.\nSecond sample line.", "10", "3"),
    chunk("eu_ai_act:art_15:par_1", "Sample systems shall reach a sample level.", "15"),
    chunk("eu_ai_act:art_15:par_3", "Sample levels shall be declared.", "15", "3"),
    chunk("uk:a", "Sample UK guidance text.", "Sample UK section", "", "ico_ai_guidance", "UK"),
]

AUDIT = {
    "run": {"created_at": "2026-01-01T00:00:00+00:00", "models": {"model_a": "model_a-abc"}},
    "dataset": {"train": {"name": "train", "n_rows": 80}, "test": {"name": "test", "n_rows": 20}},
    "results": [
        result("data:DQ-01", "Missing values", 0.0, 0.05, "pass", "EU AI Act Art. 10(3)"),
        result("model_a:ACC-01-macro_f1", "Predictive performance (macro_f1)", 0.6364, 0.6, "needs_review",
               "EU AI Act Art. 15(1), 15(3)", ci=(0.56, 0.707)),
        result("model_a:ACC-01-accuracy", "Predictive performance (accuracy)", None, 0.7, "fail",
               "EU AI Act Art. 15(1), 15(3)"),
    ],
}


def requirement(requirement_id, chunk_ids, grounded=True, text="Sample requirement with 2 parts."):
    return Requirement(
        requirement_id=requirement_id, text=text, source="eu_ai_act", jurisdiction="EU",
        article="10", paragraphs=["3"], chunk_ids=chunk_ids, source_quote="q",
        testability="semi_automatic", testability_rationale="r", grounded=grounded,
    )


EXTRACTION = [ExtractionResult("ok", "10", "fake", [], [
    requirement("REQ-10-01", ["eu_ai_act:art_10:par_3"]),                 # linked to the data check
    requirement("REQ-10-02", ["eu_ai_act:art_10:par_3"], grounded=False), # ungrounded: never reported
    requirement("REQ-9-01", ["eu_ai_act:art_9:par_1"]),                   # no check: a coverage gap
])]


@pytest.fixture
def report():
    inputs = ReportInputs(audit_output=AUDIT, chunks=CHUNKS, extraction=EXTRACTION,
                          uk_related={"EU AI Act Art. 10(3)": [CHUNKS[4]]})
    return build_report(inputs)[0]


def errors_after(report_text, old, new):
    """Tamper with the report (replace `old` by `new`) and return the verifier's errors."""
    assert old in report_text, f"test setup: {old!r} not in report"
    return verify_report(report_text.replace(old, new, 1), AUDIT, CHUNKS, EXTRACTION)["errors"]


# --- narrative ---------------------------------------------------------------

def test_placeholders_are_filled_with_numbers_and_citations():
    by_id = {e["result_id"]: e for e in AUDIT["results"]}
    sentence = "Score {{model_a:ACC-01-macro_f1.value}} with low end {{model_a:ACC-01-macro_f1.ci_low}}."
    assert fill_placeholders(sentence, by_id) == (
        "Score 0.636 [model_a:ACC-01-macro_f1] with low end 0.560 [model_a:ACC-01-macro_f1]."
    )
    assert fill_placeholders("{{missing:X.value}}", by_id) is None
    assert fill_placeholders("{{data:DQ-01.colour}}", by_id) is None


def test_template_sentence_handles_missing_values():
    sentence = template_sentence(AUDIT["results"][2])
    assert "was not measurable" in sentence
    assert "{{model_a:ACC-01-accuracy.status}}" in sentence


def test_llm_sentences_with_digits_or_without_placeholders_are_rejected():
    allowed = {"data:DQ-01"}
    assert check_llm_sentence("Missing data is {{data:DQ-01.value}}, status {{data:DQ-01.status}}.", allowed) is None
    assert "number written by the model" in check_llm_sentence("About 5% is missing {{data:DQ-01.value}}.", allowed)
    assert "no placeholder" in check_llm_sentence("The data looks clean.", allowed)
    assert "unknown placeholder" in check_llm_sentence("Score {{other:X.value}}.", allowed)


def test_llm_narrative_keeps_valid_sentences_and_reports_rejected_ones():
    class FakeLLM:
        model = "fake"
        def complete_json(self, system, user, schema):
            self.user = user
            return {"sentences": [
                "Missing data is {{data:DQ-01.value}} against {{data:DQ-01.threshold}}.",
                "This satisfies Article 10 fully.",
            ]}
    llm = FakeLLM()
    by_id = {e["result_id"]: e for e in AUDIT["results"]}
    accepted, rejected = llm_narrative([AUDIT["results"][0]], by_id, llm)
    assert accepted == ["Missing data is 0.000 [data:DQ-01] against 0.050 [data:DQ-01]."]
    assert len(rejected) == 1
    assert "value: " not in llm.user and "0.05" not in llm.user     # numbers are not sent to the LLM


# --- linking -----------------------------------------------------------------

def test_results_are_grouped_by_requirement_in_article_order():
    by_id = {c.chunk_id: c for c in CHUNKS}
    groups = group_results(AUDIT, by_id, EXTRACTION)
    assert [g.requirement_ref for g in groups] == ["EU AI Act Art. 10(3)", "EU AI Act Art. 15(1), 15(3)"]
    assert [c.chunk_id for c in groups[1].chunks] == ["eu_ai_act:art_15:par_1", "eu_ai_act:art_15:par_3"]
    assert [r.requirement_id for r in groups[0].requirements] == ["REQ-10-01"]   # only the grounded one
    assert [r.requirement_id for r in unlinked_requirements(groups, EXTRACTION)] == ["REQ-9-01"]
    assert [c.chunk_id for c in uncovered_articles(groups, CHUNKS, ["9", "10", "15"])] == ["eu_ai_act:art_9:par_1"]


# --- report + verifier -------------------------------------------------------

def test_generated_report_passes_verification(report):
    outcome = verify_report(report, AUDIT, CHUNKS, EXTRACTION)
    assert outcome["errors"] == []
    assert outcome["ok"]
    assert outcome["checked"]["table_rows"] == 3
    assert outcome["checked"]["quotes"] == 4            # three EU passages and one UK passage
    assert outcome["checked"]["requirement_lines"] == 2


def test_report_content(report):
    assert "| [model_a:ACC-01-macro_f1] | Predictive performance (macro_f1) | 0.636 | 0.560 to 0.707 | 0.600 | needs_review |" in report
    assert "> Second sample line." in report
    assert "Source: EU AI Act, Article 10(3) [eu_ai_act:art_10:par_3]" in report
    assert "- [REQ-10-01] (semi_automatic) Sample requirement with 2 parts. [eu_ai_act:art_10:par_3]" in report
    assert "REQ-10-02" not in report                    # ungrounded requirements are left out
    assert "- [REQ-9-01]" in report.split("## Provisions with no automated evidence")[1]
    assert "Nothing here is legal advice" in report


def test_verifier_catches_a_changed_table_number(report):
    assert any("table row" in e for e in errors_after(report, "| 0.636 |", "| 0.936 |"))


def test_verifier_catches_a_changed_status(report):
    assert any("table row" in e for e in errors_after(report, "| 0.050 | pass |", "| 0.050 | fail |"))


def test_verifier_catches_a_changed_number_in_the_text(report):
    errors = errors_after(report, "measured 0.636 [model_a:ACC-01-macro_f1]", "measured 0.836 [model_a:ACC-01-macro_f1]")
    assert any("does not match any number" in e for e in errors)


def test_verifier_catches_a_wrong_summary_count(report):
    assert any("summary row" in e for e in errors_after(report, "| data | 1 | 0 | 0 | 1 |", "| data | 1 | 0 | 0 | 2 |"))


def test_verifier_catches_an_invented_citation(report):
    errors = errors_after(report, "## Method and limitations", "See [eu_ai_act:art_99:par_9].\n\n## Method and limitations")
    assert any("does not exist" in e for e in errors)


def test_verifier_catches_altered_regulation_text(report):
    errors = errors_after(report, "> Sample data sets shall be sample-relevant.", "> Sample data sets may be sample-relevant.")
    assert any("differs from the downloaded text" in e for e in errors)


def test_verifier_catches_a_quote_without_a_source(report):
    errors = errors_after(report, "Source: EU AI Act, Article 15(3) [eu_ai_act:art_15:par_3]", "As everyone knows.")
    assert any("no Source line" in e for e in errors)


def test_verifier_catches_an_uncited_or_numeric_claim_in_the_narrative(report):
    marker = "<!-- narrative:end -->"
    errors = errors_after(report, marker, "The data is excellent.\n" + marker)
    assert any("cites no result" in e for e in errors)
    errors = errors_after(report, marker, "Roughly 95 percent is fine, status pass [data:DQ-01].\n" + marker)
    assert any("unverified number" in e for e in errors)


def test_verifier_catches_an_altered_requirement_line(report):
    errors = errors_after(report, "Sample requirement with 2 parts.", "Sample requirement with 3 parts.")
    assert any("differs from the requirements file" in e for e in errors)


def test_identifiers_with_digits_are_not_mistaken_for_numbers(report):
    # "macro_f1" contains a digit but is a name, not a measurement.
    assert "Predictive performance (macro_f1): measured" in report
    assert verify_report(report, AUDIT, CHUNKS, EXTRACTION)["ok"]


# --- rendering ---------------------------------------------------------------

def test_html_and_pdf_rendering(report, tmp_path):
    html = to_html(report)
    assert "<table>" in html and "<blockquote>" in html and "<h1>" in html
    to_pdf(html, tmp_path / "report.pdf")
    assert (tmp_path / "report.pdf").read_bytes().startswith(b"%PDF")


def test_images_are_embedded_in_the_html(tmp_path):
    (tmp_path / "figures").mkdir()
    (tmp_path / "figures" / "a.png").write_bytes(b"first image bytes")
    (tmp_path / "figures" / "b.png").write_bytes(b"second image bytes")
    markdown_text = "\n\n".join(
        ["![A](figures/a.png)", "![B](figures/b.png)", "![C](figures/missing.png)"]
    )
    html = to_html(markdown_text, base_dir=tmp_path)
    assert html.count("data:image/png;base64,") == 2          # each existing image is embedded
    assert "Zmlyc3QgaW1hZ2UgYnl0ZXM=" in html                 # base64 of the first file
    assert 'src="figures/missing.png"' in html                # a missing file is left as a link


# --- real project files (skipped until the audit and downloads exist) ---------

@pytest.mark.skipif(
    not (PROJECT_ROOT / "results" / "audit_results.json").exists()
    or not (PROJECT_ROOT / "regulations" / "clean" / "eu_ai_act.jsonl").exists(),
    reason="needs results/audit_results.json and the cleaned regulation chunks",
)
def test_report_from_the_real_results_passes_verification():
    from regulation_mapper.build import load_all_chunks

    audit = json.loads((PROJECT_ROOT / "results" / "audit_results.json").read_text(encoding="utf-8"))
    chunks = load_all_chunks(PROJECT_ROOT / "regulations")
    markdown, _ = build_report(ReportInputs(audit_output=audit, chunks=chunks))
    outcome = verify_report(markdown, audit, chunks)
    assert outcome["errors"] == []
    assert outcome["checked"]["table_rows"] == len(audit["results"])



def test_not_measurable_values_and_applicability_in_the_report():
    from regulation_mapper.applicability import Applicability

    audit = json.loads(json.dumps(AUDIT))      # a deep copy we can change
    audit["results"][2]["evidence"]["measurable"] = False
    extraction = [ExtractionResult("ok", "10", "fake", [], [
        requirement("REQ-10-01", ["eu_ai_act:art_10:par_3"]),
        requirement("REQ-9-01", ["eu_ai_act:art_9:par_1"]),
        requirement("REQ-9-02", ["eu_ai_act:art_9:par_1"]),
    ])]
    extraction[0].requirements[1].testability = "automatic"
    decisions = {
        "REQ-10-01": Applicability("REQ-10-01", False, "applies only to systems in Annex III point 1(a); this system is in point 5(b)", "eu_ai_act:art_10:par_3"),
        "REQ-9-01": Applicability("REQ-9-01", True, ""),
        "REQ-9-02": Applicability("REQ-9-02", True, ""),
    }
    markdown, _ = build_report(ReportInputs(audit_output=audit, chunks=CHUNKS, extraction=extraction,
                                            applicability=decisions))

    assert "| [model_a:ACC-01-accuracy] | Predictive performance (accuracy) | not measurable |" in markdown
    findings = markdown.split("## Provisions with no automated evidence")[0]
    assert "REQ-10-01" not in findings                    # not applicable: not shown as evidence
    not_applicable = markdown.split("## Requirements judged not applicable to this system")[1]
    assert "- [REQ-10-01]" in not_applicable
    assert "Not applicable: applies only to systems in Annex III point 1(a)" in not_applicable
    gaps = markdown.split("## Provisions with no automated evidence")[1].split("## Requirements judged")[0]
    assert "- [REQ-9-01] (automatic)" in gaps
    assert gaps.count("Why there is no evidence") == 1    # only the automatic one is explained
    assert verify_report(markdown, audit, CHUNKS, extraction, applicability=decisions)["errors"] == []


def test_results_table_layout_for_pdf(report):
    html = to_html(report)
    assert '<th style="width:28%">Result</th>' in html               # fixed column widths
    assert "<td>[model_a:<br/>ACC-01-macro_f1]</td>" in html          # id wraps after the colon
    # The layout change is display-only: the Markdown still verifies.
    assert verify_report(report, AUDIT, CHUNKS, EXTRACTION)["ok"]


def test_executive_summary_counts_are_verified(report):
    assert "## Executive summary" in report and "## How to read this report" in report
    assert "| Checks run | 3 |" in report
    assert "| Status needs_review | 1 |" in report
    assert "| Grounded requirements extracted | 2 |" in report       # REQ-10-02 is ungrounded
    assert "| Applicable requirements with no automated evidence | 1 |" in report   # REQ-9-01
    assert "Results with status fail: [model_a:ACC-01-accuracy]." in report
    errors = errors_after(report, "| Status pass | 1 |", "| Status pass | 2 |")
    assert any("recount gives 1" in e for e in errors)
