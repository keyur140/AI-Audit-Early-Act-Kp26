"""Parse the raw downloads into cleaned chunk files.

Reads regulations/raw/ and writes one JSON Lines file per source to
regulations/clean/. Those files are what gets embedded and searched.
"""

from __future__ import annotations

from pathlib import Path

from .chunk import Chunk, load_chunks, save_chunks
from .parse_eu import parse_eu_ai_act
from .parse_uk import parse_ico_page, parse_uk_white_paper
from .sources import SOURCES


def build_chunks(regulations_dir: str | Path) -> dict[str, list[Chunk]]:
    """Parse every source. Returns {source_id: chunks} and writes the clean files."""
    regulations_dir = Path(regulations_dir)
    by_source: dict[str, list[Chunk]] = {}

    for source in SOURCES:
        folder = regulations_dir / "raw" / source.source_id
        chunks: list[Chunk] = []
        for document in source.documents:
            raw = (folder / document.file_name).read_text(encoding="utf-8")
            if source.source_id == "eu_ai_act":
                chunks += parse_eu_ai_act(raw)
            elif source.source_id == "uk_ai_white_paper":
                chunks += parse_uk_white_paper(raw)
            elif source.source_id == "ico_ai_guidance":
                chunks += parse_ico_page(raw, document.download_url)

        ids = [chunk.chunk_id for chunk in chunks]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate chunk ids in {source.source_id}")
        save_chunks(chunks, regulations_dir / "clean" / f"{source.source_id}.jsonl")
        by_source[source.source_id] = chunks

    return by_source


def load_all_chunks(regulations_dir: str | Path) -> list[Chunk]:
    """Load every cleaned chunk file into one list."""
    chunks: list[Chunk] = []
    for path in sorted((Path(regulations_dir) / "clean").glob("*.jsonl")):
        chunks += load_chunks(path)
    return chunks
