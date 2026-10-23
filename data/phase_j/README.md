# Blind labels for the EU-UK pairs (Phase J)

These files are for you to fill in yourself. The coding assistant generated them and has not labelled any pair.

## Files

| File | What it is |
|---|---|
| `eu_uk_pairs_for_labelling.csv` | 42 pairs, about 6 per article (Articles 9 to 15), shuffled. |
| `eu_uk_pairs_human_labels_template.csv` | One empty row per pair. Fill it in, then save it as `eu_uk_pairs_human_labels.csv`. |

The pairs were drawn with seed 20261023, stratified by article: 6 per article, or every pair when an article has fewer, then topped up from the largest articles to 42.

## Keep it blind

- Label the pairs **before** you open anything under `results/phase_j/j1/` or the J1 tables in `docs/phase_j/`. Those hold the models' labels.
- The pair file shows only source text: the EU Act passage, the Act phrase the requirement rests on, and the UK passages retrieved for it. No model output is shown.
- Don't ask an AI assistant to label or check them.

## How to label each pair

Read the EU passage and phrase, then the UK passages. In `human_label`, write one of these:

| Label | When to use it |
|---|---|
| `align` | A UK passage sets a comparable expectation (an obligation, recommendation or principle) on the same matter, with at most minor differences of scope or wording. |
| `differ` | A UK passage sets an expectation on the same matter, but its scope, strength or mechanism differs by more than a minor amount. |
| `no_counterpart` | No UK passage shown sets an expectation on this matter. A passage that only defines a term, describes a technique or mentions the topic is not a counterpart. |

Put your name or initials in `annotator`. Use `notes` for hard calls. Judge only from the text shown; this is a textual comparison, not a legal opinion.

The models also saw the UK white paper principles and all the passages for the article, so your label and theirs rest on slightly different evidence. This is recorded as a limitation.

## Optional: a second annotator

For an agreement figure between two people, ask someone else to label the 20 pairs marked `yes` in the `second_annotator` column of the template, without seeing your labels. Their rows go in the same file, with their own name in `annotator`.

## Then

Save the file as `data/phase_j/eu_uk_pairs_human_labels.csv` and run `python -m phase_j --tables`. Accuracy against your labels then appears automatically in the J1b tables. It needs no API.
