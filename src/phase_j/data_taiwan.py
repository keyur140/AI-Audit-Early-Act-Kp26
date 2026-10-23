"""The second dataset for J3 and J4: UCI "Default of Credit Card Clients".

Yeh, I.-C. and Lien, C.-H. (2009). 30,000 credit card clients in Taiwan
(April to September 2005); the label is whether the client defaulted on the
next payment. Downloaded from OpenML (data_id 42477) with fetch_openml, the
same route as German Credit. OpenML names the columns x1 to x23; they are
renamed here to the UCI names.

Favourable label: "no_default" (the client paid), unfavourable: "default".

Sensitive attributes, derived like German Credit's:
- sex: SEX is 1 (male) or 2 (female) in the source data;
- age_group: 25 or under against over 25, the same threshold as German Credit.

Limitation: the data come from one bank in one country in 2005; the groups
are binary and hide differences inside each group.
"""

from __future__ import annotations

import pandas as pd
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split

from audit_runner import AuditConfig, AuditDataset
from audit_runner.data import derive_age_group

from . import settings

UCI_COLUMNS = (
    ["LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE"]
    + ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]
    + [f"BILL_AMT{i}" for i in range(1, 7)]
    + [f"PAY_AMT{i}" for i in range(1, 7)]
)
CATEGORICAL = ["EDUCATION", "MARRIAGE"]
FAVOURABLE, UNFAVOURABLE = "no_default", "default"


def load_default_credit() -> tuple[pd.DataFrame, pd.Series]:
    """(features with UCI column names, labels "no_default" / "default")."""
    data = fetch_openml(data_id=settings.J3_OPENML_ID, as_frame=True)
    X = data.data.copy()
    X.columns = UCI_COLUMNS          # x1..x23 in the UCI order
    for column in CATEGORICAL:
        X[column] = X[column].astype("category")
    # The OpenML target is "1" for default and "0" for no default.
    y = data.target.astype(str).map({"1": UNFAVOURABLE, "0": FAVOURABLE})
    y.name = "default_next_month"
    return X, y


def sensitive_features(X: pd.DataFrame, age_threshold: int = 25) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "sex": X["SEX"].map({1: "male", 2: "female"}),
            "age_group": derive_age_group(X["AGE"], age_threshold),
        },
        index=X.index,
    )


def to_dataset(X: pd.DataFrame, y: pd.Series, name: str, age_threshold: int = 25) -> AuditDataset:
    return AuditDataset(
        X=X, y=y, sensitive=sensitive_features(X, age_threshold),
        positive_label=FAVOURABLE, negative_label=UNFAVOURABLE, name=name,
    )


def load_split(config: AuditConfig | None = None) -> tuple[AuditDataset, AuditDataset]:
    """(train, test): stratified 80/20 split with the same test_size and seed as German Credit."""
    config = config or AuditConfig()
    X, y = load_default_credit()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.test_size, stratify=y, random_state=config.random_state
    )
    return (
        to_dataset(X_train, y_train, "default_credit_train", config.age_threshold),
        to_dataset(X_test, y_test, "default_credit_test", config.age_threshold),
    )
