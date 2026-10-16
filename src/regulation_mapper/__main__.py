"""Command-line entry point. Run from the project root with src on the path.

PowerShell:
    $env:PYTHONPATH = "src"
    python -m regulation_mapper download            # fetch the official documents
    python -m regulation_mapper build               # parse them into chunks
    python -m regulation_mapper index               # embed the chunks into Chroma
    python -m regulation_mapper search "bias in training data" --source eu_ai_act
    python -m regulation_mapper extract             # LLM: requirements from Articles 9 to 15
    python -m regulation_mapper classify            # LLM: risk tier of the system description
    python -m regulation_mapper compare --model claude-sonnet-5-5 --max-cost 2
                                                    # LLM: EU Articles 9 to 15 compared with UK sources

The last three call the LLM and need ANTHROPIC_API_KEY in a .env file.
"""

from __future__ import annotations

import argparse
import json
import time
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
    compare = commands.add_parser("compare", help="LLM: compare Articles 9 to 15 with UK sources")
    compare.add_argument("--model", default="claude-sonnet-5-5")
    compare.add_argument("--max-cost", type=float, default=2.0, help="spending cap in US dollars")
    compare.add_argument("--output", default=str(RESULTS_DIR / "uk_comparison.json"))
    compare.add_argument(
        "--resume", action="store_true",
        help="keep the principles and articles already in --output; map only the missing articles",
    )
    args = parser.parse_args()
    started = time.perf_counter()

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

    elif args.command == "compare":
        from .applicability import assess, load_profile
        from .build import load_all_chunks
        from .compare_uk import (
            UKComparison,
            extract_principles,
            load_comparison,
            map_article,
            principle_passages,
            retrieve_ico_candidates,
            save_comparison,
        )
        from .extract import load_extraction
        from .index import SentenceTransformerEmbedder, open_index
        from .llm import AnthropicLLM, LLMError
        from .retrieval import Retriever

        chunks = load_all_chunks(REGULATIONS_DIR)
        extraction = load_extraction(RESULTS_DIR / "requirements.json")
        decisions = assess(
            extraction,
            {c.chunk_id: c for c in chunks},
            load_profile(Path("data") / "processed" / "system_profile.json"),
        )
        retriever = Retriever(open_index(INDEX_DIR), SentenceTransformerEmbedder())
        llm = AnthropicLLM(model=args.model, max_cost_usd=args.max_cost)

        wp_passages = principle_passages(chunks)
        articles = []
        principles = []
        done = set()
        previous_usage = []
        if args.resume and Path(args.output).exists():
            # Keep what an earlier, interrupted run already produced.
            earlier = load_comparison(args.output)
            if earlier.model != args.model:
                raise SystemExit(f"{args.output} was made with {earlier.model}, not {args.model}.")
            principles, articles = earlier.principles, earlier.articles
            done = {a.eu_article for a in articles}
            usage_file = Path(args.output).with_suffix(".usage.json")
            if usage_file.exists():
                previous_usage = json.loads(usage_file.read_text(encoding="utf-8"))["calls"]
            print(f"Resuming: keeping {len(principles)} principles and Articles {sorted(done, key=int)}")
        try:
            if not principles:
                principles = extract_principles(wp_passages, llm)
            grounded = [p for p in principles if p.grounded]
            print(f"UK principles: {len(principles)} total, {len(grounded)} grounded, "
                  f"spent about ${llm.cost_usd():.2f}")
            for result in extraction:
                if result.article not in IN_SCOPE_ARTICLES or result.article in done:
                    continue
                requirements = [
                    r for r in result.requirements
                    if r.grounded and decisions[r.requirement_id].applicable
                ]
                ico_passages, candidates = retrieve_ico_candidates(retriever, requirements)
                article = map_article(
                    result.article, requirements, grounded, wp_passages + ico_passages, llm, candidates
                )
                articles.append(article)
                ok = sum(m.grounded for m in article.mappings)
                flagged = sum(m.consistency_flag or m.weak_differ_flag for m in article.mappings)
                print(f"Article {result.article}: {len(requirements)} requirements, {len(ico_passages)} ICO "
                      f"passages, {len(article.mappings)} mapped, {ok} grounded, {flagged} flagged, "
                      f"{len(article.unmapped)} unmapped, spent about ${llm.cost_usd():.2f}")
        except LLMError as error:
            print(f"Stopped: {error}")
        articles.sort(key=lambda a: int(a.eu_article))   # keep article order after a resume
        save_comparison(UKComparison(args.model, principles, articles), args.output)
        # The usage file covers every call made for this output, across resumed runs.
        all_calls = previous_usage + llm.usage_log
        previous_cost = AnthropicLLM.__new__(AnthropicLLM)   # reuse the price calculation only
        previous_cost.usage_log = all_calls
        Path(args.output).with_suffix(".usage.json").write_text(
            json.dumps({"model": args.model, "estimated_cost_usd": previous_cost.cost_usd(),
                        "calls": all_calls}, indent=2),
            encoding="utf-8",
        )
        print(f"Saved {args.output} (this run about ${llm.cost_usd():.2f}, "
              f"all runs for this file about ${previous_cost.cost_usd():.2f})")

    if args.command in ("extract", "classify", "compare"):
        from evaluation.timings import record_timing

        record_timing(f"regulation_mapper_{args.command}", time.perf_counter() - started)


if __name__ == "__main__":
    main()
