"""Tests for the derivation of the sensitive attributes."""

import pandas as pd
import pytest

from audit_runner.data import derive_age_group, derive_sensitive_features, derive_sex


def test_derive_sex_from_all_four_personal_status_values():
    status = pd.Series(
        ["male single", "female div/dep/mar", "male div/sep", "male mar/wid"]
    )
    assert derive_sex(status).tolist() == ["male", "female", "male", "male"]


def test_derive_sex_handles_quotes_and_category_dtype():
    status = pd.Series(["'female div/dep/mar'", " Male single "], dtype="category")
    assert derive_sex(status).tolist() == ["female", "male"]


def test_derive_sex_rejects_unknown_values():
    with pytest.raises(ValueError):
        derive_sex(pd.Series(["male single", "unknown"]))


def test_age_group_boundary_is_inclusive_for_the_younger_group():
    ages = pd.Series([19, 25, 26, 60])
    assert derive_age_group(ages, threshold=25).tolist() == [
        "25_or_under",
        "25_or_under",
        "over_25",
        "over_25",
    ]


def test_sensitive_features_keep_the_row_index():
    X = pd.DataFrame(
        {"personal_status": ["male single", "female div/dep/mar"], "age": [30, 22]},
        index=[10, 20],
    )
    sensitive = derive_sensitive_features(X, age_threshold=25)
    assert sensitive.index.tolist() == [10, 20]
    assert sensitive.loc[20].to_dict() == {"sex": "female", "age_group": "25_or_under"}
