# Limits and issues

What did not work, stated as plainly as what did:

- Testability labels from the extractor agree with the author no better than chance, and less often than always giving the most common label would.
- Moderate planted faults are often missed; only strong faults are caught reliably.
- Retrieval and risk-tier results rest on few gold items, so their uncertainty is wide.
- The manual-audit comparison rests on a small random sample of checks, labelled by one person.
- The judgements in the gold labels are the author's, but the AI assistant offered the question wording, the risk-case descriptions and the criteria options the author chose from.
- No manual-audit session was timed, so there is no valid time comparison.
- The study read the EU AI Act of 2024; parts of it changed in July 2026. See `docs/LAW_VERSION.md` in the repository.
- The comparison with the UK was not checked by a person and depends on the wording of the prompt.
- Nobody outside the lab has repeated the study yet.
- One dataset and one kind of system; every threshold is a heuristic; LLM answers cannot be pinned to a seed.

The full limitations register is in `docs/research_log.md`; the issues log is `ISSUES.md`; deviations from the KP26 Method are in `DEVIATIONS.md`.
