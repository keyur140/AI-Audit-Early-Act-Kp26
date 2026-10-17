# Withdrawn results: not valid evidence

Every file in this folder was computed against reference data drafted by the coding assistant (an LLM):

| File | Computed against |
|---|---|
| `harness_summary.json`, `requirement_agreement.csv` | the AI-drafted requirement gold standard and the assisted manual audit |
| `manual_audit_proposed.csv` | the assisted manual audit (notebook `05_manual_audit_ai_draft.ipynb`) |
| `retrieval_per_question.csv`, `retrieval_summary.json` | retrieval questions drafted by the assistant |
| `risk_classifier_runs.csv`, `risk_classifier_summary.json` | risk cases drafted by the assistant |

They were withdrawn on 2026-10-17 because an LLM-drafted reference cannot independently test an LLM pipeline. They are kept only as a record of what happened. Do not quote them as results, and do not use them for SQ1, SQ2 or SQ4.

See the research log entry "Reversal: AI-drafted gold standard and manual audit withdrawn (2026-10-17)", decision D31 and limitations L26 and L27.
