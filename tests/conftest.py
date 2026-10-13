"""Shared test helpers. pytest loads conftest.py automatically.

A "fixture" is a function whose return value pytest passes into any test that
names it as a parameter (similar to dependency injection of test data).
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from audit_runner import AuditConfig, AuditDataset


class FixedModel:
    """A fake model that returns the predictions it was given.

    Python uses "duck typing": the checks only need an object with a
    .predict(X) method, so no interface or base class is required.
    """

    def __init__(self, predictions):
        self.predictions = np.asarray(predictions)

    def predict(self, X):
        return self.predictions


@pytest.fixture
def config():
    # Small bootstrap count keeps the tests fast. min_group_size=1 switches off
    # the small-group rule unless a test sets it on purpose.
    return AuditConfig(n_bootstrap=200, min_group_size=1)


@pytest.fixture
def tiny_data():
    """Eight applicants in two groups (A and B), with hand-checkable numbers.

    Group A: 2 good, 2 bad.   Group B: 2 good, 2 bad.
    """
    X = pd.DataFrame({"income": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]})
    y = pd.Series(["good", "good", "bad", "bad", "good", "good", "bad", "bad"])
    sensitive = pd.DataFrame({"group": ["A", "A", "A", "A", "B", "B", "B", "B"]})
    return AuditDataset(X=X, y=y, sensitive=sensitive, name="tiny")


def make_synthetic(n: int, seed: int, name: str) -> AuditDataset:
    """A small made-up loan dataset where the label depends on two features.

    `signal` (numeric) and `colour` (categorical) decide the label;
    `noise` is unrelated to it. This lets tests check that explanations rank
    the informative features above the uninformative one.
    """
    rng = np.random.default_rng(seed)
    signal = rng.normal(size=n)
    noise = rng.normal(size=n)
    colour = rng.choice(["red", "green", "blue"], size=n)
    score = 2.0 * signal + np.where(colour == "red", 1.5, -0.5) + rng.normal(scale=0.3, size=n)
    X = pd.DataFrame({"signal": signal, "noise": noise, "colour": colour})
    y = pd.Series(np.where(score > 0, "good", "bad"))
    sensitive = pd.DataFrame({"group": rng.choice(["A", "B"], size=n)})
    return AuditDataset(X=X, y=y, sensitive=sensitive, name=name)


def make_pipeline(classifier) -> Pipeline:
    """Same shape as the notebook 01 pipelines: steps "pre" and "clf"."""
    preprocess = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["colour"]),
            ("num", StandardScaler(), ["signal", "noise"]),
        ]
    )
    return Pipeline([("pre", preprocess), ("clf", classifier)])


# scope="session" builds these once and reuses them in every test (faster).
@pytest.fixture(scope="session")
def synthetic_train():
    return make_synthetic(300, seed=0, name="synthetic_train")


@pytest.fixture(scope="session")
def synthetic_test():
    return make_synthetic(120, seed=1, name="synthetic_test")


@pytest.fixture(scope="session")
def linear_model(synthetic_train):
    return make_pipeline(LogisticRegression(max_iter=1000)).fit(
        synthetic_train.X, synthetic_train.y
    )


@pytest.fixture(scope="session")
def forest_model(synthetic_train):
    return make_pipeline(RandomForestClassifier(n_estimators=20, random_state=0)).fit(
        synthetic_train.X, synthetic_train.y
    )


@pytest.fixture
def fast_config():
    """Settings small enough for quick tests on the synthetic data."""
    return AuditConfig(
        sensitive_attributes=("group",),
        n_bootstrap=100,
        n_robustness_repeats=3,
        shap_background_size=30,
        shap_n_explain=20,
        shap_n_reruns=3,
        shap_top_k=2,
    )
