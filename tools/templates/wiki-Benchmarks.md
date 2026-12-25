# Benchmarks

*Rendered from `docs/kp26/facts.json` by `python tools/make_docs.py`. The full page is `docs/BENCHMARKS.md` in the repository. The baselines were chosen after the results were frozen: context, not a preregistered test.*

| Stage | This pipeline | Simple baseline |
|---|---|---|
| Risk tier ({{bench_risk_n}} cases) | {{bench_risk_score:.0%}} | {{bench_risk_majority:.0%}}, most common tier |
| Retrieval, mean reciprocal rank ({{bench_ret_questions}} questions) | {{ret_mrr:.2f}} | {{bench_ret_bm25_mrr:.2f}}, BM25 keyword search |
| Agreement with the manual audit ({{bench_manual_n}} checks) | {{bench_manual_score:.0%}} | {{bench_manual_majority:.0%}}, most common status |
| Testability labels ({{bench_testability_n}} requirements) | {{bench_testability_score:.1%}} | {{bench_testability_majority:.1%}}, most common label: the pipeline is worse |

The sets are small, so the intervals are wide and only the testability result is a clear difference.
