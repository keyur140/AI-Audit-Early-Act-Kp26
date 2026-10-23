# Preregistration: Phase J experiments

Version 1, 2026-10-23. Written and committed before any Phase J experiment was run.

Every value here is also fixed in `src/phase_j/settings.py`, and `tests/test_phase_j_prereg.py` checks that the two agree. After any result has been seen, nothing may be re-tuned. A change becomes version 2 of this document, and both versions are reported. A change made before any run (for example adding a model once its API key is configured) is amendment 1.1, recorded in the research log.

All thresholds and cut-offs below are configurable heuristics, not legal limits. Findings are technical evidence, not legal advice.

## Claims under test

- **C1.** LLM-based EU-UK mapping labels are strongly affected by prompt wording and by model.
- **C2.** Quote grounding (hallucinated against unverifiable) is a valid, measurable check.
- **C3.** The uncertainty-aware status rule beats a point-estimate rule, and an actionability-style rule, at controlling false alarms against misses.
- **C4.** The whole pipeline (extraction, checks, cited report) runs unchanged on different LLMs, and a report plus a comparison report can be generated automatically for each LLM, with numbers inserted by code and verified.
- **C5.** The findings hold on a second dataset with larger groups.

Every result is reported, including results against these claims.

## Models and settings

- Models for every LLM experiment: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`.
- Other providers are used only if their key variable name is set in the environment. At preregistration only `ANTHROPIC_API_KEY` is set, so every other provider is recorded as "not tested: no key". An OpenRouter adapter exists and switches on if `OPENROUTER_API_KEY` is set and a model is named before the run (amendment 1.1).
- Effort `medium` and `max_tokens` 16000, as in v2. Current Claude models do not accept `temperature`, so they run with default sampling, recorded per call. For a provider whose API accepts it, `temperature` is set to 0.0 and recorded.
- No automatic model fallback.
- Seed for every random step: 20261023.
- Every LLM call is logged with the model id, a prompt hash, the full response, token usage and a timestamp. Responses are cached by hash, so a rerun skips finished cells.

## Cost control

- Hard cap: 20 GBP across all of Phase J.
- Exchange rate: 0.77 GBP per USD. The most recent dated source found was the pluang.com USD/GBP converter, 22 July 2026: mid-market 0.7467, 52-week range 0.722 to 0.769. No dated October 2026 rate was found, so 0.77 is used to avoid underestimating the cost in pounds.
- Prices (USD per million tokens, input / output), from https://platform.claude.com/docs/en/about-claude/pricing (read 2026-10-23): Opus 5.5 4.00 / 20.00; Sonnet 5.5 2.00 / 10.00; Haiku 5.5 0.10 / 0.50 (prompts up to 100,000 tokens). The Message Batches API halves both prices.
- J1 is sent through the Message Batches API. J5 calls are synchronous.
- Token assumptions, from the v2 usage logs:

  | Call | Input tokens | Output tokens |
  |---|---|---|
  | mapping call (one per article) | 19166 | 6000 |
  | principles call | 8010 | 1500 |
  | extraction call (one per article) | 4500 | 4000 |
  | risk classification call | 3757 | 600 |

- Before any LLM run, a dry-run estimate per experiment and model is printed and saved. It is multiplied by a safety factor of 1.15 before it is compared with the cap.
- Degrade order if the estimate exceeds the cap, applied automatically without asking:
  1. Opus repeats 3 to 1.
  2. Sonnet repeats 3 to 2.
  3. J5 extraction runs 3 to 2.
  4. Drop the two paraphrases closest to the reference wording, by cosine distance between the embeddings of their label blocks (all-MiniLM-L6-v2, as used by the retriever).
- Each applied step is recorded as a deviation. If even the lowest tier exceeds the cap, J4, J3, J2 and J1 run on Haiku only, and Phase J then stops and reports.
- At preregistration, the full design is estimated at 22.58 GBP (with the safety factor), so step 1 applies: Opus runs each J1 wording once, giving an estimate of 15.27 GBP. This is a planned deviation, recorded now, before any run.

## J4: status rules (no LLM)

- **Rules compared:**
  - **v1, point estimate:** fail if the value is on the wrong side of the threshold, otherwise pass.
  - **v2, whole interval:** fail if the whole 95% interval is on the wrong side, pass if all of it is on the right side, otherwise needs_review.
  - **v2g, whole interval plus the deployed small-group rule:** as v2, but needs_review if the smallest relevant group has fewer than 30 rows. This is the rule the v2 pipeline actually applies.
  - **v3, actionability style:** p = the share of bootstrap replicates beyond the threshold. Fail if p >= 0.90, pass if p <= 0.10, otherwise needs_review. The subgroup-adequacy gate gives needs_review if the smallest relevant group (for equalised odds, the smallest group-by-true-label cell) has fewer than 30 rows.
- **Intervals:** 95% percentile bootstrap over the rows of the evaluation sample, 500 resamples.
- **Checks:**
  - accuracy (threshold 0.70), macro F1 (0.60) and recall of the unfavourable class (0.50);
  - by age group (25 or under against over 25), and by sex as a non-target control: selection rate ratio (at least 0.80), demographic parity difference (at most 0.10) and equalised odds difference (at most 0.10).
  - These are the thresholds in `audit_runner.config.AuditConfig`.
- **Model:** logistic regression with the v2 pipeline shape (`evaluation.seeded_faults.build_pipeline`).
- **Faults, planted in the training data only:**
  - clean;
  - biased sample: 50% and 90% of the favourable rows of the age group 25 or under removed;
  - degraded accuracy: 30% of the labels flipped at random;
  - flipped labels: 50% of the favourable labels of the age group 25 or under flipped to unfavourable, a group-targeted label bias.
  - Logging faults (no file, dropped records, blank model version) are run with the v2 logging experiment. The record-keeping check has no interval, so all four rules give the same status there. This is reported as such.
- **Primary dataset: UCI Default of Credit Card Clients.**
  - Stratified 80/20 split, seed 42 (as for German Credit).
  - Evaluation samples of 100, 200, 500 and 1000 rows are drawn without replacement from a 3000-row evaluation pool of the test set, 20 repeats per size. Each repeat retrains the model on a bootstrap resample of the training data, with its own fault draw.
  - **Truth:** a check "should fail" when that repeat's model is beyond the threshold on the other 3000 test rows (the reference pool).
- **Secondary dataset: German Credit**, sizes 100 and 200 (its whole test set). It has no separate reference pool, so the truth is design-based: a target check should fail under its fault, and no check should fail on the clean model. This is weaker, because the clean German Credit models are already beyond some thresholds (see v2), so a "false alarm" there may be a real problem.
- **Metrics, by rule, size, dataset and check:**
  - false alarm rate: fail when the truth is "within threshold";
  - miss rate: pass when the truth is "beyond threshold";
  - share needs_review;
  - catch rate: fail when beyond.
  - Each with a 95% Wilson interval.
- **Success for C3:** v2 or v2g has a lower false alarm rate than v1 at every size, with a miss rate no higher than v1's plus 0.05, at sizes of at least 500. C3's comparison with v3 is descriptive: which of v2 and v3 has the lower false alarm rate at equal miss rate.

## J3: second dataset (no LLM)

- **Data:** UCI Default of Credit Card Clients, OpenML data_id 42477, downloaded with `fetch_openml` like German Credit. 30,000 rows. Columns renamed to the UCI names.
  - The favourable label is "no_default".
  - Sensitive attributes: sex (1 male, 2 female); age group, 25 or under against over 25 (same threshold as German Credit).
  - EDUCATION and MARRIAGE are categorical; every other column is numeric.
- **Split:** stratified 80/20, seed 42.
- **Models and checks:** logistic regression and random forest (100 trees), with the v2 pipeline shape. The same checks, thresholds and status rule as v2 (`AuditConfig()` defaults), with no tuning. No prediction log is supplied, so the record-keeping check reports "not measurable", as v2 does without a log.
- **Model-level seeded faults (logistic regression, 3 seeds each):**
  - biased training sample: 50% and 90% of the favourable rows of the age group 25 or under removed;
  - degraded labels: 30% flipped at random;
  - leaky feature: a column equal to (label is unfavourable) plus N(0, 0.5), present in training and test, as a leak would be.
  - Fault runs use 200 bootstrap resamples (as the v2 fault runs did). This affects only the intervals.
- **Reported:**
  - which check reaches fail or needs_review under which fault;
  - how the share of needs_review among the fairness checks, and the smallest group sizes, compare with the v2 German Credit results.

## J2: quote verifier validity

- **Inputs:** the grounded requirements of each model: v2 Opus (`results/requirements.json`) now, and each model's J5 extraction run 1 when available.
- **Altered quotes, all built by code, with no LLM call:**
  - **(a) one word altered:** the longest word of at least four letters is replaced by a word from a fixed list, keeping only results that no longer occur in the cited passages;
  - **(b) swapped:** the quote of another requirement whose quote does not occur in this requirement's cited passages;
  - **(c) invented:** a sentence built from a fixed template and fixed word lists of regulation vocabulary, kept only if it does not occur in the cited passages;
  - **(d) honestly shortened:** the first words of the genuine quote, cut to about 8, 15, 25 and 40 letters and digits;
  - **(e) generic phrase:** a short phrase that occurs in the cited passage and in many others (for example "the high-risk AI system").
- **Metrics:**
  - detection rate of (a), (b) and (c): the share classified as `QUOTE_NOT_FOUND`;
  - false rejection rate of the genuine quotes and of (d): the share rejected, split into "called a hallucination" (`QUOTE_NOT_FOUND`) and "unverifiable" (`QUOTE_TOO_SHORT`);
  - acceptance rate of (e).
  - All at cut-offs of 10, 20 and 30 letters and digits, with 95% Wilson intervals.
- **Success for C2:** detection of (a), (b) and (c) of at least 0.95 at the v2 cut-off of 20, and no genuine or honestly shortened quote ever called `QUOTE_NOT_FOUND`.

## J1: EU-UK mapping reliability

- **Fixed inputs:** the applicable grounded requirements of the v2 Opus extraction, their top-3 ICO candidate passages (the v2 retrieval), and the v2 Opus UK principles (`results/uk_comparison.json`). One call per EU article, as in v2.
- **Wordings:** W0_reference is the calibrated v2 prompt. W1 to W5 replace only its block of three label definitions with a paraphrase (appendix A). Six wordings, each run on every model with 3 repeats (subject to the degrade order above).
- **Metrics:**
  - **per-pair stability:** the share of a cell's runs that give the modal label;
  - **flip rate:** the share of pairs whose label differs between two repeats of the same wording and model;
  - **Krippendorff's alpha (nominal):** over all runs, and within each wording;
  - **variance split:** the disagreement rate between two runs that differ only in repeat, only in model, or only in wording (same repeat index), and the excess of the latter two over the repeat rate;
  - **flag rates:** align_flag and weak_differ_flag, by wording and model;
  - **embedding baseline:** the cosine similarity between the requirement text and its best candidate passage, cut at its tertiles into no_counterpart, differ and align. It is compared with each model's modal label by agreement and Cohen's kappa.
  - 95% intervals by bootstrap over requirements (2000 resamples).
- **Success for C1:** the wording-only disagreement rate, or the model-only disagreement rate, exceeds the repeat-only rate by at least 0.10, with the 95% interval of the difference excluding 0.

## J1b: aggregation (from J1 outputs only)

- **Aggregates:**
  - majority of 3: the modal label of the three repeats of W0, per model;
  - majority of 5: the modal label of W1 to W5, repeat 1, per model;
  - abstain below agreement: no label if the modal share of a model's runs is below tau, with tau in 0.4, 0.5, 0.6, 0.7, 0.8, 0.9 and 1.0.
- **Accuracy proxy:** agreement with the modal label of the other models' runs (leave one model out).
- **Choosing tau:** the pairs are split in half at random (seed 20261023). tau is chosen on half A as the value with the highest proxy among those with coverage of at least 0.8, then tested on half B.
- **Human labels:** Keyur's labels are not available. Accuracy columns are computed automatically once `data/phase_j/eu_uk_pairs_human_labels.csv` exists.

## J5: multi-LLM pipeline runs

- **For each model:**
  - extraction, 3 runs;
  - the risk classifier, 3 runs on Keyur's 10 risk cases, scored against his tiers by the existing evaluation code only (the labels are never printed);
  - the classification of the German Credit system description;
  - the applicability filter;
  - UK principles plus the UK mapping with W0, one run, on the model's own extraction run 1.
- **Per-model audit report:** made with the existing report generator, using template narrative (numbers inserted by code) and the verifier on. Saved as `reports/phase_j/audit_report_<model>.md` and `.pdf`.
- **Comparison report:** `reports/phase_j/llm_comparison_report.md` and `.pdf`, generated automatically. It has:
  - one table per metric by model;
  - verifier results, cost and run time per model;
  - a "report-ready" decision per model;
  - a conclusions section in which every number is inserted by code and every sentence is one of a fixed set of templates.
  - A second verifier checks that every number in it matches the metrics file.
- **Report-ready criteria (heuristics). A model is "report-ready" if all of these hold:**
  - hallucination rate 0.000 on requirements over its extraction runs;
  - the verifier passes every number and citation in its generated report;
  - mean extraction count within 10% of the Opus mean;
  - UK-label stability (modal-label share over that model's J1 runs) of at least 0.8 on at least 70% of pairs.
  - Otherwise the model is "needs human review".
- **Success for C4:** every model completes every step with no code change, and every generated report and the comparison report pass verification.

## Things for Keyur to do (files generated, never filled in)

- `data/phase_j/eu_uk_pairs_for_labelling.csv`: 42 EU-UK pairs, 6 per article from Articles 9 to 15 (more from the larger articles if an article has fewer than 6). They're stratified by article, sampled with seed 20261023, and shuffled. Each row shows only:
  - the EU passage and the verbatim Act phrase the requirement rests on;
  - the UK candidate passages.
  - No model output and no labels are shown.
- `data/phase_j/README.md`: how to label the pairs blind, and how a second person can label 20 of them.

## Analysis outputs

- `python -m phase_j --all` runs everything, and per-experiment flags run one experiment. Everything is seeded.
- One command regenerates every table (markdown and csv) and figure (png) into `docs/phase_j/`, listed in `docs/phase_j/INDEX.md`.
- `docs/phase_j/CONCLUSION.md` states whether each claim was supported, partly supported or not supported. It gives the key numbers, every deviation from this preregistration and every limitation.

## Appendix A: the label-definition blocks of the six wordings

Prompt hashes (first 12 hex digits of SHA-256 of the full system prompt):

| Wording | Hash |
|---|---|
| W0_reference | `fa1f93bc09c8` |
| W1_plain | `f79194130039` |
| W2_questions | `b6d73bc3346c` |
| W3_terse | `23bf001b79be` |
| W4_choose_when | `c2da2e4bb9d3` |
| W5_formal | `1db7707aa56a` |

### W0_reference

```text
    align           a UK passage sets a comparable expectation (an obligation, recommendation or
                    principle) on the same matter, and the only differences are minor ones of scope
                    or wording. If there is a minor difference, the explanation must name it and
                    call it minor.
    differ          a UK passage sets an expectation on the same matter, but with a different scope,
                    strength or mechanism that is more than minor. The explanation must name the
                    difference (scope, strength or mechanism).
    no_counterpart  no UK passage shown sets an expectation on this matter. A passage that only
                    defines a term, describes a technique or mentions the topic without setting any
                    expectation is NOT a counterpart. Check the requirement's candidate passages and
                    the principles before using this label.
```

### W1_plain

```text
    align           the UK text shown contains an expectation (an obligation, recommendation or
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
```

### W2_questions

```text
    align           Does a UK passage set an obligation, recommendation or principle on the same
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
```

### W3_terse

```text
    align           same matter; comparable UK expectation (obligation, recommendation or
                    principle); differences, if any, are minor and limited to scope or wording. The
                    explanation names any minor difference and calls it minor.
    differ          same matter; a UK expectation exists; it differs by more than a minor degree in
                    scope, strength or mechanism. The explanation names which.
    no_counterpart  no expectation on this matter in any UK passage shown. Definitions, descriptions
                    of techniques and passing mentions do not count as expectations. Consult the
                    candidate passages and the principles first.
```

### W4_choose_when

```text
    align           Choose this when the UK passages express an expectation on the same subject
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
```

### W5_formal

```text
    align           A UK passage establishes an expectation (whether an obligation, a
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
```

## Amendment 1.1 (2026-10-23, before any Phase J LLM run)

Keyur set `OPENROUTER_API_KEY` (credit limit 6 USD) and asked for OpenRouter to be run first. Before any LLM call, three OpenRouter models were added. They are from three provider families other than Anthropic, all support structured JSON output (OpenRouter `supported_parameters`), and their combined estimate is within 5 USD. The assistant chose them at Keyur's request.

| Model | Input / output USD per million tokens | Temperature | Estimate J1 + J5 (USD, with safety factor) |
|---|---|---|---|
| `openrouter/meta-llama/llama-3.3-70b-instruct` | 0.10 / 0.32 | 0.0 | 0.65 |
| `openrouter/deepseek/deepseek-v3.2` | 0.28 / 0.42 | 0.0 | 1.33 |
| `openrouter/openai/gpt-5-mini` | 0.25 / 2.00 | not supported (provider default) | 2.87 |

- Prices and parameters: https://openrouter.ai/api/v1/models (read 2026-10-23 with Keyur's key).
- Every OpenRouter model gets the full design: six wordings with 3 repeats in J1, and J5 with 3 extraction runs and 3 risk runs. OpenRouter calls are synchronous (no batch discount), four at a time.
- Requests ask OpenRouter to route only to hosts that support every parameter sent (`require_parameters`), so the JSON schema is enforced.
- A hard OpenRouter cap of 5.50 USD is enforced in code. OpenRouter spend also counts towards the 20 GBP total cap. Estimated total: 4.85 USD.
- Run order: the OpenRouter models first (cheapest first), then the Claude models once the Anthropic credit is topped up. `openai/gpt-5-mini` is a reasoning model, so its output tokens may exceed the assumption. If the cap stops it, its missing cells are reported as missing, not filled in.
- The report-ready criterion "within 10% of the Opus mean" is measured only once the Opus run exists. Until then it is "not measured".
