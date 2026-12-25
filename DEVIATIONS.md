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
| K5 | Each release archived with its own DOI (Zenodo) and the freeze root recorded outside the repository. | Partly done. The author deposited the finished results on OSF on 2026-12-25: [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S). There is no Zenodo archive yet, and the files on the OSF page have not been compared with this repository, because OSF refuses the machines the checks run on. | Until that comparison is made, the lock can only be trusted as far as the repository history. The root to look for on the OSF page is the one in `freeze/FREEZE.json`. |
| K6 | LLM outputs pinned (temperature 0, fixed seed). | The model does not accept a temperature or seed setting (limitation L13); stability is measured over repeated runs instead. | Results describe one model at one time. |
