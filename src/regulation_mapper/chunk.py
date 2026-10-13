"""The Chunk type: one retrievable piece of regulation or guidance text.

A chunk is the unit the retriever returns and the unit a report cites. Its
`text` is always copied from a downloaded official document, never written or
paraphrased by this code or by an LLM.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Chunk:
    """One piece of source text plus the metadata needed to cite and filter it.

    Attributes:
        chunk_id: Unique, stable id, for example "eu_ai_act:art_10:par_2:p1".
            Reports cite this id.
        text: The source text of this chunk, verbatim.
        source: Short id of the document, for example "eu_ai_act".
        jurisdiction: "EU" or "UK".
        section_type: "article", "recital", "annex" (EU AI Act) or "section"
            (UK documents).
        article: For the AI Act, the article number as text ("10"), the annex
            ("Annex III") or the recital ("Recital 27"). For UK documents, the
            section heading, because they have no articles.
        paragraph: Paragraph number within the article as text ("2"), or ""
            when the article has no numbered paragraphs. For UK documents, the
            numbered paragraph a chunk starts at, when there is one.
        title: Heading of the article or section, for example
            "Data and data governance".
        context: A short lead-in copied from the source, shown before `text`
            when the chunk is the continuation of a longer paragraph.
        url: Where a person can read this part of the official document.
    """

    chunk_id: str
    text: str
    source: str
    jurisdiction: str
    section_type: str
    article: str
    paragraph: str
    title: str = ""
    context: str = ""
    url: str = ""

    def citation(self) -> str:
        """A human-readable reference, for example "EU AI Act, Article 10(2)"."""
        if self.source == "eu_ai_act":
            if self.section_type == "article":
                paragraph = f"({self.paragraph})" if self.paragraph else ""
                return f"EU AI Act, Article {self.article}{paragraph}"
            return f"EU AI Act, {self.article}"
        label = {
            "uk_ai_white_paper": "UK AI regulation white paper",
            "ico_ai_guidance": "ICO guidance on AI and data protection",
        }.get(self.source, self.source)
        return f"{label}, {self.article}" + (f", {self.title}" if self.title else "")

    def text_for_embedding(self) -> str:
        """The text that is embedded and shown to the LLM.

        A header and the lead-in are placed before the verbatim text so that a
        chunk such as "(d) the adoption of appropriate measures..." still
        carries which article and sentence it belongs to.
        """
        header = self.citation()
        if self.title and self.title not in header:
            header += f" - {self.title}"
        parts = [header]
        if self.context:
            parts.append(self.context)
        parts.append(self.text)
        return "\n".join(parts)

    def metadata(self) -> dict[str, str]:
        """Everything except the text, as a flat dict of strings (for Chroma)."""
        data = asdict(self)
        del data["text"]
        return data


def save_chunks(chunks: list[Chunk], path: str | Path) -> None:
    """Write chunks to a JSON Lines file (one JSON object per line)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            # ensure_ascii=False keeps characters such as quotation marks readable.
            f.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")


def load_chunks(path: str | Path) -> list[Chunk]:
    """Read chunks back from a JSON Lines file."""
    chunks = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            chunks.append(Chunk(**json.loads(line)))   # ** unpacks the dict into named arguments
    return chunks
