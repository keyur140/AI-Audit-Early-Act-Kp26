# Frozen state

The results of the study are frozen at the git tag `dissertation-results-v1`. `freeze/FREEZE.json` holds the SHA-256 of every file in the frozen folders and their Merkle root, and reports any file changed, missing or added. The lock was made after the tag, so run it on `main`, where the frozen files are still the same.

```bash
python verify.py                                 # everything in one go, Python only
python -m kp26kit status freeze/FREEZE.json      # MATCHES_FREEZE
python -m kp26kit verify . --strict              # every tracked file against SHA256SUMS.txt
python tools/make_docs.py --check                # every published number traced to a fact from the results files
```

CI checks the tagged commit against the lock on every push. Work continues on `main`; new experiments go on their own branch. Where the frozen study differs from the KP26 Method is listed in `DEVIATIONS.md`.
