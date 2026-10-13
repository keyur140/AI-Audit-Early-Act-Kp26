"""The individual checks. Each check is one function that returns one CheckResult."""

from .accuracy import check_accuracy
from .data_quality import (
    check_class_balance,
    check_duplicates,
    check_group_representation,
    check_missing_values,
)
from .explainability import check_explainability, shap_values_by_feature
from .fairness import (
    check_demographic_parity_difference,
    check_equalised_odds_difference,
    check_selection_rate_ratio,
    group_metrics,
)
from .record_keeping import check_log_completeness
from .robustness import check_missing_value_robustness, check_noise_robustness

# __all__ lists the public names of this package (what `from checks import *` exports).
__all__ = [
    "check_accuracy",
    "check_class_balance",
    "check_demographic_parity_difference",
    "check_duplicates",
    "check_equalised_odds_difference",
    "check_explainability",
    "check_group_representation",
    "check_log_completeness",
    "check_missing_value_robustness",
    "check_missing_values",
    "check_noise_robustness",
    "check_selection_rate_ratio",
    "group_metrics",
    "shap_values_by_feature",
]
