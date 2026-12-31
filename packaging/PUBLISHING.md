# Publishing ai-audit-act-kp26

> **Not legal advice.** Nothing here authorises a release. Do not publish a new version until each step is explicitly approved.

Package: [`ai-audit-act-kp26`](https://pypi.org/project/ai-audit-act-kp26/), scoped to `audit_runner`, `regulation_mapper` and `reporting`. It has its own version numbers. They are independent of the releases of this repository (`v1.0.0`, `v1.0.1`).

| Version | What it is |
|---|---|
| `0.1.0`, `0.1.1` (26 December 2026) | First uploads. `evaluation/timings.py` and the licence text were missing, so two of the three commands did not start (ISSUES #31). `0.1.1` changed only the wording of the page |
| `0.1.2` | Both are in. All three commands start after a plain `pip install`. The audit stops when a model prepares its data in another way than the study, and the report stops with more than two models (ISSUES #32, #33) |
| `0.1.3` | Both are corrected, with the files in `packaging/fixed/` |

## How it is published

`.github/workflows/pypi-package.yml` runs on every change to the package, on pull requests and on `main`:

1. `packaging/extract.py` copies the package's files from `src/`, puts the corrected files from `packaging/fixed/` in their place, and stops if one of them imports something that is not copied.
2. The wheel and the source archive are built once. `packaging/check_package.py files` compares every file with `src/` or `packaging/fixed/`, looks for the licence text, and refuses a relative link on the page.
3. The same build is installed in a clean environment on Python 3.11, 3.12 and 3.13. `check_package.py commands` starts every command, runs an audit and its report to the last line on made-up data, and `check_explanations.py` compares the explanations with answers calculated without SHAP. On 3.13 every module is loaded with all extras.

It uploads in one case only: a person starts it by hand (Actions, PyPI package, Run workflow) on `main` and picks `pypi`. Then the build that was just tested goes to PyPI with Trusted Publishing (OIDC, no stored token). A tag or a release of this repository uploads nothing.

`src/` made the frozen results, so an error found in it later is not corrected there. The corrected file goes into `packaging/fixed/`, under the same path, with a note at the top that says what changed (DECISIONS K12). To see the difference: `diff src/audit_runner/plotting.py packaging/fixed/audit_runner/plotting.py`.

A version number can be used once. PyPI never accepts it again, even after a file is deleted, and a published page can only be changed with a new version. So collect small corrections and publish them together.

## Build and verify locally

```bash
python packaging/extract.py
python -m pip install --upgrade build twine
python -m build packaging
python -m twine check --strict packaging/dist/*
python packaging/check_package.py files

python -m venv /tmp/try && /tmp/try/bin/pip install packaging/dist/*.whl
/tmp/try/bin/python packaging/check_package.py commands
```

## Before a new version

- [ ] Confirm the freeze position: packaging lives under `packaging/` so frozen root files are untouched; merging must not alter fingerprinted paths without updating the freeze record deliberately.
- [ ] Re-check the current law and guidance dates in `packaging/README.md`.
- [ ] Confirm licence metadata: AGPL-3.0-only in the distribution, commercial licence linked, docs/results CC BY 4.0 where stated.
- [ ] Raise `version` in `packaging/pyproject.toml`, and add the change to `CHANGELOG.md` and to the table above. Do not write "published" before it is.
- [ ] Every check of the pull request is green, and so is `main` after the merge.
- [ ] Read `packaging/README.md` as a stranger would: it is the page on PyPI.
- [ ] The author says yes to this version.
- [ ] After the upload: install it from PyPI in an empty environment and run `check_package.py commands`.
