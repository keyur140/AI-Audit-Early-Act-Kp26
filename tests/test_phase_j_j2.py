"""J2: the altered quotes are built correctly and the verdict matches the pipeline's quote check."""

import numpy as np

from phase_j import j2_quote_verifier as j2
from regulation_mapper.chunk import Chunk
from regulation_mapper.llm import QUOTE_NOT_FOUND, QUOTE_TOO_SHORT, quote_problem


def chunk(text, cid="eu:art_1:par_1"):
    return Chunk(chunk_id=cid, source="eu_ai_act", jurisdiction="EU", section_type="article",
                 article="1", paragraph="1", title="t", text=text)


PASSAGE = chunk("Providers shall ensure that the high-risk AI system is tested before it is placed on the market.")


def test_verdict_at_20_matches_quote_problem():
    for quote in ("tested before it is placed on the market", "the high-risk AI system", "tested quarterly"):
        expected = quote_problem(quote, [PASSAGE]) or "accepted"
        assert j2.verdict(quote, [PASSAGE], 20) == expected


def test_cutoff_changes_only_the_too_short_verdict():
    assert j2.verdict("the high-risk AI system", [PASSAGE], 10) == "accepted"
    assert j2.verdict("the high-risk AI system", [PASSAGE], 30) == QUOTE_TOO_SHORT
    assert j2.verdict("invented words here", [PASSAGE], 10) == QUOTE_NOT_FOUND


def test_altered_quotes_are_absent_and_shortened_quotes_present():
    quote = "tested before it is placed on the market"
    altered = j2.one_word_altered(quote, [PASSAGE])
    assert altered and altered != quote and j2.verdict(altered, [PASSAGE], 10) == QUOTE_NOT_FOUND
    short = j2.shortened(quote, 8)
    assert short == "tested before" and j2.verdict(short, [PASSAGE], 10) == "accepted"
    made_up = j2.invented(np.random.default_rng(0), [PASSAGE])
    assert made_up and j2.verdict(made_up, [PASSAGE], 10) == QUOTE_NOT_FOUND
    assert j2.faithful_reword("Providers shall ensure") == "Providers must ensure"
