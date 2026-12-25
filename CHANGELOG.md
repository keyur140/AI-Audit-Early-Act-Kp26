# Changelog

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID 0009-0008-5261-043X

The frozen results never change in place. Anything after `dissertation-results-v1` is listed here with what it
touches; `python -m kp26kit status freeze/FREEZE.json` shows whether the frozen files are still as they were.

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

## dissertation-results-v1 (2026-10-23): results frozen for the dissertation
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
