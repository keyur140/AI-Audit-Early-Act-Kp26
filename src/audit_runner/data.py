"""Loading the German Credit data and deriving the sensitive attributes.

LIMITATIONS of the sensitive attributes (state these in the dissertation):

1. Sex is not a column in this dataset. It is derived from `personal_status`,
   which mixes sex with marital status ("male single", "female div/dep/mar",
   "male div/sep", "male mar/wid"). The categories are not symmetric: there is
   no "female single" value in the data, so sex and marital status cannot be
   separated.
2. The coding of this column in the original 1994 dataset has been questioned.
   Groemping (2019), "South German Credit Data: Correcting a Widely Used Data
   Set", reports coding errors in the original file, including in this
   attribute. Check that paper before relying on the derived sex variable.
   Results by sex are therefore a demonstration of the method, not a reliable
   finding about men and women.
3. Age group is a two-way split at a configurable threshold (default 25).
   A binary split hides differences inside each group.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split

from .config import AuditConfig   # the leading dot means "from this same package"


@dataclass
class AuditDataset:
    """A set of rows to audit, with labels and sensitive attributes side by side.

    Attributes:
        X: Feature table, exactly as the model expects it.
        y: True labels ("good" or "bad" for German Credit).
        sensitive: One column per sensitive attribute, same row order as X.
        positive_label: The favourable outcome. For a loan model this is the
            label that means "approve".
        negative_label: The unfavourable outcome.
        name: Label used in reports, for example "german_credit_test".
    """

    X: pd.DataFrame
    y: pd.Series
    sensitive: pd.DataFrame
    positive_label: str = "good"
    negative_label: str = "bad"
    name: str = "dataset"


def binarise(labels, positive_label: str) -> np.ndarray:
    """Turn labels such as "good"/"bad" into an array of 1 (positive) and 0."""
    return (np.asarray(labels).astype(str) == positive_label).astype(int)


def derive_sex(personal_status: pd.Series) -> pd.Series:
    """Derive "male" / "female" from the personal_status column.

    See limitations 1 and 2 in the module docstring.
    """
    # .astype(str) turns the categorical column into text; .str gives
    # vectorised string methods that run on every row at once (no loop needed).
    cleaned = personal_status.astype(str).str.strip().str.strip("'").str.lower()
    is_female = cleaned.str.startswith("female")
    is_male = cleaned.str.startswith("male")

    unknown = cleaned[~(is_female | is_male)]   # ~ is "not" for boolean columns
    if not unknown.empty:
        raise ValueError(
            f"Unexpected personal_status values: {sorted(unknown.unique())}"
        )
    # Series.where keeps values where the condition is True, else uses the other value.
    return pd.Series("male", index=personal_status.index).where(~is_female, "female")


def derive_age_group(age: pd.Series, threshold: int = 25) -> pd.Series:
    """Split age into two groups at `threshold` (see limitation 3)."""
    younger = f"{threshold}_or_under"
    older = f"over_{threshold}"
    return pd.Series(older, index=age.index).where(age > threshold, younger)


def derive_sensitive_features(X: pd.DataFrame, age_threshold: int = 25) -> pd.DataFrame:
    """Return a table with the columns `sex` and `age_group` for the rows of X."""
    return pd.DataFrame(
        {
            "sex": derive_sex(X["personal_status"]),
            "age_group": derive_age_group(X["age"], age_threshold),
        },
        index=X.index,
    )


def load_german_credit() -> tuple[pd.DataFrame, pd.Series]:
    """Download (or read from cache) the German Credit data from OpenML."""
    data = fetch_openml("credit-g", version=1, as_frame=True)
    return data.data, data.target


def load_audit_datasets(config: AuditConfig) -> tuple[AuditDataset, AuditDataset]:
    """Return (train, test) for German Credit.

    The split uses the same test_size, stratification and random_state as
    notebooks/01_baseline_model.ipynb, so `test` contains exactly the rows the
    saved models never saw during training.
    """
    X, y = load_german_credit()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.test_size, stratify=y, random_state=config.random_state
    )
    train = AuditDataset(
        X=X_train,
        y=y_train,
        sensitive=derive_sensitive_features(X_train, config.age_threshold),
        name="german_credit_train",
    )
    test = AuditDataset(
        X=X_test,
        y=y_test,
        sensitive=derive_sensitive_features(X_test, config.age_threshold),
        name="german_credit_test",
    )
    return train, test
