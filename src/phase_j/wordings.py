"""The six J1 wordings of the EU-UK mapping prompt (frozen in preregistration version 1).

W0_reference is the calibrated v2 prompt (regulation_mapper.compare_uk.MAPPING_PROMPT),
used unchanged. W1 to W5 replace ONLY its block of three label definitions
with a paraphrase that keeps the same meaning; the rest of the prompt (what
the model is given, the fields to return, the rules on citations and quotes)
is identical. So any change in the labels comes from how the definitions are
worded, not from what is asked.
"""

from __future__ import annotations

import hashlib

from regulation_mapper.compare_uk import MAPPING_PROMPT

# The label-definition block inside MAPPING_PROMPT, located by its first and
# last lines so a later edit of the v2 prompt cannot go unnoticed.
_BLOCK_START = "    align           a UK passage sets a comparable expectation"
_BLOCK_END = "the principles before using this label.\n"


def _reference_block() -> str:
    start = MAPPING_PROMPT.index(_BLOCK_START)
    end = MAPPING_PROMPT.index(_BLOCK_END, start) + len(_BLOCK_END)
    return MAPPING_PROMPT[start:end]


PARAPHRASES = {
    "W1_plain": """    align           the UK text shown contains an expectation (an obligation, recommendation or
                    principle) about the same matter that is comparable to the EU requirement; any
                    difference is only minor, in scope or wording. Name any such difference in the
                    explanation and describe it as minor.
    differ          the UK text shown contains an expectation about the same matter, but it differs
                    from the EU requirement in scope, strength or mechanism by more than a minor
                    amount. Name the difference (scope, strength or mechanism) in the explanation.
    no_counterpart  none of the UK text shown contains an expectation about this matter. Text that
                    merely defines a term, describes a technique or mentions the subject without
                    setting an expectation does not count. Look at the requirement's candidate
                    passages and at the principles before choosing this label.
""",
    "W2_questions": """    align           Does a UK passage set an obligation, recommendation or principle on the same
                    matter that is essentially equivalent, differing at most slightly in scope or
                    wording? Then use align. If there is a slight difference, the explanation must
                    state it and call it minor.
    differ          Does a UK passage set an expectation on the same matter whose scope, strength or
                    mechanism differs by more than a minor amount? Then use differ, and state in the
                    explanation which of scope, strength or mechanism differs.
    no_counterpart  Does no UK passage shown set any expectation on this matter? Then use
                    no_counterpart. Passages that only define a term, describe a technique or touch
                    on the topic without setting an expectation are not counterparts. Review the
                    candidate passages and the principles before choosing it.
""",
    "W3_terse": """    align           same matter; comparable UK expectation (obligation, recommendation or
                    principle); differences, if any, are minor and limited to scope or wording. The
                    explanation names any minor difference and calls it minor.
    differ          same matter; a UK expectation exists; it differs by more than a minor degree in
                    scope, strength or mechanism. The explanation names which.
    no_counterpart  no expectation on this matter in any UK passage shown. Definitions, descriptions
                    of techniques and passing mentions do not count as expectations. Consult the
                    candidate passages and the principles first.
""",
    "W4_choose_when": """    align           Choose this when the UK passages express an expectation on the same subject
                    that matches the EU requirement apart from small differences of scope or
                    phrasing. Any such small difference must be identified in the explanation as
                    minor.
    differ          Choose this when the UK passages express an expectation on the same subject but
                    it is materially different in its scope, its strength or its mechanism. The
                    explanation must identify the material difference.
    no_counterpart  Choose this when the UK passages shown express no expectation on the subject at
                    all. Defining a term, describing a method or referring to the subject without an
                    expectation does not make a passage a counterpart. Before choosing this, check
                    the requirement's candidate passages and the principles.
""",
    "W5_formal": """    align           A UK passage establishes an expectation (whether an obligation, a
                    recommendation or a principle) concerning the same matter, and it departs from
                    the EU requirement only in minor respects of scope or wording. Where such a
                    departure exists, the explanation shall identify it and characterise it as minor.
    differ          A UK passage establishes an expectation concerning the same matter, but it
                    departs from the EU requirement in scope, strength or mechanism in a respect
                    that is more than minor. The explanation shall identify that respect.
    no_counterpart  No UK passage shown establishes an expectation concerning this matter. A
                    passage that only defines a term, describes a technique or refers to the topic
                    without establishing an expectation is not a counterpart. Consider the
                    requirement's candidate passages and the principles before selecting this label.
""",
}


def label_block(wording: str) -> str:
    """The label-definition block of one wording."""
    if wording == "W0_reference":
        return _reference_block()
    return PARAPHRASES[wording]


def prompt_for(wording: str) -> str:
    """The full system prompt for one wording."""
    if wording == "W0_reference":
        return MAPPING_PROMPT
    return MAPPING_PROMPT.replace(_reference_block(), PARAPHRASES[wording])


def wording_hash(wording: str) -> str:
    """First 12 hex digits of the SHA-256 of the full prompt, recorded in the preregistration."""
    return hashlib.sha256(prompt_for(wording).encode("utf-8")).hexdigest()[:12]
