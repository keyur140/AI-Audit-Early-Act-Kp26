# Contributing

Issues, questions and suggestions are welcome as GitHub issues. Because the code is offered under both
AGPL-3.0 and a commercial licence, code can be accepted only if you agree in writing that the author may
release your contribution under both (see [`COMMERCIAL.md`](COMMERCIAL.md)).

Before a pull request:

```bash
pytest -q                                    # every test passes
python tools/kp26_facts.py && python tools/attack_tests.py && python tools/kp26_facts.py && python tools/make_visuals.py && python tools/make_docs.py && python tools/make_docs_pdfs.py   # only if results changed
python -m unittest discover -s checks        # the checkers, and every page against every other
python -m kp26kit sums .                     # refresh SHA256SUMS.txt last
```

Never change a frozen file (see `freeze/FREEZE.json`) on `main`. New experiments go on their own branch, with a
plan frozen before the data are opened, and every change is written in `CHANGELOG.md`, `DECISIONS.md` and
`ISSUES.md`. Write a short entry in `docs/research_log.md` after each work session.
