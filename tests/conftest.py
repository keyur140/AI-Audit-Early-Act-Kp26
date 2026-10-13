"""Shared test helpers. pytest loads conftest.py automatically.

A "fixture" is a function whose return value pytest passes into any test that
names it as a parameter (similar to dependency injection of test data).
"""

import numpy as np
import pandas as pd
import pytest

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
