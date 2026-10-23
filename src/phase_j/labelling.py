"""Files for Keyur's blind labelling of EU-UK pairs (generated, never filled in).

    data/phase_j/eu_uk_pairs_for_labelling.csv         the pairs to label
    data/phase_j/eu_uk_pairs_human_labels_template.csv  where the labels go
    data/phase_j/README.md                               how to label them

A pair is one EU requirement from the J1 inputs with the UK passages shown
for it. The file shows ONLY source text:
- EU side: the text of the AI Act passage(s) the requirement cites, and the
  verbatim Act phrase it rests on (Act words, not model wording);
- UK side: the requirement's top-3 ICO candidate passages (chosen by the
  retriever, not by an LLM).
No model output, label, flag or explanation is shown, and the rows are
shuffled.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from regulation_mapper.build import load_all_chunks

from . import settings

README = """# Blind labels for the EU-UK pairs (Phase J)

These files are for you to fill in yourself. The coding assistant generated them and has not labelled any pair.

## Files

| File | What it is |
|---|---|
| `eu_uk_pairs_for_labelling.csv` | {n} pairs, about 6 per article (Articles 9 to 15), shuffled. |
| `eu_uk_pairs_human_labels_template.csv` | One empty row per pair. Fill it in, then save it as `eu_uk_pairs_human_labels.csv`. |

The pairs were drawn with seed {seed}, stratified by article: 6 per article, or every pair when an article has fewer, then topped up from the largest articles to {n}.

## Keep it blind

- Label the pairs **before** you open anything under `results/phase_j/j1/` or the J1 tables in `docs/phase_j/`. Those hold the models' labels.
- The pair file shows only source text: the EU Act passage, the Act phrase the requirement rests on, and the UK passages retrieved for it. No model output is shown.
- Don't ask an AI assistant to label or check them.

## How to label each pair

Read the EU passage and phrase, then the UK passages. In `human_label`, write one of these:

| Label | When to use it |
|---|---|
| `align` | A UK passage sets a comparable expectation (an obligation, recommendation or principle) on the same matter, with at most minor differences of scope or wording. |
| `differ` | A UK passage sets an expectation on the same matter, but its scope, strength or mechanism differs by more than a minor amount. |
| `no_counterpart` | No UK passage shown sets an expectation on this matter. A passage that only defines a term, describes a technique or mentions the topic is not a counterpart. |

Put your name or initials in `annotator`. Use `notes` for hard calls. Judge only from the text shown; this is a textual comparison, not a legal opinion.

The models also saw the UK white paper principles and all the passages for the article, so your label and theirs rest on slightly different evidence. This is recorded as a limitation.

## Optional: a second annotator

For an agreement figure between two people, ask someone else to label the {k} pairs marked `yes` in the `second_annotator` column of the template, without seeing your labels. Their rows go in the same file, with their own name in `annotator`.

## Then

Save the file as `data/phase_j/eu_uk_pairs_human_labels.csv` and run `python -m phase_j --tables`. Accuracy against your labels then appears automatically in the J1b tables. It needs no API.
"""


def pairs_table(inputs, seed: int = settings.SEED, size: int = settings.LABEL_SAMPLE_SIZE,
                chunks_by_id: dict | None = None) -> pd.DataFrame:
    """The stratified, shuffled sample of pairs (source text only)."""
    rng = np.random.default_rng(seed)
    per_article = size // len(inputs)
    chosen = []
    leftovers = []
    for item in inputs:
        ids = [r.requirement_id for r in item.requirements]
        picked = list(rng.choice(ids, size=min(per_article, len(ids)), replace=False))
        chosen += [(item, rid) for rid in picked]
        leftovers += [(item, rid) for rid in ids if rid not in picked]
    if len(chosen) < size:   # top up from the largest articles
        leftovers.sort(key=lambda pair: -len(pair[0].requirements))
        extra = rng.choice(len(leftovers[: 3 * (size - len(chosen))]), size=size - len(chosen), replace=False)
        chosen += [leftovers[i] for i in sorted(extra)]
    rows = []
    for item, rid in chosen:
        requirement = next(r for r in item.requirements if r.requirement_id == rid)
        lookup = chunks_by_id or {c.chunk_id: c for c in item.uk_passages}
        eu_text = "\n\n".join(chunks_by_id[c].text for c in requirement.chunk_ids) if chunks_by_id else ""
        uk_ids = item.candidates.get(rid, [])
        rows.append({
            "pair_id": rid,
            "eu_article": item.article,
            "eu_chunk_ids": " ".join(requirement.chunk_ids),
            "eu_passage": eu_text,
            "eu_act_phrase": requirement.source_quote,
            "uk_chunk_ids": " ".join(uk_ids),
            "uk_passages": "\n\n".join(f"[{cid}] {lookup[cid].text}" for cid in uk_ids if cid in lookup),
        })
    table = pd.DataFrame(rows)
    return table.iloc[rng.permutation(len(table))].reset_index(drop=True)


def write(root=".", inputs=None) -> dict:
    root = Path(root)
    out = root / settings.DATA_DIR
    out.mkdir(parents=True, exist_ok=True)
    if inputs is None:
        from .j1_mapping import load_inputs

        inputs = load_inputs(root)
    chunks_by_id = {c.chunk_id: c for c in load_all_chunks(root / "regulations")}
    table = pairs_table(inputs, chunks_by_id=chunks_by_id)
    table.to_csv(out / "eu_uk_pairs_for_labelling.csv", index=False, encoding="utf-8")
    second = set(np.random.default_rng(settings.SEED + 1).choice(table["pair_id"], size=settings.LABEL_SECOND_ANNOTATOR,
                                                                  replace=False))
    template = pd.DataFrame({"pair_id": table["pair_id"], "human_label": "", "annotator": "", "notes": "",
                             "second_annotator": ["yes" if p in second else "" for p in table["pair_id"]]})
    template.to_csv(out / "eu_uk_pairs_human_labels_template.csv", index=False, encoding="utf-8")
    (out / "README.md").write_text(README.format(n=len(table), seed=settings.SEED, k=settings.LABEL_SECOND_ANNOTATOR),
                                   encoding="utf-8")
    return {"pairs": len(table), "per_article": table["eu_article"].value_counts().sort_index().to_dict()}
