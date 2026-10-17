# Guide: your gold standard and manual audit

This guide covers the files in `data/gold/` that you fill in yourself. The project code never fills in your judgement columns: it only creates empty templates and label-free samples, and checks their format.

`data/gold/README.md` is out of date; this guide is current.

## Do not open these files

They hold the reference data the coding assistant drafted on 2026-10-17, which you withdrew. They are kept only as a record. Opening them while you label would defeat the purpose:

- `data/gold/*_ai_draft.*` (gold standard, manual audit, criteria, time log, retrieval questions, risk cases)
- `notebooks/05_manual_audit_ai_draft.ipynb`
- `results/evaluation/withdrawn_ai_draft_gold/`

## What to fill in

| File | What it is | Rows |
|---|---|---|
| `requirement_gold_sample.csv` | **Start here.** A random sample of the extracted requirements to judge. | 40 |
| `manual_audit_sample.csv` | **Then this.** A random sample of the automated checks to audit yourself. | 10 |
| `missed_requirements.csv` | Obligations in Articles 9 to 15 that the extractor did not produce. | 15 blank, add more if needed |
| `retrieval_questions.json` | Your questions about the Act, with the passage that answers each. | 15 blank entries |
| `risk_cases.json` | Your short system descriptions, with the risk tier you expect. | 10 blank entries |
| `requirement_gold.csv` | All 120 extracted requirements, if you want to judge more than the sample. | 120 |
| `manual_audit.csv` | All 33 checks, if you want to audit more than the sample. | 33 |

Do not judge the same id in both a sample and its full template. If you do, the validator reports a conflict when the two answers differ.

### How the samples were drawn

`python -m evaluation.templates --samples` drew simple random samples without replacement: seed 20261017 for the requirements and 20261018 for the checks. The ids were sorted before sampling, so the same seed always gives the same sample. Rows keep the order of the source files.

The samples show only what you need to find and judge each item: the id, article, paragraph, cited passage ids and the extracted text (requirements), or the check name (checks). They hide every label the tools produced: the extractor's testability, the grounding result, the applicability decision, the pipeline's statuses and values, and its link from a check to a provision.

## Order of work

1. **Requirements sample.** For each row, read the cited passage in `regulations/clean/eu_ai_act.jsonl` (search for the chunk id) and judge the extracted text. Use the Act text only.
2. **Missed requirements.** Read Articles 9 to 15 and list any obligation the extractor did not produce. Recall is only meaningful if you have done this review.
3. **Manual audit sample.** Write down your own criteria first. Then inspect the models and data yourself and give each check a status, before you look at the automated results.
4. **Retrieval questions and risk cases**, in your own words.

Time every session with the timer (see below). Keep the gold standard and the manual audit separate, so each stands on its own.

## Commands

Run these from the project root, with the virtual environment active and `$env:PYTHONPATH = "src"` set:

| Command | What it does |
|---|---|
| `python -m evaluation.validate_gold` | Checks your files for missing or invalid values and conflicts. It never changes them. |
| `python -m evaluation.timer start "label"` | Starts timing a work session. |
| `python -m evaluation.timer stop` | Stops it and records the minutes. |
| `python -m evaluation.timer summary` | Total time recorded so far. |
| `python -m evaluation.harness` | Scores the pipeline against your files, once you have labelled some rows. |

Allowed values are not case sensitive. A row you have not started is simply counted as "not done". In a row you have started, an empty cell is a warning.

## Requirement files (`requirement_gold_sample.csv`, `requirement_gold.csv`)

Reference columns (do not edit): `requirement_id`, `article`, `paragraphs`, `chunk_ids` (the passages the extractor cited), `extracted_text` (the requirement as the extractor worded it).

| Column | Allowed values | How to decide |
|---|---|---|
| `is_requirement` | `yes`, `no` | `yes` if the cited passage really places an obligation of this kind on the provider or deployer. `no` if it is a definition, a power of an authority, a permission, a duplicate, or not in the passage. |
| `correctly_stated` | `yes`, `partly`, `no` | Does `extracted_text` say what the passage says, with no conditions added or dropped? Leave empty when `is_requirement` is `no`. |
| `gold_testability` | `automatic`, `semi_automatic`, `human` | **automatic**: a program can check it from a model, dataset or log with no human judgement. **semi_automatic**: a program can produce evidence but a person must judge whether it is enough. **human**: it concerns a process, document or judgement only a person can review. |
| `applies_to_system` | `yes`, `no` | Does it apply to the German Credit system as described in `data/processed/system_description.txt` and `system_profile.json`? |
| `notes` | free text | Anything that explains a hard call. |

## `missed_requirements.csv`

One row per obligation in Articles 9 to 15 with no matching extracted requirement. Columns: `missed_id` (keep as given), `chunk_id` (an existing chunk id), `requirement_text` (your own words), `gold_testability`, `applies_to_system`, `notes`. Unused rows can stay blank.

## Manual audit files (`manual_audit_sample.csv`, `manual_audit.csv`)

| Column | Allowed values | How to decide |
|---|---|---|
| `manual_status` | `pass`, `fail`, `needs_review` | The status you would give after your own inspection, using criteria you set beforehand. |
| `manual_value` | a number, `n/a` or empty | The value you measured, if you measured one. |
| `evidence_reviewed` | free text | What you looked at, and how. |
| `agrees_with_reasoning` | `yes`, `partly`, `no` or empty | Fill in only AFTER your own status is fixed: having then read the pipeline's notes, do you agree with how it reached its status? |
| `notes` | free text | Why you decided as you did. |

The full `manual_audit.csv` also has a `requirement_ref` column (the pipeline's link to a provision). The sample hides it.

## `retrieval_questions.json` and `risk_cases.json`

Each blank entry shows the format. Fill in the text fields and delete or leave blank any entries you don't need.

- Retrieval: `question` (your own words) and `expected_chunk_ids` (the passage ids that answer it).
- Risk cases: `description`, `expected_tier` (one of the tiers listed in the file's `notes`) and `expected_chunk_ids`.

When you have finished a file, replace its `status` text with who wrote it and when. The validator warns while it still says TEMPLATE.

## What the harness reports from a sample

With a sample, precision and the agreement figures describe the sample. Precision comes with a 95% Wilson interval, which is wide for small samples (with 40 items, roughly plus or minus 10 to 15 points). Recall is an estimate: the share of real requirements in the sample is scaled to all 120, and set against the missed obligations you listed. With 10 audit checks, each check is worth 10 points of agreement.
