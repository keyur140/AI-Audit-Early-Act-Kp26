# Publishing checklist (preparation only)

> **Not legal advice.** Nothing here authorises a release. Do not publish until each step is explicitly approved.

Package: `ai-audit-act-kp26` `0.1.0`, scoped to `audit_runner`, `regulation_mapper` and `reporting`. The name returned a PyPI 404 on 26 December 2026, which suggests it was unregistered then; that is not a guarantee of availability or of any right to use it.

## Build and verify locally or in CI

```bash
python packaging/extract.py
python -m pip install --upgrade build twine
python -m build packaging
python -m twine check packaging/dist/*
```

Then install the wheel into a clean virtual environment (outside the repository, so imports cannot leak from `src/`) and import all three packages. Inspect the wheel and sdist file lists: no `app`, `evaluation`, data, results, notebooks, regulation texts, secrets or `.env` files.

## Before any upload

- [ ] Confirm the freeze position: packaging lives under `packaging/` so frozen root files are untouched; merging must not alter fingerprinted paths without updating the freeze record deliberately.
- [ ] Re-check the current law and guidance dates in `packaging/README.md`.
- [ ] Confirm licence metadata: AGPL-3.0-only in the distribution, commercial licence linked, docs/results CC BY 4.0 where stated.
- [ ] Run the repository test suite and the build-only workflow on Python 3.11 and 3.12.
- [ ] Decide versioning: `0.1.0` for the extracted package, independent of the repository release.
- [ ] Create/verify the PyPI account with two-factor authentication.
- [ ] Prefer PyPI Trusted Publishing (OIDC) from GitHub Actions over API tokens; never commit tokens.
- [ ] Publish to TestPyPI first, install from TestPyPI in a clean venv, and check the rendered project page, then seek explicit approval for PyPI.
- [ ] Tag the exact commit built, record artefact hashes, and update the changelog.

The `pypi-package.yml` workflow is build-only by design and contains no upload step.
