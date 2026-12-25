# Benchmarks

*Rendered from `docs/kp26/facts.json` by `python tools/make_docs.py`. The full page is `docs/BENCHMARKS.md` in the repository. The baselines were chosen after the results were frozen: context, not a preregistered test.*

| Stage | This pipeline | Simple baseline |
|---|---|---|
| Risk tier (10 cases) | 70% | 40%, most common tier |
| Retrieval, mean reciprocal rank (7 questions) | 0.71 | 0.50, BM25 keyword search |
| Agreement with the manual audit (10 checks) | 60% | 50%, most common status |
| Testability labels (37 requirements) | 21.6% | 62.2%, most common label: the pipeline is worse |

## Beside published results

Not a ranking: every paper used other questions and rules. Sources, dates and links are on the full page.

| Task | This study | Published |
|---|---|---|
| Risk level under the AI Act | 70% of 10 cases | 71% of scenarios (Davvetas and others, March 2026) |
| Same judgement as a person | kappa 0.45 | weighted kappa 0.62 to 0.86 (Marino and others, February 2026) |
| Writing duties from a law | 37 of 40 | 18 of 22, for the GDPR (Abualhaija and others, September 2025) |
| Credit models, share right | 75.4% and 76.2% | 74.8% and 76.0% (Gonsalves, November 2022) |

## How to read it

The sets are small, so the intervals are wide and only the testability result is a clear difference.
