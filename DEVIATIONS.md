# Deviations from the KP26 Method

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

The study was built and frozen (2026-10-13 to 2026-10-23) before it was brought under the KP26 Method
(2026-12-25). Where the frozen study differs from the method, it is listed here rather than changed (decision K2).

| Id | KP26 rule | What this project does | Effect |
|---|---|---|---|
| K1 | Freeze the plan (questions, tests, pass/fail rules) before confirmatory data are opened; register it publicly. | The questions were set in the project proposal, but no plan with pass/fail rules was frozen or registered before the gold labels were opened. The freeze lock was made after the results. | The results are checkable (fingerprinted, rerunnable) but not preregistered. They should be read as one careful evaluation, not as a confirmatory test. |
| K2 | Master seed = freeze date `YYYYMMDD`; every other seed derived from it by SHA-256 (seed standard S1, S2). | One seed, `random_state = 42` in `AuditConfig`, used for every random step; the two label-free samples used their own seeds (20261017, 20261018), written in the research log (D31). | Every random choice is still fixed and saved. The seeds are not derived from one master by the written rule. |
| K3 | Development data use a separate seed with a no-overlap self-check (S3). | Development LLM runs used a different model (Haiku) on the same requirements; there is no separate development dataset. | No overlap check is possible or needed for the model stages. |
| K4 | The confirmatory command refuses to run if the freeze is broken (`require_freeze`). | Not added: it would change frozen code. | Rerunning the pipeline on changed files is not blocked; `kp26kit status` shows the change instead. |
| K5 | Each release archived with its own DOI (Zenodo) and the freeze root recorded outside the repository. | Done late. Zenodo archived releases v1.0.0 ([10.5281/zenodo.25635255](https://doi.org/10.5281/zenodo.25635255)) and v1.0.1 ([10.5281/zenodo.25635892](https://doi.org/10.5281/zenodo.25635892)) on 2026-12-25; the repository at both holds `freeze/FREEZE.json` with the root. The finished results are also on OSF ([10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S)). The first tag, `dissertation-results-v1`, has no archive of its own. | The outside record shows that the files have not changed since 25 December 2026. It cannot show what happened between the freeze on 23 October and that day. The files on Zenodo and OSF have not been compared with the repository one by one. |
| K6 | LLM outputs pinned (temperature 0, fixed seed). | The model does not accept a temperature or seed setting (limitation L13); stability is measured over repeated runs instead. | Results describe one model at one time. |
