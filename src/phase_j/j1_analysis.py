"""J1 and J1b analysis, from results/phase_j/j1/labels.csv only (no API calls).

J1:  stability, flip rate, Krippendorff's alpha, the disagreement split
     (repeat-only / wording-only / model-only), label and flag rates by cell,
     and the embedding-similarity baseline.
J1b: majority of 3 and of 5, abstain-below-agreement curves with tau chosen
     on half of the pairs and tested on the other half, and, once Keyur's
     blind labels exist, accuracy against them.

A "pair" is one EU requirement with the UK passages shown for it; its id is
the v2 requirement id.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from . import settings
from .stats import bootstrap_ci, cohen_kappa, krippendorff_alpha_nominal, modal_label, modal_share

LABELS = ("align", "differ", "no_counterpart")


def _labels(df: pd.DataFrame) -> dict[str, dict[tuple, str]]:
    """{requirement id: {(model, wording, repeat): label}} with missing labels left out."""
    out: dict[str, dict[tuple, str]] = {}
    present = df[df["label"].notna()]
    for row in present.itertuples(index=False):
        out.setdefault(row.requirement_id, {})[(row.model, row.wording, int(row.repeat))] = row.label
    return out


# ---------------------------------------------------------------------------
# J1
# ---------------------------------------------------------------------------

def stability_by_cell(df: pd.DataFrame) -> pd.DataFrame:
    """Per (model, wording) with at least two repeats: mean modal share over repeats, and flip rate."""
    rows = []
    for (model, wording), part in df[df["label"].notna()].groupby(["model", "wording"]):
        repeats = sorted(part["repeat"].unique())
        if len(repeats) < 2:
            continue
        wide = part.pivot_table(index="requirement_id", columns="repeat", values="label", aggfunc="first")
        shares = wide.apply(lambda r: modal_share(list(r.dropna())), axis=1)
        flips = [float((wide[a] != wide[b])[wide[a].notna() & wide[b].notna()].mean())
                 for a, b in combinations(repeats, 2)]
        rows.append({"model": model, "wording": wording, "repeats": len(repeats),
                     "mean_modal_share": float(shares.mean()),
                     "share_pairs_stable_0_8": float((shares >= settings.READY_MIN_STABILITY).mean()),
                     "flip_rate": float(np.mean(flips))})
    return pd.DataFrame(rows)


def model_stability(df: pd.DataFrame) -> pd.DataFrame:
    """Per model: modal-label share of each pair over ALL that model's runs (used by the J5 criteria)."""
    rows = []
    for model, part in df[df["label"].notna()].groupby("model"):
        shares = part.groupby("requirement_id")["label"].apply(lambda s: modal_share(list(s)))
        rows.append({"model": model, "runs": part.groupby(["wording", "repeat"]).ngroups,
                     "mean_modal_share": float(shares.mean()),
                     "share_pairs_stable_0_8": float((shares >= settings.READY_MIN_STABILITY).mean()),
                     "pairs": int(len(shares))})
    return pd.DataFrame(rows)


def alphas(df: pd.DataFrame) -> pd.DataFrame:
    labels = _labels(df)
    rows = [{"scope": "all runs", "alpha": krippendorff_alpha_nominal([list(v.values()) for v in labels.values()])}]
    for wording in sorted(df["wording"].unique()):
        rows.append({"scope": f"within wording {wording}", "alpha": krippendorff_alpha_nominal(
            [[lab for (m, w, r), lab in v.items() if w == wording] for v in labels.values()])})
    for model in sorted(df["model"].unique()):
        rows.append({"scope": f"within model {model}", "alpha": krippendorff_alpha_nominal(
            [[lab for (m, w, r), lab in v.items() if m == model] for v in labels.values()])})
    return pd.DataFrame(rows)


PAIR_TYPES = ("repeat_only", "wording_only", "model_only")


def _pair_type(a: tuple, b: tuple) -> str | None:
    (m1, w1, r1), (m2, w2, r2) = a, b
    if m1 == m2 and w1 == w2 and r1 != r2:
        return "repeat_only"
    if m1 == m2 and w1 != w2 and r1 == r2:
        return "wording_only"
    if m1 != m2 and w1 == w2 and r1 == r2:
        return "model_only"
    return None


def per_requirement_disagreement(df: pd.DataFrame) -> dict[str, dict[str, float]]:
    """{requirement: {pair type: share of such run pairs that disagree}}."""
    out = {}
    for requirement, runs in _labels(df).items():
        sums = {t: [0, 0] for t in PAIR_TYPES}
        for a, b in combinations(runs, 2):
            kind = _pair_type(a, b)
            if kind:
                sums[kind][0] += runs[a] != runs[b]
                sums[kind][1] += 1
        out[requirement] = {t: (s / n if n else float("nan")) for t, (s, n) in sums.items()}
    return out


def disagreement_split(df: pd.DataFrame, n_resamples: int = settings.BOOTSTRAP_RESAMPLES) -> pd.DataFrame:
    """Mean disagreement by pair type, the excess over repeat-only, each with a bootstrap 95% interval."""
    per = per_requirement_disagreement(df)
    units = list(per.values())

    def mean_of(kind):
        return lambda us: float(np.nanmean([u[kind] for u in us])) if any(u[kind] == u[kind] for u in us) else float("nan")

    def excess(kind):
        return lambda us: mean_of(kind)(us) - mean_of("repeat_only")(us)

    rows = []
    for i, kind in enumerate(PAIR_TYPES):
        low, high = bootstrap_ci(units, mean_of(kind), n_resamples, settings.SEED + i)
        rows.append({"quantity": f"disagreement {kind}", "estimate": mean_of(kind)(units), "ci_low": low, "ci_high": high})
    for i, kind in enumerate(("wording_only", "model_only")):
        low, high = bootstrap_ci(units, excess(kind), n_resamples, settings.SEED + 10 + i)
        rows.append({"quantity": f"excess {kind} over repeat_only", "estimate": excess(kind)(units),
                     "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)


def cell_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Label shares, grounding and flag rates per (model, wording)."""
    rows = []
    for (model, wording), part in df.groupby(["model", "wording"]):
        mapped = part[part["label"].notna()]
        aligned, differed = mapped[mapped["label"] == "align"], mapped[mapped["label"] == "differ"]
        row = {"model": model, "wording": wording, "rows": len(part),
               "unmapped_share": float(part["label"].isna().mean()),
               "grounded_share": float(mapped["grounded"].astype(bool).mean()) if len(mapped) else float("nan"),
               "align_flag_rate": float(aligned["align_flag"].astype(bool).mean()) if len(aligned) else float("nan"),
               "weak_differ_flag_rate": float(differed["weak_differ_flag"].astype(bool).mean()) if len(differed) else float("nan")}
        for label in LABELS:
            row[f"share_{label}"] = float((mapped["label"] == label).mean()) if len(mapped) else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def baseline_labels(df: pd.DataFrame) -> pd.Series:
    """Embedding baseline: best-candidate similarity cut at its tertiles (label-free cut points)."""
    similarity = df.groupby("requirement_id")["similarity"].first()
    low, high = similarity.quantile(list(settings.EMBEDDING_BASELINE_QUANTILES))
    return similarity.apply(lambda s: "no_counterpart" if s < low else ("differ" if s < high else "align"))


def modal_by_model(df: pd.DataFrame, wordings=None) -> pd.DataFrame:
    """Wide table: requirement x model -> modal label over the model's runs (optionally some wordings)."""
    part = df[df["label"].notna()]
    if wordings is not None:
        part = part[part["wording"].isin(wordings)]
    return part.groupby(["requirement_id", "model"])["label"].apply(lambda s: modal_label(list(s))).unstack()


def baseline_comparison(df: pd.DataFrame) -> pd.DataFrame:
    base = baseline_labels(df)
    modal = modal_by_model(df)
    rows = []
    for model in modal.columns:
        both = modal[model].dropna().index.intersection(base.index)
        a, b = list(modal.loc[both, model]), list(base.loc[both])
        rows.append({"model": model, "n": len(both), "agreement_with_baseline": float(np.mean([x == y for x, y in zip(a, b)])),
                     "kappa_with_baseline": cohen_kappa(a, b) if len(set(a) | set(b)) > 1 else float("nan")})
    return pd.DataFrame(rows)


def model_agreement(df: pd.DataFrame) -> pd.DataFrame:
    """Agreement and kappa between each pair of models' modal labels."""
    modal = modal_by_model(df)
    rows = []
    for a, b in combinations(modal.columns, 2):
        both = modal[[a, b]].dropna()
        rows.append({"model_a": a, "model_b": b, "n": len(both),
                     "agreement": float((both[a] == both[b]).mean()) if len(both) else float("nan"),
                     "kappa": cohen_kappa(list(both[a]), list(both[b])) if len(both) else float("nan")})
    return pd.DataFrame(rows, columns=["model_a", "model_b", "n", "agreement", "kappa"])


# ---------------------------------------------------------------------------
# J1b
# ---------------------------------------------------------------------------

def read_human_labels(path: Path = settings.HUMAN_LABELS_FILE) -> pd.Series | None:
    """Keyur's blind labels {pair id: label}, or None if the file is absent or has no labels yet."""
    if not Path(path).exists():
        return None
    table = pd.read_csv(path, dtype=str).fillna("")
    table["human_label"] = table["human_label"].str.strip().str.lower()
    table = table[table["human_label"].isin(LABELS)]
    if table.empty:
        return None
    return table.drop_duplicates("pair_id").set_index("pair_id")["human_label"]


def consensus_without(df: pd.DataFrame, model: str) -> pd.Series:
    """Leave-one-model-out consensus: modal label of every other model's runs."""
    others = df[(df["model"] != model) & df["label"].notna()]
    return others.groupby("requirement_id")["label"].apply(lambda s: modal_label(list(s)))


def aggregates(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """requirement x model tables for single run, majority of 3, majority of 5 and modal over all runs."""
    present = df[df["label"].notna()]
    out = {}
    single = present[(present["wording"] == "W0_reference") & (present["repeat"] == 1)]
    out["single_W0"] = single.pivot_table(index="requirement_id", columns="model", values="label", aggfunc="first")
    w0 = present[present["wording"] == "W0_reference"]
    have3 = [m for m, part in w0.groupby("model") if part["repeat"].nunique() >= 3]
    out["majority_of_3"] = modal_by_model(w0[w0["model"].isin(have3)])
    paraphrases = present[(present["wording"] != "W0_reference") & (present["repeat"] == 1)]
    out["majority_of_paraphrases"] = modal_by_model(paraphrases)
    out["modal_all_runs"] = modal_by_model(df)
    return out


def abstain_curve(df: pd.DataFrame, requirement_ids=None) -> pd.DataFrame:
    rows = []
    present = df[df["label"].notna()]
    if requirement_ids is not None:
        present = present[present["requirement_id"].isin(requirement_ids)]
    for model, part in present.groupby("model"):
        shares = part.groupby("requirement_id")["label"].apply(lambda s: modal_share(list(s)))
        modal = part.groupby("requirement_id")["label"].apply(lambda s: modal_label(list(s)))
        consensus = consensus_without(df, model)
        for tau in settings.J1B_ABSTAIN_THRESHOLDS:
            kept = shares[shares >= tau].index.intersection(consensus.dropna().index)
            rows.append({"model": model, "tau": tau, "pairs": len(shares),
                         "coverage": len(shares[shares >= tau]) / len(shares) if len(shares) else float("nan"),
                         "proxy_accuracy": float((modal.loc[kept] == consensus.loc[kept]).mean()) if len(kept) else float("nan")})
    return pd.DataFrame(rows)


def choose_tau(df: pd.DataFrame) -> pd.DataFrame:
    """tau chosen on half A (highest proxy with coverage >= the minimum), tested on half B."""
    ids = np.array(sorted(df["requirement_id"].unique()))
    order = np.random.default_rng(settings.SEED).permutation(len(ids))
    half_a, half_b = set(ids[order[: len(ids) // 2]]), set(ids[order[len(ids) // 2:]])
    curve_a, curve_b = abstain_curve(df, half_a), abstain_curve(df, half_b)
    rows = []
    for model, part in curve_a.groupby("model"):
        eligible = part[part["coverage"] >= settings.J1B_MIN_COVERAGE].dropna(subset=["proxy_accuracy"])
        if eligible.empty:
            rows.append({"model": model, "tau": None, "note": "no tau reaches the minimum coverage on half A"})
            continue
        best = eligible.sort_values(["proxy_accuracy", "coverage", "tau"], ascending=[False, False, True]).iloc[0]
        test = curve_b[(curve_b["model"] == model) & (curve_b["tau"] == best["tau"])].iloc[0]
        rows.append({"model": model, "tau": best["tau"], "coverage_A": best["coverage"],
                     "proxy_A": best["proxy_accuracy"], "coverage_B": test["coverage"], "proxy_B": test["proxy_accuracy"]})
    return pd.DataFrame(rows)


def human_accuracy(df: pd.DataFrame, human: pd.Series) -> pd.DataFrame:
    """Accuracy and kappa of every aggregate (and the baseline) against Keyur's blind labels."""
    rows = []
    tables = aggregates(df)
    tables["embedding_baseline"] = baseline_labels(df).to_frame("baseline")
    for name, table in tables.items():
        for column in table.columns:
            both = table[column].dropna().index.intersection(human.index)
            if not len(both):
                continue
            a, b = list(table.loc[both, column]), list(human.loc[both])
            rows.append({"aggregate": name, "model": column, "n": len(both),
                         "accuracy": float(np.mean([x == y for x, y in zip(a, b)])),
                         "kappa": cohen_kappa(a, b) if len(set(a) | set(b)) > 1 else float("nan")})
    return pd.DataFrame(rows)


def run(root=".") -> dict:
    root = Path(root)
    path = root / settings.RESULTS_DIR / "j1" / "labels.csv"
    if not path.exists():
        return {"skipped": "no J1 labels yet (the J1 LLM run has not been made)"}
    df = pd.read_csv(path)
    if df.empty:
        return {"skipped": "J1 labels table is empty"}
    out = root / settings.RESULTS_DIR / "j1" / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    tables = {
        "stability_by_cell": stability_by_cell(df), "model_stability": model_stability(df), "alphas": alphas(df),
        "disagreement_split": disagreement_split(df), "cell_rates": cell_rates(df),
        "baseline_comparison": baseline_comparison(df), "model_agreement": model_agreement(df),
        "abstain_curve": abstain_curve(df), "tau_choice": choose_tau(df),
    }
    for name, table in aggregates(df).items():
        tables[f"aggregate_{name}"] = table.reset_index()
    human = read_human_labels(root / settings.HUMAN_LABELS_FILE)
    if human is not None:
        tables["human_accuracy"] = human_accuracy(df, human)
    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=False)
    return {"tables": sorted(tables), "human_labels": human is not None}
