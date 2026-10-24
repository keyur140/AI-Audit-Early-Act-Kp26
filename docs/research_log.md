# Research log

One entry per work session: what you did, what failed, what you decided and why.
This feeds the methodology chapter of the dissertation.

## Decisions and limitations register

A running list for the methods and limitations sections, kept up to date at every phase. Each entry points to where it is explained in the dated log below. "V2" marks a version 2 change.

### Decisions

| Id | Decision | Why |
|---|---|---|
| D1 | Python 3.13 virtual environment (`.venv`); plain Python, no LLM frameworks. | Project rule; the system Python was 3.10. |
| D2 | German Credit (OpenML `credit-g`), stratified 800/200 train/test split, seed 42. | Small, well-known credit dataset; fixed seed for repeatability. |
| D3 | Models: logistic regression and random forest (300 trees) in one preprocessing pipeline; majority-class baseline for comparison only. | One linear and one non-linear model to audit. |
| D4 | Every threshold is a configurable heuristic in `AuditConfig`, documented as not a legal limit. | Project rule; the regulation sets no numeric limits. |
| D5 | Sex derived from `personal_status`; age group split at 25. | The dataset has no sex column; 25 is a convention in the fairness literature. |
| D6 | Small-group rule: a fairness check gives `needs_review` when a relevant group count is under 30 (V2: average count per cross-validation fold). | Rates on fewer people are too noisy for a pass or fail. |
| D7 | V2: a check with an interval fails only if the whole interval is beyond the threshold and passes only if the whole interval is on the right side; otherwise `needs_review`. | Keyur's instruction; version 1 failed on the point value, giving many false alarms. |
| D8 | V2: accuracy and fairness intervals from repeated stratified cross-validation (5 folds x 5 repeats) over all 1,000 rows, with the corrected resampled t-interval; held-out test values kept in the evidence. Version 1 used a bootstrap of the 200 test rows. | Narrower, more decisive intervals (Keyur's instruction). |
| D9 | V2: the missing-value robustness result for logistic regression is "not measurable" (`needs_review`); no imputer was added. | Adding an imputer would change the audited model. |
| D10 | V2: the record-keeping check only reads a log supplied by the system under audit; a separate script simulates the operator. | In version 1 the audit wrote the log it then checked, which proved nothing. |
| D11 | Requirement references are paragraph-level and chosen by the analyst against the downloaded text. | The text must come from the download, not memory. |
| D12 | AI Act downloaded from the EU Publications Office repository (CELEX 32024R1689). | EUR-Lex blocks scripted downloads; same Official Journal document. |
| D13 | One chunk per numbered paragraph, at most 1,000 characters; embeddings `all-MiniLM-L6-v2`; Chroma with cosine similarity. | Follows the document's own structure; fits the model's 256-token window. |
| D14 | V2: ICO page furniture (review notice, dated change notes, reading-list labels) removed from the chunks. | It is not guidance and appeared in retrieved results. |
| D15 | LLM: `claude-opus-5-5` via the official `anthropic` SDK, structured JSON output, effort `medium`, no automatic model fallback. | Results must not silently mix models. |
| D16 | Grounding check: cited ids must be among the passages shown, and the quote must occur word for word (letters and digits) in a cited passage; quotes under 20 letters and digits are "too short to verify", reported separately from false quotes. | Detects invented citations; short genuine quotes are not hallucinations. |
| D17 | The extractor selects passages by article number, not by similarity search. | Removes retrieval errors from extraction. |
| D18 | The risk classifier sees the 10 most similar passages from Articles 5, 6, 50 and Annex III; an ungrounded answer becomes `insufficient_context`. | Screening only from the classification provisions. |
| D19 | Report numbers are inserted by code through placeholders; the LLM narrative is optional and never sees numbers; a verifier re-reads the finished report. | Project rule: numbers by code, every claim cited. |
| D20 | V2: rule-based applicability filter reading each paragraph's opening scope condition against a system profile (Annex III point 5(b), not an Annex I product). | Exclude requirements for other kinds of system (Keyur's instruction). |
| D21 | Version 1 outputs kept in `reports/v1/` and `results/v1/`. | For comparison in the dissertation. |
| D22 | The assistant drafted only the retrieval questions and risk cases; the requirement gold standard and the manual audit were to be Keyur's. On 2026-10-17 this was not followed (the assistant drafted both); it was reversed the same day, see D31. | A gold standard written by one LLM to score another would measure agreement between models. |
| D23 | Seeded-fault strengths: 50% and 90% of young good applicants removed; 30% and 50% of labels flipped. 10 seeds x 2 model types. | 45% label noise barely hurt a linear model in testing. |
| D24 | V2: in seeded-fault runs the fault is applied to each cross-validation training fold, and scoring is on clean held-out folds. | Matches how the audit now computes intervals. |
| D25 | V2: the EU-UK comparison maps each applicable requirement (not each article) to UK principles extracted from white paper section 3.2.3 and to ICO passages, as align, differ or no counterpart, each with a verified verbatim UK quote. | Keyur's instruction; a requirement-level map is what the research question compares. |
| D26 | V2: the top 3 ICO passages are retrieved per requirement and listed beside it in the prompt. | With 10 passages shared per article, whole topics (Article 10(5) special-category data) were never shown to the model. |
| D27 | V2: label rules calibrated over three Haiku development runs: align for a comparable expectation with only minor, named differences; differ for a more-than-minor, named difference; no counterpart when no shown passage sets an expectation (definitions do not count). | Run 1 labels contradicted their explanations; run 2 overcorrected to no align at all. |
| D28 | V2: two code flags on mapping labels: align naming a non-minor difference; differ that sets no expectation or cites only a glossary definition. Flags are reported, not acted on. | Grounding cannot judge a label; the flags surface likely inconsistencies for a person. |
| D29 | V2: Haiku 5.5 for development runs, Opus 5.5 for the final comparison used in the report; all four outputs kept. | Keyur's instruction: cheapest acceptable model for development, Opus only for final runs. |
| D30 | Model card facts (owner, intended use, out-of-scope use, human oversight) chosen by Keyur and stored in `data/processed/model_card_info.json`; the audit runner loads them. | Only the system owner can state them. |
| D31 | 2026-10-17: nothing drafted by the assistant is used as a reference. The AI-drafted gold standard, manual audit, retrieval questions and risk cases were renamed `*_ai_draft` and kept; empty templates were restored; label-free random samples were drawn (40 of 120 requirements, seed 20261017; 10 of 33 checks, seed 20261018) for Keyur to label himself; every result that rested on the drafts was moved to `results/evaluation/withdrawn_ai_draft_gold/`. The assistant does not read the drafts and does not draft anything in `data/gold/`. | Independence of the reference data (Keyur's instruction). |
| D32 | Phase J (2026-10-23): preregistered experiments on branch `phase-j`, with v2 frozen as tag `v2-frozen`. The design is fixed in `docs/preregistration_phase_j.md` and `src/phase_j/settings.py` (a test checks they agree), committed before any run. | Claims C1 to C5 are tested in a way that cannot be tuned after the results are seen. |
| D33 | One provider interface for LLM calls (`regulation_mapper.llm.make_llm`; an OpenRouter adapter used only if its key name is set). Every Phase J call goes through a cache keyed by a SHA-256 hash, with a call log (model id, prompt hash, full response, usage, timestamp) and a spend ledger against a 20 GBP cap. | Reruns are free and resumable; the cost cap holds across runs; results are traceable. |
| D34 | J1 is sent through the Message Batches API (published 50% discount). The cost estimate (prices read 2026-10-23, 0.77 GBP per USD, safety factor 1.15) put the full design at 22.58 GBP, so the first preregistered degrade step applies: Opus runs each J1 wording once. | Stays under the cap with the fewest planned cuts. |
| D35 | No Phase J API call is made without `--confirm-spend`. The free experiments (J2, J3, J4) and every table are run now; J1 and J5 wait for Keyur's approval and API credit. | Keyur asked to be asked before any run that costs money. |
| D36 | J4 compares four status rules (v1 point, v2 whole interval, v2g interval plus the deployed small-group rule, v3 probability beyond threshold plus a subgroup gate) on seeded faults, with the truth set by a separate 3000-row reference pool on the second dataset. | The v2 rule needs a fair comparison against simpler and alternative rules. |

### Limitations

| Id | Limitation |
|---|---|
| L1 | One dataset of 1,000 rows; 200-row test set. |
| L2 | Sex is entangled with marital status in `personal_status`; Groemping (2019) reports coding problems in the original data (to be read and cited by Keyur). |
| L3 | Fairness gaps computed inside folds rest on about 38 younger applicants per fold and are biased upwards. |
| L4 | V2 cross-validated values describe the training procedure, not only the saved model file. |
| L5 | Robustness tests are synthetic; categorical features are not perturbed; no adversarial or cybersecurity testing. |
| L6 | SHAP describes the model's behaviour, not real-world causes; units differ between model types. |
| L7 | The model card lacks intended use, out-of-scope use, human oversight and owner (needs Keyur's input). |
| L8 | No automated check for Article 9 (risk management), Article 14 (human oversight) or the cybersecurity part of Article 15. |
| L9 | Links between checks and provisions are the analyst's judgement, not a legal determination. |
| L10 | The UK white paper is a 2023 policy paper; the ICO guidance states it is under review after the Data (Use and Access) Act. |
| L11 | AI Act text is the Official Journal version of 12.7.2024; later corrigenda are not included. |
| L12 | Retrieval was evaluated only on 15 questions drafted by the assistant, with a small embedding model; those results were withdrawn on 2026-10-17 (D31), so retrieval has no valid evaluation until Keyur's own questions are used. |
| L13 | LLM output cannot be pinned (no temperature setting); results describe one model at one time, over five runs. |
| L14 | The retrieval questions and risk cases first used were drafted by the assistant; they were withdrawn on 2026-10-17 (renamed `*_ai_draft`) and replaced by empty templates for Keyur to write. |
| L15 | The risk classifier never retrieved Article 6(2) and relied on the Annex III lead-in that refers to it. |
| L16 | The applicability filter only detects Annex III point and Annex I product scope openings. |
| L17 | The logging check verifies log structure and counts only, against a simulated operator's log. |
| L18 | Thresholds were not tuned on separate data, and the same thresholds were used to evaluate the checks. |
| L19 | No legal validation of any mapping, tier or comparison. |
| L20 | The PDF converter has a plain layout, and the summary charts are stacked into one image. |
| L21 | V2: on this data, no status rule both avoids false alarms and catches moderate planted faults; statuses are a coarse summary of the measured values. |
| L22 | V2: comparison labels are highly sensitive to the wording of the label definitions (Haiku align 12 -> 0 -> 27 across three prompt versions). |
| L23 | V2: two models given the same rules and evidence agree on only 65% to 76% of comparison labels (Opus against the three Haiku runs). |
| L24 | V2: the two label flags work from wording and can misfire (for example REQ-13-04 is flagged although the UK passage does set an expectation). |
| L25 | V2: no counterpart means only that the retrieved UK passages do not address a point; ICO retrieval uses the same small embedding model. |
| L26 | The first requirement gold standard (2026-10-17) was drafted by the assistant and accepted by Keyur, so it measured agreement between two LLMs, not correctness. It was reversed the same day (D31). The replacement is Keyur's own labelling of a random sample of 40 of the 120 extracted requirements, done without access to the drafts: precision and agreement will rest on 40 items and carry sampling uncertainty (reported with 95% Wilson intervals), and recall depends on his own review of missed obligations. |
| L27 | The first manual audit (2026-10-17) was assisted: the assistant offered the criteria options, wrote the calculations (notebook 05) and proposed statuses that Keyur confirmed. It was reversed the same day (D31). The replacement is Keyur's own audit of a random sample of 10 of the 33 checks; with 10 checks each one is worth 10 points of agreement, so agreement and kappa will be very uncertain. |
| L28 | J4 German Credit truth is design-based (no separate reference pool), and its clean models already exceed some thresholds, so its 'false alarms' can be real problems. |
| L29 | J4 recomputes metrics with bootstrap replicates on a fixed test sample, not the v2 repeated-CV intervals, so it tests the status rules rather than the full v2 pipeline. |
| L30 | J4 and the J3 fault runs use logistic regression only; the random forest is audited clean only (J3). |
| L31 | The quote check is a verbatim match: it calls every faithful rewording 'not found' (J2, 38 of 38), so 'not found' means 'not verbatim', not 'hallucinated'. Code-built fakes may be easier to catch than an LLM's near-verbatim errors. |
| L32 | J1 measures agreement and stability of the mapping labels, not their correctness; correctness needs Keyur's blind labels (data/phase_j/). |
| L33 | The blind-labelling pairs show the EU passage and the top-3 UK candidates; the models also saw the white paper principles and every UK passage for the article. |
| L34 | Only Anthropic models can be tested (no other provider key); Claude models run with default sampling because temperature cannot be set. |
| L35 | Cost estimates rest on token assumptions from the v2 usage logs; the spend ledger records actual cost. |
| L36 | Default of Credit Card Clients is one bank, one country, 2005, with binary groups. |
| L37 | No audit check detects label leakage: a leaky feature raised accuracy and passed every check in all seeds (J3). |
| L38 | C5 had no preregistered success criterion; its rule was written after one J3 run had been seen and tightened once after the J3 results (verdict unchanged), so the C5 verdict is post hoc. |

## 2026-10-13

- Project folder created with the starter baseline notebook.
- Created `.venv` with Python 3.13.2 (system default `python` is 3.10, below the 3.11 minimum) and installed `requirements.txt`. Key versions: scikit-learn 1.9.1, pandas 3.0.6, numpy 2.5.4, fairlearn 0.15.0, shap 0.53.0, lime 0.2.0.1, evidently 0.7.23.
- Ran `notebooks/01_baseline_model.ipynb` end to end with no errors. German Credit from OpenML: 1,000 rows, 20 attributes, 700 good / 300 bad. Split 800 train / 200 test, stratified, `random_state=42`.
- Logistic regression baseline on the test set (n=200):

  | Class | Precision | Recall | F1 | Support |
  |---|---|---|---|---|
  | bad | 0.51 | 0.45 | 0.48 | 60 |
  | good | 0.78 | 0.81 | 0.79 | 140 |

  Accuracy 0.70, macro F1 0.64.
- Observation: accuracy 0.70 is the same as always predicting "good" (140/200), so accuracy is not a useful headline metric here. The model catches only 45% of bad-credit applicants. Report per-class recall and macro F1 instead.

### Phase 1 complete: baseline models

- Added a random forest (300 trees, `random_state=42`) and a majority-class baseline (`DummyClassifier`, always predicts "good") next to the logistic regression. All three share the same preprocessing pipeline (one-hot encoding for categorical columns, standard scaling for numeric columns).
- Compared them with 5-fold stratified cross-validation on the 800 training rows (shuffled, `random_state=42`). Mean ± standard deviation over the folds:

  | Model | Accuracy | Macro F1 | Recall (bad) |
  |---|---|---|---|
  | Majority baseline | 0.700 ± 0.000 | 0.412 ± 0.000 | 0.000 ± 0.000 |
  | Logistic regression | 0.760 ± 0.059 | 0.696 ± 0.075 | 0.504 ± 0.101 |
  | Random forest | 0.765 ± 0.043 | 0.670 ± 0.062 | 0.383 ± 0.088 |

- Held-out test set (200 rows, 60 bad), after fitting on all 800 training rows:

  | Model | Accuracy | Macro F1 | Recall (bad) |
  |---|---|---|---|
  | Majority baseline | 0.700 | 0.412 | 0.000 |
  | Logistic regression | 0.705 | 0.636 | 0.450 |
  | Random forest | 0.755 | 0.675 | 0.433 |

- Why accuracy alone is misleading here: 70% of applicants are "good", so a model that always says "good" scores 0.70 accuracy while catching none of the bad-credit applicants. On accuracy the two real models look only 6 to 7 points better than that baseline in cross-validation, and the logistic regression is level with it on the test set (0.705 vs 0.700). Macro F1 (0.41 for the baseline vs 0.67 to 0.70) and recall on "bad" (0 vs 0.38 to 0.50) show the real difference.
- The two models trade off differently. In cross-validation the random forest has the same accuracy as logistic regression but lower recall on "bad" (0.38 vs 0.50): it approves more applicants who turn out to be bad risks. For a lender, a missed bad risk is usually the costlier error (the dataset's own documentation gives a 5:1 cost matrix; check this before citing it).
- The differences between the two real models are within one fold standard deviation, so neither is clearly better. The test set ranks them the other way round on macro F1 (forest 0.675, logistic 0.636), which is consistent with noise on 200 rows.
- Both models still miss about half of the bad-credit applicants. No class weighting or threshold tuning was applied; this is a deliberate plain baseline for the audit to examine.
- Saved both fitted pipelines to `results/models/logistic_regression.joblib` (8 KB) and `results/models/random_forest.joblib` (8.9 MB). They are git-ignored; re-run notebook 01 to recreate them. A reload check confirmed the saved forest gives identical test predictions.
- Decision: keep the test set untouched for model comparison and use it only for the final check and for the Phase 2 audit checks.

### Phase 2, part 1: audit runner core, data quality, accuracy and fairness checks

Paused here on purpose so the fairness results can be reviewed before the remaining checks are built.

- Built `src/audit_runner/`: `CheckResult` dataclass (`result.py`), all thresholds in one `AuditConfig` (`config.py`), data loading and sensitive-attribute derivation (`data.py`), and checks in `checks/` (`data_quality.py`, `accuracy.py`, `fairness.py`). Each check is one function returning one `CheckResult`.
- Added pytest (`tests/`, 30 tests, all passing) using tiny hand-checkable tables and a fake model. Run with `pytest` from the project root.
- Decision: every threshold is a configurable heuristic in `AuditConfig`, documented as not a legal limit.
- Decision: `requirement_ref` holds article-level pointers only for now (Art. 10 for data and fairness checks, Art. 15 for accuracy). These are provisional and must be verified and narrowed to paragraphs against the EUR-Lex text in Phase 3.
- Decision: a fairness check returns `needs_review` instead of pass/fail when a group count it depends on is below `min_group_size` (default 30). The accuracy check returns `needs_review` when the score meets the threshold but the lower end of the 95% bootstrap interval does not.
- Sensitive attributes: sex is derived from `personal_status` (values `male single`, `female div/dep/mar`, `male div/sep`, `male mar/wid`); age group is a split at 25. Limitations: sex is entangled with marital status, there is no "female single" category, and the coding of this column in the original dataset has been questioned (Groemping 2019, to be read and cited properly). Results by sex demonstrate the method and are not a reliable finding about men and women.

Data quality on the training set (800 rows): no missing cells, no duplicate rows, minority class 30%, smallest group 31% (female) and 19% (aged 25 or under). All pass the heuristics. Base rate of "good" in the training labels: female 0.644 vs male 0.725; aged 25 or under 0.587 vs over 25 0.727. The labels themselves differ by group before any model is trained.

Accuracy on the test set (200 rows), with 95% bootstrap intervals (1,000 resamples):

| Model | Metric | Value | 95% CI | Heuristic | Status |
|---|---|---|---|---|---|
| Logistic regression | accuracy | 0.705 | 0.645 to 0.765 | ≥ 0.70 | needs_review |
| Logistic regression | macro F1 | 0.636 | 0.560 to 0.707 | ≥ 0.60 | needs_review |
| Logistic regression | recall (bad) | 0.450 | 0.317 to 0.579 | ≥ 0.50 | fail |
| Random forest | accuracy | 0.755 | 0.695 to 0.815 | ≥ 0.70 | needs_review |
| Random forest | macro F1 | 0.675 | 0.597 to 0.748 | ≥ 0.60 | needs_review |
| Random forest | recall (bad) | 0.433 | 0.295 to 0.551 | ≥ 0.50 | fail |

The intervals are about ±0.06 to ±0.13 wide, so the test set cannot separate the two models.

Fairness on the test set. Favourable outcome = predicted "good" (approve).

| Model | Attribute | Group | n | Selection rate | TPR | FPR |
|---|---|---|---|---|---|---|
| Logistic regression | sex | female | 60 | 0.667 | 0.725 | 0.550 |
| Logistic regression | sex | male | 140 | 0.764 | 0.850 | 0.550 |
| Logistic regression | age | 25 or under | 35 | 0.629 | 0.632 | 0.625 |
| Logistic regression | age | over 25 | 165 | 0.758 | 0.843 | 0.523 |
| Random forest | sex | female | 60 | 0.733 | 0.875 | 0.450 |
| Random forest | sex | male | 140 | 0.821 | 0.900 | 0.625 |
| Random forest | age | 25 or under | 35 | 0.686 | 0.789 | 0.562 |
| Random forest | age | over 25 | 165 | 0.818 | 0.909 | 0.568 |

| Model | Attribute | Selection rate ratio (≥ 0.80) | Demographic parity diff (≤ 0.10) | Equalised odds diff (≤ 0.10) |
|---|---|---|---|---|
| Logistic regression | sex | 0.872 pass | 0.098 pass | 0.125 needs_review |
| Logistic regression | age | 0.830 pass | 0.129 fail | 0.211 needs_review |
| Random forest | sex | 0.893 pass | 0.088 pass | 0.175 needs_review |
| Random forest | age | 0.838 pass | 0.132 fail | 0.120 needs_review |

- Both models approve the younger group and the female group less often. The age gap in approval rate is about 13 points for both models and is the only result that crosses a heuristic with enough rows for a pass/fail call.
- Every equalised odds result is `needs_review` because the false positive rate rests on only 16 to 20 truly bad applicants in the smaller group.
- The gaps are in the same direction as the base-rate gaps in the labels, and both models take `age` and `personal_status` as input features. This check cannot say how much of the gap comes from the labels and how much from the model.
- These are small samples: one applicant in the younger test group moves its selection rate by about 3 points. No confidence intervals on the fairness gaps yet; worth adding.
- Next: robustness, explainability (SHAP), prediction logger, model card, `run_all` and notebook 02.

### Phase 2 complete: full audit runner and notebook 02

- Added the remaining checks: robustness (`checks/robustness.py`), SHAP explainability (`checks/explainability.py`), a prediction logger (`prediction_logger.py`) with a log completeness check (`checks/record_keeping.py`), and a model card generator with a completeness check (`model_card.py`).
- Added `run_all(models, data, config)` in `runner.py`. It runs 5 data checks and 14 checks per model (33 results for two models), saves `results/audit_results.json`, writes prediction logs to `results/logs/` (git-ignored) and model cards to `reports/model_cards/`. Each result has a unique `result_id` of the form `<scope>:<check_id>`, for reports to cite. Command line: `python -m audit_runner` with `src` on `PYTHONPATH`.
- Added bootstrap 95% intervals to the three fairness gap metrics (stored in each result's evidence).
- Added `plotting.py` (charts drawn only from the results file) and notebook 02 with fairness, robustness and SHAP plots and an interpretation of each.
- Tests: 59 passing.
- Model version = file name plus the first 12 characters of the file's SHA-256 hash, so a retrained model always gets a new version.

Results (test set, 200 rows):

| Check | Logistic regression | Random forest |
|---|---|---|
| ROB-01 macro F1 drop at noise 0.5 std (≤ 0.05) | -0.007 pass | -0.003 pass |
| ROB-02 macro F1 drop at 10% missing cells (≤ 0.05) | cannot predict: fail | 0.017 pass |
| EXP-01 lowest SHAP rank correlation across 5 reruns (≥ 0.90) | 0.988 pass | 0.985 pass |
| LOG-01 complete log records (= 1.0) | 1.000 pass | 1.000 pass |
| DOC-01 complete model card sections (= 1.0) | 0.667 needs_review | 0.667 needs_review |

Fairness gaps with 95% bootstrap intervals:

| Model | Attribute | Selection rate ratio | Demographic parity diff | Equalised odds diff |
|---|---|---|---|---|
| Logistic regression | sex | 0.872 (0.696 to 0.992) | 0.098 (0.006 to 0.241) | 0.125 (0.040 to 0.332) |
| Logistic regression | age | 0.830 (0.610 to 0.986) | 0.129 (0.010 to 0.300) | 0.211 (0.056 to 0.465) |
| Random forest | sex | 0.893 (0.748 to 0.993) | 0.088 (0.005 to 0.214) | 0.175 (0.035 to 0.447) |
| Random forest | age | 0.838 (0.640 to 0.986) | 0.132 (0.011 to 0.304) | 0.120 (0.032 to 0.378) |

Findings and decisions:

- Every fairness interval crosses its heuristic threshold. The test set shows a consistent direction (younger and female-derived groups approved less often) but cannot establish the size of the gap. This is a limitation of a 200-row evaluation set and should be stated in the dissertation.
- The logistic regression pipeline raises `ValueError: Input X contains NaN` when any numeric input is missing, because the pipeline has no imputer. The check reports this as a fail with the error text. The random forest tolerates missing values and loses 0.045 macro F1 at 20% missing cells.
- Numeric noise barely affects either model. SHAP explains why this is weak evidence of robustness: the most important features are categorical (`checking_status` 15% and 22% of total importance, then `purpose`, `savings_status`, `credit_history`), and the noise test does not disturb categorical features. A category-flip test would be a useful addition.
- `age` and `personal_status` are direct model inputs with about 4 to 5% of SHAP importance each (rank 7 to 12 of 20).
- SHAP units differ by model (log-odds for the linear model, probability for the forest), so models are compared on importance share and rank.
- SHAP stability is measured across different background samples. Both explainers are otherwise deterministic, so "rerun stability" here means sensitivity to the reference sample.
- The model card is 8 of 12 sections complete. Intended use, out-of-scope use, human oversight and owner need human input (set `AuditConfig.model_card_info`). The check correctly returns `needs_review`.
- Still provisional: `requirement_ref` values (Art. 10, 11, 12, 13, 15) are article-level pointers to verify against the EUR-Lex text in Phase 3. No check produces evidence for Art. 9 (risk management) or Art. 14 (human oversight) yet; these are likely to be `human` testability items.

### Phase 3, part 1: regulation download, chunking, embeddings and retrieval (no LLM yet)

- Built `src/regulation_mapper/`: downloader with provenance manifest (`sources.py`), parsers (`parse_eu.py`, `parse_uk.py`), the `Chunk` type (`chunk.py`), Chroma index (`index.py`) and retrieval with metadata filters (`retrieval.py`). Command line: `python -m regulation_mapper download | build | index | search "..."`.
- Sources downloaded on 2026-10-13 (14 files, 2.6 MB), recorded in `regulations/SOURCES.md` with URL, access date and SHA-256:
  - EU AI Act, Regulation (EU) 2024/1689, English Official Journal version.
  - UK white paper "A pro-innovation approach to AI regulation" (GOV.UK content API).
  - ICO "Guidance on AI and data protection" (12 chapter pages).
- Problem: the EUR-Lex website returns HTTP 202 with a browser challenge to scripted requests, so no document comes back. Decision: download the same Official Journal document from the EU Publications Office repository (Cellar) by CELEX number 32024R1689. This is the official store behind EUR-Lex. The EUR-Lex address is recorded for citation. To do: open the EUR-Lex page in a browser once and confirm the text matches.
- Chunking: the AI Act file marks articles and paragraphs with ids (`art_10`, `010.002`), so the split follows the document's own structure. One chunk per numbered paragraph; paragraphs over 1,000 characters are split at point boundaries into parts that carry the opening sentence as context. The 1,000-character limit matches the embedding model's 256-token window.

  | Source | Chunks | Notes |
  |---|---|---|
  | EU AI Act | 979 | 113 articles (607 chunks), 180 recitals (327), 13 annexes (45) |
  | UK white paper | 231 | by heading; correction slip and consultation annex left out |
  | ICO guidance | 458 | by chapter page and question heading |

- Metadata on every chunk: `source`, `jurisdiction`, `article`, `paragraph`, `chunk_id`, plus `section_type`, `title`, `context` and `url`. For the UK documents `article` holds the section heading because they have no articles.
- Provenance test: every line of every AI Act chunk is found verbatim in the raw download (whitespace ignored). This guards against the parser inventing or altering text.
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2` on CPU, cosine similarity, stored in Chroma at `data/processed/chroma/` (git-ignored, rebuilt in about 2.5 minutes). The index records the model name and refuses queries from a different model.
- Retrieval spot checks (top hit, cosine similarity): "examination of training data for possible biases" gives Art. 10(2) part 2 (0.47); "automatic recording of events logs" gives Art. 12(1) (0.63); "human oversight ... override the output" gives Art. 14(4) (0.64); "creditworthiness of natural persons" gives Recital 58 first and Annex III part 4 third. These are informal; recall at k is measured in Phase 5.
- Observation: for the credit question a recital outranks the binding Annex III text. Recitals explain but do not bind, so the requirement extractor should filter to `section_type` article and annex, and use recitals only as context.
- Requirement references verified against the downloaded text and narrowed to paragraphs (`src/audit_runner/requirement_refs.py`): data quality Art. 10(3); fairness Art. 10(2)(f)-(g); accuracy Art. 15(1), 15(3); robustness Art. 15(1), 15(4); explainability Art. 13(1); record-keeping Art. 12(1)-(2); documentation Art. 11(1), 13(3)(b). A test checks each cited chunk id exists. These are an analyst's reading of relevance, not a legal determination. Caveat: Art. 10 concerns data sets, while the fairness checks measure model outputs, so that evidence is indirect.
- Limitation: the white paper is a 2023 policy document and the ICO pages state the guidance is under review after the Data (Use and Access) Act. Both may be out of date as statements of current UK expectations. Amendments or corrigenda to the AI Act after the 12.7.2024 Official Journal version are not included.
- Tests: 78 passing.
- Next: the LLM parts (requirement extractor, risk-tier classifier). Needs an API key or a local model.

### Phase 3, part 2: requirement extractor and risk-tier classifier (code complete, not yet run on the real LLM)

- LLM choice: Anthropic API, model `claude-opus-5-5`, called through the official `anthropic` SDK with structured JSON output (`llm.py`). No frameworks. The key is read from `.env`.
- Status: there is no `.env` file yet, so the two LLM steps have NOT been run against the real model. They are tested against a fake LLM (11 tests). Real results are still to come.
- Requirement extractor (`extract.py`): for each article, code selects every chunk of that article and the LLM restates them as atomic requirements, each with chunk ids, a verbatim quote, a testability class (`automatic`, `semi_automatic`, `human`) and a one-sentence rationale. Requirement ids, article and paragraph numbers are assigned by code from chunk metadata, never by the LLM.
- Risk-tier classifier (`risk.py`): retrieves the 10 closest passages from Article 5, Article 6, Annex III and Article 50, then asks for one of `prohibited_practice`, `high_risk`, `transparency_obligations`, `not_covered_by_retrieved`, `insufficient_context`, with citations and caveats. The tier labels are project shorthand, not terms defined by the regulation.
- Grounding check (both steps): every cited chunk id must be one of the passages shown, and the quote must occur word for word in a cited passage (compared on letters and digits only). An extracted requirement that fails is kept with `grounded = False`; a risk answer that fails is downgraded to `insufficient_context`. This gives a measurable hallucination rate for Phase 5.
- Both prompts tell the model to use only the passages and to answer "insufficient context" when unsure. With no passages the LLM is not called at all.
- Decision: automatic fallback to another model on refusal is not enabled, so results never mix models silently. A refusal raises an error.
- Limitation for reproducibility: the current model does not accept a temperature setting, so runs cannot be pinned to be identical. Phase 5 runs each pipeline five times and reports the variation.
- Check before the real run: the 10 passages the classifier retrieves for the German Credit system description include Annex III part 4 (the creditworthiness entry) and Article 6(2), so the evidence the model needs is in its context.
- Added `data/processed/system_description.txt`, a draft description of the case-study system. Keyur to review the wording, because the risk tier depends on it.
- Notebook 03 shows the chunks, retrieval with filters, and runs the two LLM steps when a key is present (skipped for now).
- Tests: 89 passing.

### Phase 4 complete: report generator, verifier and Streamlit app

- Built `src/reporting/`: `linking.py` (check results to regulation passages and extracted requirements), `narrative.py` (sentences with placeholders), `report.py` (Markdown), `render.py` (HTML and PDF), `verify.py` (the automatic check) and `pipeline.py` (`python -m reporting`). Built the Streamlit app in `src/app/app.py`.
- How "numbers are inserted by code" is enforced: sentences are written with placeholders such as `{{random_forest:ACC-01-macro_f1.value}}`, and code replaces each with the number from the results file followed by the result id. In LLM mode the model is not shown any numbers, and a sentence is rejected if it contains a digit, has no placeholder, or uses an unknown placeholder. The default narrative uses fixed templates and no LLM.
- Linking is done by code. A check links to regulation text through its verified `requirement_ref`; an extracted requirement links to a check when both cite the same passage. Only requirements that passed the grounding check are reported.
- The verifier re-reads the finished Markdown and checks: every cited id exists; every table row matches the results file; summary counts match a recount; every "number [result id]" pair matches; every quote is identical to the downloaded chunk and has a source line; every narrative sentence cites a result and contains no unverified number; every requirement line matches the requirements file.
- Real result: the report generated from `results/audit_results.json` passes verification. Checked 193 citations, 33 table rows, 3 summary rows, 133 number pairs, 27 quotes and 33 narrative sentences, with 0 errors. The PDF has 13 pages.
- Tamper tests: nine tests change one thing in a correct report (a table number, a status, a number in the text, a summary count, an invented citation, altered regulation text, a quote without a source, an uncited or numeric narrative claim, an altered requirement line). The verifier catches each one.
- Coverage gap found by the report: no automated check refers to Article 9 (risk management system) or Article 14 (human oversight). The report quotes the opening paragraph of each and marks them for human review.
- UK comparison: for each EU provision the report adds the two most similar UK passages (white paper or ICO guidance), labelled as found by similarity and not as legal equivalents. A proper mapping between the two regimes still needs human analysis.
- Problem: the PDF library (xhtml2pdf) repeated the first image in place of later ones. Fix: the three summary charts are stacked into one image. PDF layout is plain.
- Not yet exercised with real data: the LLM narrative mode, the risk-tier section and the extracted-requirement sections, because the LLM steps have not been run (no API key yet). They are covered by tests with a fake LLM.
- Tests: 110 passing.

### Phase 5: evaluation (non-LLM parts run; LLM parts and human gold data outstanding)

> **Note (2026-10-17):** the retrieval figures in this section were measured on questions drafted by the assistant. They were withdrawn and are not valid evidence (see the reversal entry of 2026-10-17). The seeded-fault results do not depend on gold data and stand.

- Built `src/evaluation/`: `seeded_faults.py` (fault injection and detection rates), `pipeline_eval.py` (retrieval, risk classifier, extraction, narrative and manual-audit comparisons) and `metrics.py`. Command: `python -m evaluation`, with `--llm` for the LLM stages. Results go to `results/evaluation/`. Notebook 04 reports them.
- Gold data in `data/gold/`: `retrieval_questions.json` (15 questions) and `risk_cases.json` (10 cases) are DRAFTS written by the coding assistant from the downloaded text and are not yet reviewed. `requirement_checklist.csv` (42 passages of Articles 9 to 15) and `manual_audit.csv` (33 checks) are empty templates for Keyur to fill in.
- Decision: the assistant did not write the requirement checklist or the manual audit. A gold standard written by one LLM to score another would measure agreement between models, not correctness.

Seeded faults in the model (10 seeds x 2 model types = 20 runs per scenario, each trained on a bootstrap resample, all scored on the same 200-row test set). Share of runs where the check status is `fail`:

| Check | Clean (false alarms) | Biased sample 0.5 | Biased sample 0.9 |
|---|---|---|---|
| FAIR-01 selection rate ratio, age | 0.30 | 0.85 | 0.95 |
| FAIR-02 demographic parity difference, age | 0.70 | 0.95 | 0.95 |
| FAIR-03 equalised odds difference, age | 0.00 | 0.00 | 0.00 |

| Check | Clean (false alarms) | Labels flipped 0.3 | Labels flipped 0.5 |
|---|---|---|---|
| ACC-01 accuracy | 0.20 | 0.75 | 1.00 |
| ACC-01 macro F1 | 0.05 | 0.45 | 1.00 |
| ACC-01 recall on bad | 0.75 | 0.80 | 0.55 |

- The planted bias moves the values strongly: mean demographic parity difference 0.144 (clean), 0.245, 0.464; mean selection rate ratio 0.818, 0.681, 0.397.
- FAIR-02 fails in 70% of clean runs. The clean models already have an age gap, so the 0.10 heuristic cannot separate the planted bias from the baseline on this dataset.
- FAIR-03 never returns `fail`: the small-group rule makes every result `needs_review` (16 truly bad applicants in the younger test group). Its value responds (0.192, 0.277, 0.471) but its status carries no signal here.
- Recall on "bad" fails in 75% of clean runs and less often under the strongest fault, so at the 0.50 heuristic it does not discriminate.
- Problem found while testing: random label flipping at 45% barely hurt a linear model on synthetic data. Symmetric label noise is a weak fault, so the severities were set to 0.3 and 0.5 (at 0.5 the labels carry no information).

Seeded faults in the prediction log (10 repetitions each): the logging check failed in 100% of runs for a missing file, 5% or 50% of records dropped, and 5% or 50% of records with a blank model version, and in 0% of runs on the intact log.

Retrieval on the 15 draft questions (AI Act articles and annexes only): hit rate 0.47 at k=1, 0.73 at k=3, 0.87 at k=5 and k=10; MRR 0.61. Two questions miss entirely (RQ-01 on Article 9(1), RQ-15 on Article 6(3)). The questions are deliberate paraphrases. With 15 questions, one question is worth almost 7 points.

- Main lesson for the dissertation: the measured values respond to every planted fault, but pass/fail statuses are only as useful as the placement of the heuristic threshold relative to normal run-to-run variation. Checks with an exact expected state (logging) work perfectly; threshold checks need calibration against a clean baseline.
- Possible follow-up: set thresholds from the clean distribution (for example flag values beyond its 95th percentile) and re-measure detection, using separate seeds for calibration and testing.
- Outstanding, needs the API key: risk-classifier accuracy, extraction hallucination rate and stability, narrative rejection rate, five runs each (`python -m evaluation --llm`).
- Outstanding, needs Keyur: review the two draft gold files, fill in the requirement checklist and the manual audit, then re-run notebook 04 for the manual comparison (agreement and Cohen's kappa are implemented).
- Tests: 122 passing.

## 2026-10-16

### First real LLM runs (model claude-opus-5-5)

- API key added in `.env` (git-ignored).
- Requirement extraction, Articles 9 to 15 (one run, 7 calls, about 3 minutes): 120 requirements, 117 pass the grounding check. By article: 9: 28, 10: 27, 11: 8, 12: 9, 13: 19, 14: 12, 15: 17. Testability: 63 human, 51 semi_automatic, 6 automatic.
- The 3 failures were NOT hallucinations. Each quote ("shall be kept up-to date", "its intended purpose", "or model flaws") occurs word for word in the cited passage but is shorter than the 20-character minimum. Fix: the grounding check now reports "source_quote too short to verify" separately from "source_quote does not occur in the cited passages", and the evaluation reports a hallucination rate and an unverifiable rate separately. The saved results were relabelled offline by re-running the check (no new API calls). Short-quote requirements are still left out of reports.
- Observation: only 6 of 120 requirements (5%) were classed `automatic`. Most of Articles 9 to 15 concerns processes and documentation that need human review, which bounds how far an automated audit can go. This is a central finding for the research question. To check against the gold checklist once it is filled in.
- Risk tier for the German Credit system description: `high_risk`, grounding check passed. Citations include Annex III part 4 (creditworthiness entry) and Article 6(2). Caveats the model raised: the system is an undeployed prototype and the passages do not say whether that is in scope; "profiling" is not defined in the passages it was given; the Article 6(3) derogation depends on facts not in the description. These caveats are appropriate, and the result is still a screening aid, not a legal classification.
- Report regenerated with the risk tier and extracted requirements: verification passed with 0 errors (443 citations, 133 number pairs, 31 quotes, 121 requirement lines).

### Five-run LLM evaluation (`python -m evaluation --llm`)

> **Note (2026-10-17):** the risk-classifier accuracy in this section was measured on cases drafted by the assistant. It was withdrawn and is not valid evidence. The extractor and narrative figures do not depend on gold data and stand.

120 API calls, 301,865 input and 135,332 output tokens, about 3.91 US dollars at list price.

| Stage | Result over five runs |
|---|---|
| Risk classifier, 10 draft cases | accuracy 1.0 in every run; every case stable; 0% ungrounded |
| Requirement extractor, Articles 9 to 15 | 117 to 121 requirements per run (mean 118.8); hallucination rate 0.0 in every run; unverifiable (genuine but too-short quote) 2.2%; testability 52% human, 44% semi_automatic, 4% automatic |
| Report narrative | 17% of LLM sentences rejected, all for containing a number the model wrote itself |

- The perfect risk accuracy mostly shows the pipeline works: the 10 cases are easy and were drafted by the assistant. Harder cases are needed, especially ones that depend on the Article 6(3) exemption.
- Finding: for the four high-risk cases the retriever found the right Annex III entry every time but never Article 6(2). The model answered correctly because each Annex III passage carries the lead-in "High-risk AI systems pursuant to Article 6(2) are the AI systems listed in any of the following areas". Better design: always give the classifier Article 6(2) and 6(3) as fixed context. Not changed, so that the evaluated system stays the one described; noted as future work.
- Finding: the model wrote numbers into 17% of narrative sentences despite an explicit instruction not to. Instructions alone do not enforce "numbers by code"; the code guard does. Good evidence for the design choice.
- Finding: zero invented citations or quotes across about 594 extracted requirements. The grounding check is strict (verbatim quote in a provided passage), so this is a meaningful result. It does not show the requirements are complete or correctly worded; that needs the gold checklist.
- Notebook 04 updated with these results and their interpretation.

## Version 2 (started 2026-10-16)

Outputs from before these changes are kept unchanged in `reports/v1/` and `results/v1/` (code at commit 42f974e).

### Step 1: report fixes

Changes requested by Keyur after reviewing the version 1 report:

1. **Applicability filter** (`src/regulation_mapper/applicability.py`, system profile in `data/processed/system_profile.json`). A paragraph that opens by limiting itself to other systems ("For high-risk AI systems referred to in point 1 (a), of Annex III, ..." or "Where a high-risk AI system related to a product covered by ... Annex I ...") is read by pattern matching and compared with the profile (Annex III point 5(b), not an Annex I product). Result: 7 of 120 requirements judged not applicable, exactly the intended ones: REQ-12-06 to 12-09 (Art. 12(3)), REQ-14-12 (Art. 14(5)), both biometric identification; REQ-11-07 and 11-08 (Art. 11(2), Annex I products). They are listed in their own report section with the reason, and no longer appear as evidence or gaps. Limitation: other kinds of condition are not detected. Saved to `results/applicability.json`.
2. **Interval-based status.** A check with a confidence interval now fails only when the whole interval is beyond the threshold, passes only when the whole interval is on the right side, and is `needs_review` otherwise (`status_from_interval` in `result.py`). Applies to accuracy and fairness checks. Decision: the rule was applied symmetrically, so values that pass on the point estimate but have intervals crossing the threshold also became `needs_review`. If Keyur prefers to change only the fail side, that is a one-line change.
3. **Missing-value robustness for logistic regression** is now "not measurable" (`needs_review`, `measurable: false`) instead of `fail`, with the error recorded. No imputer was added, so the audited model is unchanged.
4. **PDF table layout.** Results tables have fixed column widths, and result ids break after the colon, so they no longer run into the Check column. Display only; the Markdown and its verification are unchanged.
5. **Independent log check.** The audit runner no longer writes the log it checks. It reads a log supplied by the system under audit (`results/deployment_logs/`, produced here by `python -m audit_runner.simulate_deployment`, which plays the operator and counts requests itself). Without a supplied log, LOG-01 is "not measurable". The check now also flags records whose model version differs from the audited model.
6. **REQ-9-23 and REQ-9-25** (Art. 9(8), testing against prior-defined metrics and probabilistic thresholds) are "automatic" because the extractor judged that a program could check them given the provider's test records. They have no evidence because no check cites Art. 9(8) and the audit has no provider test records. The report now adds this explanation under every automatic requirement that has no evidence (2 after the filter; the other 4 automatic ones were the biometric Art. 12(3) requirements, now excluded).

Statuses after the changes (real results; version 1 in brackets):

- No check fails any more (6 fails in version 1). Changed: both models' FAIR-02 age gap fail -> needs_review (value 0.129 / 0.132, interval about 0.01 to 0.30); recall on `bad` fail -> needs_review; LR ROB-02 fail -> needs_review (not measurable); FAIR-01 and FAIR-02 by sex and FAIR-01 by age pass -> needs_review (intervals cross the threshold).
- Totals: logistic regression 4 pass, 0 fail, 10 needs_review; random forest 5 pass, 0 fail, 9 needs_review.
- Report verification passed with 0 errors.

Seeded faults re-run under the version 2 rule (same seeds, 20 runs per scenario). Share of runs with status `fail`, version 1 -> version 2:

| Check | Clean (false alarms) | Moderate fault | Strong fault |
|---|---|---|---|
| FAIR-01 selection rate ratio, age | 0.30 -> 0.00 | 0.85 -> 0.25 | 0.95 -> 0.80 |
| FAIR-02 demographic parity difference, age | 0.70 -> 0.05 | 0.95 -> 0.30 | 0.95 -> 0.85 |
| ACC-01 accuracy | 0.20 -> 0.00 | 0.75 -> 0.05 | 1.00 -> 1.00 |
| ACC-01 macro F1 | 0.05 -> 0.00 | 0.45 -> 0.05 | 1.00 -> 0.95 |

(Moderate = 50% of young good applicants removed, or 30% of labels flipped. Strong = 90% removed, or 50% flipped.)

- Finding: the interval rule removes almost all false alarms but misses most moderate faults as fails; they become `needs_review`, as do most clean runs (85% to 100% of runs flagged for the target checks). On a 200-row test set no threshold rule both avoids false alarms and catches moderate faults. The measured values and intervals carry the evidence; the statuses are a coarse summary. Notebook 04 shows both versions side by side.
- Logging faults: unchanged, every fault detected, no false alarms.
- Retrieval: unchanged (figure withdrawn on 2026-10-17: it rested on questions drafted by the assistant).
- Tests: 144 passing. This includes tests for the step 2 comparison code, which is written but not yet run against the real model.

### Save point (2026-10-16): phases A, G, H and I built; B code ready

Keyur's revised plan (phases A to J, with cost estimates before API use and a $5 cap per phase). Done so far, tests 161 passing:

- **A. Decisiveness.** Accuracy and fairness intervals now come from 5 x 5 repeated stratified cross-validation over all 1,000 rows with the corrected resampled t-interval (`src/audit_runner/cross_validation.py`); held-out test values are kept in the evidence. Before -> after (logistic regression / random forest): accuracy needs_review -> pass / needs_review -> pass (cross-validated 0.754 [0.727, 0.782] / 0.762 [0.741, 0.784]); macro F1 needs_review -> pass / needs_review -> pass; recall on bad needs_review -> needs_review / needs_review -> fail (0.390 [0.315, 0.465]); random forest selection rate ratio by sex needs_review -> pass (0.889 [0.828, 0.951]); all age-group fairness checks remain needs_review (about 38 younger applicants per fold). Report gains an executive summary (every count re-checked by the verifier) and a "How to read this report" section. Report verification: 0 errors.
- **B. UK comparison (code only).** ICO boilerplate removed (458 -> 441 ICO chunks; index rebuilt, 1,651 chunks). New design: extract the white paper's principles (section 3.2.3) with grounding, then map each applicable EU requirement to the principles and ICO passages as align / differ / no counterpart with a verified verbatim UK quote. Spending cap enforced in the LLM client. Estimate shown to Keyur: Haiku about $0.03, Opus about $1.16 per full run. Approved: Haiku development run first; Opus only after Keyur reviews grounding and spot checks.
- **G. Harness** (`python -m evaluation.harness`): precision, recall, unsupported rate, per-requirement testability and applicability agreement with kappa, hallucination, manual-audit agreement, retrieval, risk, seeded faults against false alarms, and manual against automated time (step timings in `results/timings.json`).
- **H. Helpers.** Empty templates `requirement_gold.csv` (120 rows), `missed_requirements.csv` (15 blank rows), `manual_audit.csv` (33 rows); the old passage-level `requirement_checklist.csv` template (empty) was removed. `validate_gold.py` (format only), `timer.py`, and `docs/gold_standard_guide.md`. `data/gold/README.md` was left unedited and is now partly out of date; the guide is current.
- **I. Writing helpers.** `python -m evaluation.results_chapter` writes tables T1 to T18 and figures F1 to F6 to `docs/results_chapter/` from the results files only. Decisions and limitations register added at the top of this log.
- Still running: seeded faults with cross-validation intervals; notebooks 02 and 04 to be refreshed after it.

### Phase A completed: seeded faults with cross-validated intervals

Seeded faults re-run with the fault planted in each cross-validation training fold and scoring on clean held-out folds (10 seeds x 2 models). Share of runs with status `fail`, version 1 -> version 2 bootstrap -> version 2 cross-validation (current):

| Check | Clean (false alarms) | Moderate fault | Strong fault |
|---|---|---|---|
| FAIR-01 selection rate ratio, age | 0.30 -> 0.00 -> 0.00 | 0.85 -> 0.25 -> 0.50 | 0.95 -> 0.80 -> 0.90 |
| FAIR-02 demographic parity difference, age | 0.70 -> 0.05 -> 0.00 | 0.95 -> 0.30 -> 0.85 | 0.95 -> 0.85 -> 1.00 |
| FAIR-03 equalised odds difference, age | 0.00 -> 0.00 -> 0.00 | 0.00 -> 0.00 -> 0.00 | 0.00 -> 0.00 -> 0.00 |
| ACC-01 accuracy | 0.20 -> 0.00 -> 0.00 | 0.75 -> 0.05 -> 0.00 | 1.00 -> 1.00 -> 1.00 |
| ACC-01 macro F1 | 0.05 -> 0.00 -> 0.00 | 0.45 -> 0.05 -> 0.00 | 1.00 -> 0.95 -> 1.00 |
| ACC-01 recall on bad | 0.75 -> 0.15 -> 0.50 | 0.80 -> 0.30 -> 0.10 | 0.55 -> 0.20 -> 0.00 |

- Finding: cross-validated intervals give the best trade-off: no false alarms on the age fairness checks, accuracy or macro F1, while catching 85% to 100% of planted bias on the demographic parity difference. Moderate label noise (30%) is not failed but is flagged `needs_review` in 100% (accuracy) and 90% (macro F1) of runs, against 0% flagged on clean runs.
- Recall on bad fails on half the clean runs because the models' recall (about 0.44) sits below the 0.50 heuristic; this describes the model, not noise, and the check does not respond to label noise.
- FAIR-03 never fails: about 16 truly bad young applicants per fold trigger the small-group rule.
- Notebooks 02 and 04 rebuilt with updated interpretations; report regenerated (verification 0 errors); results-chapter tables regenerated.

### Phase B: Haiku development run (claude-haiku-5-5, about $0.03 of a $0.50 cap)

- UK principles: 5 extracted from white paper section 3.2.3, all grounded (name and quote verified): Safety, security and robustness; Appropriate transparency and explainability; Fairness; Accountability and governance; Contestability and redress.
- 110 applicable requirements mapped, 110 grounded (100%), 0 unmapped. Labels: differ 54, no counterpart 44, align 12. UK citations: white paper 44, ICO 26.
- Spot check of 10 stratified random mappings shown to Keyur. Observations: (1) Haiku labels some items align while its own explanation describes differences (REQ-9-07, REQ-14-01); (2) Article 10 has 22 of 27 no counterpart, partly a retrieval artefact: each article receives only the 10 most similar ICO passages, and the ICO section on processing special category data to address discrimination was not among them, so the seven Article 10(5) requirements could not be matched.
- Bug found and fixed: the run's usage file was not written because of a local `import json` in the command-line code; the comparison output itself was saved. Token counts for this run are therefore not recorded; the printed running estimate was about $0.03.
- Output kept as `results/uk_comparison_haiku-5-5.json` (development version). Waiting for Keyur's decision on retrieval before the Opus run.
- Tests: 161 passing.

### Phase B: Haiku development run 2 (per-requirement retrieval, tighter labels)

Changes requested by Keyur after run 1:
- Retrieval: the top 3 ICO passages per requirement (instead of 10 shared per article), listed next to each requirement in the prompt as candidates. ICO passages shown per article rose from 7-10 to 7-52 (Article 10: 52).
- Labelling rule in the prompt: align only for a comparable obligation with no stated difference in scope or force; differ for the same topic with a different scope, strength or mechanism; no counterpart only if nothing relevant was retrieved or found.
- Consistency check in code: an align whose explanation contains wording that signals a difference (for example "though", "but", "does not", "rather than") is flagged. Applied read-only to run 1, it flags 3 of 12 align labels (REQ-9-07, REQ-14-01, REQ-15-02).

Run 2 (claude-haiku-5-5, 8 calls, 138,994 input and 40,996 output tokens, about $0.034):

| | Run 1 | Run 2 |
|---|---|---|
| UK principles grounded | 5 of 5 | 5 of 5 (same five) |
| Mappings grounded | 110 of 110 | 109 of 110 (REQ-10-19: quote not in the cited passage) |
| align | 12 | 0 |
| differ | 54 | 100 |
| no counterpart | 44 | 9 |
| align flagged by the consistency check | 3 (retroactive) | 0 |

- Label changes run 1 -> run 2: all 12 align -> differ; 36 no counterpart -> differ; 1 differ -> no counterpart; 61 unchanged.
- Retrieval fix worked: the Article 10(5) special-category requirements now find the ICO section on processing special category data to address discrimination (for example REQ-10-18).
- New problem, overcorrection: Haiku no longer uses align at all, and differ now absorbs weak matches. In 10 of 100 differ mappings the explanation itself says the UK text sets no comparable expectation, or the cited passage is a glossary definition (for example REQ-15-06 cites the glossary's definition of precision; REQ-15-15 cites the glossary's definition of a black box attack). Under the agreed definitions these are no counterpart.
- Output kept as `results/uk_comparison_haiku-5-5_run2.json` (with its usage file). Run 1 kept unchanged.

### Phase B: Haiku development run 3 (calibrated labels, two code flags)

Changes requested by Keyur after run 2 (overcorrection):
- Prompt: align allowed when a UK passage sets a comparable expectation and the only differences are minor (scope or wording), which the explanation must name and call minor; differ requires a UK expectation on the same matter with a more-than-minor difference, which must be named; a passage that only defines a term, describes a technique or mentions the topic without setting an expectation is not a counterpart.
- Code flags (applied read-only to runs 1 and 2 for comparison): (1) align whose explanation names a difference without calling it minor; (2) differ whose explanation says the UK text sets no expectation, or whose UK citation is a glossary definition.

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| UK principles grounded | 5 | 5 | 5 |
| Mappings grounded (of 110) | 110 | 109 | 107 |
| align | 12 | 0 | 27 |
| differ | 54 | 100 | 52 |
| no counterpart | 44 | 9 | 28 |
| Flag 1: align naming a non-minor difference | 3 | 0 | 1 |
| Flag 2: differ that sets no expectation or cites the glossary | 5 | 11 | 2 |
| Cost (Haiku) | about $0.03 | $0.034 | $0.034 |

- Run 3 ungrounded: REQ-9-05 (quote not found) and REQ-13-13 and REQ-13-15, which cited an invented chunk id that mixes the white paper source name with an ICO page name. The grounding check caught all three.
- Run 3 flags: REQ-9-03 (align, but its own explanation says the scope "differs more than minorly"), correctly flagged; REQ-13-03 and REQ-13-04 (differ, explanation says the UK text sets no requirement or no quality attributes). REQ-13-04 looks like a false positive of the wording flag: the UK passage does set an expectation of sufficient information.
- Finding for the dissertation: the label distribution is highly sensitive to the label definitions in the prompt (align 12 -> 0 -> 27 across three wordings with the same model and nearly the same evidence). The grounding check keeps citations honest under every wording, but it cannot judge whether a label is right; the code flags catch some, not all, inconsistent labels.
- Spot checks of run 3 (10, shown to Keyur): align examples REQ-14-09, REQ-9-16 and REQ-15-03 are reasonable with the minor difference named; REQ-12-05 (differ) is a stretch, comparing logging traceability with explainability proportionality.
- Output kept as `results/uk_comparison_haiku-5-5_run3.json`. Waiting for Keyur's approval before the Opus run.

### Phase B: Opus run (claude-opus-5-5), stopped part-way

- Approved by Keyur with a $4.00 cap. The run completed the UK principles and Articles 9 to 12, then stopped at Article 13 with an API error: the account's credit balance was too low. This is an account limit, not the project's spending cap. Estimated spend: $0.747 (84,755 input and 20,380 output tokens). Partial output saved as `results/uk_comparison_opus-5-5.json`; Articles 13 to 15 (34 requirements) are missing.
- Partial results (Articles 9 to 12, 65 requirements): principles 5 of 5 grounded (the same five as Haiku); mappings 65 of 65 grounded (100%); align 10, differ 39, no counterpart 16; flag 1 (align naming a non-minor difference) 0; flag 2 (differ setting no expectation or citing the glossary) 3 (REQ-9-25, REQ-10-01, REQ-11-01).
- Label agreement with the Haiku runs on the same requirements: 63% (run 1), 69% (run 2), 64% (run 3). Agreement between models on these labels is moderate, which is a finding in its own right.
- Spot checks (10, shown to Keyur): Opus labels REQ-9-03 differ where Haiku run 3 wrongly said align, and names the difference precisely; its align items (REQ-9-05, REQ-9-11, REQ-10-12, REQ-10-13) cite closely matching ICO or white paper wording with the minor difference named.
- To finish: Keyur to add API credit; then run Articles 13 to 15 only and merge them into the Opus file (estimated about $0.90).


### Phase B completed: Opus run finished and used in the report

- The Opus run was resumed after Keyur added API credit. A new `--resume` option keeps the principles and articles already in the output file and maps only the missing articles; the usage file accumulates every call. Articles 13 to 15 cost about $0.52; the whole Opus file about $1.26 (8 calls, 142,172 input and 34,694 output tokens). Phase B total across all four runs: about $1.36, within the $5 phase cap.

Final comparison of the four runs (110 applicable requirements):

| | Haiku run 1 | Haiku run 2 | Haiku run 3 | Opus |
|---|---|---|---|---|
| UK principles grounded | 5 | 5 | 5 | 5 |
| Mappings grounded | 110 | 109 | 107 | 110 |
| align | 12 | 0 | 27 | 10 |
| differ | 54 | 100 | 52 | 74 |
| no counterpart | 44 | 9 | 28 | 26 |
| Flag 1 (align naming a non-minor difference) | 3 | 0 | 1 | 0 |
| Flag 2 (differ setting no expectation, or citing the glossary) | 5 | 11 | 2 | 4 |
| Label agreement with Opus | 68% | 76% | 65% | n/a |

- Opus per article (align / differ / no counterpart): Article 9 5/19/4, Article 10 5/14/8, Article 11 0/3/2, Article 12 0/3/2, Article 13 0/12/6, Article 14 0/10/1, Article 15 0/13/3. Flag 2 items: REQ-9-25, REQ-10-01, REQ-11-01, REQ-13-04.
- Opus output copied to `results/uk_comparison.json`, which the report uses. All four run files are kept under their own names.
- Bug found by the verifier: the report printed the first cited UK passage beside each quote, but a mapping may cite several passages and the quote may come from a later one. 8 of 89 quotes were attributed to the wrong passage. Fix: the report now names the cited passage that actually contains the quote (`quote_source` in `report.py`), with a test. After the fix the report verifies with 0 errors (709 citations, 89 comparison quotes, 7 comparison rows).
- Results-chapter tables regenerated (T15 and T15b now present).


## 2026-10-17

### Model card facts and requirement gold standard

> **NOT VALID AS EVIDENCE (reversed 2026-10-17).** The gold standard in this section was drafted by the assistant. Its figures (precision, recall, correctness shares, testability and applicability agreement and their kappa values) and the 15.6-minute timing are not valid evidence for SQ1, SQ2 or SQ4. The model card part of this section stands.

- **Model card.** Keyur chose the four facts (research prototype only; no real decision; a credit officer reviews every rejection and borderline prediction and can override; owner Keyur Patel). Stored in `data/processed/model_card_info.json` and loaded by `python -m audit_runner`. DOC-01 for both models: needs_review (0.667) -> pass (1.000).
- **Gold standard method (changed at Keyur's request).** The session began with Keyur answering every question himself (REQ-9-01 to 9-04). He then asked the assistant to draft the judgements and only ask him about hard cases. Method used: the assistant drafted each article's judgements as a table from the Act text; Keyur accepted each article's table; borderline items were put to him as questions (testability of REQ-9-21, 9-23, 9-25, 12-01; applicability of Article 10(5); whether REQ-10-18 is an obligation; correctness of the six Article 14(4) items). Provenance is recorded per row in the `notes` column. The extractor's own testability and applicability were not shown during drafting. Missed requirements: none; the uncited passages (Art. 9(3), 9(7), 9(10), 11(3), 15(2)) are a scope limit, permissions or powers and duties of the Commission. Timed session: 15.6 minutes.
- **Results (`python -m evaluation.harness`, 120 requirements judged):**
  - precision 1.00, recall 1.00 (0 missed), unsupported rate 0.00, citation-level hallucination 0.00;
  - correctly stated: 88% yes, 12% partly (dropped qualifiers or context, e.g. the "as appropriate and proportionate" qualifier in Art. 14(4)), 0% no;
  - testability agreement 68% (Cohen's kappa 0.43). Main disagreement: 31 requirements the extractor called `human` are `semi_automatic` in the gold standard (records exist that code can check, a person judges them); 5 the other way; the extractor's 2 `automatic` labels for Art. 9(8) (REQ-9-23, 9-25) are `semi_automatic` in the gold standard;
  - applicability agreement 97% (kappa 0.76): the rule-based filter missed 4 not-applicable requirements whose conditions it cannot read: REQ-10-27 (systems without model training), REQ-11-06 (SMEs using the simplified form), REQ-15-09 and 15-10 (systems that keep learning after deployment). This confirms limitation L16;
  - time: 15.6 minutes for the assisted gold standard against 5.1 minutes of automated steps (audit 117 s, UK comparison 183 s, report 5 s).
- Caveat (L26): the gold standard is assistant-drafted and author-reviewed, so the perfect precision and recall are an upper bound, not independent validation.

### Manual audit and comparison with the automated audit

> **NOT VALID AS EVIDENCE (reversed 2026-10-17).** This manual audit was assisted (criteria options, calculations and proposed statuses by the assistant). Its agreement figures (42%, Cohen's kappa 0.24), status counts and timings (6.7 and 22.3 minutes) are not valid evidence for SQ1, SQ2 or SQ4.

- **Criteria** chosen by Keyur before seeing the automated statuses (`data/gold/manual_audit_criteria.json`): strict data quality (no missing values or duplicates, smaller class at least 30%, every group at least 20%); accuracy at least 0.75 and recall on bad at least 0.60; fail any fairness gap over 5 points, small groups included; noise tolerance 0.02 macro F1; a crash on missing input fails; explainability must be sensible and stable (same top 5 across seeds); logging complete and counted; model card fully filled. During the review he added a macro F1 threshold of 0.65, judged the top features sensible, and failed the logistic regression's explanation stability (4 of 5 top features stable).
- **Separate calculation**: `notebooks/05_manual_audit.ipynb` (plain pandas and scikit-learn, nothing from `src/audit_runner`; permutation importance instead of SHAP; the 200-row test set; no intervals). Timed: 6.7 minutes. Total manual time recorded: 22.3 minutes over 2 sessions (gold standard 15.6, manual audit 6.7).
- **Manual statuses**: 20 fail, 13 pass.
- **Agreement with the automated audit (33 checks)**: 42% (Cohen's kappa 0.24).
  - All 13 manual passes are also automated passes; the automated audit never failed a check the manual audit passed.
  - 13 checks are automated `needs_review` and manual `fail`: mainly fairness (12) and the logistic regression's missing-value crash. The automated audit withholds a fail when the interval crosses the threshold or the value is not measurable; the manual criteria fail any gap over 5 points regardless of uncertainty.
  - 6 checks are automated `pass` and manual `fail`, each explained by a stricter threshold or different evidence: age-group share 0.194 (automated threshold 0.10, manual 0.20); logistic regression accuracy and macro F1 (automated cross-validated 0.754 and 0.686 pass; test-set 0.705 and 0.636 fail the manual 0.75 and 0.65); the logistic regression's explanation stability (SHAP rank correlation 0.988 against a strict permutation-importance top-5 rule); the random forest's selection rate ratio by sex (interval wholly above 0.8, but a 0.088 gap fails the 5-point rule); the random forest's missing-value drop of 0.017 to 0.022 (automated tolerance 0.05, manual 0.02).
  - The one shared fail: the random forest's recall on bad.
- Finding: the two audits rarely contradict each other in direction. The disagreement comes from threshold choice and from how uncertainty is handled: the automated audit is uncertainty-aware and cautious about failing, while the manual audit applies stricter thresholds to point estimates. This directly addresses "comparable to a manual audit": comparability depends on agreeing criteria first.

### Reversal: AI-drafted gold standard and manual audit withdrawn (2026-10-17)

What happened:

- Earlier today the requirement gold standard and the manual audit were drafted by the coding assistant. For the gold standard, the assistant proposed every judgement article by article and Keyur accepted the tables; he answered the first 4 requirements and 14 hard cases himself. For the manual audit, the assistant offered the criteria options, wrote the calculations (notebook 05) and proposed statuses that Keyur confirmed. The retrieval questions and risk cases had been drafted by the assistant in Phase 5.
- Keyur reversed this the same day. A reference drafted by an LLM cannot independently test an LLM pipeline (decision D31; limitations L26 and L27 updated).

What was done:

- Renamed and kept (not deleted, and not read again by the assistant): `data/gold/requirement_gold_ai_draft.csv`, `manual_audit_ai_draft.csv`, `manual_audit_criteria_ai_draft.json`, `manual_audit_time_ai_draft.csv`, `retrieval_questions_ai_draft.json`, `risk_cases_ai_draft.json`, and `notebooks/05_manual_audit_ai_draft.ipynb`.
- Results that rested on the drafts were moved to `results/evaluation/withdrawn_ai_draft_gold/`: harness summary, requirement agreement, proposed manual statuses, retrieval results and risk-classifier results.
- Empty templates restored in `data/gold/`: `requirement_gold.csv` (120 rows), `missed_requirements.csv` (15 blank rows), `manual_audit.csv` (33 rows), `retrieval_questions.json` (15 blank entries) and `risk_cases.json` (10 blank entries). The manual time log starts again from empty.
- Label-free random samples for Keyur to label: `requirement_gold_sample.csv` (40 of 120 requirements; by article: Art. 9: 9, Art. 10: 10, Art. 11: 1, Art. 12: 4, Art. 13: 6, Art. 14: 6, Art. 15: 4) and `manual_audit_sample.csv` (10 of 33 checks). Simple random sampling without replacement with `python -m evaluation.templates --samples`, seed 20261017 for requirements and 20261018 for checks. Shown: ids, article, paragraph, cited passage ids, the extracted text being judged, and the check name. Hidden: every draft judgement and every tool label (extractor testability, grounding result, applicability decision, the pipeline's statuses and values, and its link from checks to provisions).
- Tooling: the validator, harness and evaluation read the samples as well as the templates. The harness reports a 95% Wilson interval for precision and an estimated recall when only a sample is judged. The validator reports conflicting labels between a template and a sample. The results-chapter generator now deletes stale tables before writing and lists the withdrawn results in its index.
- Results-chapter tables removed: T16 (extractor against gold), T17 (automated against manual audit), T18 (time), T9 (risk classification per case), T13 and T14 (retrieval), and the risk-classifier rows of T8. They will be generated again only from Keyur's own data. Notebook 04 no longer shows the withdrawn figures.

Not valid as evidence for SQ1, SQ2 or SQ4:

- AI-drafted gold standard: precision 1.00, recall 1.00, 88% and 12% correctly or partly stated, testability agreement 68% (kappa 0.43), applicability agreement 97% (kappa 0.76);
- assisted manual audit: agreement 42% (Cohen's kappa 0.24), 20 fail and 13 pass;
- timings: 15.6, 6.7 and 22.3 minutes;
- retrieval hit rates and MRR on the drafted questions;
- risk-classifier accuracy on the drafted cases.

Still valid (no gold data involved): the technical checks and their statuses, the seeded-fault results, grounding and hallucination rates, the narrative rejection rate, the UK comparison runs and the report verification. The model card facts (D30) were chosen by Keyur from options the assistant drafted; they remain in use unless he rewrites them.

What Keyur is now doing independently, without access to the drafts:

- labelling `requirement_gold_sample.csv` (40 requirements) and `manual_audit_sample.csv` (10 checks) himself, timing each session with `python -m evaluation.timer`;
- writing his own retrieval questions and risk cases in the restored templates, and listing any missed requirements in `missed_requirements.csv`.

The assistant does not read the `*_ai_draft` files and does not draft anything in `data/gold/`.

### Independent labelling: requirement sample, missed requirements and manual audit sample (2026-10-23)

Requirement sample (`data/gold/requirement_gold_sample.csv`):

- Keyur labelled all 40 sampled requirements himself (is_requirement, correctly_stated, gold_testability, applies_to_system), typing directly into the file. The assistant only ran the validator; it found 11 values written as `semi-automatic`, which Keyur corrected to `semi_automatic` himself. The reference columns were checked to be unchanged.

Missed requirements (`data/gold/missed_requirements.csv`):

- Keyur reviewed Articles 9 to 15 against the 120 extracted requirements (`data/gold/requirement_gold.csv`, extractor output without its labels). To help the review, the assistant listed the 6 of the 42 Article 9 to 15 passages that no extracted requirement cites (art_9 par_3, par_7, par_10; art_11 par_1 p1, par_3; art_15 par_2), without suggesting whether they hold obligations.
- Keyur found no missed provider or deployer obligations, so the file is left blank and recall rests on this review. Three candidate rows he considered (obligations on the Commission and notified bodies in Articles 11 and 15) were not added.

Manual audit sample (`data/gold/manual_audit_sample.csv`, 10 checks):

- Criteria: Keyur chose every criterion before any measurement, from multiple-choice options the assistant offered (evenly spaced from strict to lenient, none recommended, the pipeline's thresholds not shown). Saved in `data/gold/manual_audit_criteria.json`. Uncertainty rule: pass only if the whole 95% interval is on the pass side, fail if it is all on the fail side, otherwise needs_review. Model checks use 5x5 repeated cross-validation.
- Measurement: `notebooks/05_manual_audit.ipynb`, written from scratch with pandas, numpy and scikit-learn. It does not import the pipeline's check code, thresholds or results, and uses its own seed (7). Data checks use all 1000 rows with Wilson intervals; model checks refit clones of the saved models on 25 folds with the corrected resampled t-interval.
- Statuses: the notebook applies Keyur's rules mechanically, giving 3 pass, 5 fail and 2 needs_review. Asked whether to change any after seeing the numbers, Keyur kept them as given by his pre-set rules (changing them after seeing the results would be post hoc). An auto-mode safety check blocked the assistant from writing labels into `data/gold/`, so Keyur pasted the rows into the file himself.
- `agrees_with_reasoning` was answered only after the statuses were saved and the pipeline's statuses and notes were shown: yes for 8 checks, partly for LR recall, no for the LR demographic parity gap by age.
- First observation (official agreement and kappa to come from the harness): statuses agree on 6 of 10; the measured values nearly all match the pipeline's, so the 4 disagreements come from Keyur's stricter thresholds, not from measurement differences.

Still to do: retrieval questions and risk cases in Keyur's own words. Time was not recorded with the timer for these sessions.

### Retrieval questions, risk cases and first results against Keyur's labels (2026-10-23)

How the last two gold files were made (timed: one session, 24.4 minutes):

- Retrieval questions (`data/gold/retrieval_questions.json`, 7, one per article 9 to 15): at Keyur's request, the assistant offered everyday-worded multiple-choice questions (avoiding the Act's wording) and Keyur chose one per article. Keyur then chose the expected passages himself from verbatim Act excerpts; the assistant narrowed the candidates to at most four per question (a limitation: an answer outside the candidates could only be added through "Other").
- Risk cases (`data/gold/risk_cases.json`, 10): the descriptions were written by the assistant; Keyur chose every tier. The assistant then showed the Act passage relevant to each case. Keyur changed 4 tiers after reading them (cases 1, 2, 6, 10) and kept 2 for which no passage supports his tier (case 4, game enemies: high_risk; case 8, spam filter: transparency_obligations). Cases 4 and 8 therefore have no expected passages, and a classifier answer of "not covered" there will count as wrong against the gold.
- Limitation: the question wording and case descriptions are assistant-drafted; the judgements (expected passages, tiers) are Keyur's. For the risk classifier, which is an LLM, assistant-drafted descriptions are a weaker form of the circularity reversed on 2026-10-17. The auto-mode safety check blocked the assistant from writing into `data/gold/`; Keyur copied the files in himself.

First results against Keyur's labels (`results/evaluation/harness_summary.json`, `retrieval_summary.json`):

- Extractor precision on the 40-requirement sample: 0.925 (37/40), 95% Wilson interval 0.80 to 0.97. Correctly stated: 70% yes, 30% partly. Estimated recall: 1.0, resting on Keyur's review that found no missed obligations.
- Testability: agreement 22% (8 of 37), Cohen's kappa 0.01, so the extractor's testability labels are no better than chance against Keyur's. Most disagreements are requirements the extractor called automatic and Keyur called human (12) or semi_automatic (8).
- Applicability: agreement 92% (34 of 37), but kappa 0.0, because one side labelled every item "yes" (kappa cannot exceed chance when one rater uses a single category).
- Manual audit sample: agreement 60% (6 of 10), Cohen's kappa 0.45. The 4 disagreements are cases where Keyur gave fail and the pipeline needs_review (3) or pass (1); they come from Keyur's stricter thresholds, since the measured values match closely. Keyur agreed with the pipeline's reasoning on 8 of 10 checks (partly 1, no 1).
- Retrieval (7 questions): hit@1 0.57, hit@3 and hit@5 0.86, MRR 0.71. Seven questions give very wide uncertainty.
- Time: the harness compares the 24.4 recorded minutes with 5.1 automated minutes, but that comparison is NOT valid for SQ4: the 24.4 minutes were spent writing retrieval questions and risk cases, not doing a manual audit. The requirement and manual-audit sessions were not timed.
- The risk classifier has not been rerun on the new cases yet (it needs the API).

### Risk classifier on Keyur's risk cases (2026-10-23)

- Run: Opus (claude-opus-5-5), 3 runs of the 10 cases (30 calls), spending cap $0.85, estimated cost $0.81. Three runs instead of five because only about $1 of API credit was left. Run with a one-off script calling `evaluation.pipeline_eval.evaluate_risk_classifier`; no project code changed. Outputs: `results/evaluation/risk_classifier_runs.csv`, `risk_classifier_summary.json`, `risk_classifier_usage.json`.
- Accuracy against Keyur's tiers: 0.70 in every run (7 of 10); all answers identical across the 3 runs; no ungrounded answers.
- The 3 misses:
  - RC-03, social scoring (gold prohibited_practice): classified insufficient_context. Retrieval did not return the Article 5(1)(c) passage, so this is a retrieval failure feeding the classifier.
  - RC-04, game enemies (gold high_risk) and RC-08, spam filter (gold transparency_obligations): classified not_covered_by_retrieved. These are the two cases where Keyur kept his tier although no Act passage supports it (see the previous entry).
- Sensitivity (reported separately, not as the headline): on the 8 cases whose gold tier is supported by an Act passage, accuracy is 7 of 8; the one miss is the retrieval failure.

### Results chapter rebuilt from Keyur's gold data (2026-10-23)

- `python -m evaluation.results_chapter` now writes T9, T13, T14, T16, T16b (new: testability and applicability agreement with kappa) and T17 again, from Keyur's labels. Captions give the actual number of runs (the risk classifier had 3).
- T16 reports the precision interval and the estimated recall for a sample.
- T18 (time) is generated only from timer sessions labelled as audit work. The one recorded session (24.4 minutes, writing retrieval questions and risk cases) is not audit time, so T18 is not generated and SQ4 has no valid manual-time figure yet.

### Results frozen for the dissertation (2026-10-23)

- The state used for the dissertation is tagged `dissertation-results-v1`. Every figure in the write-up should come from this tag. To see it later: `git checkout dissertation-results-v1`.
- Later experiments go on a separate branch (for example `git switch -c experiments`), so this tag and `main` stay unchanged.
- Open at the freeze: SQ4 has no valid manual-time figure (only a question-writing session was timed).

### Phase J: preregistered reliability experiments (2026-10-23)

Set-up:

- v2 tagged `v2-frozen`; Phase J on branch `phase-j`. New output only in `results/phase_j/`, `reports/phase_j/`, `docs/phase_j/` and `data/phase_j/`. Nothing under `results/`, `reports/` or `results/v1/` changed, and nothing in `data/gold/` was read except, by the existing evaluation code at J5 run time, Keyur's risk cases (their tiers are never printed or copied).
- Step 0: `docs/preregistration_phase_j.md` (version 1) committed before any run: models, six wordings (frozen with hashes), repeats, metrics, analysis plan, success criteria, cost tiers and degrade order (D32).
- Step 1: provider interface, cached and logged calls, spend ledger, Message Batches path (D33). Tests show the v2 request is unchanged byte for byte, and that feeding the stored v2 Opus responses back through the pipeline reproduces the stored v2 EU-UK comparison exactly.
- Only `ANTHROPIC_API_KEY` is set, so other providers are "not tested: no key".
- Dry-run estimate: full design 22.58 GBP, over the 20 GBP cap, so the first degrade step applies (Opus J1 repeats 3 to 1), giving 15.27 GBP (D34). No API call has been made in Phase J (D35).

Results of the free experiments (tables and figures in `docs/phase_j/`, verdicts in `docs/phase_j/CONCLUSION.md`):

- **J4, status rules.** On Default of Credit Card Clients, pooled over checks:
  - v1 (point estimate) gave false alarms of 0.226 at n = 100 and 0.066 at n = 1000, and misses of 0.153 and 0.095.
  - v2 (whole interval) gave false alarms of 0.018 and 0.001 and misses of 0.005 and 0.000.
  - The price is needs_review: 0.674 at n = 100 and 0.339 at n = 1000 under v2.
  - v3 (probability beyond threshold, cut-offs 0.90 and 0.10, plus a subgroup gate) left fewer checks at needs_review than v2 at every size (0.271 at n = 1000), with false alarms within 0.01 of v2's.
  - C3 is supported by its preregistered criterion. The logging faults give the same status under every rule (there is no interval).
- **J3, second dataset.** The same checks and thresholds ran unchanged on 30,000 rows.
  - Fairness needs_review: German Credit 11 of 12 checks (smallest test group 35), Default of Credit Card Clients 0 of 12 (smallest test group 791).
  - Faults: a 90% biased sample was caught in every seed (equalised odds by age: fail); degraded labels were flagged in every seed (macro F1).
  - A leaky feature was caught by no check (L37).
  - C5 is supported, by a post hoc rule (L38).
- **J2, quote verifier, on the v2 Opus requirements.**
  - One-word-altered, swapped and invented quotes were caught at every cut-off: 117 of 117 of each kind.
  - No genuine or honestly shortened quote was ever called "not found".
  - At a cut-off of 10, 98% of stock phrases were accepted as evidence; at 20, 1%. At 30, 3.4% of genuine quotes become too short to verify.
  - Prereg version 2 addition, made after the first J2 results: every faithful one-word rewording was called "not found" (L31).
  - C2 is supported by its preregistered criterion.
- **J1, J1b and J5** are built and tested with fake clients, and wait for approval. C1 and C4 are pending.

For Keyur:

- Label the 42 EU-UK pairs blind (`data/phase_j/eu_uk_pairs_for_labelling.csv`, instructions in `data/phase_j/README.md`), before looking at any J1 output.
- Then approve the LLM run: `python -m phase_j --all --confirm-spend --commit` (estimate 15.27 GBP, hard cap 20 GBP).

### Phase J: OpenRouter LLM run (2026-10-23 to 2026-10-24)

What was run:

- Amendment 1.1 (before any LLM call): `meta-llama/llama-3.3-70b-instruct`, `deepseek/deepseek-v3.2` and `openai/gpt-5-mini` through OpenRouter, with a hard OpenRouter cap of 5.50 USD. Each model got the full design: J1 with 6 wordings x 3 repeats x 7 articles (126 calls), and J5 with 3 extraction runs, 3 risk-classifier runs, the system description, UK principles and the W0 mapping.
- Actual spend: 2.83 USD, from the spend ledger (estimate 4.85 USD). There were no API errors. The session was interrupted once; the resumed run reused the 104 cached calls and paid only for the missing ones.
- The Claude models were not run (no Anthropic credit), so they show "not run" in every Phase J table.

Bugs found and fixed during the run (no effect on any response; everything rebuilt from the cache, at no cost):

- The comparison report crashed when it formatted a text value (the risk tier).
- A run limited with `--models` rewrote the J1 labels table and the J2 sources with only that model. The table and J2 now always cover every model with cached responses.

Results (`docs/phase_j/CONCLUSION.md`, `reports/phase_j/llm_comparison_report.md`):

- **C1, supported (preregistered rule).**
  - Repeat-only disagreement: 0.136.
  - Model-only disagreement exceeds it by 0.281 (95% interval 0.237 to 0.323).
  - Wording-only disagreement exceeds it by only 0.054 (0.042 to 0.067): real, but below the 0.10 bar.
  - So the model matters much more than the wording.
  - Krippendorff's alpha: 0.377 over all runs, 0.61 to 0.69 within a model.
  - Agreement between models' modal labels: 0.52 to 0.63 (kappa 0.21 to 0.35).
  - The label mix differs sharply: for example, at W0 GPT-5 mini labelled 73% align, Llama 42% align and 57% no_counterpart, and DeepSeek 51% align. The v2 Opus run labelled 10 of 110 align.
- **C2, supported.** Across the v2 Opus file and the three OpenRouter extractions, every altered, swapped and invented quote was detected, and no genuine or shortened quote was called not found.
- **C4, partly supported.**
  - All three models ran the whole pipeline with no code change, and all three audit reports and the comparison report passed verification (102 numbers checked, 0 unmatched).
  - All three are "needs human review": requirement hallucination rates were 0.066 (Llama), 0.027 (DeepSeek) and 0.031 (GPT-5 mini), against the preregistered 0.000.
  - The Opus extraction-count criterion cannot be measured until Opus is run.
  - UK-label stability met the criterion for all three (0.70 to 0.75 of pairs stable).
- **Risk classifier on Keyur's 10 cases (3 runs):** accuracy 0.667 (Llama), 0.800 (DeepSeek) and 0.700 (GPT-5 mini). All three classified the German Credit system as high_risk.
- **Embedding baseline:** agreement with each model's modal label was 0.41 to 0.46 (kappa 0.11 to 0.19).

Still open: the Claude models (estimate 15.27 GBP, once credit is topped up), Keyur's blind labels for the 42 pairs, and a timed manual audit.
