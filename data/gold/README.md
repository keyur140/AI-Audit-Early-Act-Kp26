# Gold-standard data for the evaluation

These files are the human reference the pipeline is scored against. A gold standard is only worth something if a person wrote or checked it, so every file here needs your review before its results go in the dissertation.

| File | What it is | Status |
|---|---|---|
| `retrieval_questions.json` | 15 questions about the AI Act, each with the chunk ids that answer it. Used for recall at k. | Draft written by the coding assistant. Review each question and expected chunk. Add UK questions. |
| `risk_cases.json` | 10 short system descriptions with an expected risk tier. Used for risk-classification accuracy. | Draft written by the coding assistant. The tiers are a first reading, not legal determinations. Review with your supervisor and add harder cases. |
| `requirement_checklist.csv` | One row per passage of Articles 9 to 15. You fill in the gold columns. | Empty template. Write the gold columns yourself, without looking at the LLM's output first. |
| `manual_audit.csv` | One row per automated check. You fill in the status you would give after your own audit. | Empty template. Do your manual audit before reading the automated statuses, to avoid anchoring. |

## How to fill in the templates

`requirement_checklist.csv`, for each passage:

- `contains_requirement`: `yes` or `no`.
- `gold_requirements`: the obligations in your own words, one per line inside the cell.
- `gold_testability`: `automatic`, `semi_automatic` or `human`. If a passage holds several requirements with different classes, give the class of the main one and explain in `reviewer_notes`.

`manual_audit.csv`, for each check:

- `manual_status`: `pass`, `fail` or `needs_review`, from your own inspection of the model and data.
- `manual_notes`: what you looked at and why you decided as you did.

## Why the assistant did not fill in the last two

The extractor being evaluated is an LLM, and so is the assistant. A checklist written by one LLM to score another would measure agreement between models, not correctness.

Record in `docs/research_log.md` when you reviewed each file and what you changed.
