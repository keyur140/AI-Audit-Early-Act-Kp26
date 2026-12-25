# AI AUDIT ACT KP26 issues log

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  
*Conducted independently; not an official Brunel University London project.*

Every known problem, in easy words, with what was done. Problems found during the study (2026-10-13 to
2026-10-23) are told in full in [`docs/research_log.md`](docs/research_log.md); the limitations register there
(L1 to L27) lists every known weakness of the method. This log adds the problems found when the repository was
brought under the KP26 Method, and keeps the open ones in view.

| # | Date | Problem | How it was found | What was done | Status |
|---|---|---|---|---|---|
| 1 | 2026-10-16 | In version 1 the audit wrote the prediction log that it then checked, which proved nothing. | Review of the record-keeping check. | The audit only reads a log supplied by the system; a separate script simulates the operator (D10). | fixed (version 2) |
| 2 | 2026-10-16 | Version 1 failed checks on the point value, giving many false alarms. | Seeded-fault results. | Interval-based statuses from repeated cross-validation (D7, D8). | fixed (version 2) |
| 3 | 2026-10-16 | Whole ICO topics were never shown to the model when ten passages were shared per article. | Reading the prompts. | Top three ICO passages retrieved per requirement (D26). | fixed (version 2) |
| 4 | 2026-10-17 | The first gold standard and manual audit were drafted by the coding assistant, so they measured agreement between two LLMs. | The author's review the same day. | Withdrawn and kept as a record in `results/evaluation/withdrawn_ai_draft_gold/`; replaced by the author's own labels on random samples (D31). | fixed, disclosed |
| 5 | 2026-10-23 | Testability labels from the extractor agree with the author no better than chance. | Evaluation against the author's labels. | Reported as a main result, not hidden. | open (finding) |
| 6 | 2026-10-23 | Moderate planted faults are often missed (one fairness check never fails; the milder label flip is not caught). | Seeded-fault experiment. | Reported (L21). No status rule on this data both avoids false alarms and catches moderate faults. | open (finding) |
| 7 | 2026-10-23 | One risk case was missed because retrieval did not return the social-scoring passage. | Risk classifier evaluation. | Reported as a retrieval failure feeding the classifier. | open (finding) |
| 8 | 2026-10-23 | No manual-audit session was timed, so there is no valid manual-time figure. | Results chapter build (T18 not generated). | Disclosed; the only timed session is not counted as audit time. | open |
| 9 | 2026-12-25 | The tag `dissertation-results-v1` named in the research log was not on GitHub. | Listing the remote tags. | It belongs on commit `e60fc30`, the freeze commit. The author published it as a GitHub release on 2026-12-25; the remote tag was then checked to point at `e60fc30`. CI checks the same commit by its full hash. | fixed |
| 10 | 2026-12-25 | `requirements.txt` gives no versions, so a later install can pull different libraries. | KP26 review. | Not changed (it is frozen). `requirements-lock.txt` records the exact versions of a full passing test run; the versions of the frozen run are in `results/audit_results.json`. | handled |
| 11 | 2026-12-25 | The frozen results had no fingerprint outside git history. | KP26 review. | `freeze/FREEZE.json` and `SHA256SUMS.txt`; CI checks both. The lock's Merkle root still needs an outside record (DEVIATIONS K5). | partly fixed |
| 12 | 2026-12-25 | Code check (ruff, pyflakes and bugbear rules) over `src/`: no correctness bug found. Cosmetic only: one unused import (`src/reporting/report.py`), two f-strings without placeholders (`src/audit_runner/model_card.py`), `zip()` without `strict=`. | Static check. | Not changed, because `src/` is frozen and none of them changes a result. To clean up in the next version. | open (cosmetic) |
| 13 | 2026-12-25 | A regulation-parsing test prints an `XMLParsedAsHTMLWarning` from BeautifulSoup. | Test run. | Harmless (the test passes and the parsed text is checked); to silence in the next version. | open (cosmetic) |
| 14 | 2026-12-25 | No Anthropic API key in the build environment, so the LLM stages were not rerun for this update. | Setting up the environment. | Not needed: nothing in the LLM stages changed. The tests that cover them use recorded or stubbed answers. | noted |
| 15 | 2026-12-25 | The README called the gold labels the author's own without saying that the AI assistant offered the question wording, risk-case descriptions and criteria options. | Final read before going public. | Said in the README limits and on the wiki, with a pointer to the status line in each `data/gold/` file. No label or result changed. | fixed |
