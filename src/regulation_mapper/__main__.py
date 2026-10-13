"""Command-line entry point. Run from the project root with src on the path.

PowerShell:
    $env:PYTHONPATH = "src"
    python -m regulation_mapper download            # fetch the official documents
    python -m regulation_mapper build               # parse them into chunks
    python -m regulation_mapper index               # embed the chunks into Chroma
    python -m regulation_mapper search "bias in training data" --source eu_ai_act
    python -m regulation_mapper extract             # LLM: requirements from Articles 9 to 15
    python -m regulation_mapper classify            # LLM: risk tier of the system description

The last two call the LLM and need ANTHROPIC_API_KEY in a .env file.
"""

from __future__ import annotations

import argparse
from pathlib import Path

REGULATIONS_DIR = Path("regulations")
INDEX_DIR = Path("data") / "processed" / "chroma"
RESULTS_DIR = Path("results")
SYSTEM_DESCRIPTION = Path("data") / "processed" / "system_description.txt"
IN_SCOPE_ARTICLES = [str(n) for n in range(9, 16)]   # Articles 9 to 15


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
    commands.add_parser("extract", help="LLM: extract requirements from Articles 9 to 15")
    commands.add_parser("classify", help="LLM: classify the risk tier of the system")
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

    elif args.command == "extract":
        from .build import load_all_chunks
        from .extract import extract_for_articles, save_extraction
        from .llm import AnthropicLLM

        llm = AnthropicLLM()
        results = extract_for_articles(load_all_chunks(REGULATIONS_DIR), llm, IN_SCOPE_ARTICLES)
        save_extraction(results, RESULTS_DIR / "requirements.json")
        for result in results:
            grounded = len(result.grounded())
            print(f"Article {result.article}: {len(result.requirements)} requirements, {grounded} grounded")
        print(f"Saved {RESULTS_DIR / 'requirements.json'}")

    elif args.command == "classify":
        import json
        from dataclasses import asdict

        from .index import SentenceTransformerEmbedder, open_index
        from .llm import AnthropicLLM
        from .retrieval import Retriever
        from .risk import classify_risk, retrieve_classification_passages

        description = SYSTEM_DESCRIPTION.read_text(encoding="utf-8")
        retriever = Retriever(open_index(INDEX_DIR), SentenceTransformerEmbedder())
        passages = retrieve_classification_passages(retriever, description)
        result = classify_risk(description, passages, AnthropicLLM())
        output = RESULTS_DIR / "risk_classification.json"
        output.write_text(json.dumps(asdict(result), indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Tier: {result.tier} (grounded: {result.grounded})")
        print(f"Saved {output}")


if __name__ == "__main__":
    main()
