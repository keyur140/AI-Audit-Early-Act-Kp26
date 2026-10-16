"""Command-line entry point. From the project root with src on the path:

    python -m reporting            # template narrative, with related UK passages
    python -m reporting --llm      # the LLM writes the narrative (needs the API key)
    python -m reporting --no-uk    # skip the UK passages (faster: no embedding model)
"""

import argparse
import time
from pathlib import Path

from evaluation.timings import record_timing

from .pipeline import generate_report


def main() -> None:
    parser = argparse.ArgumentParser(prog="reporting")
    parser.add_argument("--llm", action="store_true", help="let the LLM write the narrative")
    parser.add_argument("--no-uk", action="store_true", help="leave out related UK passages")
    args = parser.parse_args()

    retriever = None
    if not args.no_uk:
        from regulation_mapper.index import SentenceTransformerEmbedder, open_index
        from regulation_mapper.retrieval import Retriever

        index_dir = Path("data") / "processed" / "chroma"
        retriever = Retriever(open_index(index_dir), SentenceTransformerEmbedder())

    llm = None
    if args.llm:
        from regulation_mapper.llm import AnthropicLLM

        llm = AnthropicLLM()

    started = time.perf_counter()
    verification = generate_report(".", retriever=retriever, llm=llm)
    record_timing("reporting", time.perf_counter() - started)
    print("Wrote reports/audit_report.md, .html and .pdf")
    print("Checked:", verification["checked"])
    if verification["ok"]:
        print("Verification passed: every cited id exists and every number matches the results file.")
    else:
        print(f"Verification FAILED with {len(verification['errors'])} error(s):")
        for error in verification["errors"]:
            print("  -", error)
        raise SystemExit(1)   # a non-zero exit code signals failure to scripts


if __name__ == "__main__":
    main()
