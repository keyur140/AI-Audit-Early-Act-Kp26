# Project layout

| Folder | What is there |
|---|---|
| `src/` | The pipeline: audit runner, regulation mapper, reporting, evaluation, app |
| `data/gold/` | The author's own labels |
| `regulations/` | Byte-identical official downloads, clean chunks, sources and hashes |
| `results/`, `reports/` | Frozen outputs (version 1 kept in `v1/`, withdrawn results kept as a record) |
| `docs/` | Research log, results chapter, `RESULTS.md`, charts, KP26 facts and traces |
| `tools/` | KP26 tools: facts, charts, rendered documents, freeze |
| `freeze/`, `SHA256SUMS.txt` | Freeze lock and file fingerprints |
| `tests/` | The test suite |
