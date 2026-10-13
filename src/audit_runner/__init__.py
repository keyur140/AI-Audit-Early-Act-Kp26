"""Technical checks for auditing a machine-learning model.

A folder becomes an importable Python package when it contains an __init__.py
file. The imports below let callers write `from audit_runner import CheckResult`
instead of the longer `from audit_runner.result import CheckResult`.
"""

from .config import AuditConfig
from .data import AuditDataset, derive_sensitive_features, load_audit_datasets
from .result import FAIL, NEEDS_REVIEW, PASS, CheckResult

__all__ = [
    "AuditConfig",
    "AuditDataset",
    "CheckResult",
    "FAIL",
    "NEEDS_REVIEW",
    "PASS",
    "derive_sensitive_features",
    "load_audit_datasets",
]
