# Results

*Rendered from `docs/kp26/facts.json` by `python tools/make_docs.py`. The full page with charts is `docs/RESULTS.md` in the repository.*

| Stage | Headline |
|---|---|
| Technical audit | {{audit_checks}} check results: {{audit_pass}} pass, {{audit_needs_review}} needs review, {{audit_fail}} fail |
| Requirement extraction | {{req_extracted}} requirements; precision {{gold_precision:.1%}} on {{gold_req_judged}} judged |
| Grounding | {{ext_hallucination:.1%}} invented quotes over {{ext_runs}} runs |
| Testability labels | kappa {{gold_testability_kappa:.2f}} (no better than chance) |
| Retrieval | MRR {{ret_mrr:.2f}} on {{ret_questions}} questions |
| Risk tier | {{risk_accuracy:.0%}} accuracy on {{risk_cases}} cases, {{risk_runs}} runs |
| Manual audit | {{manual_agreement:.0%}} agreement, kappa {{manual_kappa:.2f}} on {{manual_compared}} checks |
| Prediction log faults | {{fault_logging_detected}} of {{fault_logging_scenarios}} caught |

What did not work is listed on the [[Limits and issues|Limits-and-issues]] page.
