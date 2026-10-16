# Guide: filling in the gold standard and the manual audit

This guide covers the files in `data/gold/` that you fill in yourself. The project code never fills in your judgement columns. It only creates the empty templates and checks their format.

## Order of work

Do the steps in this order to avoid being anchored by the pipeline's answers:

1. **Manual audit first** (`manual_audit.csv`). Inspect the models and data yourself before reading `results/audit_results.json` or the report.
2. **Missed requirements** (`missed_requirements.csv`). Read Articles 9 to 15 in the official text and note obligations, before looking at the extracted list.
3. **Judge the extracted requirements** (`requirement_gold.csv`).
4. **Review the drafts** `retrieval_questions.json` and `risk_cases.json`, which the assistant wrote and you have not yet checked.

Time yourself throughout with the timer (see the end of this guide).

## Commands

Run these from the project root, with the virtual environment active and `$env:PYTHONPATH = "src"` set:

| Command | What it does |
|---|---|
| `python -m evaluation.templates` | Creates the empty templates. Refuses to overwrite a file that already has entries. |
| `python -m evaluation.validate_gold` | Checks your files for missing or invalid values. It never changes them. |
| `python -m evaluation.timer start "label"` | Starts timing a work session. |
| `python -m evaluation.timer stop` | Stops it and records the minutes. |
| `python -m evaluation.timer summary` | Total time recorded so far. |
| `python -m evaluation.harness` | Scores the pipeline against your files (see `src/evaluation/harness.py`). |

Allowed values are not case sensitive. Leave a cell empty if you have not decided yet: the validator reports empty cells as warnings, not errors.

## `requirement_gold.csv`: one row per extracted requirement

Reference columns (filled in by the template; do not edit):

| Column | Meaning |
|---|---|
| `requirement_id` | The extractor's id, for example `REQ-10-04`. |
| `article`, `paragraphs` | Where the requirement comes from. |
| `chunk_ids` | The passage(s) the extractor cited. Find them in `regulations/clean/eu_ai_act.jsonl`. |
| `extracted_text` | The requirement as the extractor worded it. |

Your columns:

| Column | Allowed values | How to decide |
|---|---|---|
| `is_requirement` | `yes`, `no` | `yes` if the cited passage really places an obligation of this kind on the provider or deployer. `no` if it is a definition, a power of an authority, a permission, a duplicate, or not in the passage. |
| `correctly_stated` | `yes`, `partly`, `no` | Does `extracted_text` say what the passage says, with no conditions added or dropped? `partly` if it is the right obligation but loses or adds a detail. Leave empty when `is_requirement` is `no`. |
| `gold_testability` | `automatic`, `semi_automatic`, `human` | Your own judgement, using the same definitions the extractor was given. **automatic**: a program can check it from a model, dataset or log with no human judgement. **semi_automatic**: a program can produce evidence but a person must judge whether it is enough. **human**: it concerns a process, document or judgement only a person can review. |
| `applies_to_system` | `yes`, `no` | Does it apply to the German Credit system as described in `data/processed/system_description.txt` and `system_profile.json`? |
| `notes` | free text | Anything that explains a hard call. |

Do not look at the extractor's own testability or applicability before filling in yours. The template leaves them out on purpose.

## `missed_requirements.csv`: obligations the extractor did not produce

Fill in one row per obligation in Articles 9 to 15 that has no matching row in `requirement_gold.csv`. The template has 15 blank rows (`MISSED-01` to `MISSED-15`); add more rows with the next ids if you need them. Unused rows can stay blank.

| Column | Allowed values | How to decide |
|---|---|---|
| `missed_id` | keep as given | |
| `chunk_id` | an existing chunk id | The passage the obligation is in. |
| `requirement_text` | free text | The obligation in your own words. |
| `gold_testability` | `automatic`, `semi_automatic`, `human` | As above. |
| `applies_to_system` | `yes`, `no` | As above. |
| `notes` | free text | |

These rows give the recall of the extractor: requirements it should have found and did not.

## `manual_audit.csv`: one row per automated check

Reference columns: `result_id`, `check`, `requirement_ref`.

| Column | Allowed values | How to decide |
|---|---|---|
| `manual_status` | `pass`, `fail`, `needs_review` | The status you would give after your own inspection. Use the same meanings as the report's "How to read this report" section, and decide your own thresholds before you look at the pipeline's. |
| `manual_value` | a number, `n/a` or empty | The value you measured, if you measured one. |
| `evidence_reviewed` | free text | What you looked at, for example "confusion matrix by age group, notebook 02". |
| `agrees_with_reasoning` | `yes`, `partly`, `no` or empty | Fill in only AFTER your own status is fixed: having now read the pipeline's notes, do you agree with how it reached its status? |
| `notes` | free text | Why you decided as you did. |

## `retrieval_questions.json` and `risk_cases.json`

Both are drafts written by the assistant. Each file's `status` field says `DRAFT`, and the validator warns until you change it. When reviewing:

- Check every expected chunk id answers the question or supports the tier. Open the chunk in `regulations/clean/eu_ai_act.jsonl`.
- Rewrite, remove or add questions and cases as you see fit. Add UK questions, and risk cases that depend on the Article 6(3) exemption.
- When you have finished, change `status` to say who reviewed it and when.

## Timing

Start the timer whenever you work on these files, and stop it when you take a break:

```powershell
python -m evaluation.timer start "manual audit: fairness"
python -m evaluation.timer stop
```

Each session goes into `data/gold/manual_audit_time.csv`. The harness reports the total next to the pipeline's run time, for the efficiency comparison.

## Checking your files

Run `python -m evaluation.validate_gold` as often as you like. Errors (wrong values, unknown ids, missing columns) must be fixed. Warnings about empty cells are expected until you finish.
