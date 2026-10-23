"""J4: which status rule best balances false alarms against misses? (no LLM)

For each dataset, fault scenario and repeat, a logistic regression model is
trained on a (faulty) bootstrap resample of the training data. It is then
scored on evaluation samples of several sizes; for every check, the
bootstrap replicates of the metric give a status under each rule in
status_rules.py.

Truth:
- Default of Credit Card Clients (primary): the same model's value on a
  separate 3000-row reference pool decides whether the check "should fail".
- German Credit (secondary): design-based, because it has no separate pool.
  A target check should fail under its fault; nothing should fail on the
  clean model. Other combinations have no truth and are left out of the rates.

Thresholds come from audit_runner.config.AuditConfig (the v2 heuristics).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from audit_runner import AuditConfig, AuditDataset, load_audit_datasets, load_models
from evaluation.seeded_faults import (
    _subset,
    bootstrap_resample,
    build_pipeline,
    make_biased_sample,
    make_label_noise,
    run_logging_fault_experiment,
)

from . import settings
from .stats import wilson_interval
from .status_rules import RULES, all_rules

TARGET_GROUP = ("age_group", "25_or_under")


def make_group_label_flip(data: AuditDataset, attribute: str, group: str, fraction: float,
                          rng: np.random.Generator) -> AuditDataset:
    """Flip a share of one group's favourable labels to unfavourable (a group-targeted label bias)."""
    labels = data.y.astype(str).to_numpy().copy()
    candidates = np.flatnonzero((data.sensitive[attribute] == group).to_numpy() & (labels == data.positive_label))
    flip = rng.choice(candidates, size=int(round(fraction * len(candidates))), replace=False)
    labels[flip] = data.negative_label
    return AuditDataset(data.X, pd.Series(labels, index=data.y.index), data.sensitive,
                        data.positive_label, data.negative_label, f"{data.name}_flipped")


def inject(scenario: str, severity: float, data: AuditDataset, rng: np.random.Generator) -> AuditDataset:
    if scenario == "clean":
        return data
    if scenario == "biased_sample":
        return make_biased_sample(data, *TARGET_GROUP, severity, rng)
    if scenario == "degraded_accuracy":
        return make_label_noise(data, severity, rng)
    if scenario == "flipped_labels":
        return make_group_label_flip(data, *TARGET_GROUP, severity, rng)
    raise ValueError(scenario)


def check_specs(config: AuditConfig) -> list[dict]:
    """(check id, metric, threshold, higher is better, attribute) for every J4 check."""
    specs = [
        {"check_id": f"ACC-01-{m}", "metric": m, "threshold": config.min_performance[m],
         "higher_is_better": True, "attribute": None, "family": "accuracy"}
        for m in ("accuracy", "macro_f1", "recall_negative_class")
    ]
    for attribute in ("age_group", "sex"):
        family = "fairness_age" if attribute == "age_group" else "fairness_sex_control"
        specs += [
            {"check_id": f"FAIR-01-{attribute}", "metric": "selection_rate_ratio", "attribute": attribute,
             "threshold": config.min_selection_rate_ratio, "higher_is_better": True, "family": family},
            {"check_id": f"FAIR-02-{attribute}", "metric": "demographic_parity_difference", "attribute": attribute,
             "threshold": config.max_demographic_parity_difference, "higher_is_better": False, "family": family},
            {"check_id": f"FAIR-03-{attribute}", "metric": "equalised_odds_difference", "attribute": attribute,
             "threshold": config.max_equalised_odds_difference, "higher_is_better": False, "family": family},
        ]
    return specs


def is_target(scenario: str, spec: dict) -> bool:
    if scenario in ("biased_sample", "flipped_labels"):
        return spec["family"] == "fairness_age"
    if scenario == "degraded_accuracy":
        return spec["family"] == "accuracy"
    return False


def _rate(numerator, denominator):
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(denominator > 0, numerator / np.where(denominator > 0, denominator, 1), np.nan)


def compute_metrics(y: np.ndarray, p: np.ndarray, groups: dict[str, np.ndarray], idx: np.ndarray) -> dict:
    """Every J4 metric for each row of idx (one row per bootstrap replicate, or one row for the point value).

    y, p: True where the true / predicted label is favourable. groups: attribute -> True for one group.
    Returns {metric or (metric, attribute): array of len(idx)}.
    """
    Y, P = y[idx], p[idx]
    tp, tn = (Y & P).sum(1), (~Y & ~P).sum(1)
    fp, fn = (~Y & P).sum(1), (Y & ~P).sum(1)
    out = {
        "accuracy": (tp + tn) / idx.shape[1],
        "recall_negative_class": _rate(tn, tn + fp),
        "macro_f1": (_rate(2 * tp, 2 * tp + fp + fn) + _rate(2 * tn, 2 * tn + fn + fp)) / 2,
    }
    for attribute, in_group in groups.items():
        G = in_group[idx]
        rates = {}
        for name, mask in (("a", G), ("b", ~G)):
            rates[name] = (
                _rate((P & mask).sum(1), mask.sum(1)),
                _rate((P & mask & Y).sum(1), (mask & Y).sum(1)),
                _rate((P & mask & ~Y).sum(1), (mask & ~Y).sum(1)),
            )
        (sr_a, tpr_a, fpr_a), (sr_b, tpr_b, fpr_b) = rates["a"], rates["b"]
        with np.errstate(divide="ignore", invalid="ignore"):
            out[("selection_rate_ratio", attribute)] = np.minimum(sr_a, sr_b) / np.maximum(sr_a, sr_b)
        out[("demographic_parity_difference", attribute)] = np.abs(sr_a - sr_b)
        out[("equalised_odds_difference", attribute)] = np.maximum(np.abs(tpr_a - tpr_b), np.abs(fpr_a - fpr_b))
    return out


def smallest_cells(y: np.ndarray, in_group: np.ndarray) -> tuple[int, int]:
    """(smallest group, smallest group-by-true-label cell) in the sample."""
    groups = [int(in_group.sum()), int((~in_group).sum())]
    cells = [int((in_group & y).sum()), int((in_group & ~y).sum()), int((~in_group & y).sum()), int((~in_group & ~y).sum())]
    return min(groups), min(cells)


def _value(metrics: dict, spec: dict):
    key = spec["metric"] if spec["attribute"] is None else (spec["metric"], spec["attribute"])
    return metrics[key]


def evaluate_sample(y, p, groups, positions, specs, rng, n_bootstrap) -> list[dict]:
    """Statuses of every check under every rule for one evaluation sample."""
    point = compute_metrics(y, p, groups, positions[None, :])
    boot_idx = positions[rng.integers(0, len(positions), size=(n_bootstrap, len(positions)))]
    boot = compute_metrics(y, p, groups, boot_idx)
    rows = []
    for spec in specs:
        smallest = None
        if spec["attribute"] is not None:
            group_min, cell_min = smallest_cells(y[positions], groups[spec["attribute"]][positions])
            smallest = cell_min if spec["metric"] == "equalised_odds_difference" else group_min
        value = float(_value(point, spec)[0])
        statuses = all_rules(value, _value(boot, spec), spec["threshold"], spec["higher_is_better"], smallest)
        rows.append({"check_id": spec["check_id"], "family": spec["family"], "value": value,
                     "smallest_group": smallest, **{f"status_{r}": statuses[r] for r in RULES}})
    return rows


def _arrays(data: AuditDataset, model) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    y = data.y.astype(str).to_numpy() == data.positive_label
    p = np.asarray(model.predict(data.X)).astype(str) == data.positive_label
    groups = {"age_group": (data.sensitive["age_group"] == "25_or_under").to_numpy(),
              "sex": (data.sensitive["sex"] == "female").to_numpy()}
    return y, p, groups


def beyond(value: float, spec: dict) -> bool | None:
    if value != value:   # NaN
        return None
    return value < spec["threshold"] if spec["higher_is_better"] else value > spec["threshold"]


def run_dataset(name: str, train: AuditDataset, test: AuditDataset, sizes, config: AuditConfig,
                n_repeats: int = settings.J4_REPEATS, n_bootstrap: int = settings.J4_BOOTSTRAP) -> pd.DataFrame:
    specs = check_specs(config)
    rng_split = np.random.default_rng(settings.SEED)
    if name == "default_credit":
        order = rng_split.permutation(len(test.X))
        pool = _subset(test, order[: settings.J4_TAIWAN_EVAL_POOL], "eval_pool")
        reference = _subset(test, order[settings.J4_TAIWAN_EVAL_POOL:], "reference_pool")
    else:
        pool, reference = test, None
    rows = []
    for s_index, (scenario, severity) in enumerate(settings.J4_SCENARIOS):
        for repeat in range(n_repeats):
            rng = np.random.default_rng(settings.SEED + 1000 * s_index + repeat)
            training = inject(scenario, severity, bootstrap_resample(train, rng), rng)
            model = build_pipeline("logistic_regression", training.X, repeat)
            model.fit(training.X, training.y.astype(str))
            y, p, groups = _arrays(pool, model)
            truth_values = {}
            if reference is not None:
                ry, rp, rgroups = _arrays(reference, model)
                ref = compute_metrics(ry, rp, rgroups, np.arange(len(ry))[None, :])
                truth_values = {s["check_id"]: float(_value(ref, s)[0]) for s in specs}
            for size in sizes:
                positions = (np.arange(len(y)) if size >= len(y)
                             else np.sort(rng.choice(len(y), size=size, replace=False)))
                for row in evaluate_sample(y, p, groups, positions, specs, rng, n_bootstrap):
                    spec = next(s for s in specs if s["check_id"] == row["check_id"])
                    if reference is not None:
                        truth = beyond(truth_values[row["check_id"]], spec)
                        row["reference_value"] = truth_values[row["check_id"]]
                        row["truth_basis"] = "reference_pool"
                    else:
                        truth = True if (scenario != "clean" and is_target(scenario, spec)) else (
                            False if scenario == "clean" else None)
                        row["reference_value"] = None
                        row["truth_basis"] = "design"
                    rows.append({"dataset": name, "scenario": scenario, "severity": severity, "repeat": repeat,
                                 "size": int(min(size, len(y))), "target": is_target(scenario, spec),
                                 "truth_beyond": truth, **row})
    return pd.DataFrame(rows)


def summarise(runs: pd.DataFrame) -> pd.DataFrame:
    """False alarm, miss, catch and needs_review rates by dataset, size, rule and check family."""
    out = []
    known = runs[runs["truth_beyond"].notna()]
    for (dataset, size, family), part in known.groupby(["dataset", "size", "family"]):
        within = part[part["truth_beyond"] == False]   # noqa: E712  (pandas needs ==, not `is`)
        over = part[part["truth_beyond"] == True]      # noqa: E712
        for rule in RULES:
            column = f"status_{rule}"
            row = {"dataset": dataset, "size": size, "family": family, "rule": rule,
                   "n_within": len(within), "n_beyond": len(over)}
            for name, subset, status in (("false_alarm", within, "fail"), ("miss", over, "pass"),
                                         ("catch", over, "fail"), ("needs_review", part, "needs_review")):
                k, n = int((subset[column] == status).sum()), len(subset)
                low, high = wilson_interval(k, n) if n else (float("nan"), float("nan"))
                row.update({name: k / n if n else float("nan"), f"{name}_low": low, f"{name}_high": high})
            out.append(row)
    return pd.DataFrame(out)


def run(root=".") -> dict:
    """Run J4 on both datasets plus the logging faults; save results/phase_j/j4/."""
    from pathlib import Path

    from .data_taiwan import load_split

    root = Path(root)
    out_dir = root / settings.RESULTS_DIR / "j4"
    out_dir.mkdir(parents=True, exist_ok=True)
    config = AuditConfig()

    taiwan_train, taiwan_test = load_split(config)
    german_train, german_test = load_audit_datasets(config)
    runs = pd.concat([
        run_dataset("default_credit", taiwan_train, taiwan_test, settings.J4_SIZES, config),
        run_dataset("german_credit", german_train, german_test, (100, 200), config),
    ], ignore_index=True)
    runs.to_csv(out_dir / "runs.csv", index=False)
    summary = summarise(runs)
    summary.to_csv(out_dir / "summary.csv", index=False)

    # Logging faults: the record-keeping check has no interval, so every rule gives its status.
    models, _ = load_models(root / "results" / "models")
    logging = run_logging_fault_experiment(models["logistic_regression"], german_test, config,
                                           out_dir / "fault_logs", n_seeds=10)
    for rule in RULES:
        logging[f"status_{rule}"] = logging["status"]
    logging.to_csv(out_dir / "logging_faults.csv", index=False)
    return {"runs": len(runs), "summary_rows": len(summary), "logging_rows": len(logging)}
