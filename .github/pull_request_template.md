<!-- AI AUDIT ACT KP26, KP26 Research Lab. Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project. -->
**What changes, and why?**


**Checks**

- [ ] `python verify.py` ends with ALL CHECKS PASSED, and `pytest -q` passes
- [ ] No frozen file was changed (`python -m kp26kit status freeze/FREEZE.json`)
- [ ] Every new number comes from `docs/kp26/facts.json`
- [ ] A fix has a test that fails without it
- [ ] `python -m kp26kit sums .` was run as the last step
- [ ] A known problem that stays open has a row in `ISSUES.md`
- [ ] No password, no key and no private file is in the change
- [ ] Code from outside: I agree that the author may release it under both licences (see `COMMERCIAL.md`)
