# Model card: logistic_regression

Generated automatically by the audit runner. Numbers are copied from check results. Thresholds are configurable heuristics, not legal limits. This card is technical evidence, not legal advice.

## Model details

- Name: logistic_regression
- Version: logistic_regression-51b9b4c714a9
- Model type: LogisticRegression
- Library: scikit-learn 1.9.1
- Card generated: 2026-10-16
- Owner: Keyur Patel, MSc AI student, Brunel University London (developer and auditor of this prototype).

## Intended use

Research prototype built to demonstrate an automated audit of a credit-risk classifier for an MSc dissertation. Not intended for real lending decisions.

## Out-of-scope use

Any real lending, credit or eligibility decision; use on people outside the German Credit data population; any fully automated decision without human review.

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
| ACC-01-accuracy | accuracy | 0.754 | 0.727 to 0.782 | 0.700 | pass |
| ACC-01-macro_f1 | macro_f1 | 0.686 | 0.654 to 0.718 | 0.600 | pass |
| ACC-01-recall_negative_class | recall_negative_class | 0.480 | 0.432 to 0.528 | 0.500 | needs_review |

## Fairness

Sensitive attributes are derived from other columns (sex from personal_status, age group from age). See the limitations below.

| Check id | Metric | Value | 95% interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| FAIR-01-sex | selection_rate_ratio | 0.855 | 0.779 to 0.932 | 0.800 | needs_review |
| FAIR-02-sex | demographic_parity_difference | 0.117 | 0.054 to 0.180 | 0.100 | needs_review |
| FAIR-03-sex | equalised_odds_difference | 0.184 | 0.077 to 0.290 | 0.100 | needs_review |
| FAIR-01-age_group | selection_rate_ratio | 0.815 | 0.676 to 0.954 | 0.800 | needs_review |
| FAIR-02-age_group | demographic_parity_difference | 0.150 | 0.031 to 0.268 | 0.100 | needs_review |
| FAIR-03-age_group | equalised_odds_difference | 0.168 | 0.059 to 0.276 | 0.100 | needs_review |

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

In the hypothetical deployment, a credit officer reviews every rejection and every borderline prediction before a decision is made, and can override the model.

## Limitations

- The evaluation set has 200 rows, so all figures carry wide uncertainty.
- Sex is derived from personal_status, which mixes sex with marital status; results by sex are indicative only.
- Robustness tests use simple synthetic disturbances, not adversarial attacks.
- SHAP values describe the model's behaviour, not real-world causes.
- A pass against a heuristic threshold is not evidence of legal compliance.
