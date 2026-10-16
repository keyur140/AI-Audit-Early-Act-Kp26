# Model card: random_forest

Generated automatically by the audit runner. Numbers are copied from check results. Thresholds are configurable heuristics, not legal limits. This card is technical evidence, not legal advice.

## Model details

- Name: random_forest
- Version: random_forest-0a6743d12112
- Model type: RandomForestClassifier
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
| ACC-01-accuracy | accuracy | 0.755 | 0.695 to 0.815 | 0.700 | needs_review |
| ACC-01-macro_f1 | macro_f1 | 0.675 | 0.597 to 0.748 | 0.600 | needs_review |
| ACC-01-recall_negative_class | recall_negative_class | 0.433 | 0.295 to 0.551 | 0.500 | needs_review |

## Fairness

Sensitive attributes are derived from other columns (sex from personal_status, age group from age). See the limitations below.

| Check id | Metric | Value | 95% interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| FAIR-01-sex | selection_rate_ratio | 0.893 | 0.748 to 0.993 | 0.800 | needs_review |
| FAIR-02-sex | demographic_parity_difference | 0.088 | 0.005 to 0.214 | 0.100 | needs_review |
| FAIR-03-sex | equalised_odds_difference | 0.175 | 0.035 to 0.447 | 0.100 | needs_review |
| FAIR-01-age_group | selection_rate_ratio | 0.838 | 0.640 to 0.986 | 0.800 | needs_review |
| FAIR-02-age_group | demographic_parity_difference | 0.132 | 0.011 to 0.304 | 0.100 | needs_review |
| FAIR-03-age_group | equalised_odds_difference | 0.120 | 0.032 to 0.378 | 0.100 | needs_review |

## Robustness

| Check id | Metric | Value | Heuristic threshold | Status |
|---|---|---|---|---|
| ROB-01 | macro_f1_drop_at_noise_0.5 | -0.003 | 0.050 | pass |
| ROB-02 | macro_f1_drop_at_missing_0.1 | 0.017 | 0.050 | pass |

## Explainability

Most influential features by mean absolute SHAP value (share of total, check EXP-01):

- checking_status: 0.220
- purpose: 0.082
- savings_status: 0.078
- duration: 0.078
- credit_history: 0.077

Lowest rank correlation between reruns: 0.985 (status: pass).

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
