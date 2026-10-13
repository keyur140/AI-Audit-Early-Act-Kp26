"""Settings for the audit runner, all in one place.

IMPORTANT: every threshold below is a configurable heuristic chosen for this
project. None of them is a legal limit, and none comes from the text of the
EU AI Act or any UK guidance. Passing a threshold does not show compliance and
failing one does not show a breach. Change them to suit the system under audit
and report the values you used.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AuditConfig:
    """All tunable settings. Create with AuditConfig() for the defaults, or
    override single values by name: AuditConfig(min_selection_rate_ratio=0.9).
    """

    # --- Reproducibility ---
    random_state: int = 42          # seed for every random step
    test_size: float = 0.2          # must match notebook 01 to reproduce its split

    # --- Sensitive attributes ---
    # Applicants aged <= this value form the younger group. 25 is a split often
    # used with German Credit in the fairness literature; it is a convention.
    age_threshold: int = 25

    # --- Data quality (heuristics, not legal limits) ---
    max_missing_fraction: float = 0.05      # worst column may have at most 5% missing
    max_duplicate_fraction: float = 0.01    # at most 1% fully duplicated rows
    min_minority_class_fraction: float = 0.20   # smaller class should be at least 20%
    min_group_fraction: float = 0.10        # each sensitive group should be at least 10%

    # --- Accuracy (heuristics, not legal limits) ---
    n_bootstrap: int = 1000                 # bootstrap resamples for confidence intervals
    confidence_level: float = 0.95
    # Minimum acceptable score per metric. field(default_factory=...) gives each
    # config object its own dict (see the note in result.py).
    min_performance: dict[str, float] = field(
        default_factory=lambda: {
            "accuracy": 0.70,
            "macro_f1": 0.60,
            "recall_negative_class": 0.50,
        }
    )

    # --- Fairness (heuristics, not legal limits) ---
    # 0.8 echoes the "four-fifths" rule of thumb from US employment guidance.
    # It is used here only as a screening heuristic.
    min_selection_rate_ratio: float = 0.80
    max_demographic_parity_difference: float = 0.10
    max_equalised_odds_difference: float = 0.10
    # Below this many rows in a group, rates are too noisy to judge, so the
    # check returns "needs_review" instead of pass or fail.
    min_group_size: int = 30
