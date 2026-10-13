"""Parser for the EU AI Act (Regulation (EU) 2024/1689), Official Journal XHTML.

The Official Journal file marks its structure with ids, which this parser
relies on instead of guessing from the text:

    <div id="rct_27">       recital 27
    <div id="art_10">       Article 10
      <p class="oj-ti-art">   "Article 10"
      <p class="oj-sti-art">  the article heading
      <div id="010.002">      paragraph 2 of Article 10
    <div id="anx_III">      Annex III

Points such as (a), (b) are laid out as two-column tables: the marker in the
first cell and the text in the second.

Splitting rule: one chunk per numbered paragraph. A paragraph longer than
MAX_CHUNK_CHARS is split into parts (p1, p2, ...) at point boundaries, and each
later part carries the paragraph's opening sentence as `context`.
"""

from __future__ import annotations

import re
import warnings

from bs4 import BeautifulSoup, Tag, XMLParsedAsHTMLWarning

from .chunk import Chunk
from .text_utils import MAX_CHUNK_CHARS, clean_text, group_lines

# The file is XHTML. The forgiving HTML parser handles it well, so silence the
# notice BeautifulSoup prints about that choice.
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

SOURCE = "eu_ai_act"
JURISDICTION = "EU"
# The stable "ELI" address of the regulation on EUR-Lex.
ELI_URL = "http://data.europa.eu/eli/reg/2024/1689/oj"

# A marker cell holds things like "(a)", "1.", "(iii)" or a dash.
_MARKER = re.compile(r"^(\(?[0-9a-zA-Z]{1,4}[.)]|[—–-])$")


def _lines(element: Tag) -> list[str]:
    """Flatten an element into text lines, joining each point marker to its text.

    Works recursively because points can contain sub-points, which are tables
    nested inside table cells.
    """
    lines: list[str] = []
    for child in element.children:
        if not isinstance(child, Tag):
            continue   # skip bare text nodes (whitespace between tags)
        if child.name == "p":
            text = clean_text(child.get_text(" "))
            if text:
                lines.append(text)
        elif child.name == "table":
            for row in child.find_all("tr"):
                # Only rows that belong to THIS table, not to a nested one.
                if row.find_parent("table") is not child:
                    continue
                cells = row.find_all("td", recursive=False)
                marker = clean_text(cells[0].get_text(" ")) if cells else ""
                if len(cells) == 2 and _MARKER.match(marker):
                    inner = _lines(cells[1])
                    if inner:
                        inner[0] = f"{marker} {inner[0]}"   # "(a)" + " the identification..."
                    lines.extend(inner)
                else:
                    for cell in cells:
                        lines.extend(_lines(cell))
        else:
            # div, tbody and anything else: look inside.
            lines.extend(_lines(child))
    return lines


def _make_chunks(
    lines: list[str],
    base_id: str,
    section_type: str,
    article: str,
    paragraph: str,
    title: str,
    url: str,
) -> list[Chunk]:
    """Turn the lines of one paragraph into one chunk, or several parts if long."""
    groups = group_lines(lines, MAX_CHUNK_CHARS)
    if not groups:
        return []
    lead_in = lines[0] if len(lines[0]) <= 300 else ""   # opening sentence, if short enough

    chunks = []
    for number, group in enumerate(groups, start=1):   # count from 1, not 0
        single = len(groups) == 1
        chunks.append(
            Chunk(
                chunk_id=base_id if single else f"{base_id}:p{number}",
                text="\n".join(group),
                source=SOURCE,
                jurisdiction=JURISDICTION,
                section_type=section_type,
                article=article,
                paragraph=paragraph,
                title=title,
                context=lead_in if number > 1 else "",
                url=url,
            )
        )
    return chunks


def parse_eu_ai_act(html: str) -> list[Chunk]:
    """Split the Official Journal XHTML into chunks.

    Returns recitals, then articles, then annexes, in document order.
    """
    soup = BeautifulSoup(html, "lxml")
    chunks: list[Chunk] = []

    # --- Recitals: <div id="rct_N"> ---
    for div in soup.find_all("div", id=re.compile(r"^rct_\d+$")):
        number = div["id"].split("_")[1]
        lines = _lines(div)
        # The first line starts with the recital's own marker, e.g. "(27) ...". Drop the marker.
        if lines:
            lines[0] = re.sub(r"^\(\d+\)\s*", "", lines[0])
        chunks.extend(
            _make_chunks(
                lines, f"{SOURCE}:rct_{number}", "recital", f"Recital {number}", "", "", ELI_URL
            )
        )

    # --- Articles: <div id="art_N"> ---
    for div in soup.find_all("div", id=re.compile(r"^art_\d+$")):
        number = div["id"].split("_")[1]
        heading = div.find("p", class_="oj-sti-art")
        title = clean_text(heading.get_text(" ")) if heading else ""
        url = f"{ELI_URL}#art_{number}"

        paragraph_divs = [
            child
            for child in div.find_all("div", recursive=False)
            if re.fullmatch(r"\d{3}\.\d{3}", child.get("id", ""))
        ]
        if paragraph_divs:
            for paragraph_div in paragraph_divs:
                paragraph = str(int(paragraph_div["id"].split(".")[1]))   # "002" -> "2"
                lines = _lines(paragraph_div)
                # Drop the paragraph's own number from the start of the text ("2. The risk...").
                if lines:
                    lines[0] = re.sub(rf"^{paragraph}\.\s*", "", lines[0])
                chunks.extend(
                    _make_chunks(
                        lines,
                        f"{SOURCE}:art_{number}:par_{paragraph}",
                        "article",
                        number,
                        paragraph,
                        title,
                        url,
                    )
                )
        else:
            # An article without numbered paragraphs (for example Article 3, Definitions).
            # Take every line of the article, then drop its number and heading lines.
            body = [
                line
                for line in _lines(div)
                if line != title and not re.fullmatch(r"Article \d+", line)
            ]
            chunks.extend(
                _make_chunks(body, f"{SOURCE}:art_{number}", "article", number, "", title, url)
            )

    # --- Annexes: <div id="anx_III"> ---
    for div in soup.find_all("div", id=re.compile(r"^anx_[IVX]+$")):
        roman = div["id"].split("_")[1]
        headings = [clean_text(p.get_text(" ")) for p in div.find_all("p", class_="oj-doc-ti")]
        title = headings[1] if len(headings) > 1 else ""
        lines = [line for line in _lines(div) if line not in headings]
        chunks.extend(
            _make_chunks(
                lines,
                f"{SOURCE}:anx_{roman}",
                "annex",
                f"Annex {roman}",
                "",
                title,
                f"{ELI_URL}#anx_{roman}",
            )
        )

    return chunks

