"""Which requirement each group of checks gives evidence for.

PROVISIONAL: these are article-level pointers only, taken from the dissertation
scope (EU AI Act, Regulation (EU) 2024/1689, Articles 9 to 15). They have not
yet been checked against the official text. Phase 3 downloads the regulation
from EUR-Lex; after that, each reference must be verified and narrowed to the
exact paragraph using the downloaded text, not from memory.

A reference says "this check produces evidence relevant to this article".
It does not say the article is satisfied or breached.
"""

DATA_GOVERNANCE = "EU AI Act Art. 10"
ACCURACY = "EU AI Act Art. 15"
# Fairness checks look for bias in outcomes. They are filed under Art. 10 for
# now; whether Art. 10, Art. 15 or both is the better home is a Phase 3 question.
FAIRNESS = "EU AI Act Art. 10"
ROBUSTNESS = "EU AI Act Art. 15"
EXPLAINABILITY = "EU AI Act Art. 13"
RECORD_KEEPING = "EU AI Act Art. 12"
DOCUMENTATION = "EU AI Act Art. 11"
