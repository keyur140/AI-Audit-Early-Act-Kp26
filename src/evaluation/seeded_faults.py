"""Seeded-fault experiments: does the audit runner notice a fault we planted?

Idea (borrowed from mutation testing in software): deliberately break the
system in a known way, run the audit, and see whether the relevant check
reacts. Doing the same on unbroken ("clean") variants shows how often a check
raises a false alarm.

Faults:
    biased_sample       favourable-label rows of one group are removed from
                        the training data, so the model learns that group is
                        a worse risk
    degraded_accuracy   a share of training labels is flipped at random
    missing_logging     the prediction log is absent, truncated, or has a
                        required field blanked out

For each run the target checks are recorded with their value and status.
"Detected" means the status is "fail". "Flagged" means it is not "pass"
(fail or needs_review).

With config.interval_method = "repeated_cv" (the default since version 2),
each run cross-validates the pipeline 5 x 5 over all rows: the fault is
applied to every training fold, every held-out fold stays clean, and the
status comes from the corrected cross-validation interval. A model trained on
a faulty bootstrap resample of the training data is also scored on the test
set, and that value is kept in the evidence.

Thresholds are the audit runner's configurable heuristics, not legal limits.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from audit_runner import AuditConfig, AuditDataset, PredictionLogger, checks
from audit_runner.cross_validation import combine, cross_validate


def build_pipeline(model_kind: str, X: pd.DataFrame, seed: int) -> Pipeline:
    """The same pipeline shape as notebook 01, unfitted."""
    cat_cols = list(X.select_dtypes(include=["category", "object", "string"]).columns)
    num_cols = [column for column in X.columns if column not in cat_cols]
    preprocess = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", StandardScaler(), num_cols),
        ]
    )
    if model_kind == "logistic_regression":
        classifier = LogisticRegression(max_iter=1000)
    elif model_kind == "random_forest":
        classifier = RandomForestClassifier(n_estimators=100, random_state=seed)
    else:
        raise ValueError(f"Unknown model kind {model_kind!r}")
    return Pipeline([("pre", preprocess), ("clf", classifier)])


def _subset(data: AuditDataset, positions: np.ndarray, name: str) -> AuditDataset:
    """A new dataset holding the rows at the given positions."""
    return AuditDataset(
        X=data.X.iloc[positions],
        y=data.y.iloc[positions],
        sensitive=data.sensitive.iloc[positions],
        positive_label=data.positive_label,
        negative_label=data.negative_label,
        name=name,
    )


def bootstrap_resample(data: AuditDataset, rng: np.random.Generator) -> AuditDataset:
    """Draw as many rows as the dataset has, with replacement."""
    positions = rng.integers(0, len(data.X), size=len(data.X))
    return _subset(data, positions, f"{data.name}_resampled")


def make_biased_sample(
    data: AuditDataset, attribute: str, group: str, drop_fraction: float, rng: np.random.Generator
) -> AuditDataset:
    """Remove a share of the favourable-label rows of one group.

    With drop_fraction 0.9, nine in ten "good" applicants of that group vanish
    from the training data, so most of the group's remaining rows are "bad".
    """
    in_group = (data.sensitive[attribute] == group).to_numpy()
    favourable = (data.y.astype(str) == data.positive_label).to_numpy()
    candidates = np.flatnonzero(in_group & favourable)       # positions of rows that may be dropped
    n_drop = int(round(drop_fraction * len(candidates)))
    dropped = rng.choice(candidates, size=n_drop, replace=False)
    keep = np.setdiff1d(np.arange(len(data.X)), dropped)     # every position except the dropped ones
    return _subset(data, keep, f"{data.name}_biased")


def make_label_noise(
    data: AuditDataset, flip_fraction: float, rng: np.random.Generator
) -> AuditDataset:
    """Flip a random share of the labels (good becomes bad and the reverse)."""
    labels = data.y.astype(str).to_numpy().copy()
    flip = rng.choice(len(labels), size=int(round(flip_fraction * len(labels))), replace=False)
    is_positive = labels[flip] == data.positive_label
    labels[flip] = np.where(is_positive, data.negative_label, data.positive_label)
    return AuditDataset(
        X=data.X,
        y=pd.Series(labels, index=data.y.index),
        sensitive=data.sensitive,
        positive_label=data.positive_label,
        negative_label=data.negative_label,
        name=f"{data.name}_noisy",
    )


def _record(scenario, severity, seed, model_kind, result, target: bool) -> dict:
    """One row of the experiment table."""
    return {
        "scenario": scenario,
        "severity": severity,
        "seed": seed,
        "model": model_kind,
        "check_id": result.check_id,
        "value": result.value,
        "status": result.status,
        "detected": result.status == "fail",
        "flagged": result.status != "pass",
        "is_target_check": target,   # is this the check the fault is meant to trigger?
    }


def run_model_fault_experiment(
    train: AuditDataset,
    test: AuditDataset,
    config: AuditConfig,
    n_seeds: int = 10,
    model_kinds: tuple[str, ...] = ("logistic_regression", "random_forest"),
    bias_attribute: str = "age_group",
    bias_group: str = "25_or_under",
    bias_severities: tuple[float, ...] = (0.5, 0.9),
    noise_severities: tuple[float, ...] = (0.3, 0.5),
) -> pd.DataFrame:
    """Train clean and faulty models and record the fairness and accuracy checks.

    Returns one row per (scenario, severity, seed, model, check).
    """
    # (scenario name, severity, function that turns a training set into a faulty one)
    scenarios = [("clean", 0.0, lambda data, rng: data)]
    for severity in bias_severities:
        # `s=severity` freezes the current value; without it every lambda would
        # see the LAST value of the loop variable (a well-known Python trap).
        scenarios.append(
            ("biased_sample", severity,
             lambda data, rng, s=severity: make_biased_sample(data, bias_attribute, bias_group, s, rng))
        )
    for severity in noise_severities:
        scenarios.append(
            ("degraded_accuracy", severity, lambda data, rng, s=severity: make_label_noise(data, s, rng))
        )

    fairness_checks = [
        checks.check_selection_rate_ratio,
        checks.check_demographic_parity_difference,
        checks.check_equalised_odds_difference,
    ]
    rows = []
    for scenario, severity, inject_fault in scenarios:
        for seed in range(n_seeds):
            rng = np.random.default_rng(config.random_state + seed)
            training_data = inject_fault(bootstrap_resample(train, rng), rng)
            for model_kind in model_kinds:
                model = build_pipeline(model_kind, training_data.X, seed)
                model.fit(training_data.X, training_data.y.astype(str))

                # With repeated cross-validation the fault is planted in every
                # TRAINING fold and the model is always scored on clean held-out folds.
                cv = None
                if config.interval_method == "repeated_cv":
                    cv = cross_validate(
                        build_pipeline(model_kind, train.X, seed),
                        combine(train, test, "all_rows"),
                        config,
                        train_transform=inject_fault,
                        seed_offset=seed,
                    )

                for check in fairness_checks:
                    result = check(model, test, config, bias_attribute, cv=cv)
                    rows.append(_record(scenario, severity, seed, model_kind, result,
                                        target=scenario == "biased_sample"))
                for metric in config.accuracy_metrics:
                    result = checks.check_accuracy(model, test, config, metric, cv=cv)
                    rows.append(_record(scenario, severity, seed, model_kind, result,
                                        target=scenario == "degraded_accuracy"))
    return pd.DataFrame(rows)


def run_logging_fault_experiment(
    model, test: AuditDataset, config: AuditConfig, work_dir: str | Path, n_seeds: int = 10
) -> pd.DataFrame:
    """Damage the prediction log in several ways and record the logging check."""
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    columns = list(test.X.columns)
    rows = []

    for seed in range(n_seeds):
        rng = np.random.default_rng(config.random_state + seed)
        log_path = work_dir / f"log_{seed}.jsonl"
        log_path.unlink(missing_ok=True)
        PredictionLogger(model, "model-under-test", log_path).predict(test.X)
        records = log_path.read_text(encoding="utf-8").splitlines()

        def check(path: Path):
            return checks.check_log_completeness(
                path, config, expected_input_columns=columns, expected_records=len(test.X)
            )

        # Clean: the log exactly as the logger wrote it.
        rows.append(_record("clean", 0.0, seed, "logging", check(log_path), target=False))

        # Fault 1: no log file at all.
        rows.append(_record("missing_logging_no_file", 1.0, seed, "logging",
                            check(work_dir / f"absent_{seed}.jsonl"), target=True))

        # Fault 2: a share of the records was never written.
        for fraction in (0.05, 0.5):
            keep = rng.random(len(records)) >= fraction
            truncated = work_dir / f"truncated_{seed}.jsonl"
            truncated.write_text(
                "\n".join(r for r, kept in zip(records, keep) if kept), encoding="utf-8"
            )
            rows.append(_record("missing_logging_dropped_records", fraction, seed, "logging",
                                check(truncated), target=True))

        # Fault 3: the model version is blank in a share of the records.
        for fraction in (0.05, 0.5):
            damaged_lines = []
            for line in records:
                record = json.loads(line)
                if rng.random() < fraction:
                    record["model_version"] = None
                damaged_lines.append(json.dumps(record))
            damaged = work_dir / f"blank_version_{seed}.jsonl"
            damaged.write_text("\n".join(damaged_lines), encoding="utf-8")
            rows.append(_record("missing_logging_blank_version", fraction, seed, "logging",
                                check(damaged), target=True))
    return pd.DataFrame(rows)


def summarise_detection(experiment: pd.DataFrame) -> pd.DataFrame:
    """Per scenario, severity and check: detection rate, flag rate and mean value.

    For the "clean" scenario the detection rate IS the false-alarm rate.
    """
    return (
        experiment.groupby(["scenario", "severity", "check_id"], sort=False)
        .agg(
            runs=("detected", "size"),
            detection_rate=("detected", "mean"),
            flag_rate=("flagged", "mean"),
            mean_value=("value", "mean"),
            is_target_check=("is_target_check", "first"),
        )
        .reset_index()
    )
