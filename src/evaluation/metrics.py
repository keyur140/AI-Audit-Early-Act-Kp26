"""Small, dependency-light metric functions used by the evaluation.

Each function takes plain lists and returns plain numbers, so they are easy to
test by hand.
"""

from __future__ import annotations

from collections import Counter
from math import sqrt
from statistics import mean, pstdev


def hit_at_k(retrieved: list[str], expected: list[str], k: int) -> bool:
    """True if at least one expected id is among the first k retrieved ids."""
    return any(item in expected for item in retrieved[:k])


def recall_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    """Share of the expected ids that appear among the first k retrieved ids."""
    if not expected:
        return 0.0
    found = sum(1 for item in expected if item in retrieved[:k])
    return found / len(expected)


def reciprocal_rank(retrieved: list[str], expected: list[str]) -> float:
    """1 / rank of the first expected id (1.0 if it is first, 0.0 if absent)."""
    for position, item in enumerate(retrieved, start=1):
        if item in expected:
            return 1.0 / position
    return 0.0


def rate(flags: list[bool]) -> float:
    """Share of True values. Used for detection and false-alarm rates."""
    return sum(flags) / len(flags) if flags else 0.0


def accuracy(predicted: list[str], expected: list[str]) -> float:
    """Share of positions where the two lists agree."""
    if not expected:
        return 0.0
    return sum(p == e for p, e in zip(predicted, expected)) / len(expected)


def cohen_kappa(first: list[str], second: list[str]) -> float:
    """Agreement between two raters, corrected for agreement expected by chance.

    1.0 = perfect agreement, 0.0 = no better than chance, below 0 = worse.
    Returns 1.0 when both raters give the same single label to everything.
    """
    if len(first) != len(second) or not first:
        raise ValueError("Both lists must be non-empty and the same length.")
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second)) / n
    first_counts, second_counts = Counter(first), Counter(second)
    labels = set(first_counts) | set(second_counts)      # | is set union
    expected = sum((first_counts[label] / n) * (second_counts[label] / n) for label in labels)
    if expected == 1.0:
        return 1.0
    return (observed - expected) / (1.0 - expected)


def summarise(values: list[float]) -> dict[str, float]:
    """Mean, standard deviation, minimum and maximum of repeated measurements."""
    return {
        "n": len(values),
        "mean": mean(values),
        "std": pstdev(values) if len(values) > 1 else 0.0,
        "min": min(values),
        "max": max(values),
    }


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion (better than the plain formula for small n).

    Used for precision estimated from a labelled sample.
    """
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))
