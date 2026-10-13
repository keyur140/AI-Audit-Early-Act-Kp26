"""Embeddings and the Chroma vector store.

An embedding turns a piece of text into a list of numbers (a vector) so that
texts with similar meaning get vectors that point in similar directions.
Chroma stores the vectors on disk and finds the ones closest to a query.

The embedder is passed in as an object with one method, encode(texts). That
keeps the rest of the code independent of the model, and lets the tests use a
tiny fake embedder instead of downloading a real model.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

import chromadb
import numpy as np

from .chunk import Chunk

DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "regulations"


# A Protocol is Python's structural interface: any class with a matching
# encode() method counts as an Embedder, without declaring that it implements it.
class Embedder(Protocol):
    name: str

    def encode(self, texts: list[str]) -> np.ndarray:
        """Return one row of numbers per text."""
        ...


class SentenceTransformerEmbedder:
    """Embedder backed by a sentence-transformers model, run locally on the CPU."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        # Imported here, not at the top of the file, because loading the
        # library takes several seconds and the tests do not need it.
        from sentence_transformers import SentenceTransformer

        self.name = model_name
        self._model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> np.ndarray:
        # normalize_embeddings=True scales every vector to length 1, so cosine
        # similarity depends only on direction.
        return self._model.encode(
            texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False
        )


def build_index(
    chunks: list[Chunk], index_dir: str | Path, embedder: Embedder, batch_size: int = 500
):
    """Embed every chunk and store it in a fresh Chroma collection.

    Any existing collection is replaced, so the index always matches the
    cleaned chunk files exactly. Returns the collection.
    """
    client = chromadb.PersistentClient(path=str(index_dir))
    existing = [collection.name for collection in client.list_collections()]
    if COLLECTION_NAME in existing:
        client.delete_collection(COLLECTION_NAME)
    collection = client.create_collection(
        COLLECTION_NAME,
        # "cosine" makes Chroma rank by the angle between vectors.
        metadata={"hnsw:space": "cosine", "embedding_model": embedder.name},
    )

    for start in range(0, len(chunks), batch_size):   # step through the list in batches
        batch = chunks[start : start + batch_size]
        vectors = embedder.encode([chunk.text_for_embedding() for chunk in batch])
        collection.add(
            ids=[chunk.chunk_id for chunk in batch],
            documents=[chunk.text for chunk in batch],          # the verbatim text
            metadatas=[chunk.metadata() for chunk in batch],
            embeddings=np.asarray(vectors, dtype=float).tolist(),
        )
    return collection


def open_index(index_dir: str | Path):
    """Open the collection built by build_index."""
    client = chromadb.PersistentClient(path=str(index_dir))
    return client.get_collection(COLLECTION_NAME)
