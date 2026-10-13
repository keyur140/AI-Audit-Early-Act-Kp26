"""Tests for CheckResult. pytest runs every function whose name starts with test_."""

import json

import numpy as np
import pytest

from audit_runner import CheckResult
from audit_runner.result import status_from_threshold, to_jsonable


def make_result(**overrides):
    """Build a valid CheckResult; keyword arguments replace single fields."""
    fields = dict(
        check_id="X-01",
        requirement_ref="ref",
        name="name",
        metric="m",
        value=0.5,
        threshold=0.8,
        status="pass",
    )
    fields.update(overrides)
    return CheckResult(**fields)   # ** unpacks the dict into named arguments


def test_invalid_status_is_rejected():
    with pytest.raises(ValueError):   # the block must raise ValueError to pass
        make_result(status="maybe")


def test_numpy_values_become_json_serialisable():
    result = make_result(
        value=np.float64(0.25),
        evidence={"count": np.int64(3), "rates": {"a": np.float64(0.1)}},
    )
    as_dict = json.loads(json.dumps(result.to_dict()))   # fails if not serialisable
    assert as_dict["value"] == 0.25
    assert as_dict["evidence"] == {"count": 3, "rates": {"a": 0.1}}


def test_nan_becomes_none():
    assert to_jsonable(float("nan")) is None
    assert to_jsonable({"x": np.float64("nan")}) == {"x": None}


def test_evidence_dict_is_not_shared_between_instances():
    first = make_result()
    second = make_result()
    first.evidence["only_first"] = 1
    assert second.evidence == {}


def test_status_from_threshold_directions():
    assert status_from_threshold(0.9, 0.8, higher_is_better=True) == "pass"
    assert status_from_threshold(0.7, 0.8, higher_is_better=True) == "fail"
    assert status_from_threshold(0.05, 0.1, higher_is_better=False) == "pass"
    assert status_from_threshold(0.2, 0.1, higher_is_better=False) == "fail"
    # A value exactly on the threshold passes in both directions.
    assert status_from_threshold(0.8, 0.8, higher_is_better=True) == "pass"
    assert status_from_threshold(0.1, 0.1, higher_is_better=False) == "pass"
