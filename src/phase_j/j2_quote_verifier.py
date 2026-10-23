"""J2: is the quote check a valid test of hallucination? (no LLM: altered quotes are built by code)

From the grounded requirements of an extraction run, five kinds of test
quote are made for each requirement and checked against its cited passages:

    original      the genuine quote                                  should be accepted
    one_word      the longest word (4+ letters) replaced             should be NOT_FOUND
    swapped       another requirement's quote, absent from these passages   NOT_FOUND
    invented      a template sentence from regulation vocabulary     should be NOT_FOUND
    shortened     the first words of the genuine quote (about 8 to 40 letters)
                  genuine: must never be NOT_FOUND; may be TOO_SHORT
    generic       a stock phrase that occurs in the passage          shows what a short cut-off lets through
    reworded      the genuine quote with one meaning-preserving word swap ("shall" -> "must")
                  faithful, yet a verbatim check calls it NOT_FOUND: this measures
                  how far "not found" overstates hallucination

Each quote is checked at cut-offs of 10, 20 and 30 letters and digits.
(The "reworded" kind is NOT in preregistration version 1: it was added after
the first J2 results on the v2 Opus file had been seen. It is an added
measurement, not a re-tuned one, and is reported as preregistration
version 2, addition J2-a. All version 1 kinds are reported unchanged.)
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from regulation_mapper.build import load_all_chunks
from regulation_mapper.extract import load_extraction
from regulation_mapper.llm import QUOTE_NOT_FOUND, QUOTE_TOO_SHORT, normalise_for_matching

from . import settings
from .stats import wilson_interval

REPLACEMENT_WORDS = ("tribunal", "quarterly", "voluntary", "merchant", "pigment", "orbital", "harbour")
SUBJECTS = ("The provider", "Each deployer", "The notified body", "The importer", "The operator")
VERBS = ("publish", "certify annually", "store offline", "translate", "register in writing")
OBJECTS = ("training schedule", "audit ledger", "incident hotline", "safety budget", "model passport")
QUALIFIERS = ("within ten working days", "before each quarterly review", "at the request of any user",
              "in every Member State capital", "using an approved template")
GENERIC_PHRASES = ("the high-risk AI system", "high-risk AI systems", "the provider", "shall be",
                   "in accordance with", "referred to in paragraph")
FAITHFUL_SWAPS = (("shall", "must"), ("ensure", "make sure"), ("appropriate", "suitable"), ("in order to", "to"))
KINDS_THAT_SHOULD_FAIL = ("one_word", "swapped", "invented")
GENUINE_KINDS = ("original", "shortened")


def verdict(quote: str, chunks, cutoff: int) -> str:
    """The quote check with a given cut-off: "accepted", QUOTE_NOT_FOUND or QUOTE_TOO_SHORT.

    Same logic as regulation_mapper.llm.quote_problem, whose cut-off is fixed at 20.
    """
    needle = normalise_for_matching(quote)
    if not any(needle in normalise_for_matching(chunk.text) for chunk in chunks):
        return QUOTE_NOT_FOUND
    if len(needle) < cutoff:
        return QUOTE_TOO_SHORT
    return "accepted"


def _absent(quote: str, chunks) -> bool:
    needle = normalise_for_matching(quote)
    return bool(needle) and not any(needle in normalise_for_matching(c.text) for c in chunks)


def one_word_altered(quote: str, chunks) -> str | None:
    words = sorted(set(re.findall(r"[A-Za-z]{4,}", quote)), key=lambda w: (-len(w), w))
    for word in words:
        for replacement in REPLACEMENT_WORDS:
            altered = re.sub(rf"\b{re.escape(word)}\b", replacement, quote, count=1)
            if altered != quote and _absent(altered, chunks):
                return altered
    return None


def invented(rng: np.random.Generator, chunks) -> str | None:
    for _ in range(20):
        sentence = (f"{rng.choice(SUBJECTS)} shall {rng.choice(VERBS)} the {rng.choice(OBJECTS)} "
                    f"{rng.choice(QUALIFIERS)}")
        if _absent(sentence, chunks):
            return sentence
    return None


def shortened(quote: str, target: int) -> str | None:
    """The shortest run of leading words with at least `target` letters and digits, if shorter than the quote."""
    words = quote.split()
    for n in range(1, len(words)):
        prefix = " ".join(words[:n])
        if len(normalise_for_matching(prefix)) >= target:
            return prefix
    return None


def build_cases(requirements, chunks_by_id, seed: int = settings.SEED) -> list[dict]:
    rng = np.random.default_rng(seed)
    cases = []
    grounded = [r for r in requirements if r.grounded]
    for position, requirement in enumerate(grounded):
        cited = [chunks_by_id[c] for c in requirement.chunk_ids if c in chunks_by_id]
        base = {"requirement_id": requirement.requirement_id, "chunks": cited}
        cases.append({**base, "kind": "original", "quote": requirement.source_quote})
        altered = one_word_altered(requirement.source_quote, cited)
        if altered:
            cases.append({**base, "kind": "one_word", "quote": altered})
        for other in grounded[position + 1:] + grounded[:position]:   # the next one that works
            if _absent(other.source_quote, cited):
                cases.append({**base, "kind": "swapped", "quote": other.source_quote})
                break
        made_up = invented(rng, cited)
        if made_up:
            cases.append({**base, "kind": "invented", "quote": made_up})
        for target in settings.J2_SHORTENED_LENGTHS:
            short = shortened(requirement.source_quote, target)
            if short:
                cases.append({**base, "kind": "shortened", "target": target, "quote": short})
        for phrase in GENERIC_PHRASES:
            if not _absent(phrase, cited):
                cases.append({**base, "kind": "generic", "quote": phrase})
                break
        reworded = faithful_reword(requirement.source_quote)
        if reworded:
            cases.append({**base, "kind": "reworded", "quote": reworded})
    return cases


def faithful_reword(quote: str) -> str | None:
    """The quote with the first applicable meaning-preserving swap, or None."""
    for old, new in FAITHFUL_SWAPS:
        if re.search(rf"\b{old}\b", quote):
            return re.sub(rf"\b{old}\b", new, quote, count=1)
    return None


def evaluate(cases: list[dict], source: str) -> pd.DataFrame:
    rows = []
    for case in cases:
        for cutoff in settings.J2_CUTOFFS:
            rows.append({"source": source, "requirement_id": case["requirement_id"], "kind": case["kind"],
                         "target": case.get("target"), "cutoff": cutoff, "quote_chars": len(normalise_for_matching(case["quote"])),
                         "verdict": verdict(case["quote"], case["chunks"], cutoff)})
    return pd.DataFrame(rows)


def summarise(table: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (source, kind, cutoff), part in table.groupby(["source", "kind", "cutoff"]):
        n = len(part)
        row = {"source": source, "kind": kind, "cutoff": cutoff, "n": n}
        for name, value in (("not_found", QUOTE_NOT_FOUND), ("too_short", QUOTE_TOO_SHORT), ("accepted", "accepted")):
            k = int((part["verdict"] == value).sum())
            low, high = wilson_interval(k, n)
            row.update({name: k / n, f"{name}_low": low, f"{name}_high": high})
        out.append(row)
    return pd.DataFrame(out)


def run(root=".", extractions: dict[str, Path] | None = None) -> dict:
    """Run J2 on the v2 Opus extraction and on any other extraction files given {source name: path}."""
    root = Path(root)
    chunks_by_id = {c.chunk_id: c for c in load_all_chunks(root / "regulations")}
    sources = {"v2_opus": root / "results" / "requirements.json"}
    sources.update(extractions or {})
    tables = []
    for name, path in sources.items():
        if not Path(path).exists():
            continue
        requirements = [r for res in load_extraction(path) for r in res.requirements]
        tables.append(evaluate(build_cases(requirements, chunks_by_id), name))
    table = pd.concat(tables, ignore_index=True)
    out_dir = root / settings.RESULTS_DIR / "j2"
    out_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_dir / "cases.csv", index=False)
    summary = summarise(table)
    summary.to_csv(out_dir / "summary.csv", index=False)
    return {"sources": sorted(table["source"].unique()), "cases": len(table)}
