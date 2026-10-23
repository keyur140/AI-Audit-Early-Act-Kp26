"""Phase J: status rules, statistics and the J4 metric code."""

import math

import numpy as np
import pandas as pd
import pytest

from phase_j import settings
from phase_j.stats import bootstrap_ci, krippendorff_alpha_nominal, modal_label, modal_share
from phase_j.status_rules import all_rules, probability_beyond, rule_v1, rule_v2, rule_v2g, rule_v3


# --- status rules ------------------------------------------------------------

def test_v1_uses_the_point_value_only():
    assert rule_v1(0.69, 0.70, True) == "fail"
    assert rule_v1(0.71, 0.70, True) == "pass"
    assert rule_v1(float("nan"), 0.70, True) == "needs_review"


def test_v2_needs_the_whole_interval_beyond():
    assert rule_v2(0.60, 0.69, 0.70, True) == "fail"
    assert rule_v2(0.65, 0.75, 0.70, True) == "needs_review"
    assert rule_v2(0.71, 0.80, 0.70, True) == "pass"
    assert rule_v2(0.11, 0.20, 0.10, False) == "fail"


def test_v2g_adds_the_small_group_gate():
    assert rule_v2g(0.11, 0.20, 0.10, False, smallest_group=29) == "needs_review"
    assert rule_v2g(0.11, 0.20, 0.10, False, smallest_group=30) == "fail"


def test_v3_uses_the_probability_beyond_the_threshold():
    replicates = np.array([0.05] * 5 + [0.15] * 95)       # 95% beyond 0.10
    assert probability_beyond(replicates, 0.10, False) == pytest.approx(0.95)
    assert rule_v3(replicates, 0.10, False, smallest_group=100) == "fail"
    assert rule_v3(np.array([0.05] * 95 + [0.15] * 5), 0.10, False, 100) == "pass"
    assert rule_v3(np.array([0.05] * 50 + [0.15] * 50), 0.10, False, 100) == "needs_review"
    assert rule_v3(replicates, 0.10, False, smallest_group=10) == "needs_review"


def test_all_rules_uses_a_percentile_interval():
    replicates = np.linspace(0.60, 0.69, 101)
    out = all_rules(0.64, replicates, 0.70, True, None)
    assert out == {"v1": "fail", "v2": "fail", "v2g": "fail", "v3": "fail"}


# --- statistics ----------------------------------------------------------------

def test_krippendorff_alpha_known_values():
    assert krippendorff_alpha_nominal([["a", "a"], ["b", "b"], ["c", "c"]]) == pytest.approx(1.0)
    # Worked by hand: coincidences a-a 2, b-b 2, a-b 1, b-a 1; D_o = 2, D_e = 18 / 5.
    assert krippendorff_alpha_nominal([["a", "a"], ["b", "b"], ["a", "b"]]) == pytest.approx(1 - 2 / 3.6)
    # Units with one label are ignored; missing labels are allowed.
    assert krippendorff_alpha_nominal([["a", None], ["a", "a"], ["b", "b"]]) == pytest.approx(1.0)


def test_modal_share_and_label():
    assert modal_share(["align", "differ", "differ"]) == pytest.approx(2 / 3)
    assert modal_label(["differ", "align", "align", "differ"]) == "differ"   # a tie goes to the first seen
    assert math.isnan(modal_share([None, None]))


def test_bootstrap_ci_brackets_the_mean():
    low, high = bootstrap_ci(list(range(100)), lambda xs: float(np.mean(xs)), 500, seed=1)
    assert low < 49.5 < high


# --- J4 metric code ------------------------------------------------------------

def test_j4_metrics_match_sklearn_and_fairlearn():
    from fairlearn.metrics import (
        demographic_parity_difference,
        demographic_parity_ratio,
        equalized_odds_difference,
    )
    from sklearn.metrics import accuracy_score, f1_score, recall_score

    from phase_j.j4_status_rules import compute_metrics

    rng = np.random.default_rng(0)
    n = 400
    y, p, g = rng.random(n) < 0.7, rng.random(n) < 0.6, rng.random(n) < 0.3
    out = compute_metrics(y, p, {"age_group": g}, np.arange(n)[None, :])
    assert out["accuracy"][0] == pytest.approx(accuracy_score(y, p))
    assert out["macro_f1"][0] == pytest.approx(f1_score(y, p, average="macro"))
    assert out["recall_negative_class"][0] == pytest.approx(recall_score(~y, ~p))
    assert out[("demographic_parity_difference", "age_group")][0] == pytest.approx(
        demographic_parity_difference(y, p, sensitive_features=g))
    assert out[("selection_rate_ratio", "age_group")][0] == pytest.approx(
        demographic_parity_ratio(y, p, sensitive_features=g))
    assert out[("equalised_odds_difference", "age_group")][0] == pytest.approx(
        equalized_odds_difference(y, p, sensitive_features=g))


def test_group_label_flip_changes_only_the_target_groups_favourable_rows():
    from audit_runner import AuditDataset
    from phase_j.j4_status_rules import make_group_label_flip

    data = AuditDataset(
        X=pd.DataFrame({"x": range(8)}),
        y=pd.Series(["good", "good", "bad", "good", "good", "good", "bad", "good"]),
        sensitive=pd.DataFrame({"age_group": ["25_or_under"] * 4 + ["over_25"] * 4}),
    )
    flipped = make_group_label_flip(data, "age_group", "25_or_under", 1.0, np.random.default_rng(0))
    assert flipped.y.tolist() == ["bad", "bad", "bad", "bad", "good", "good", "bad", "good"]


def test_j4_run_dataset_smoke(small_german_split):
    from audit_runner import AuditConfig
    from phase_j.j4_status_rules import run_dataset, summarise

    train, test = small_german_split
    runs = run_dataset("german_credit", train, test, (60,), AuditConfig(), n_repeats=1, n_bootstrap=20)
    assert set(runs["scenario"]) == {s for s, _ in settings.J4_SCENARIOS}
    assert {"status_v1", "status_v2", "status_v2g", "status_v3", "truth_beyond"} <= set(runs.columns)
    summary = summarise(runs)
    assert set(summary["rule"]) == {"v1", "v2", "v2g", "v3"}


@pytest.fixture
def small_german_split():
    """A small synthetic stand-in for German Credit with the same column roles."""
    from audit_runner import AuditDataset

    rng = np.random.default_rng(3)

    def make(n, name):
        X = pd.DataFrame({
            "duration": rng.integers(6, 48, n),
            "age": rng.integers(19, 70, n),
            "purpose": pd.Categorical(rng.choice(["car", "tv", "education"], n)),
        })
        y = pd.Series(np.where(rng.random(n) < 0.7, "good", "bad"))
        sensitive = pd.DataFrame({
            "age_group": np.where(X["age"] <= 25, "25_or_under", "over_25"),
            "sex": rng.choice(["male", "female"], n),
        })
        return AuditDataset(X, y, sensitive, name=name)

    return make(300, "train"), make(120, "test")
