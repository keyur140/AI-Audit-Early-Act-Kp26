"""Tests for the evaluation metrics, seeded faults and gold-data comparisons."""

import csv

import numpy as np
import pytest

from audit_runner import AuditConfig
from evaluation.metrics import (
    accuracy,
    cohen_kappa,
    hit_at_k,
    rate,
    recall_at_k,
    reciprocal_rank,
    summarise,
)
from evaluation.pipeline_eval import (
    compare_with_manual_audit,
    evaluate_extraction,
    evaluate_retrieval,
)
from evaluation.seeded_faults import (
    bootstrap_resample,
    make_biased_sample,
    make_label_noise,
    run_logging_fault_experiment,
    run_model_fault_experiment,
    summarise_detection,
)
from regulation_mapper.chunk import Chunk


# --- metrics -----------------------------------------------------------------

def test_retrieval_metrics_by_hand():
    retrieved = ["a", "b", "c", "d"]
    assert hit_at_k(retrieved, ["c"], k=3) and not hit_at_k(retrieved, ["c"], k=2)
    assert recall_at_k(retrieved, ["a", "d"], k=3) == 0.5      # "a" found, "d" is at rank 4
    assert recall_at_k(retrieved, ["a", "d"], k=4) == 1.0
    assert reciprocal_rank(retrieved, ["c", "d"]) == pytest.approx(1 / 3)
    assert reciprocal_rank(retrieved, ["z"]) == 0.0
    assert recall_at_k(retrieved, [], k=3) == 0.0


def test_rate_accuracy_and_summary():
    assert rate([True, False, True, True]) == 0.75
    assert rate([]) == 0.0
    assert accuracy(["a", "b", "c"], ["a", "x", "c"]) == pytest.approx(2 / 3)
    assert summarise([1.0, 3.0]) == {"n": 2, "mean": 2.0, "std": 1.0, "min": 1.0, "max": 3.0}


def test_cohen_kappa_known_values():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    # Two raters, 4 items: agree on 2. Each uses "a" and "b" half the time, so
    # chance agreement is 0.5 and observed is 0.5: kappa = 0.
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == pytest.approx(0.0)
    assert cohen_kappa(["a", "a"], ["a", "a"]) == 1.0           # one label only
    with pytest.raises(ValueError):
        cohen_kappa(["a"], ["a", "b"])


# --- fault injection ---------------------------------------------------------

def test_biased_sample_removes_only_favourable_rows_of_the_target_group(synthetic_train):
    rng = np.random.default_rng(0)
    biased = make_biased_sample(synthetic_train, "group", "A", 0.9, rng)

    def count(data, group, label):
        return int(((data.sensitive["group"] == group) & (data.y == label)).sum())

    assert count(biased, "A", "good") == count(synthetic_train, "A", "good") - round(0.9 * count(synthetic_train, "A", "good"))
    assert count(biased, "A", "bad") == count(synthetic_train, "A", "bad")      # untouched
    assert count(biased, "B", "good") == count(synthetic_train, "B", "good")    # untouched
    assert len(biased.X) == len(biased.y) == len(biased.sensitive)


def test_label_noise_flips_the_requested_share(synthetic_train):
    noisy = make_label_noise(synthetic_train, 0.25, np.random.default_rng(0))
    changed = (noisy.y.to_numpy() != synthetic_train.y.to_numpy()).mean()
    assert changed == pytest.approx(0.25, abs=0.01)
    assert set(noisy.y.unique()) <= {"good", "bad"}             # <= on sets means "is a subset of"
    assert (synthetic_train.y != noisy.y).sum() > 0 and synthetic_train.name == "synthetic_train"


def test_bootstrap_resample_keeps_size_and_alignment(synthetic_train):
    resampled = bootstrap_resample(synthetic_train, np.random.default_rng(0))
    assert len(resampled.X) == len(synthetic_train.X)
    assert (resampled.X.index == resampled.y.index).all()
    assert (resampled.X.index == resampled.sensitive.index).all()
    assert resampled.X.index.duplicated().any()                 # with replacement: some rows repeat


def make_data_with_group_feature(n, seed, name):
    """Like the shared synthetic data, but the model can SEE the group.

    The label depends only on `signal`, so a clean model treats both groups
    alike. A biased training sample can then teach the model to use `group`,
    which is what happens with age in the German Credit data.
    """
    import pandas as pd

    from audit_runner import AuditDataset

    rng = np.random.default_rng(seed)
    signal = rng.normal(size=n)
    group = rng.choice(["A", "B"], size=n)
    y = pd.Series(np.where(signal + rng.normal(scale=0.5, size=n) > 0, "good", "bad"))
    X = pd.DataFrame({"signal": signal, "group": group})
    return AuditDataset(X=X, y=y, sensitive=pd.DataFrame({"group": group}), name=name)


@pytest.fixture(scope="module")
def fault_experiment():
    config = AuditConfig(n_bootstrap=50, min_group_size=1)
    return run_model_fault_experiment(
        make_data_with_group_feature(600, 0, "train"),
        make_data_with_group_feature(300, 1, "test"),
        config, n_seeds=3,
        model_kinds=("logistic_regression",),
        bias_attribute="group", bias_group="A",
        bias_severities=(0.95,), noise_severities=(0.5,),
    )


def test_fault_experiment_has_one_row_per_run_and_check(fault_experiment):
    # 3 scenarios x 3 seeds x 1 model x (3 fairness + 3 accuracy checks)
    assert len(fault_experiment) == 3 * 3 * 1 * 6
    assert set(fault_experiment["scenario"]) == {"clean", "biased_sample", "degraded_accuracy"}
    assert not fault_experiment[fault_experiment["scenario"] == "clean"]["is_target_check"].any()


def test_planted_faults_move_the_target_metrics(fault_experiment):
    summary = summarise_detection(fault_experiment).set_index(["scenario", "check_id"])
    # Removing nearly all favourable examples of group A widens the approval gap.
    assert (summary.loc[("biased_sample", "FAIR-02-group"), "mean_value"]
            > summary.loc[("clean", "FAIR-02-group"), "mean_value"] + 0.2)
    assert summary.loc[("biased_sample", "FAIR-02-group"), "detection_rate"] == 1.0
    # Flipping half the labels makes them unrelated to the features, which destroys accuracy.
    assert (summary.loc[("degraded_accuracy", "ACC-01-accuracy"), "mean_value"]
            < summary.loc[("clean", "ACC-01-accuracy"), "mean_value"] - 0.1)
    # The clean synthetic models are accurate, so the accuracy check raises no false alarm.
    assert summary.loc[("clean", "ACC-01-accuracy"), "detection_rate"] == 0.0


def test_logging_faults_are_detected_and_the_clean_log_passes(tmp_path, linear_model, synthetic_test):
    table = run_logging_fault_experiment(linear_model, synthetic_test, AuditConfig(), tmp_path, n_seeds=2)
    summary = summarise_detection(table).set_index(["scenario", "severity"])
    assert summary.loc[("clean", 0.0), "detection_rate"] == 0.0
    assert summary.loc[("missing_logging_no_file", 1.0), "detection_rate"] == 1.0
    assert summary.loc[("missing_logging_dropped_records", 0.5), "detection_rate"] == 1.0
    assert summary.loc[("missing_logging_blank_version", 0.5), "detection_rate"] == 1.0
    assert summary.loc[("missing_logging_blank_version", 0.5), "mean_value"] == pytest.approx(0.5, abs=0.15)


# --- gold comparisons --------------------------------------------------------

class FakeHit:
    def __init__(self, chunk_id):
        self.chunk = type("C", (), {"chunk_id": chunk_id})()   # a throwaway object with one attribute


class FakeRetriever:
    """Returns a fixed ranking and records the filters it was called with."""

    def __init__(self, ranking):
        self.ranking, self.filters = ranking, None

    def search(self, query, k=5, **filters):
        self.filters = filters
        return [FakeHit(chunk_id) for chunk_id in self.ranking[:k]]


def test_evaluate_retrieval_scores_against_gold_and_passes_filters():
    gold = {
        "filters": {"source": "eu_ai_act"},
        "questions": [
            {"id": "Q1", "question": "first?", "expected_chunk_ids": ["a"]},     # rank 1
            {"id": "Q2", "question": "second?", "expected_chunk_ids": ["c"]},    # rank 3
            {"id": "Q3", "question": "third?", "expected_chunk_ids": ["zzz"]},   # never found
        ],
    }
    retriever = FakeRetriever(["a", "b", "c", "d"])
    table, summary = evaluate_retrieval(retriever, gold, ks=(1, 3))
    assert retriever.filters == {"source": "eu_ai_act"}
    assert table["hit@1"].tolist() == [True, False, False]
    assert summary["hit@1"] == pytest.approx(1 / 3)
    assert summary["hit@3"] == pytest.approx(2 / 3)
    assert summary["mrr"] == pytest.approx((1 + 1 / 3 + 0) / 3)


def test_compare_with_manual_audit_ignores_blank_rows(tmp_path):
    audit = {"results": [
        {"result_id": "m:A", "status": "pass"},
        {"result_id": "m:B", "status": "fail"},
        {"result_id": "m:C", "status": "needs_review"},
    ]}
    path = tmp_path / "manual.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["result_id", "check", "requirement_ref", "manual_status", "manual_notes"])
        writer.writerow(["m:A", "", "", "pass", ""])
        writer.writerow(["m:B", "", "", "pass", "I disagree"])
        writer.writerow(["m:C", "", "", "", ""])                  # not reviewed yet

    outcome = compare_with_manual_audit(audit, path)
    assert outcome["n_compared"] == 2
    assert outcome["agreement"] == 0.5

    path.write_text("result_id,check,requirement_ref,manual_status,manual_notes\nm:A,,,,\n", encoding="utf-8")
    assert compare_with_manual_audit(audit, path)["n_compared"] == 0


def test_evaluate_extraction_measures_hallucination_and_gold_coverage():
    chunks = [
        Chunk("eu_ai_act:art_7:par_1", "Sample systems shall keep a written record of every sample event.",
              "eu_ai_act", "EU", "article", "7", "1"),
        Chunk("eu_ai_act:art_7:par_2", "Sample definitions apply for the sample purposes of this text.",
              "eu_ai_act", "EU", "article", "7", "2"),
    ]

    class FakeLLM:
        model = "fake"
        def complete_json(self, system, user, schema):
            return {"status": "ok", "requirements": [
                {"text": "Keep a record.", "chunk_ids": ["eu_ai_act:art_7:par_1"],
                 "source_quote": "keep a written record of every sample event",
                 "testability": "automatic", "testability_rationale": "r"},
                {"text": "Invented duty.", "chunk_ids": ["eu_ai_act:art_7:par_1"],
                 "source_quote": "this phrase is not in the passage at all",
                 "testability": "human", "testability_rationale": "r"},
            ]}

    gold = [
        {"chunk_id": "eu_ai_act:art_7:par_1", "contains_requirement": "yes", "gold_testability": "automatic"},
        {"chunk_id": "eu_ai_act:art_7:par_2", "contains_requirement": "no", "gold_testability": ""},
    ]
    table, summary = evaluate_extraction(chunks, FakeLLM(), ["7"], gold, n_runs=2)
    assert len(table) == 4                                        # 2 requirements x 2 runs
    assert summary["hallucination_rate"]["mean"] == 0.5           # one of two quotes is invented
    assert summary["unverifiable_rate"]["mean"] == 0.0
    assert summary["requirements_per_run"]["std"] == 0.0          # identical runs
    assert summary["gold_passage_coverage"]["mean"] == 1.0
    assert summary["extraction_from_non_requirement_passages"]["mean"] == 0.0
    assert summary["testability_agreement_with_gold"]["mean"] == 1.0



def test_blank_gold_entries_are_skipped_by_retrieval_evaluation():
    gold = {"questions": [
        {"id": "Q1", "question": "", "expected_chunk_ids": []},          # blank template slot
        {"id": "Q2", "question": "second?", "expected_chunk_ids": ["c"]},
    ]}
    table, summary = evaluate_retrieval(FakeRetriever(["a", "b", "c"]), gold, ks=(1, 3))
    assert summary["n_questions"] == 1 and table["id"].tolist() == ["Q2"]
    table, summary = evaluate_retrieval(FakeRetriever(["a"]), {"questions": [gold["questions"][0]]})
    assert summary["n_questions"] == 0 and table.empty


def test_wilson_interval_known_value():
    from evaluation.metrics import wilson_interval

    low, high = wilson_interval(8, 10)
    assert low == pytest.approx(0.490, abs=0.001) and high == pytest.approx(0.943, abs=0.001)
    assert wilson_interval(0, 0) == (0.0, 0.0)
