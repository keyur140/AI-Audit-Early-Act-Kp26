"""J3: does the audit behave the same on a second, larger dataset? (no LLM)

1. Clean audit: logistic regression and random forest on UCI Default of
   Credit Card Clients, with the same checks, thresholds and status rule as
   v2 (AuditConfig() defaults, no tuning). No prediction log is supplied, so
   the record-keeping check is "not measurable", as in v2 without a log.
2. Seeded faults (logistic regression, 3 seeds each): a biased training
   sample, degraded labels and a leaky feature. As in the v2 fault
   experiment, training-data faults are planted in every cross-validation
   TRAINING fold while every held-out fold stays clean. The leaky feature is
   different: a leak is a property of the data, so the column is present in
   training and test.
3. Comparison with German Credit: the share of needs_review among the
   fairness checks and the smallest group sizes.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from audit_runner import AuditConfig, AuditDataset, checks
from audit_runner.cross_validation import combine, cross_validate
from audit_runner.runner import run_data_checks, run_model_checks
from evaluation.seeded_faults import bootstrap_resample, build_pipeline, make_biased_sample, make_label_noise

from . import settings
from .data_taiwan import load_split

LEAK_COLUMN = "LEAK"
FAIRNESS_PREFIXES = ("FAIR-01", "FAIR-02", "FAIR-03")


def add_leak(data: AuditDataset, rng: np.random.Generator) -> AuditDataset:
    """A column equal to (label is unfavourable) plus Gaussian noise: the label leaks into the features."""
    unfavourable = (data.y.astype(str) == data.negative_label).astype(float).to_numpy()
    X = data.X.copy()
    X[LEAK_COLUMN] = unfavourable + rng.normal(0, settings.J3_LEAK_NOISE_SD, len(X))
    return AuditDataset(X, data.y, data.sensitive, data.positive_label, data.negative_label, f"{data.name}_leaky")


def scenarios() -> list[tuple[str, float]]:
    out = [("clean", 0.0)]
    out += [("biased_sample", s) for s in settings.J3_BIAS_SEVERITIES]
    out += [("degraded_labels", settings.J3_NOISE_SEVERITY), ("leaky_feature", 1.0)]
    return out


def training_fault(scenario: str, severity: float):
    """The function applied to each training fold, or None."""
    if scenario == "biased_sample":
        return lambda data, rng: make_biased_sample(data, "age_group", "25_or_under", severity, rng)
    if scenario == "degraded_labels":
        return lambda data, rng: make_label_noise(data, severity, rng)
    return None


def model_check_results(model, train: AuditDataset, test: AuditDataset, config: AuditConfig, cv) -> list:
    """The model checks of run_model_checks, except record-keeping and the model card."""
    results = [checks.check_accuracy(model, test, config, m, cv=cv) for m in config.accuracy_metrics]
    for attribute in config.sensitive_attributes:
        results += [
            checks.check_selection_rate_ratio(model, test, config, attribute, cv=cv),
            checks.check_demographic_parity_difference(model, test, config, attribute, cv=cv),
            checks.check_equalised_odds_difference(model, test, config, attribute, cv=cv),
        ]
    results += [
        checks.check_noise_robustness(model, test, config),
        checks.check_missing_value_robustness(model, test, config),
        checks.check_explainability(model, test, config, background=train),
    ]
    return results


def run_fault(scenario: str, severity: float, seed: int, train: AuditDataset, test: AuditDataset,
              config: AuditConfig) -> list[dict]:
    rng = np.random.default_rng(settings.SEED + 100 * seed)
    if scenario == "leaky_feature":
        train, test = add_leak(train, rng), add_leak(test, rng)
    transform = training_fault(scenario, severity)
    training = bootstrap_resample(train, rng)
    if transform is not None:
        training = transform(training, rng)
    model = build_pipeline("logistic_regression", training.X, seed)
    model.fit(training.X, training.y.astype(str))
    cv = cross_validate(build_pipeline("logistic_regression", train.X, seed), combine(train, test, "all_rows"),
                        config, train_transform=transform, seed_offset=seed)
    return [
        {"scenario": scenario, "severity": severity, "seed": seed, "check_id": r.check_id,
         "value": r.value, "threshold": r.threshold, "status": r.status}
        for r in model_check_results(model, training, test, config, cv)
    ]


def clean_audit(train: AuditDataset, test: AuditDataset, config: AuditConfig, root: Path) -> list[dict]:
    """Every check on both models, exactly as the v2 runner does it (no log supplied)."""
    entries = [{"result_id": f"data:{r.check_id}", "scope": "data", **r.to_dict()} for r in run_data_checks(train, config)]
    for name in ("logistic_regression", "random_forest"):
        model = build_pipeline(name, train.X, settings.SEED)
        model.fit(train.X, train.y.astype(str))
        results, _card = run_model_checks(name, model, f"{name}-phase_j", train, test, config, root)
        entries += [{"result_id": f"{name}:{r.check_id}", "scope": name, **r.to_dict()} for r in results]
    return entries


def needs_review_comparison(taiwan_entries: list[dict], german_entries: list[dict],
                            taiwan_test: AuditDataset, german_test: AuditDataset) -> pd.DataFrame:
    rows = []
    for dataset, entries, test in (("german_credit", german_entries, german_test),
                                   ("default_credit", taiwan_entries, taiwan_test)):
        fairness = [e for e in entries if e["check_id"].startswith(FAIRNESS_PREFIXES)]
        statuses = pd.Series([e["status"] for e in fairness])
        smallest = {attr: int(test.sensitive[attr].value_counts().min()) for attr in ("sex", "age_group")}
        rows.append({
            "dataset": dataset, "test_rows": len(test.X), "fairness_checks": len(fairness),
            "needs_review": int((statuses == "needs_review").sum()),
            "share_needs_review": float((statuses == "needs_review").mean()),
            "fail": int((statuses == "fail").sum()), "pass": int((statuses == "pass").sum()),
            "smallest_sex_group_test": smallest["sex"], "smallest_age_group_test": smallest["age_group"],
        })
    return pd.DataFrame(rows)


def run(root=".", include_faults: bool = True) -> dict:
    root = Path(root)
    out_dir = root / settings.RESULTS_DIR / "j3"
    out_dir.mkdir(parents=True, exist_ok=True)
    config = AuditConfig()
    train, test = load_split(config)

    audit_file = out_dir / "audit_results_default_credit.json"
    if audit_file.exists():   # resumable: the clean audit is not repeated
        entries = json.loads(audit_file.read_text(encoding="utf-8"))["results"]
    else:
        entries = clean_audit(train, test, config, root / settings.RESULTS_DIR / "j3")
        audit_file.write_text(json.dumps({"dataset": {"train": len(train.X), "test": len(test.X)},
                                          "results": entries}, indent=2), encoding="utf-8")

    from audit_runner import load_audit_datasets

    german = json.loads((root / "results" / "audit_results.json").read_text(encoding="utf-8"))["results"]
    _, german_test = load_audit_datasets(config)
    needs_review_comparison(entries, german, test, german_test).to_csv(out_dir / "needs_review_comparison.csv", index=False)

    if include_faults:
        fault_config = AuditConfig(n_bootstrap=settings.J3_FAULT_N_BOOTSTRAP)
        fault_file = out_dir / "fault_runs.csv"
        done = pd.read_csv(fault_file) if fault_file.exists() else pd.DataFrame()
        for scenario, severity in scenarios():
            for seed in range(settings.J3_FAULT_SEEDS):
                if not done.empty and ((done["scenario"] == scenario) & (done["severity"] == severity)
                                       & (done["seed"] == seed)).any():
                    continue   # resumable: finished cells are skipped
                rows = pd.DataFrame(run_fault(scenario, severity, seed, train, test, fault_config))
                done = pd.concat([done, rows], ignore_index=True)
                done.to_csv(fault_file, index=False)
        summary = (done.groupby(["scenario", "severity", "check_id"], sort=False)["status"]
                   .agg(fail=lambda s: (s == "fail").mean(), needs_review=lambda s: (s == "needs_review").mean(),
                        passed=lambda s: (s == "pass").mean(), runs="size").reset_index())
        summary.to_csv(out_dir / "fault_summary.csv", index=False)
    return {"clean_checks": len(entries)}
