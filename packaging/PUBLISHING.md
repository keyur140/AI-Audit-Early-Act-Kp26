# Publishing ai-audit-act-kp26

> **Not legal advice.** Nothing here authorises a release. Do not publish a new version until each step is explicitly approved.

Package: [`ai-audit-act-kp26`](https://pypi.org/project/ai-audit-act-kp26/), scoped to `audit_runner`, `regulation_mapper` and `reporting`. Versions `0.1.0` and `0.1.1` were published on PyPI on 26 December 2026. `0.1.1` changed only the wording of the package description.

The package has its own version numbers. They are independent of the releases of this repository (`v1.0.0`, `v1.0.1`).

## How it is published

`.github/workflows/pypi-package.yml` builds the package on Python 3.11 and 3.12 for every pull request that touches `packaging/`, and uploads nothing there. It uploads to PyPI, with Trusted Publishing (OIDC, no stored token), in two cases only:

- the workflow is started by hand (Actions, PyPI package, Run workflow), or
- a person pushes a tag that starts with `v`, or makes one with a release on the website.

So a new release of the repository made on the website also starts an upload. PyPI never accepts the same version twice: if `version` in `packaging/pyproject.toml` was not raised, that upload is refused and the run ends red. Nothing on PyPI changes then.

## Build and verify locally

```bash
python packaging/extract.py
python -m pip install --upgrade build twine
python -m build packaging
python -m twine check packaging/dist/*
```

Then install the wheel into a clean virtual environment (outside the repository, so imports cannot leak from `src/`) and import all three packages. Inspect the wheel and sdist file lists: no `app`, `evaluation`, data, results, notebooks, regulation texts, secrets or `.env` files.

## Before a new version

- [ ] Confirm the freeze position: packaging lives under `packaging/` so frozen root files are untouched; merging must not alter fingerprinted paths without updating the freeze record deliberately.
- [ ] Re-check the current law and guidance dates in `packaging/README.md`.
- [ ] Confirm licence metadata: AGPL-3.0-only in the distribution, commercial licence linked, docs/results CC BY 4.0 where stated.
- [ ] Run the repository test suite and the build on Python 3.11 and 3.12.
- [ ] Raise `version` in `packaging/pyproject.toml` and the version named in `packaging/README.md`.
- [ ] Publish to TestPyPI first, install from TestPyPI in a clean environment, and check the rendered project page, then seek explicit approval for PyPI.
- [ ] Tag the exact commit built, record the hashes of the files, and update the changelog.
