# How to check and repeat this study

**Author:** KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)  
*Conducted independently; not an official Brunel University London project.*

You do not need to contact the author, and you do not need an API key for steps 1 to 4.

**Nobody outside the lab has done this yet.** If you do, please [tell us what you got](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/issues/new?template=reproduction.yml). A result that does not match is as welcome as one that does.

| What | Can you repeat it? |
|---|---|
| The files are the ones we published | Yes: step 1, a few seconds |
| The results follow from the saved rows | Yes: step 1 |
| Planted changes are noticed | Yes: step 2 |
| The tests of the program | Yes: step 3 |
| The audit of the two credit models | Yes: step 4. Small differences are possible with other library versions |
| The answers of the language model | **Not exactly.** The model has no fixed seed and may be withdrawn. Step 5 makes new answers to compare |
| The author's own labels | No. They are one person's judgement. You can make your own: [`docs/gold_standard_guide.md`](docs/gold_standard_guide.md) |

## 1. Check everything with one command

You need Python 3.10 or newer and nothing else.

```bash
git clone https://github.com/keyur140/AI-Audit-Early-Act-Kp26 && cd AI-Audit-Early-Act-Kp26
python verify.py
```

It must end with `ALL CHECKS PASSED`. It compares every file with its fingerprint, and a second program works the results out again without using the study's code.

## 2. Attack the evidence

```bash
python tools/attack_tests.py --check     # about half a minute; no file is changed
python tools/meaning.py                  # duties whose wording a person should read
python tools/robustness.py               # how much the small samples matter
python tools/law_check.py                # which duties a later law has touched
```

## 3. Run the tests

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-lock.txt                   # exact versions, Python 3.13
pytest -q
python -m unittest discover -s checks                  # tests of the checkers themselves
```

Or in a container: `docker build -t ai-audit-act-kp26 . && docker run --rm ai-audit-act-kp26`.

## 4. Repeat the audit of the credit models

Work in a **copy** of the folder, because these steps write new results over the saved ones. You need the internet once, for the public dataset.

```bash
export PYTHONPATH=src                                  # Windows PowerShell: $env:PYTHONPATH = "src"
jupyter nbconvert --execute --to notebook --inplace notebooks/01_baseline_model.ipynb
python -m audit_runner.simulate_deployment
python -m audit_runner
python tools/recheck.py                                # lists every number that came out differently
```

## 5. Repeat the language model stages

These cost money. Put your own Anthropic key in `.env` ([`.env.example`](.env.example)), work in a copy, and run steps 6 and 7 of the [pipeline table](README.md#run-the-pipeline). Expect other wording and slightly other counts: five runs of ours gave between 117 and 121 duties.

## 6. Check that the results were not changed later

```bash
pip install "git+https://github.com/keyur140/kp26-method@v1.2.3"
python -m kp26kit status freeze/FREEZE.json            # MATCHES_FREEZE
```

The root in [`freeze/FREEZE.json`](freeze/FREEZE.json) must be `3c5d85166bcbd9f130dbc319afa9c19f7365fbbcc7ff5b9dd2bccd2454a221c2`.
