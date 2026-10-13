"""Which requirement each group of checks gives evidence for.

These references were checked against the text of Regulation (EU) 2024/1689
downloaded from the official source (see regulations/SOURCES.md). The chunk ids
in REQUIREMENT_CHUNKS point at the exact downloaded passages, and a test
confirms every id exists.

What a reference means: "this check produces technical evidence that is
relevant to this provision". It does not mean the provision is satisfied or
breached, and the choice of provision is an analyst's reading, not a legal
determination. Two caveats in particular:

- Article 10 is about training, validation and testing DATA SETS. The fairness
  checks measure a model's OUTPUTS on a test set, so they are indirect evidence
  for the bias examination in Article 10(2)(f) and (g).
- No automated check here covers Article 9 (risk management system) or
  Article 14 (human oversight). Those need human review.
"""

DATA_GOVERNANCE = "EU AI Act Art. 10(3)"
FAIRNESS = "EU AI Act Art. 10(2)(f)-(g)"
ACCURACY = "EU AI Act Art. 15(1), 15(3)"
ROBUSTNESS = "EU AI Act Art. 15(1), 15(4)"
EXPLAINABILITY = "EU AI Act Art. 13(1)"
RECORD_KEEPING = "EU AI Act Art. 12(1)-(2)"
DOCUMENTATION = "EU AI Act Art. 11(1), 13(3)(b)"

# Reference -> ids of the downloaded chunks that hold the cited text.
REQUIREMENT_CHUNKS = {
    DATA_GOVERNANCE: ["eu_ai_act:art_10:par_3"],
    FAIRNESS: ["eu_ai_act:art_10:par_2:p2"],
    ACCURACY: ["eu_ai_act:art_15:par_1", "eu_ai_act:art_15:par_3"],
    ROBUSTNESS: ["eu_ai_act:art_15:par_1", "eu_ai_act:art_15:par_4"],
    EXPLAINABILITY: ["eu_ai_act:art_13:par_1"],
    RECORD_KEEPING: ["eu_ai_act:art_12:par_1", "eu_ai_act:art_12:par_2"],
    DOCUMENTATION: ["eu_ai_act:art_11:par_1:p1", "eu_ai_act:art_13:par_3:p1"],
}
