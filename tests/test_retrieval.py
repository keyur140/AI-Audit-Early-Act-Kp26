"""Tests for the vector index and retrieval, using a tiny fake embedder.

The fake embedder counts words, so two texts are "similar" when they share
words. That is enough to test the plumbing without downloading a real model.
"""

import re
import zlib

import numpy as np
import pytest

from regulation_mapper.chunk import Chunk
from regulation_mapper.index import build_index, open_index
from regulation_mapper.retrieval import Retriever, build_where


class WordCountEmbedder:
    """Maps each word to one of 256 slots and counts occurrences."""

    name = "fake-word-count"

    def encode(self, texts):
        vectors = np.zeros((len(texts), 256))
        for row, text in enumerate(texts):
            for word in re.findall(r"[a-z]+", text.lower()):
                # crc32 is a stable hash (Python's built-in hash() changes between runs).
                vectors[row, zlib.crc32(word.encode()) % 256] += 1
            norm = np.linalg.norm(vectors[row])
            if norm:
                vectors[row] /= norm
        return vectors


def make_chunk(chunk_id, text, source="eu_ai_act", jurisdiction="EU", article="1", paragraph="1"):
    return Chunk(
        chunk_id=chunk_id, text=text, source=source, jurisdiction=jurisdiction,
        section_type="article", article=article, paragraph=paragraph, title="", url="http://x",
    )


CHUNKS = [
    make_chunk("eu:a", "apples and oranges are fruit", article="1"),
    make_chunk("eu:b", "logging of events and record keeping", article="2"),
    make_chunk("eu:c", "bias in training data sets", article="3"),
    make_chunk("uk:a", "bias and discrimination in data", source="ico_ai_guidance", jurisdiction="UK", article="Fairness", paragraph=""),
]


@pytest.fixture
def retriever(tmp_path):
    embedder = WordCountEmbedder()
    return Retriever(build_index(CHUNKS, tmp_path / "index", embedder), embedder)


def test_build_where_translates_filters():
    assert build_where() is None
    assert build_where(source="eu_ai_act", article=None) == {"source": "eu_ai_act"}
    assert build_where(source="eu_ai_act", article=["9", 10]) == {
        "$and": [{"source": "eu_ai_act"}, {"article": {"$in": ["9", "10"]}}]
    }
    with pytest.raises(ValueError):
        build_where(colour="red")


def test_search_ranks_the_best_match_first(retriever):
    hits = retriever.search("record keeping and logging", k=2)
    assert hits[0].chunk.chunk_id == "eu:b"
    assert hits[0].rank == 1
    assert hits[0].score > hits[1].score
    assert hits[0].chunk == CHUNKS[1]            # the chunk comes back complete and unchanged


def test_search_filters_by_jurisdiction_source_and_article(retriever):
    assert retriever.search("bias in data", k=1)[0].chunk.chunk_id in {"eu:c", "uk:a"}
    assert retriever.search("bias in data", k=1, jurisdiction="UK")[0].chunk.chunk_id == "uk:a"
    assert retriever.search("bias in data", k=1, source="eu_ai_act")[0].chunk.chunk_id == "eu:c"
    hits = retriever.search("bias in data", k=4, source="eu_ai_act", article=["1", "2"])
    assert {h.chunk.chunk_id for h in hits} == {"eu:a", "eu:b"}   # article 3 is filtered out


def test_get_returns_chunks_by_id_and_skips_unknown_ids(retriever):
    chunks = retriever.get(["uk:a", "missing", "eu:a"])
    assert [c.chunk_id for c in chunks] == ["uk:a", "eu:a"]


def test_index_persists_on_disk_and_is_rebuilt_cleanly(tmp_path):
    embedder = WordCountEmbedder()
    build_index(CHUNKS, tmp_path / "index", embedder)
    assert open_index(tmp_path / "index").count() == 4
    build_index(CHUNKS[:2], tmp_path / "index", embedder)     # rebuilding replaces the old index
    assert open_index(tmp_path / "index").count() == 2


def test_retriever_rejects_a_different_embedding_model(tmp_path):
    collection = build_index(CHUNKS, tmp_path / "index", WordCountEmbedder())
    other = WordCountEmbedder()
    other.name = "some-other-model"
    with pytest.raises(ValueError):
        Retriever(collection, other)
