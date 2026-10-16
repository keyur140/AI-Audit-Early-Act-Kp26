"""The CheckResult type: one record per technical check.

Every check in this package returns exactly one CheckResult, so the report
generator and the evaluation code can treat all checks the same way.

A finding here is technical evidence about a model or dataset. It is not a
legal conclusion about compliance with any regulation.
"""

# `from __future__ import annotations` lets type hints refer to classes that are
# defined later in the file. It has no effect at run time.
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Any

# The only allowed values for CheckResult.status.
# A tuple (round brackets) is an immutable list.
PASS = "pass"
FAIL = "fail"
NEEDS_REVIEW = "needs_review"
VALID_STATUSES = (PASS, FAIL, NEEDS_REVIEW)


# @dataclass generates the constructor, equals and toString for us from the
# field list below. It is the closest Python equivalent of a Java record.
@dataclass
class CheckResult:
    """The outcome of one technical check.

    Attributes:
        check_id: Stable identifier, for example "FAIR-02-sex". Reports cite this id.
        requirement_ref: The requirement this check gives evidence for,
            for example "EU AI Act Art. 10". See requirement_refs.py.
        name: Short human-readable title.
        metric: Name of the number that was measured.
        value: The measured number. None if it could not be computed.
        threshold: The heuristic limit the value was compared with. None if no
            limit applies. Thresholds are configurable heuristics, not legal limits.
        status: "pass", "fail" or "needs_review".
        evidence: Supporting numbers (group tables, counts, confidence intervals).
            Must contain only JSON-friendly types.
        notes: Plain-language explanation, limitations and caveats.
    """

    check_id: str
    requirement_ref: str
    name: str
    metric: str
    value: float | None        # `float | None` means "a float or None" (None is Python's null)
    threshold: float | None
    status: str
    # A mutable default (like a dict) must be created per instance with
    # default_factory. Writing `evidence: dict = {}` would share ONE dict
    # between all instances, which is a classic Python bug.
    evidence: dict[str, Any] = field(default_factory=dict)
    notes: str = ""

    def __post_init__(self) -> None:
        """Runs automatically after the generated constructor. Used for validation."""
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"status must be one of {VALID_STATUSES}, got {self.status!r}"
            )
        # Convert numpy numbers and similar into plain Python types, so that
        # json.dump works without a custom encoder.
        self.value = to_jsonable(self.value)
        self.threshold = to_jsonable(self.threshold)
        self.evidence = to_jsonable(self.evidence)

    def to_dict(self) -> dict[str, Any]:
        """Return the result as a plain dict, ready for json.dump."""
        return asdict(self)


def to_jsonable(obj: Any) -> Any:
    """Recursively convert `obj` into types the json module can write.

    numpy and pandas use their own number types (numpy.float64 and so on).
    They all provide .item(), which returns the plain Python equivalent.
    NaN becomes None because NaN is not valid JSON.
    """
    if isinstance(obj, dict):
        # Dict comprehension: builds a new dict in one expression.
        return {str(key): to_jsonable(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(item) for item in obj]
    if hasattr(obj, "item") and not isinstance(obj, (str, bytes)):
        obj = obj.item()
    if isinstance(obj, float) and math.isnan(obj):
        return None
    return obj


def status_from_interval(
    ci_low: float, ci_high: float, threshold: float, higher_is_better: bool
) -> str:
    """Status from a confidence interval instead of a single value.

    fail          the WHOLE interval is on the wrong side of the threshold
    pass          the whole interval is on the right side (or touches it)
    needs_review  the interval crosses the threshold, so the data cannot
                  tell which side the true value is on

    The threshold is a configurable heuristic, not a legal limit.
    """
    if higher_is_better:
        if ci_high < threshold:
            return FAIL
        return PASS if ci_low >= threshold else NEEDS_REVIEW
    if ci_low > threshold:
        return FAIL
    return PASS if ci_high <= threshold else NEEDS_REVIEW


def status_from_threshold(
    value: float, threshold: float, higher_is_better: bool
) -> str:
    """Compare a measured value with a heuristic threshold.

    Args:
        value: The measured number.
        threshold: The heuristic limit (a configurable value, not a legal limit).
        higher_is_better: True when the value should be at least the threshold
            (for example macro F1), False when it should be at most the
            threshold (for example a fairness difference).
    """
    if higher_is_better:
        return PASS if value >= threshold else FAIL
    return PASS if value <= threshold else FAIL
