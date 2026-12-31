# Decisions log

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

Every design decision of the study, with its reason, is in the **decisions register (D1 to D31)** at the top of
[`docs/research_log.md`](docs/research_log.md#decisions), written as the work went on. It is kept there, not
copied here, so that there is one record and it cannot drift. The register is part of the research log, which is
dated session by session.

Decisions made after the results were frozen:

| Id | Date | Decision | Why |
|---|---|---|---|
| K1 | 2026-12-25 | Adopt the KP26 Method (level 2, "honest") for the repository: checksums, freeze lock, traced numbers, three logs, CI. | The author's standard across all KP26 repositories. |
| K2 | 2026-12-25 | Do not change any frozen file to fit the KP26 rules (for example the seed). Record the differences in `DEVIATIONS.md` instead. | Changing a frozen file would change or invalidate the frozen results. |
| K3 | 2026-12-25 | The freeze covers results, code, tests, gold labels, regulations, notebooks and the results chapter; the research log and the new KP26 documents are outside it. | The log and the documents keep growing; the results must not. |
| K4 | 2026-12-25 | CI checks the freeze on the frozen commit `e60fc30` (tag `dissertation-results-v1`), not on `main`. | Work continues on `main`; the tag is the frozen state. |
| K5 | 2026-12-25 | Code AGPL-3.0-only or a commercial licence; documents, results and gold labels CC BY 4.0. | The author's licensing across KP26 repositories. |
| K6 | 2026-12-25 | Add simple baselines (most common label, untuned BM25, random order) for the headline scores, labelled as chosen after the freeze. | A score without a baseline is hard to read. They are context, not a preregistered test, and change no frozen file. |
| K7 | 2026-12-25 | Add a second checker that shares no code with the study, attack tests, a robustness page, a claims page and a law check. All are post hoc and change no frozen file. | One program can repeat its own mistake, and a check that never failed proves little. |
| K8 | 2026-12-25 | Keep the frozen results on the 2024 text of the Act and mark the changed duties, instead of running again on the new text. | A new text needs new model answers and new labels: that is a new version, not a correction. |
| K9 | 2026-12-25 | Tests of the new tools live in `checks/`, not in `tests/`. | `tests/` is frozen, and a file added there would break the freeze. |
| K10 | 2026-12-25 | Show published results of others beside ours, each with its source, date and the reason why the two cannot be compared directly. | A reader wants to know whether a score is usual. A ranking would be false, because no paper used our questions. |
| K11 | 2026-12-26 | The live demo is a plain web page with the saved results. It calls no language model and sends nothing. | It costs nothing to keep running, needs no key, and shows exactly what was frozen. A demo with a live model would give new, unchecked answers. |
| K12 | 2026-12-31 | An error found in the code after the freeze is corrected in the PyPI package only. The corrected file goes into `packaging/fixed/` and takes the place of the copy from `src/`. | `src/` made the frozen results and has to stay as it was, but people who install the package need code that works on their models. |
