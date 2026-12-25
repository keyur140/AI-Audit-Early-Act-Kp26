# Benchmarks

*Rendered from `docs/kp26/facts.json` by `python tools/make_docs.py`. The full page is `docs/BENCHMARKS.md` in the repository. The baselines were chosen after the results were frozen: context, not a preregistered test.*

| Stage | This pipeline | Simple baseline |
|---|---|---|
| Risk tier (10 cases) | 70% | 40%, most common tier |
| Retrieval, mean reciprocal rank (7 questions) | 0.71 | 0.50, BM25 keyword search |
| Agreement with the manual audit (10 checks) | 60% | 50%, most common status |
| Testability labels (37 requirements) | 21.6% | 62.2%, most common label: the pipeline is worse |

The sets are small, so the intervals are wide and only the testability result is a clear difference.
