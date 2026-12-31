# Changelog

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

The frozen results never change in place. Anything after `dissertation-results-v1` is listed here with what it
touches; `python -m kp26kit status freeze/FREEZE.json` shows whether the frozen files are still as they were.

## After v1.0.1 (frozen code, data and results unchanged)
- The code packages `audit_runner`, `regulation_mapper` and `reporting` are on PyPI as [`ai-audit-act-kp26`](https://pypi.org/project/ai-audit-act-kp26/), first uploaded on 26 December 2026. In 0.1.0 and 0.1.1 one file and the licence text were missing, so `audit_runner` and `reporting` did not start; 0.1.2 has both (ISSUES #31). The files are in `packaging/`; `packaging/PUBLISHING.md` says how it works and what is checked before an upload.
- PyPI package 0.1.3, published on 31 December 2026: the audit no longer stops when a model prepares its data in another way than the study (ISSUES #32), and the report works with any number of models (ISSUES #33). The corrected files are in `packaging/fixed/`; `src/`, which made the frozen results, is unchanged. `packaging/PUBLISHING.md` says how it is uploaded.
- The logo banner that was on the README for part of 26 December, and two one-time workflows, are removed.
- A [live demo](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/demo/) in `docs/demo/`, made from the saved results by `tools/make_demo.py`. `checks/test_demo.py` compares it with them.
- The two Zenodo DOIs are named with the right release again (ISSUES #29).

## v1.0.1 (2026-12-25): published by the author (frozen code, data and results unchanged)
- Zenodo archived the release: [10.5281/zenodo.25635892](https://doi.org/10.5281/zenodo.25635892).
- `.github/workflows/fix-checksums.yml`, added by the author: makes the checksum list again after an edit on the website.
- The checksum list made again after the edits of the release (ISSUES #26); the OSF and Zenodo DOIs on every page that names a source or a citation.
- `checks/test_documents.py` also compares the live page, `docs/index.html`, with the facts.
- CodeQL steps updated to v4.39.7.

## v1.0.0 (2026-12-25): published by the author
- The repository is public, with a live page (`docs/index.html`) and a wiki.
- The finished results are deposited on OSF: [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S). It is not a preregistration.
- Zenodo archived the release: [10.5281/zenodo.25635255](https://doi.org/10.5281/zenodo.25635255).

## 2026-12-25: every page compared with every other (frozen code, data and results unchanged)
- [`docs/LABELS.md`](docs/LABELS.md): the author's label files as they are now. It replaces the frozen, outdated `data/gold/README.md` (ISSUES #18).
- [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) now also shows seven published sources with dates and links (`docs/kp26/published_benchmarks.json`).
- `checks/test_documents.py`: CI now compares titles, identifiers, links, issue numbers and counts across all pages (ISSUES #25).
- Corrected: commands on the wiki page about the frozen state (ISSUES #23), a rounding (ISSUES #24), what the study had said about later changes
  of the law (ISSUES #16). The version of the law is now named on the results page, the wiki and in the citation file.
- Limitations L28 to L30 added to the research log.

## 2026-12-25: stronger checks (frozen code, data and results unchanged)
- A second checker with its own formulas (`tools/recheck.py`, standard library only) and one command for everything (`verify.py`).
- Attack tests (`tools/attack_tests.py`, [`docs/ATTACKS.md`](docs/ATTACKS.md)) and a word screen for changed meaning (`tools/meaning.py`).
- The law check: which duties the 2026 amendment touches (`tools/law_check.py`, [`docs/LAW_VERSION.md`](docs/LAW_VERSION.md)).
- [`docs/ROBUSTNESS.md`](docs/ROBUSTNESS.md), [`docs/CLAIMS.md`](docs/CLAIMS.md) and [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md).
- [`docs/GUIDE.md`](docs/GUIDE.md), a tour in three layers that starts without computer knowledge, and PDFs of the main pages in `docs/pdf/`.
- `tools/osf_deposit.py` and [`osf/OSF_REGISTRATION.md`](osf/OSF_REGISTRATION.md) for the OSF deposit, tested against a stand-in server.
- [`REPRODUCE.md`](REPRODUCE.md), [`RESPONSIBLE_USE.md`](RESPONSIBLE_USE.md), `CODE_OF_CONDUCT.md`, `AUTHORS.yaml`, `codemeta.json`, `.zenodo.json`,
  `Dockerfile`, a parts list (`sbom.cdx.json`), forms for issues and pull requests.
- Workflows: CodeQL and OpenSSF Scorecard (they start when the repository is public), a monthly look-up of known package
  problems, and a release started by hand with a signed statement of where it was built.
- Eight new pictures; the older charts redrawn with plain words. The sentence on clean models in `docs/RESULTS.md` corrected (ISSUES #20).

## 2026-12-25: KP26 standards (repository only; frozen code, data and results unchanged)
- The tag `dissertation-results-v1` named in the research log is now on GitHub, on commit `e60fc30`, published by the
  author as the release "AI AUDIT ACT KP26: frozen results v1" with the freeze's Merkle root (ISSUES #9). CI checks
  that commit against the freeze by its full hash.
- `freeze/FREEZE.json`: SHA-256 and Merkle root of every file in the frozen folders, with watch patterns so an
  added file is caught (`tools/freeze_results.py` rebuilds it byte for byte from the tag).
- Benchmarks page (`docs/BENCHMARKS.md`, `tools/benchmarks.py`): each headline score beside a simple baseline (most
  common label, BM25 keyword search, random order), computed from the frozen files without any LLM call (decision K6).
- Repository renamed by the author from `ai-audit-dissertation` to `AI-Audit-Early-Act-Kp26`; links updated, old links redirect.
- `SHA256SUMS.txt` for every tracked file; CI fails on a wrong checksum.
- README rewritten in the KP26 style; its results block, `docs/RESULTS.md` and the wiki results page are rendered
  from `docs/kp26/facts.json` with a trace (`tools/kp26_facts.py`, `tools/make_docs.py`); eight charts drawn from
  the results files (`tools/make_visuals.py`).
- Licences: code AGPL-3.0-only or commercial (`LICENSE`, `COMMERCIAL.md`), documents and results CC BY 4.0
  (`LICENSE-DOCS.md`), third-party terms in `NOTICE.md`; `CITATION.cff`.
- Logs: `ISSUES.md`, `DECISIONS.md`, `DEVIATIONS.md`; `SECURITY.md`, `CONTRIBUTING.md`, `.env.example`,
  `requirements-lock.txt` (exact versions of a full passing test run), KP26 checklist score.
- CI (`tests.yml`): tests on Python 3.11 and 3.13, checksums, traced numbers, and the freeze checked on the tag;
  `wiki-sync.yml` copies `wiki/` to the GitHub wiki.

## Branch `phase-j` (2026-10-24, not merged)
- Later multi-LLM experiments (OpenRouter run over three models, quote verifier, comparison report). Kept on its
  own branch so the frozen results stay as they are; not part of `dissertation-results-v1`.

## dissertation-results-v1 (2026-10-23): results frozen
- 2026-10-23: the author's own labels (requirement sample, missed-requirement review, manual audit sample,
  retrieval questions, risk cases); risk classifier on the author's cases (Opus, 3 runs); results chapter rebuilt.
- 2026-10-17: model card facts; AI-drafted gold standard and manual audit withdrawn the same day (decision D31),
  results that rested on them moved to `results/evaluation/withdrawn_ai_draft_gold/`.
- 2026-10-16 to 2026-10-17: version 2 (applicability filter, interval-based statuses, cross-validated intervals,
  independent log check); EU to UK comparison developed on Haiku and run on Opus.
- 2026-10-16: first real LLM results and the five-run evaluation.
- 2026-10-13: project structure, baseline models, audit runner, regulation download and retrieval, requirement
  extractor and risk classifier, report generator, verifier, Streamlit app, evaluation code.

The full story, session by session, is in [`docs/research_log.md`](docs/research_log.md).
