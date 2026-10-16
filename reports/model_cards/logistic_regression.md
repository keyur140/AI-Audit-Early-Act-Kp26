# Model card: logistic_regression

Generated automatically by the audit runner. Numbers are copied from check results. Thresholds are configurable heuristics, not legal limits. This card is technical evidence, not legal advice.

## Model details

- Name: logistic_regression
- Version: logistic_regression-51b9b4c714a9
- Model type: LogisticRegression
- Library: scikit-learn 1.9.1
- Card generated: 2026-10-16
- Owner: TODO (human input needed)

## Intended use

TODO (human input needed)

## Out-of-scope use

TODO (human input needed)

## Training data

- Dataset: german_credit_train
- Rows: 800
- Features: 20
- Label counts: {'good': 560, 'bad': 240}
- Favourable label: good

## Evaluation data

- Dataset: german_credit_test
- Rows: 200
- Features: 20
- Label counts: {'good': 140, 'bad': 60}
- Favourable label: good

## Performance

| Check id | Metric | Value | 95% interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| ACC-01-accuracy | accuracy | 0.705 | 0.645 to 0.765 | 0.700 | needs_review |
| ACC-01-macro_f1 | macro_f1 | 0.636 | 0.560 to 0.707 | 0.600 | needs_review |
| ACC-01-recall_negative_class | recall_negative_class | 0.450 | 0.317 to 0.579 | 0.500 | needs_review |

## Fairness

Sensitive attributes are derived from other columns (sex from personal_status, age group from age). See the limitations below.

| Check id | Metric | Value | 95% interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| FAIR-01-sex | selection_rate_ratio | 0.872 | 0.696 to 0.992 | 0.800 | needs_review |
| FAIR-02-sex | demographic_parity_difference | 0.098 | 0.006 to 0.241 | 0.100 | needs_review |
| FAIR-03-sex | equalised_odds_difference | 0.125 | 0.040 to 0.332 | 0.100 | needs_review |
| FAIR-01-age_group | selection_rate_ratio | 0.830 | 0.610 to 0.986 | 0.800 | needs_review |
| FAIR-02-age_group | demographic_parity_difference | 0.129 | 0.010 to 0.300 | 0.100 | needs_review |
| FAIR-03-age_group | equalised_odds_difference | 0.211 | 0.056 to 0.465 | 0.100 | needs_review |

## Robustness

| Check id | Metric | Value | Heuristic threshold | Status |
|---|---|---|---|---|
| ROB-01 | macro_f1_drop_at_noise_0.5 | -0.007 | 0.050 | pass |
| ROB-02 | macro_f1_drop_at_missing_0.1 | n/a | 0.050 | needs_review |

## Explainability

Most influential features by mean absolute SHAP value (share of total, check EXP-01):

- checking_status: 0.152
- purpose: 0.113
- savings_status: 0.080
- credit_history: 0.080
- installment_commitment: 0.075

Lowest rank correlation between reruns: 0.988 (status: pass).

## Record-keeping

| Check id | Metric | Value | Heuristic threshold | Status |
|---|---|---|---|---|
| LOG-01 | complete_record_fraction | 1.000 | 1.000 | pass |

## Human oversight

TODO (human input needed)

## Limitations

- The evaluation set has 200 rows, so all figures carry wide uncertainty.
- Sex is derived from personal_status, which mixes sex with marital status; results by sex are indicative only.
- Robustness tests use simple synthetic disturbances, not adversarial attacks.
- SHAP values describe the model's behaviour, not real-world causes.
- A pass against a heuristic threshold is not evidence of legal compliance.
