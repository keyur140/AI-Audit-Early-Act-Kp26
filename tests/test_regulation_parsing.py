"""Tests for the regulation parsers and text helpers.

The small HTML samples below copy the markup conventions of the real files but
contain made-up placeholder wording, so the tests do not depend on a download.
A second group of tests runs on the real downloads when they are present.
"""

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from regulation_mapper.build import load_all_chunks
from regulation_mapper.chunk import Chunk, load_chunks, save_chunks
from regulation_mapper.parse_eu import parse_eu_ai_act
from regulation_mapper.parse_uk import parse_ico_page, parse_uk_white_paper
from regulation_mapper.text_utils import clean_text, group_lines, split_long_line

REGULATIONS_DIR = Path(__file__).resolve().parents[1] / "regulations"


def point(marker: str, inner: str) -> str:
    """One two-column table row in Official Journal style: marker cell + text cell."""
    return (
        f'<table><tbody><tr><td><p class="oj-normal">{marker}</p></td>'
        f"<td>{inner}</td></tr></tbody></table>"
    )


SAMPLE_EU = f"""
<html><body>
<div class="eli-subdivision" id="rct_1">{point("(1)", '<p class="oj-normal">Sample recital text.</p>')}</div>
<div class="eli-subdivision" id="art_7">
  <p class="oj-ti-art">Article\xa07</p>
  <div class="eli-title"><p class="oj-sti-art">Sample heading</p></div>
  <div id="007.001"><p class="oj-normal">1.\xa0\xa0\xa0First sample paragraph.</p></div>
  <div id="007.002">
    <p class="oj-normal">2.\xa0\xa0\xa0Second sample paragraph, with points:</p>
    {point("(a)", '<p class="oj-normal">sample point a;</p>')}
    {point("(b)", '<p class="oj-normal">sample point b:</p>' + point("(i)", '<p class="oj-normal">sample sub-point.</p>'))}
  </div>
</div>
<div class="eli-subdivision" id="art_8">
  <p class="oj-ti-art">Article\xa08</p>
  <div class="eli-title"><p class="oj-sti-art">Sample definitions</p></div>
  <p class="oj-normal">Sample opening line:</p>
  {point("(1)", '<p class="oj-normal">sample definition one;</p>')}
</div>
<div class="eli-container" id="anx_II">
  <p class="oj-doc-ti">ANNEX\xa0II</p><p class="oj-doc-ti">Sample annex heading</p>
  <p class="oj-normal">Sample annex line.</p>
</div>
</body></html>
"""


def test_clean_text_normalises_spaces():
    assert clean_text("Article\xa09 \n  text") == "Article 9 text"


def test_group_lines_keeps_every_line_in_order_and_respects_the_limit():
    lines = [f"line {i} " + "x" * 40 for i in range(30)]
    groups = group_lines(lines, max_chars=200)
    assert [line for group in groups for line in group] == lines   # nothing lost or reordered
    assert all(len("\n".join(group)) <= 200 for group in groups)
    assert len(groups) > 1


def test_split_long_line_cuts_at_sentence_ends():
    line = "First sentence here. Second sentence here; third part here: fourth."
    pieces = split_long_line(line, max_chars=30)
    assert " ".join(pieces) == line
    assert all(len(piece) <= 30 for piece in pieces)


def test_eu_parser_chunk_ids_and_metadata():
    chunks = {c.chunk_id: c for c in parse_eu_ai_act(SAMPLE_EU)}
    assert list(chunks) == [
        "eu_ai_act:rct_1",
        "eu_ai_act:art_7:par_1",
        "eu_ai_act:art_7:par_2",
        "eu_ai_act:art_8",
        "eu_ai_act:anx_II",
    ]
    paragraph = chunks["eu_ai_act:art_7:par_2"]
    assert (paragraph.article, paragraph.paragraph, paragraph.title) == ("7", "2", "Sample heading")
    assert paragraph.section_type == "article"
    assert paragraph.jurisdiction == "EU"
    assert paragraph.citation() == "EU AI Act, Article 7(2)"
    assert chunks["eu_ai_act:art_8"].citation() == "EU AI Act, Article 8"
    assert chunks["eu_ai_act:rct_1"].citation() == "EU AI Act, Recital 1"
    assert chunks["eu_ai_act:anx_II"].title == "Sample annex heading"


def test_eu_parser_joins_point_markers_and_nested_points():
    chunks = {c.chunk_id: c for c in parse_eu_ai_act(SAMPLE_EU)}
    assert chunks["eu_ai_act:art_7:par_1"].text == "First sample paragraph."   # "1." removed
    assert chunks["eu_ai_act:art_7:par_2"].text.splitlines() == [
        "Second sample paragraph, with points:",
        "(a) sample point a;",
        "(b) sample point b:",
        "(i) sample sub-point.",
    ]
    assert chunks["eu_ai_act:rct_1"].text == "Sample recital text."            # "(1)" removed
    assert chunks["eu_ai_act:art_8"].text.splitlines() == [
        "Sample opening line:",
        "(1) sample definition one;",
    ]
    assert chunks["eu_ai_act:anx_II"].text == "Sample annex line."


def test_long_paragraph_is_split_into_parts_with_context():
    points = "".join(point(f"({i})", f'<p class="oj-normal">{"word " * 60}</p>') for i in range(6))
    html = f"""<div id="art_5"><p class="oj-ti-art">Article 5</p>
      <div id="005.001"><p class="oj-normal">1. Opening sentence:</p>{points}</div></div>"""
    chunks = parse_eu_ai_act(html)
    assert len(chunks) > 1
    assert [c.chunk_id for c in chunks][:2] == ["eu_ai_act:art_5:par_1:p1", "eu_ai_act:art_5:par_1:p2"]
    assert chunks[0].context == ""
    assert chunks[1].context == "Opening sentence:"        # later parts carry the lead-in
    assert all(len(c.text) <= 1000 for c in chunks)
    assert "Opening sentence:" in chunks[1].text_for_embedding()


def test_white_paper_parser_tracks_headings_and_paragraph_numbers():
    body = """<div class="govspeak">
      <h2>Correction slip</h2><p>Skipped text.</p>
      <h2>Part 9: Sample part</h2>
      <h3>9.1 Sample sub-heading</h3>
      <p>12. Sample numbered paragraph<sup><a class="footnote">[footnote 3]</a></sup> .</p>
      <ul><li>sample bullet</li></ul>
      <div class="footnotes"><p>Footnote text to drop.</p></div>
    </div>"""
    chunks = parse_uk_white_paper(json.dumps({"details": {"body": body}}))
    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk.chunk_id == "uk_ai_white_paper:part-9-sample-part:c1"
    assert (chunk.jurisdiction, chunk.article, chunk.title) == ("UK", "Part 9: Sample part", "9.1 Sample sub-heading")
    assert chunk.paragraph == "12"
    assert chunk.text.splitlines() == ["12. Sample numbered paragraph.", "sample bullet"]


def test_ico_parser_uses_page_title_and_question_headings():
    html = """<html><body><nav><div class="prose"></div></nav><main>
      <h1>Sample chapter title</h1>
      <div class="prose"><h3>Sample question?</h3><p>Sample answer.</p><ul><li>item one</li></ul></div>
    </main></body></html>"""
    chunks = parse_ico_page(html, "https://example.org/guidance/sample-chapter/")
    assert len(chunks) == 1
    assert chunks[0].chunk_id == "ico_ai_guidance:sample-chapter:c1"
    assert chunks[0].article == "Sample chapter title"
    assert chunks[0].title == "Sample question?"
    assert chunks[0].text.splitlines() == ["Sample answer.", "item one"]


def test_chunks_round_trip_through_jsonl(tmp_path):
    chunks = parse_eu_ai_act(SAMPLE_EU)
    save_chunks(chunks, tmp_path / "chunks.jsonl")
    assert load_chunks(tmp_path / "chunks.jsonl") == chunks   # dataclasses compare field by field


# ---------------------------------------------------------------------------
# Tests on the real downloads. Skipped when the files have not been fetched.
# ---------------------------------------------------------------------------

needs_downloads = pytest.mark.skipif(
    not (REGULATIONS_DIR / "clean" / "eu_ai_act.jsonl").exists(),
    reason="run `python -m regulation_mapper download` and `build` first",
)


@needs_downloads
def test_real_ai_act_has_the_expected_structure():
    chunks = load_chunks(REGULATIONS_DIR / "clean" / "eu_ai_act.jsonl")
    articles = {int(c.article) for c in chunks if c.section_type == "article"}
    assert articles == set(range(1, 114))                       # Articles 1 to 113
    assert len({c.article for c in chunks if c.section_type == "recital"}) == 180
    assert len({c.article for c in chunks if c.section_type == "annex"}) == 13
    # The dissertation's scope: every one of Articles 9 to 15 has a first paragraph.
    ids = {c.chunk_id for c in chunks}
    for article in range(9, 16):
        assert any(i.startswith(f"eu_ai_act:art_{article}:par_1") for i in ids)


@needs_downloads
def test_every_ai_act_chunk_is_verbatim_source_text():
    """Provenance check: each line of each chunk must occur in the raw download."""
    raw = (REGULATIONS_DIR / "raw" / "eu_ai_act" / "32024R1689_EN.xhtml").read_text(encoding="utf-8")
    # Compare with all whitespace removed, so layout differences do not matter.
    source_text = re.sub(r"\s+", "", clean_text(BeautifulSoup(raw, "lxml").get_text(" ")))
    chunks = load_chunks(REGULATIONS_DIR / "clean" / "eu_ai_act.jsonl")
    for chunk in chunks:
        for line in chunk.text.splitlines():
            assert re.sub(r"\s+", "", line) in source_text, chunk.chunk_id


@needs_downloads
def test_chunk_ids_are_unique_across_all_sources_and_fit_the_embedder():
    chunks = load_all_chunks(REGULATIONS_DIR)
    ids = [c.chunk_id for c in chunks]
    assert len(ids) == len(set(ids))
    assert {c.jurisdiction for c in chunks} == {"EU", "UK"}
    assert all(0 < len(c.text) <= 1000 for c in chunks)
    assert all(isinstance(c, Chunk) and c.url.startswith("http") for c in chunks)


@needs_downloads
def test_requirement_references_point_at_real_chunks():
    """Every chunk id the audit runner cites must exist in the downloaded text."""
    from audit_runner.requirement_refs import REQUIREMENT_CHUNKS

    ids = {c.chunk_id for c in load_chunks(REGULATIONS_DIR / "clean" / "eu_ai_act.jsonl")}
    for reference, chunk_ids in REQUIREMENT_CHUNKS.items():
        assert chunk_ids, reference
        for chunk_id in chunk_ids:
            assert chunk_id in ids, f"{reference} cites unknown chunk {chunk_id}"



def test_ico_page_furniture_is_left_out():
    from regulation_mapper.parse_uk import is_boilerplate

    assert is_boilerplate("Due to changes made by the Data (Use and Access) Act, this guidance is under review.")
    assert is_boilerplate("15 March 2023 - This is a new chapter with new content.")
    assert is_boilerplate("Further reading outside this guidance")
    assert is_boilerplate("Supplementary reading in this guidance")
    assert not is_boilerplate("Further reading of the sample data shows that sample groups differ in many sample ways.")
    assert not is_boilerplate("You must consider whether sample processing is fair.")
