"""The four status rules compared in J4 (preregistration version 1).

    v1   point estimate: the value against the threshold
    v2   whole interval: fail only if the whole interval is on the wrong side
    v2g  v2 plus the deployed small-group rule (what the v2 pipeline applies)
    v3   actionability style: p = share of bootstrap replicates beyond the
         threshold; fail if p >= 0.90, pass if p <= 0.10, otherwise
         needs_review; needs_review if a relevant group is below 30 rows

Thresholds are configurable heuristics, not legal limits.
"""

from __future__ import annotations

import math

import numpy as np

from audit_runner.result import FAIL, NEEDS_REVIEW, PASS, status_from_interval, status_from_threshold

from . import settings

RULES = ("v1", "v2", "v2g", "v3")


def _missing(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def rule_v1(value, threshold, higher_is_better) -> str:
    if _missing(value):
        return NEEDS_REVIEW
    return status_from_threshold(value, threshold, higher_is_better)


def rule_v2(ci_low, ci_high, threshold, higher_is_better) -> str:
    if _missing(ci_low) or _missing(ci_high):
        return NEEDS_REVIEW
    return status_from_interval(ci_low, ci_high, threshold, higher_is_better)


def rule_v2g(ci_low, ci_high, threshold, higher_is_better, smallest_group) -> str:
    if smallest_group is not None and smallest_group < settings.J4_MIN_GROUP_SIZE:
        return NEEDS_REVIEW
    return rule_v2(ci_low, ci_high, threshold, higher_is_better)


def probability_beyond(replicates, threshold, higher_is_better) -> float:
    """Share of the (non-missing) bootstrap replicates on the wrong side of the threshold."""
    values = np.asarray(replicates, dtype=float)
    values = values[~np.isnan(values)]
    if values.size == 0:
        return float("nan")
    beyond = values < threshold if higher_is_better else values > threshold
    return float(beyond.mean())


def rule_v3(replicates, threshold, higher_is_better, smallest_group) -> str:
    if smallest_group is not None and smallest_group < settings.J4_MIN_GROUP_SIZE:
        return NEEDS_REVIEW
    p = probability_beyond(replicates, threshold, higher_is_better)
    if math.isnan(p):
        return NEEDS_REVIEW
    if p >= settings.J4_V3_FAIL_PROBABILITY:
        return FAIL
    if p <= settings.J4_V3_PASS_PROBABILITY:
        return PASS
    return NEEDS_REVIEW


def all_rules(value, replicates, threshold, higher_is_better, smallest_group=None) -> dict[str, str]:
    """Status under every rule, with a 95% percentile interval from the replicates."""
    values = np.asarray(replicates, dtype=float)
    values = values[~np.isnan(values)]
    if values.size:
        ci_low, ci_high = np.percentile(values, [2.5, 97.5])
    else:
        ci_low = ci_high = float("nan")
    return {
        "v1": rule_v1(value, threshold, higher_is_better),
        "v2": rule_v2(ci_low, ci_high, threshold, higher_is_better),
        "v2g": rule_v2g(ci_low, ci_high, threshold, higher_is_better, smallest_group),
        "v3": rule_v3(values, threshold, higher_is_better, smallest_group),
    }
