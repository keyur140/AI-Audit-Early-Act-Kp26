"""J1: how much do EU-UK mapping labels depend on prompt wording, model and chance?

Fixed inputs (exactly those of the v2 comparison, results/uk_comparison.json):
the applicable grounded requirements of the v2 Opus extraction, the v2 UK
principles, and per article the same UK passages in the same order, plus
each requirement's top-3 ICO candidates (recomputed by the same retriever
and checked against the stored passage list).

Varied: the wording of the three label definitions (settings.J1_WORDINGS),
the model, and the repeat. One call per (model, wording, repeat, article).
Responses are cached by hash, so a rerun only makes the missing calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from regulation_mapper.build import load_all_chunks
from regulation_mapper.compare_uk import load_comparison, map_article, principle_passages, retrieve_ico_candidates
from regulation_mapper.extract import load_extraction
from regulation_mapper.llm import LLMError

from . import settings
from .costs import Plan, price
from .llm_layer import CallStore, MissingResponse, RecordingLLM, SpendLedger, provider_of, submit_batch
from .wordings import prompt_for


@dataclass
class ArticleInput:
    article: str
    requirements: list            # Requirement objects, in v2 order
    principles: list              # the grounded v2 UK principles
    uk_passages: list             # Chunk objects, in v2 order
    candidates: dict[str, list[str]]
    similarity: dict[str, float]  # requirement id -> cosine similarity of its best candidate


def load_inputs(root=".", retriever=None) -> list[ArticleInput]:
    """The v2 inputs per article. Raises if the recomputed passages differ from the stored ones."""
    root = Path(root)
    chunks = load_all_chunks(root / "regulations")
    by_id = {c.chunk_id: c for c in chunks}
    stored = load_comparison(root / "results" / "uk_comparison.json")
    requirements = {r.requirement_id: r for res in load_extraction(root / "results" / "requirements.json")
                    for r in res.requirements}
    principles = [p for p in stored.principles if p.grounded]
    if retriever is None:
        from regulation_mapper.index import SentenceTransformerEmbedder, open_index
        from regulation_mapper.retrieval import Retriever

        retriever = Retriever(open_index(root / "data" / "processed" / "chroma"), SentenceTransformerEmbedder())
    white_paper = principle_passages(chunks)
    inputs = []
    for article in stored.articles:
        reqs = [requirements[rid] for rid in article.requirement_ids]
        ico, candidates = retrieve_ico_candidates(retriever, reqs)
        recomputed = [c.chunk_id for c in white_paper + ico]
        if recomputed != article.uk_passage_ids:
            raise RuntimeError(f"Article {article.eu_article}: retrieval no longer reproduces the v2 passages.")
        similarity = {}
        for r in reqs:
            hits = retriever.search(r.text, k=1, source="ico_ai_guidance")
            similarity[r.requirement_id] = float(hits[0].score) if hits else float("nan")
        inputs.append(ArticleInput(article.eu_article, reqs, principles,
                                   [by_id[cid] for cid in article.uk_passage_ids], candidates, similarity))
    return inputs


def cells(plan: Plan, model: str):
    """Every (wording, repeat) cell this model runs under the plan."""
    for wording in plan.j1_wordings:
        for repeat in range(1, plan.j1_repeats[model] + 1):
            yield wording, repeat


def _map(llm: RecordingLLM, item: ArticleInput, wording: str):
    return map_article(item.article, item.requirements, item.principles, item.uk_passages, llm,
                       item.candidates, system_prompt=prompt_for(wording))


def missing_requests(plan: Plan, model: str, inputs: list[ArticleInput], store: CallStore,
                     ledger: SpendLedger) -> list[tuple[str, dict]]:
    """(key, params) of every call not cached yet. Makes no API call."""
    base = RecordingLLM(model, "J1", store, ledger, offline=True)
    missing = []
    for wording, repeat in cells(plan, model):
        llm = base.with_repeat(repeat)
        for item in inputs:
            try:
                _map(llm, item, wording)
            except MissingResponse as needed:
                missing.append((needed.key, needed.params))
    return missing


def planned_usd(model: str, n_calls: int, batch: bool) -> float:
    input_price, output_price = price(model, batch)
    tokens = settings.TOKENS["mapping_call"]
    return n_calls * (tokens["input"] * input_price + tokens["output"] * output_price) / 1e6


def fetch(plan: Plan, inputs: list[ArticleInput], store: CallStore, ledger: SpendLedger,
          use_batch: bool = settings.J1_USES_BATCH_API, make_inner=None) -> dict:
    """Make every missing J1 call (batch for Anthropic models, else one at a time).

    `make_inner` builds the real client; tests pass a fake. None means regulation_mapper.llm.make_llm.
    """
    report = {}
    for model in plan.models:
        missing = missing_requests(plan, model, inputs, store, ledger)
        if not missing:
            report[model] = {"missing": 0}
            continue
        batch = use_batch and provider_of(model) == "anthropic"
        if batch:
            report[model] = submit_batch(model, "J1", missing, store, ledger, planned_usd(model, len(missing), True))
        else:
            # No batch API: one call per cell, four at a time. Each task gets its own client.
            from concurrent.futures import ThreadPoolExecutor

            def one(task):
                wording, repeat, item = task
                llm = RecordingLLM(model, "J1", store, ledger, make_inner=make_inner, repeat=repeat)
                try:
                    _map(llm, item, wording)
                    return None
                except LLMError as error:
                    return str(error)

            tasks = [(w, r, item) for w, r in cells(plan, model) for item in inputs]
            with ThreadPoolExecutor(max_workers=4) as pool:
                errors = [e for e in pool.map(one, tasks) if e]
            report[model] = {"called": len(missing), "errors": len(errors), "first_error": errors[0] if errors else None}
    return report


def labels_table(plan: Plan, inputs: list[ArticleInput], store: CallStore, ledger: SpendLedger) -> pd.DataFrame:
    """One row per (model, wording, repeat, requirement), from the cache only."""
    rows = []
    for model in plan.models:
        for wording, repeat in cells(plan, model):
            llm = RecordingLLM(model, "J1", store, ledger, repeat=repeat, offline=True)
            for item in inputs:
                try:
                    mapped = _map(llm, item, wording)
                except MissingResponse:
                    continue   # not fetched (for example stopped by the cost cap): reported as missing
                by_requirement = {m.requirement_id: m for m in mapped.mappings}
                for requirement in item.requirements:
                    m = by_requirement.get(requirement.requirement_id)
                    rows.append({
                        "model": model, "wording": wording, "repeat": repeat, "article": item.article,
                        "requirement_id": requirement.requirement_id,
                        "label": m.label if m else None,
                        "grounded": m.grounded if m else None,
                        "align_flag": m.consistency_flag if m else None,
                        "weak_differ_flag": m.weak_differ_flag if m else None,
                        "similarity": item.similarity[requirement.requirement_id],
                    })
    return pd.DataFrame(rows)


def run(root=".", plan: Plan | None = None, fetch_missing: bool = True) -> dict:
    root = Path(root)
    from .costs import full_plan

    plan = plan or full_plan()
    store = CallStore(root / settings.CACHE_DIR, root / settings.CALL_LOG_DIR)
    ledger = SpendLedger(root / settings.RESULTS_DIR / "spend_ledger.json")
    inputs = load_inputs(root)
    report = fetch(plan, inputs, store, ledger) if fetch_missing else {}
    # The table covers EVERY model with cached responses, not only the models fetched in this run
    # (a run with --models fetches one model, but the analysis compares them all).
    from .llm_layer import available_models

    all_models = tuple(dict.fromkeys(list(available_models()[0]) + list(plan.models)))
    table = labels_table(full_plan(all_models), inputs, store, ledger)
    out_dir = root / settings.RESULTS_DIR / "j1"
    out_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_dir / "labels.csv", index=False)
    return {"fetch": report, "rows": len(table)}
