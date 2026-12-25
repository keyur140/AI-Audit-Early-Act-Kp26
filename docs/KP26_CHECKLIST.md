# AI AUDIT ACT KP26 against the KP26 checklist

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X · checked 2026-12-25 against
[KP26 checklist 1.1.0](https://github.com/keyur140/kp26-method/blob/main/CHECKLIST.md)

Each "yes" points to something anyone can open. Path: 🔬 study (the project makes claims that data could prove
wrong). Level reached: 🥈 level 2 "honest" except item 8 (not applicable); level 3 "registered" is not reached.

| # | Item | Answer | Evidence |
|---|---|---|---|
| 1 | Plan frozen before confirmatory data were opened | no | [`DEVIATIONS.md`](../DEVIATIONS.md) K1 |
| 2 | Lock file with SHA-256 of plan, config and code, whole folders, root recorded outside | half: lock yes; OSF deposit made, its files not yet compared with this repository | [`freeze/FREEZE.json`](../freeze/FREEZE.json), DEVIATIONS K5 |
| 3 | `status` command prints `MATCHES_FREEZE` or what changed | yes | `python -m kp26kit status freeze/FREEZE.json` |
| 4 | Confirmatory command refuses to start if the freeze is broken | no | DEVIATIONS K4 |
| 5 | Plan registered publicly with a timestamp | no | DEVIATIONS K1 |
| 6 | One master seed in the config | yes (not date-based) | `src/audit_runner/config.py` (`random_state`), DEVIATIONS K2 |
| 7 | Every other seed derived by a written rule | no | DEVIATIONS K2 |
| 8 | Development data use a separate seed with a no-overlap check | not applicable | DEVIATIONS K3 |
| 9 | Runs save the seeds they used | yes | `results/audit_results.json` → `config.random_state`; sample seeds in the research log (D31) |
| 10 | Every tracked file in one checksum file | yes | [`SHA256SUMS.txt`](../SHA256SUMS.txt) |
| 11 | CI fails if a checksum is wrong | yes | [`.github/workflows/tests.yml`](../.github/workflows/tests.yml) |
| 12 | Each run writes a manifest (config, seeds, versions) | yes | `results/audit_results.json` → `run`, `config`; `regulations/raw/manifest.json`; LLM usage files |
| 13 | Each release archived with its own DOI | half: OSF deposit [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S); no Zenodo archive | DEVIATIONS K5 |
| 14 | Every number in reports, tables and figures produced by code | yes | `src/reporting/` placeholders (D19), `python -m evaluation.results_chapter`, `tools/make_docs.py`, `tools/make_visuals.py` |
| 15 | Every number traced to a named output | yes | `docs/kp26/traces/`, `python tools/make_docs.py --check`; report verifier `reports/audit_report_verification.json` |
| 16 | A planted-effect check passes before real results count | yes | `results/evaluation/seeded_faults_*_summary.csv` |
| 17 | A null check finds nothing when nothing is there | yes | the `clean` scenario in the same files; the clean prediction log gives no false alarm. The clean random forest always fails the recall check, which is a real weakness and not a false alarm (ISSUES #20) |
| 18 | Automated tests run on every change | yes | `tests.yml` badge in the README |
| 19 | `DECISIONS`, `DEVIATIONS` and `ISSUES` logs | yes | [`DECISIONS.md`](../DECISIONS.md), [`DEVIATIONS.md`](../DEVIATIONS.md), [`ISSUES.md`](../ISSUES.md) |
| 20 | Failed results reported as prominently as supported ones | yes | "What did not work" in [`RESULTS.md`](RESULTS.md); withdrawn results kept and labelled |

**Score: 13 yes and 2 half out of 19 applicable items, with the pointers above.** The next steps to level 3 are
comparing the files on OSF with the freeze root (item 2), archiving each release with a DOI (item 13) and, for any
new experiment, freezing and registering its plan first (items 1, 4 and 5).

## More than the checklist asks

| What | Where |
|---|---|
| A second checker that shares no code with the study | `python verify.py`, [`tools/recheck.py`](../tools/recheck.py) |
| Attack tests on the saved evidence | [`ATTACKS.md`](ATTACKS.md) |
| A list of claims, each with its proof and its limit | [`CLAIMS.md`](CLAIMS.md) |
| How much the small samples and the chosen limits matter | [`ROBUSTNESS.md`](ROBUSTNESS.md) |
| A check whether the law has changed since | [`LAW_VERSION.md`](LAW_VERSION.md) |
| A tour that needs no computer knowledge | [`GUIDE.md`](GUIDE.md) |
