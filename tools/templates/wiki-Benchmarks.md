# Benchmarks

*Rendered from `docs/kp26/facts.json` by `python tools/make_docs.py`. The full page is `docs/BENCHMARKS.md` in the repository. The baselines were chosen after the results were frozen: context, not a preregistered test.*

| Stage | This pipeline | Simple baseline |
|---|---|---|
| Risk tier ({{bench_risk_n}} cases) | {{bench_risk_score:.0%}} | {{bench_risk_majority:.0%}}, most common tier |
| Retrieval, mean reciprocal rank ({{bench_ret_questions}} questions) | {{ret_mrr:.2f}} | {{bench_ret_bm25_mrr:.2f}}, BM25 keyword search |
| Agreement with the manual audit ({{bench_manual_n}} checks) | {{bench_manual_score:.0%}} | {{bench_manual_majority:.0%}}, most common status |
| Testability labels ({{bench_testability_n}} requirements) | {{bench_testability_score:.1%}} | {{bench_testability_majority:.1%}}, most common label: the pipeline is worse |

## Beside published results

Not a ranking: every paper used other questions and rules. Sources, dates and links are on the full page.

| Task | This study | Published |
|---|---|---|
| Risk level under the AI Act | {{risk_accuracy:.0%}} of {{risk_cases}} cases | {{pub_risk_recall:.0%}} of scenarios (Davvetas and others, March 2026) |
| Same judgement as a person | kappa {{manual_kappa:.2f}} | weighted kappa {{pub_aireg_kappa_lowest:.2f}} to {{pub_aireg_kappa_highest:.2f}} (Marino and others, February 2026) |
| Writing duties from a law | {{gold_right}} of {{gold_req_judged}} | {{pub_gdpr_right}} of {{pub_gdpr_judged}}, for the GDPR (Abualhaija and others, September 2025) |
| Credit models, share right | {{bench_lr_accuracy:.1%}} and {{bench_rf_accuracy:.1%}} | {{pub_credit_lr_accuracy:.1%}} and {{pub_credit_rf_accuracy:.1%}} (Gonsalves, November 2022) |

## How to read it

The sets are small, so the intervals are wide and only the testability result is a clear difference.
