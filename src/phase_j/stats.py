"""Statistics used by the Phase J analyses (plain numpy; no extra libraries).

    krippendorff_alpha_nominal   agreement among many raters, missing values allowed
    modal_share                  share of a set of labels that equal the most common one
    bootstrap_ci                 95% percentile interval of a statistic over resampled units
    wilson_interval              (re-exported) interval for a proportion
"""

from __future__ import annotations

from collections import Counter
from typing import Callable, Sequence

import numpy as np

from evaluation.metrics import cohen_kappa, wilson_interval  # noqa: F401  (re-exported)


def modal_share(labels: Sequence) -> float:
    """Share of labels equal to the most common one (1.0 when all agree). Missing labels are ignored."""
    present = [x for x in labels if x is not None]
    if not present:
        return float("nan")
    return Counter(present).most_common(1)[0][1] / len(present)


def modal_label(labels: Sequence):
    """The most common label; ties go to the label seen first, so the result is deterministic."""
    present = [x for x in labels if x is not None]
    if not present:
        return None
    counts = Counter(present)
    best = max(counts.values())
    return next(x for x in present if counts[x] == best)


def krippendorff_alpha_nominal(units: Sequence[Sequence]) -> float:
    """Krippendorff's alpha for nominal data.

    `units` holds one list per unit (here: per requirement) of the labels the
    raters gave it (here: one per run); None marks a missing label. Units with
    fewer than two labels are ignored, as the method requires.

    alpha = 1 - D_observed / D_expected, from the coincidence matrix
    (Krippendorff 2011, "Computing Krippendorff's alpha-reliability").
    """
    coincidence: Counter = Counter()
    for labels in units:
        present = [x for x in labels if x is not None]
        m = len(present)
        if m < 2:
            continue
        counts = Counter(present)
        for c in counts:
            for k in counts:
                pairs = counts[c] * (counts[k] - (1 if c == k else 0))
                if pairs:
                    coincidence[(c, k)] += pairs / (m - 1)
    n_total = sum(coincidence.values())
    if n_total == 0:
        return float("nan")
    marginals: Counter = Counter()
    for (c, _), value in coincidence.items():
        marginals[c] += value
    observed = sum(v for (c, k), v in coincidence.items() if c != k)
    expected = sum(marginals[c] * marginals[k] for c in marginals for k in marginals if c != k) / (n_total - 1)
    if expected == 0:
        return 1.0 if observed == 0 else float("nan")
    return 1.0 - observed / expected


def bootstrap_ci(
    units: Sequence, statistic: Callable[[list], float], n_resamples: int, seed: int
) -> tuple[float, float]:
    """95% percentile interval of statistic(resampled units)."""
    rng = np.random.default_rng(seed)
    units = list(units)
    values = []
    for _ in range(n_resamples):
        picks = rng.integers(0, len(units), size=len(units))
        value = statistic([units[i] for i in picks])
        if value == value:   # skip NaN (NaN is the only value not equal to itself)
            values.append(value)
    if not values:
        return float("nan"), float("nan")
    low, high = np.percentile(values, [2.5, 97.5])
    return float(low), float(high)
