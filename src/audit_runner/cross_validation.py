"""Repeated stratified cross-validation (5 folds x 5 repeats) for metric intervals.

Why: a single 200-row test set gives wide bootstrap intervals, so most checks
end in needs_review. Repeated cross-validation uses all 1,000 rows: the model
is retrained 25 times, each time scored on a different held-out fifth of the
data, and the 25 scores give a tighter estimate of how the TRAINING PROCEDURE
performs.

What it measures: the pipeline's configuration (preprocessing, model type,
hyperparameters) retrained on folds of the data, not the one saved model file.
The held-out test-set value of the saved model is kept in each result's
evidence for comparison.

Interval: the 25 fold scores are not independent, because the training sets
overlap. A plain standard error would be too small. This module uses the
corrected resampled t-interval (Nadeau and Bengio, 2003; applied to repeated
k-fold by Bouckaert and Frank, 2004):

    variance of the mean = (1 / (k * r) + n_test / n_train) * s^2

where s^2 is the variance of the 25 fold scores, k = 5 folds, r = 5 repeats,
and n_test / n_train = 1 / (k - 1). Check the two papers before citing them.

Fairness caveat: a gap is computed inside each fold (about 200 rows, so the
younger group has about 38 people). Gaps between a highest and a lowest group
are biased upwards on small samples, so fold-level gaps run somewhat high.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import clone
from sklearn.model_selection import RepeatedStratifiedKFold

from .config import AuditConfig
from .data import AuditDataset, binarise


@dataclass
class FoldPrediction:
    """The held-out predictions of one fold."""

    y_true: np.ndarray            # 1 = favourable, 0 = not
    y_pred: np.ndarray
    sensitive: pd.DataFrame       # sensitive attributes of the held-out rows


@dataclass
class CrossValidation:
    """All folds of one repeated cross-validation run."""

    folds: list[FoldPrediction]
    n_splits: int
    n_repeats: int
    n_rows: int

    def scores(self, metric_fn) -> np.ndarray:
        """metric_fn(y_true, y_pred) for every fold."""
        return np.array([metric_fn(f.y_true, f.y_pred) for f in self.folds])

    def interval(self, scores: np.ndarray, confidence_level: float) -> tuple[float, float, float]:
        """(mean, low, high) with the corrected resampled t-interval."""
        return corrected_interval(scores, self.n_splits, self.n_repeats, confidence_level)


def corrected_interval(
    scores: np.ndarray, n_splits: int, n_repeats: int, confidence_level: float
) -> tuple[float, float, float]:
    """Mean and corrected t-interval of repeated k-fold scores (see module docstring)."""
    scores = np.asarray(scores, dtype=float)
    scores = scores[~np.isnan(scores)]          # a fold can lack a group; skip it
    n = len(scores)
    mean = float(scores.mean())
    if n < 2:
        return mean, mean, mean
    test_train_ratio = 1.0 / (n_splits - 1)
    variance_of_mean = (1.0 / n + test_train_ratio) * scores.var(ddof=1)
    t_value = stats.t.ppf(0.5 + confidence_level / 2, df=n - 1)
    half_width = float(t_value * np.sqrt(variance_of_mean))
    return mean, mean - half_width, mean + half_width


def combine(first: AuditDataset, second: AuditDataset, name: str) -> AuditDataset:
    """Stack two datasets (for example train and test) into one."""
    return AuditDataset(
        X=pd.concat([first.X, second.X]),
        y=pd.concat([first.y, second.y]),
        sensitive=pd.concat([first.sensitive, second.sensitive]),
        positive_label=first.positive_label,
        negative_label=first.negative_label,
        name=name,
    )


def cross_validate(
    estimator, data: AuditDataset, config: AuditConfig, train_transform=None, seed_offset: int = 0
) -> CrossValidation:
    """Retrain a copy of `estimator` on each training fold and keep the held-out predictions.

    Args:
        estimator: A fitted or unfitted scikit-learn pipeline. It is cloned
            (copied without its fitted state) for every fold.
        data: All rows to cross-validate over.
        config: Uses cv_folds, cv_repeats and random_state.
        train_transform: Optional function (training AuditDataset, rng) ->
            AuditDataset applied to each TRAINING fold only. Used by the
            seeded-fault experiments to plant a fault while scoring on clean data.
        seed_offset: Added to the random seed, to vary repeated experiments.
    """
    splitter = RepeatedStratifiedKFold(
        n_splits=config.cv_folds, n_repeats=config.cv_repeats, random_state=config.random_state + seed_offset
    )
    rng = np.random.default_rng(config.random_state + seed_offset)
    labels = data.y.astype(str)
    folds = []
    for train_positions, test_positions in splitter.split(data.X, labels):
        train = AuditDataset(
            X=data.X.iloc[train_positions],
            y=data.y.iloc[train_positions],
            sensitive=data.sensitive.iloc[train_positions],
            positive_label=data.positive_label,
            negative_label=data.negative_label,
        )
        if train_transform is not None:
            train = train_transform(train, rng)
        model = clone(estimator).fit(train.X, train.y.astype(str))
        test_X = data.X.iloc[test_positions]
        folds.append(
            FoldPrediction(
                y_true=binarise(labels.iloc[test_positions], data.positive_label),
                y_pred=binarise(model.predict(test_X), data.positive_label),
                sensitive=data.sensitive.iloc[test_positions].reset_index(drop=True),
            )
        )
    return CrossValidation(folds, config.cv_folds, config.cv_repeats, len(data.X))
