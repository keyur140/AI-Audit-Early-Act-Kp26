"""Check the explanations of the installed package on many ways to prepare the data.

    python packaging/check_explanations.py

0.1.2 stopped with KeyError when a pipeline filled gaps, dropped a category, or left a column as it was
(ISSUES #32). For a linear model on columns that are prepared one by one, the right answer is known without
SHAP: replace one column by the values of the background rows and see how far the log-odds move on average.
Every layout below has to give that number for every column. Needs the installed package. Not legal advice.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from audit_runner.checks import check_explainability, shap_values_by_feature
from audit_runner.config import AuditConfig
from audit_runner.data import AuditDataset
from sklearn.compose import ColumnTransformer
from sklearn.compose import make_column_selector as choose
from sklearn.decomposition import PCA
from sklearn.ensemble import BaggingClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_selection import SelectKBest
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, KBinsDiscretizer, OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore")
NUM, CAT = ["duration", "credit_amount", "age"], ["housing", "purpose"]


def hot(**options):
    return OneHotEncoder(handle_unknown="ignore", **options)


def columns(*branches, **options):
    return ColumnTransformer([(str(i), *branch) for i, branch in enumerate(branches)], **options)


scaled = (StandardScaler(), NUM)
LAYOUTS = {
    "one-hot, then scaled (the study)": columns((hot(), CAT), scaled),
    "scaled, then one-hot": columns(scaled, (hot(), CAT)),
    "gaps filled first": columns(
        (make_pipeline(SimpleImputer(), StandardScaler()), NUM),
        (make_pipeline(SimpleImputer(strategy="most_frequent"), hot()), CAT)),
    "gaps marked in a column of their own": columns((SimpleImputer(add_indicator=True), NUM), (hot(), CAT)),
    "first category dropped": columns(scaled, (OneHotEncoder(drop="first"), CAT)),
    "rare categories together": columns(scaled, (hot(min_frequency=0.15), CAT)),
    "rare together, first dropped": columns(scaled, (hot(min_frequency=0.15, drop="first"), CAT)),
    "numbers for categories": columns(("passthrough", NUM), (OrdinalEncoder(), CAT)),
    "the rest passed through": columns((hot(), CAT), remainder="passthrough"),
    "the rest scaled": columns((hot(), CAT), remainder=StandardScaler()),
    "columns chosen by type": columns(
        (StandardScaler(), choose(dtype_include=np.number)), (hot(), choose(dtype_exclude=np.number))),
    "columns chosen by number": columns((StandardScaler(), [0, 2, 4]), (hot(), [1, 3])),
    "a slice, a mask and one name": columns(
        (StandardScaler(), slice(0, 1)), (hot(), [False, True, False, False, False]),
        (StandardScaler(), slice("credit_amount", "credit_amount")), (hot(), ["purpose"])),
    "columns left out": columns((StandardScaler(), ["duration"]), (hot(), ["purpose"])),
    "bins": columns((KBinsDiscretizer(3, quantile_method="averaged_inverted_cdf"), NUM), (hot(), CAT)),
    "logarithm": columns((FunctionTransformer(np.log1p), NUM), (hot(), CAT)),
    "best categories kept": columns(scaled, (make_pipeline(hot(), SelectKBest(k=3)), CAT)),
    "tables between the steps": columns(scaled, (hot(sparse_output=False), CAT)).set_output(transform="pandas"),
    "a table inside a table": columns((columns(scaled, (hot(), ["housing"])), NUM + ["housing"]), (hot(), ["purpose"])),
}


def made_up_applicants(n: int = 300) -> tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(26)
    X = pd.DataFrame({
        "duration": rng.integers(4, 60, n).astype(float),
        "housing": pd.Categorical(rng.choice(["own", "rent", "for free"], n, p=[0.6, 0.3, 0.1])),
        "credit_amount": rng.integers(250, 9000, n),
        "purpose": pd.Categorical(rng.choice(["car", "tv", "school", "repairs"], n, p=[0.4, 0.4, 0.1, 0.1])),
        "age": rng.integers(19, 70, n),
    })
    score = X["duration"] + 8 * (X["housing"] == "rent") + 6 * (X["purpose"] == "car") + rng.normal(0, 12, n)
    return X, pd.Series(np.where(score < 38, "good", "bad"), name="class")


def expected(model, X: pd.DataFrame, background: pd.DataFrame) -> pd.DataFrame:
    """How far the log-odds move when one column takes the background values. No SHAP involved."""
    answer = {}
    for name in X.columns:
        moved = X.loc[X.index.repeat(len(background))].reset_index(drop=True)
        moved[name] = pd.concat([background[name]] * len(X), ignore_index=True)
        changed = model.decision_function(moved).reshape(len(X), len(background)).mean(axis=1)
        answer[name] = model.decision_function(X) - changed
    return pd.DataFrame(answer, index=X.index)


def pipeline(prepare, classifier=None) -> Pipeline:
    if classifier is None:
        classifier = LogisticRegression(max_iter=5000)
    return Pipeline([("pre", prepare), ("clf", classifier)])


def main() -> int:
    X, y = made_up_applicants()
    gaps = X.copy()
    gaps.loc[::7, "duration"] = np.nan
    problems = 0

    def report(ok: bool, label: str, detail: str = "") -> None:
        nonlocal problems
        problems += not ok
        print("ok  " if ok else "FAIL", label, detail)

    for label, prepare in LAYOUTS.items():
        table = gaps if label.startswith("gaps") else X
        model = pipeline(prepare).fit(table, y)
        rows, background = table.iloc[:12], table.iloc[100:140]
        for favourable, sign in (("good", 1), ("bad", -1)):
            try:
                found = shap_values_by_feature(model, rows, background, favourable)
                difference = np.abs(found - sign * expected(model, rows, background)).to_numpy().max()
                report(difference < 1e-8, f"{label}, towards {favourable}", f"(largest difference {difference:.0e})")
            except Exception as error:   # any crash is a problem to report, not the end of the check
                report(False, label, f"{type(error).__name__}: {error}")

    data = AuditDataset(X=X, y=y, sensitive=X[[]], name="made_up")
    config = AuditConfig(shap_n_explain=20, shap_background_size=30, shap_n_reruns=2)
    trees = (RandomForestClassifier(20, random_state=0), GradientBoostingClassifier(n_estimators=10, random_state=0))
    # The contributions of one row add up to its probability minus the average one. SHAP itself is up to
    # 0.004 off for this forest, so the limit is wide; a wrong sign or class is off by much more.
    for classifier in trees:
        model = pipeline(LAYOUTS["gaps filled first"], classifier).fit(X, y)
        for column, favourable in enumerate(model.classes_):
            found = shap_values_by_feature(model, X.iloc[:12], X.iloc[100:140], favourable).sum(axis=1)
            chance = model.predict_proba(X)[:, column]
            difference = np.abs(found - (chance[:12] - chance[100:140].mean())).max()
            report(difference < 0.01, f"{type(classifier).__name__}, towards {favourable}", f"({difference:.0e})")

    # What cannot be explained is said, with the reason, and the audit goes on.
    unclear = {
        "PCA mixes the columns": pipeline(columns((PCA(2), NUM), (hot(), CAT))),
        "SHAP does not know the model": pipeline(LAYOUTS["scaled, then one-hot"], BaggingClassifier(n_estimators=3)),
    }
    for label, model in unclear.items():
        result = check_explainability(model.fit(X, y), data, config, data)
        reason = result.evidence.get("error_message", "")
        report(result.status == "needs_review" and result.value is None and bool(reason), label, f"({reason[:70]})")

    print(f"explanations: {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
