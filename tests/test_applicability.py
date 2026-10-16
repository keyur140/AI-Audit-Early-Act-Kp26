"""Tests for the applicability filter and how the report uses it.

Passages below copy only the scope-setting opening pattern of real paragraphs;
the rest of the wording is placeholder text.
"""

from regulation_mapper.applicability import SystemProfile, assess, parse_points, scope_exclusion
from regulation_mapper.chunk import Chunk
from regulation_mapper.extract import ExtractionResult, Requirement

CREDIT = SystemProfile(annex_iii_points=["5(b)"], annex_i_product=False)


def chunk(chunk_id, text, context=""):
    return Chunk(chunk_id, text, "eu_ai_act", "EU", "article", "12", "3", context=context)


def test_parse_points():
    assert parse_points("1 (a)") == ["1(a)"]
    assert parse_points("1, 6 and 7") == ["1", "6", "7"]
    assert parse_points("5(b) or 5(c)") == ["5(b)", "5(c)"]


def test_paragraph_scoped_to_another_annex_iii_point_is_excluded():
    passage = chunk("a", "For high-risk AI systems referred to in point 1 (a), of Annex III, sample duties apply:")
    assert "point 1(a)" in scope_exclusion(passage, CREDIT)


def test_matching_point_or_whole_area_is_not_excluded():
    assert scope_exclusion(chunk("a", "For high-risk AI systems referred to in point 5(b) of Annex III, x."), CREDIT) == ""
    assert scope_exclusion(chunk("a", "For high-risk AI systems referred to in point 5 of Annex III, x."), CREDIT) == ""
    assert scope_exclusion(chunk("a", "For high-risk AI systems referred to in points 1, 5 and 7 of Annex III, x."), CREDIT) == ""
    # A different letter in the same area does not cover point 5(b).
    assert scope_exclusion(chunk("a", "For high-risk AI systems referred to in point 5(a) of Annex III, x."), CREDIT) != ""


def test_reference_outside_the_opening_condition_is_ignored():
    # Mentioning Annex III later in a sentence does not limit the paragraph's scope.
    passage = chunk("a", "Providers shall keep sample records, including for systems in point 1 (a), of Annex III.")
    assert scope_exclusion(passage, CREDIT) == ""


def test_later_part_uses_the_paragraphs_lead_in():
    later_part = chunk("a:p2", "(c) a sample item;", context="For high-risk AI systems referred to in point 1 (a), of Annex III, the sample shall provide:")
    assert scope_exclusion(later_part, CREDIT) != ""


def test_annex_i_product_condition():
    passage = chunk("a", "Where a high-risk AI system related to a product covered by the legislation listed in Section A of Annex I is placed on the market, x.")
    assert "Annex I" in scope_exclusion(passage, CREDIT)
    assert scope_exclusion(passage, SystemProfile(["5(b)"], annex_i_product=True)) == ""
    # "Annex III" must not be mistaken for "Annex I".
    assert scope_exclusion(chunk("a", "Where a sample product is listed in Annex III point 5, x."), CREDIT) == ""


def test_requirement_is_excluded_only_if_every_cited_passage_excludes_it():
    scoped = chunk("scoped", "For high-risk AI systems referred to in point 1 (a), of Annex III, sample duties apply:")
    general = chunk("general", "High-risk AI systems shall keep sample records.")

    def req(rid, ids):
        return Requirement(rid, "t", "eu_ai_act", "EU", "12", ["3"], ids, "q", "automatic", "r", True)

    extraction = [ExtractionResult("ok", "12", "fake", [], [
        req("R1", ["scoped"]),
        req("R2", ["scoped", "general"]),
        req("R3", ["general"]),
    ])]
    decisions = assess(extraction, {"scoped": scoped, "general": general}, CREDIT)
    assert [decisions[r].applicable for r in ["R1", "R2", "R3"]] == [False, True, True]
    assert decisions["R1"].scope_chunk_id == "scoped"
