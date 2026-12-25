## Results at a glance

*Rendered by `python tools/make_docs.py` from the frozen results (tag `dissertation-results-v1`). Every number below is traced to a named fact in [`docs/kp26/facts.json`](docs/kp26/facts.json); CI fails if one is typed or edited by hand. The full tables are in [`docs/RESULTS.md`](docs/RESULTS.md) and [`docs/results_chapter/`](docs/results_chapter/INDEX.md).*

| Stage | What was measured | Result | Verdict |
|---|---|---|---|
| 🔧 Technical audit | {{audit_checks}} check results on the data and {{audit_models}} models (German Credit, {{data_train_rows}} training and {{data_test_rows}} test rows) | {{audit_pass}} pass · {{audit_needs_review}} needs review · {{audit_fail}} fail | 🟢 runs end to end |
| 📜 Requirement extraction | {{req_extracted}} requirements from Articles {{req_first_article}} to {{req_last_article}}; precision on {{gold_req_judged}} that the author judged | **{{gold_precision:.1%}}** (95% Wilson interval {{gold_precision_lo:.1%}} to {{gold_precision_hi:.1%}}) | 🟢 strong |
| 🧭 Reach of the tests | {{cov_applicable}} requirements that apply to this system | {{cov_with_evidence}} have some automated evidence · {{cov_no_evidence}} need a person | 🟡 tests cover a part |
| 🔎 Grounding | Quotes that do not occur in the cited passage, over {{ext_runs}} runs | **{{ext_hallucination:.1%}}** invented · {{ext_unverifiable:.1%}} too short to verify | 🟢 strong |
| 🏷️ Testability labels | Agreement with the author on {{gold_testability_n}} requirements | {{gold_testability_agree:.1%}} · Cohen's kappa **{{gold_testability_kappa:.2f}}** | 🔴 no better than chance |
| 📚 Retrieval | {{ret_questions}} gold questions over the Act | MRR **{{ret_mrr:.2f}}** · right passage first {{ret_hit1:.0%}} · in top three {{ret_hit3:.0%}} | 🟡 mixed, few questions |
| 🇬🇧 EU beside UK | {{uk_mapped}} requirements compared by the LLM, not checked by a person | {{uk_align}} align · {{uk_differ}} differ · {{uk_none}} no counterpart found | 🟡 depends on the prompt |
| ⚖️ Risk tier | {{risk_cases}} cases × {{risk_runs}} runs (Opus) | **{{risk_accuracy:.0%}}** accuracy · {{risk_stable:.0%}} of cases identical across runs · {{risk_ungrounded:.0%}} ungrounded | 🟡 mixed |
| 🧑‍⚖️ Against a manual audit | {{manual_compared}} checks that the author audited by hand | {{manual_agreement:.0%}} agreement · kappa **{{manual_kappa:.2f}}** · the author agreed with the reasoning on {{manual_reason_yes}} of {{manual_compared}} | 🟡 moderate |
| 🧪 Planted faults | Biased sample and flipped labels, {{fault_biased_sample_runs}} runs per cell | strongest faults caught in {{fault_biased_sample_best_detection:.0%}} and {{fault_degraded_accuracy_best_detection:.0%}} of runs; moderate faults often missed | 🟡 strong faults only |
| 📝 Prediction log faults | {{fault_logging_scenarios}} broken-log scenarios | {{fault_logging_detected}} caught · {{fault_logging_clean_false_alarm:.0%}} false alarms on the clean log | 🟢 strong |
| ✍️ LLM narrative | Sentences rejected by the number checker, {{narr_runs}} runs | {{narr_rejection:.1%}} rejected, all for a number the model wrote | 🟢 guard works |

**Is the evidence sound?** A second checker works the results out again with its own formulas. We also changed the evidence on purpose {{atk_tried:,}} times, one change at a time, and the content checks noticed {{atk_before_seal:,}}: see [`docs/ATTACKS.md`](docs/ATTACKS.md).

**Against simple baselines** (chosen after the freeze, so context rather than a test): risk tier {{bench_risk_score:.0%}} against {{bench_risk_majority:.0%}} for always giving the most common label · retrieval MRR {{ret_mrr:.2f}} against {{bench_ret_bm25_mrr:.2f}} for keyword search · manual-audit agreement {{bench_manual_score:.0%}} against {{bench_manual_majority:.0%}} · testability labels {{bench_testability_score:.1%}} against {{bench_testability_majority:.1%}}, **worse than the baseline**. The question sets are small and the intervals wide: see [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md).

**Beside published work** (other data and rules, so not a ranking): risk level {{risk_accuracy:.0%}} here and {{pub_risk_recall:.0%}} in a published AI Act benchmark (March 2026) · agreement with a person, kappa {{manual_kappa:.2f}} here and weighted kappa {{pub_aireg_kappa_lowest:.2f}} to {{pub_aireg_kappa_highest:.2f}} with three legal experts per text (February 2026). Seven sources with dates and links: [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md#second-beside-published-results).

![Exam results, one dot per answer](docs/img/exam_results.png)

![How well each stage did](docs/img/scoreboard.png)

![Each stage against a simple baseline](docs/img/benchmarks.png)

![Planted faults: share of runs in which each check fails](docs/img/seeded_faults.png)

More charts: [fairness](docs/img/fairness.png) · [reach of the tests](docs/img/coverage.png) · [EU beside UK](docs/img/uk_comparison.png) · [attack tests](docs/img/attacks.png) · [check results by status](docs/img/audit_status.png) · [requirements per article](docs/img/requirements_by_article.png) · [retrieval](docs/img/retrieval.png) · [agreement and kappa](docs/img/agreement_kappa.png) · [risk cases](docs/img/risk_cases.png)
