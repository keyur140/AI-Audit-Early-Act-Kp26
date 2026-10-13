"""Retrieval: find the chunks most similar to a question, with optional filters.

Example:

    retriever = Retriever(open_index("data/processed/chroma"), embedder)
    hits = retriever.search("examination of training data for bias",
                            k=5, source="eu_ai_act", article=["9", "10"])
    for hit in hits:
        print(hit.score, hit.chunk.citation())
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .chunk import Chunk
from .index import Embedder

# The metadata fields a search can be filtered on.
FILTER_FIELDS = ("source", "jurisdiction", "section_type", "article", "paragraph")


@dataclass
class RetrievedChunk:
    """One search hit."""

    chunk: Chunk
    score: float    # cosine similarity: 1.0 = same direction, 0 = unrelated
    rank: int       # 1 = best match


def build_where(**filters) -> dict | None:
    """Translate keyword filters into Chroma's filter syntax.

    `**filters` collects any named arguments into a dict. Each value may be a
    single string or a list of strings (meaning "any of these"). Filters that
    are None are ignored.

        build_where(source="eu_ai_act", article=["9", "10"])
        -> {"$and": [{"source": "eu_ai_act"}, {"article": {"$in": ["9", "10"]}}]}
    """
    conditions = []
    for name, value in filters.items():
        if value is None:
            continue
        if name not in FILTER_FIELDS:
            raise ValueError(f"Cannot filter on {name!r}. Choose from {FILTER_FIELDS}")
        if isinstance(value, (list, tuple, set)):
            conditions.append({name: {"$in": [str(v) for v in value]}})
        else:
            conditions.append({name: str(value)})

    if not conditions:
        return None
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}


class Retriever:
    """Searches a Chroma collection with the same embedder that built it."""

    def __init__(self, collection, embedder: Embedder):
        built_with = (collection.metadata or {}).get("embedding_model")
        if built_with and built_with != embedder.name:
            # Vectors from two different models cannot be compared.
            raise ValueError(
                f"Index was built with {built_with!r} but the embedder is {embedder.name!r}."
            )
        self.collection = collection
        self.embedder = embedder

    def search(
        self,
        query: str,
        k: int = 5,
        *,   # the filters below must be passed by name
        source=None,
        jurisdiction=None,
        section_type=None,
        article=None,
        paragraph=None,
    ) -> list[RetrievedChunk]:
        """Return the k chunks most similar to `query`, best first."""
        where = build_where(
            source=source,
            jurisdiction=jurisdiction,
            section_type=section_type,
            article=article,
            paragraph=paragraph,
        )
        query_vector = np.asarray(self.embedder.encode([query]), dtype=float)[0].tolist()
        result = self.collection.query(
            query_embeddings=[query_vector],
            n_results=k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        # Chroma returns one list per query; we sent one query, so take index 0.
        hits = []
        rows = zip(result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0])
        for rank, (chunk_id, text, metadata, distance) in enumerate(rows, start=1):
            chunk = Chunk(text=text, **metadata)   # metadata holds every other Chunk field
            hits.append(RetrievedChunk(chunk=chunk, score=1.0 - float(distance), rank=rank))
        return hits

    def get(self, chunk_ids: list[str]) -> list[Chunk]:
        """Fetch chunks by id, in the order asked for. Unknown ids are skipped."""
        result = self.collection.get(ids=chunk_ids, include=["documents", "metadatas"])
        by_id = {
            chunk_id: Chunk(text=text, **metadata)
            for chunk_id, text, metadata in zip(
                result["ids"], result["documents"], result["metadatas"]
            )
        }
        return [by_id[chunk_id] for chunk_id in chunk_ids if chunk_id in by_id]
