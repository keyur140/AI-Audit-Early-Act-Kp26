"""Command-line entry point. Run from the project root with src on the path.

PowerShell:
    $env:PYTHONPATH = "src"
    python -m regulation_mapper download            # fetch the official documents
    python -m regulation_mapper build               # parse them into chunks
    python -m regulation_mapper index               # embed the chunks into Chroma
    python -m regulation_mapper search "bias in training data" --source eu_ai_act
"""

from __future__ import annotations

import argparse
from pathlib import Path

REGULATIONS_DIR = Path("regulations")
INDEX_DIR = Path("data") / "processed" / "chroma"


def main() -> None:
    # argparse builds the command-line interface and its --help text.
    parser = argparse.ArgumentParser(prog="regulation_mapper")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("download", help="download the official documents")
    commands.add_parser("build", help="parse the downloads into chunks")
    commands.add_parser("index", help="embed the chunks and store them in Chroma")
    search = commands.add_parser("search", help="search the index")
    search.add_argument("query")
    search.add_argument("-k", type=int, default=5)
    search.add_argument("--source")
    search.add_argument("--jurisdiction")
    search.add_argument("--article", nargs="*")   # zero or more values
    args = parser.parse_args()

    if args.command == "download":
        from .sources import download_all

        manifest = download_all(REGULATIONS_DIR)
        print(f"Downloaded {len(manifest)} files. See regulations/SOURCES.md")

    elif args.command == "build":
        from .build import build_chunks

        for source_id, chunks in build_chunks(REGULATIONS_DIR).items():
            print(f"{source_id}: {len(chunks)} chunks")

    elif args.command == "index":
        from .build import load_all_chunks
        from .index import SentenceTransformerEmbedder, build_index

        chunks = load_all_chunks(REGULATIONS_DIR)
        collection = build_index(chunks, INDEX_DIR, SentenceTransformerEmbedder())
        print(f"Indexed {collection.count()} chunks in {INDEX_DIR}")

    elif args.command == "search":
        from .index import SentenceTransformerEmbedder, open_index
        from .retrieval import Retriever

        retriever = Retriever(open_index(INDEX_DIR), SentenceTransformerEmbedder())
        hits = retriever.search(
            args.query,
            k=args.k,
            source=args.source,
            jurisdiction=args.jurisdiction,
            article=args.article or None,
        )
        for hit in hits:
            print(f"{hit.rank}. [{hit.score:.3f}] {hit.chunk.chunk_id}  ({hit.chunk.citation()})")
            print(f"   {hit.chunk.text[:200]}")


if __name__ == "__main__":
    main()
