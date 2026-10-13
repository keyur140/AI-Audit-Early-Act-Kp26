"""Small text helpers shared by the parsers."""

from __future__ import annotations

import re
import unicodedata

# The embedding model reads at most 256 tokens, roughly 1,000 characters of
# legal English. Longer chunks would be silently cut off when embedded.
MAX_CHUNK_CHARS = 1000


def clean_text(text: str) -> str:
    """Normalise whitespace and unusual space characters.

    Official Journal HTML uses non-breaking spaces (as in "Article\\xa09").
    NFKC normalisation turns those into ordinary spaces. No words are changed.
    """
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip()


def split_long_line(line: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split one over-long line at sentence ends so each piece fits max_chars."""
    if len(line) <= max_chars:
        return [line]
    # Split after ". ", "; " or ": " while keeping the punctuation (a "lookbehind").
    sentences = re.split(r"(?<=[.;:])\s+", line)
    pieces: list[str] = []
    current = ""
    for sentence in sentences:
        if current and len(current) + 1 + len(sentence) > max_chars:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)
    # A single sentence can still be too long: cut it at word boundaries.
    result: list[str] = []
    for piece in pieces:
        while len(piece) > max_chars:
            cut = piece.rfind(" ", 0, max_chars)   # last space before the limit
            cut = cut if cut > 0 else max_chars
            result.append(piece[:cut])
            piece = piece[cut:].strip()
        result.append(piece)
    return result


def group_lines(lines: list[str], max_chars: int = MAX_CHUNK_CHARS) -> list[list[str]]:
    """Pack consecutive lines into groups of at most max_chars characters.

    Lines are never reordered and never dropped: joining all groups gives back
    the original lines.
    """
    groups: list[list[str]] = []
    current: list[str] = []
    size = 0
    for raw_line in lines:
        for line in split_long_line(raw_line, max_chars):
            if current and size + len(line) + 1 > max_chars:
                groups.append(current)
                current, size = [], 0
            current.append(line)
            size += len(line) + 1
    if current:
        groups.append(current)
    return groups
