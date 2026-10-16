"""Parsers for the two UK documents.

Neither document has articles. They are organised by headings, so a chunk's
`article` field holds the section heading and `title` the sub-heading.

    UK AI regulation white paper   one HTML body from the GOV.UK content API
    ICO guidance on AI             one HTML page per chapter of the guidance

Both are guidance or policy documents, not legislation. The white paper sets
out the government's proposed principles-based approach; it does not create
legal duties by itself.
"""

from __future__ import annotations

import json
import re

from bs4 import BeautifulSoup, Tag

from .chunk import Chunk
from .text_utils import MAX_CHUNK_CHARS, clean_text, group_lines

WHITE_PAPER_URL = (
    "https://www.gov.uk/government/publications/"
    "ai-regulation-a-pro-innovation-approach/white-paper"
)
# Sections of the white paper that are not about the regulatory approach itself.
WHITE_PAPER_SKIP = ("Correction slip", "Annex C")

_BLOCK_TAGS = ("p", "li", "blockquote", "td", "th")


def _slug(text: str) -> str:
    """ "Part 3: An innovative approach" -> "part-3-an-innovative-approach" """
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


# Page furniture repeated across the ICO pages: a review notice, dated
# change notes ("15 March 2023 - This is a new chapter ...") and reading-list
# labels. They are not guidance, so they are left out of the chunks. The review
# notice is recorded once in regulations/SOURCES.md instead.
BOILERPLATE = re.compile(
    r"^(Due to changes made by the Data \(Use and Access\) Act"
    r"|\d{1,2} [A-Z][a-z]+ \d{4}\s*-"
    r"|(Further|Supplementary) reading\b[^.]{0,60}$)"
)


def is_boilerplate(line: str) -> bool:
    return bool(BOILERPLATE.match(line))


def _block_text(tag: Tag) -> str:
    """Text of one paragraph-like element, without footnote markers."""
    text = clean_text(tag.get_text(" "))
    text = re.sub(r"\s*\[footnote \d+\]", "", text)   # GOV.UK footnote links
    return re.sub(r"\s+([.,;:])", r"\1", text)        # no space before punctuation


def _walk_sections(container: Tag, heading_tags: tuple[str, str]):
    """Yield (heading, sub_heading, lines) for each run of text under a heading.

    `heading_tags` names the two heading levels to track, for example
    ("h2", "h3"). This is a generator: `yield` hands back one result at a
    time, and the caller loops over them (like a Java Iterator).
    """
    top, sub = heading_tags
    heading, sub_heading, lines = "", "", []
    for tag in container.find_all([top, sub, *_BLOCK_TAGS]):
        if tag.name in (top, sub):
            if lines:
                yield heading, sub_heading, lines
                lines = []
            if tag.name == top:
                heading, sub_heading = clean_text(tag.get_text(" ")), ""
            else:
                sub_heading = clean_text(tag.get_text(" "))
            continue
        # Skip a block that contains other blocks (e.g. a <li> holding <p>s):
        # its inner blocks are visited separately, so this avoids duplicates.
        if tag.find(_BLOCK_TAGS):
            continue
        text = _block_text(tag)
        if text and not is_boilerplate(text):
            lines.append(text)
    if lines:
        yield heading, sub_heading, lines


def _first_paragraph_number(lines: list[str]) -> str:
    """The number a group starts with ("42. The framework..." -> "42"), or ""."""
    match = re.match(r"^(\d{1,3})\.\s", lines[0])
    return match.group(1) if match else ""


def parse_uk_white_paper(content_api_json: str) -> list[Chunk]:
    """Split the white paper (GOV.UK content API response) into chunks."""
    body_html = json.loads(content_api_json)["details"]["body"]
    soup = BeautifulSoup(body_html, "lxml")
    for footnotes in soup.find_all("div", class_="footnotes"):
        footnotes.decompose()   # remove the footnote list from the tree

    chunks: list[Chunk] = []
    counters: dict[str, int] = {}   # chunks made so far per section, for unique ids
    for heading, sub_heading, lines in _walk_sections(soup, ("h2", "h3")):
        if not heading or heading.startswith(WHITE_PAPER_SKIP):
            continue
        for group in group_lines(lines, MAX_CHUNK_CHARS):
            counters[heading] = counters.get(heading, 0) + 1
            chunks.append(
                Chunk(
                    chunk_id=f"uk_ai_white_paper:{_slug(heading)}:c{counters[heading]}",
                    text="\n".join(group),
                    source="uk_ai_white_paper",
                    jurisdiction="UK",
                    section_type="section",
                    article=heading,
                    paragraph=_first_paragraph_number(group),
                    title=sub_heading,
                    url=WHITE_PAPER_URL,
                )
            )
    return chunks


def parse_ico_page(html: str, url: str) -> list[Chunk]:
    """Split one page of the ICO guidance into chunks."""
    soup = BeautifulSoup(html, "lxml")
    main = soup.find("main") or soup
    page_heading = main.find("h1")
    page_title = clean_text(page_heading.get_text(" ")) if page_heading else url
    page_slug = url.rstrip("/").split("/")[-1]

    # The guidance text sits in "prose" blocks; navigation and footers do not.
    blocks = main.find_all("div", class_="prose")
    chunks: list[Chunk] = []
    counter = 0
    for block in blocks:
        if block.find_parent("div", class_="prose"):
            continue   # nested block: already covered by its parent
        # ICO pages use h2 and h3 for the questions each chapter answers.
        for heading, sub_heading, lines in _walk_sections(block, ("h2", "h3")):
            section_title = sub_heading or heading
            for group in group_lines(lines, MAX_CHUNK_CHARS):
                counter += 1
                chunks.append(
                    Chunk(
                        chunk_id=f"ico_ai_guidance:{page_slug[:60]}:c{counter}",
                        text="\n".join(group),
                        source="ico_ai_guidance",
                        jurisdiction="UK",
                        section_type="section",
                        article=page_title,
                        paragraph="",
                        title=section_title,
                        url=url,
                    )
                )
    return chunks
