"""Model card generator and a completeness check for the card.

A model card is a short document describing a model: what it is, what data it
was trained and tested on, how well it performs, and its limits.

Every number in the card is copied by code from a CheckResult. Parts that only
a person can know (intended use, human oversight arrangements, the owner) come
from AuditConfig.model_card_info. If they are not supplied, the card shows a
clear placeholder and the completeness check returns needs_review.

The card is technical documentation produced by this prototype. It is not the
technical documentation a regulation may require, and it is not legal advice.
"""

from __future__ import annotations

from datetime import datetime, timezone

import sklearn

from .config import AuditConfig
from .data import AuditDataset
from .requirement_refs import DOCUMENTATION
from .result import FAIL, NEEDS_REVIEW, PASS, CheckResult

PLACEHOLDER = "TODO (human input needed)"

# Section headings the card must contain, in order.
REQUIRED_SECTIONS = (
    "Model details",
    "Intended use",
    "Out-of-scope use",
    "Training data",
    "Evaluation data",
    "Performance",
    "Fairness",
    "Robustness",
    "Explainability",
    "Record-keeping",
    "Human oversight",
    "Limitations",
)


def _fmt(value) -> str:
    """Format a number to three decimals, or "n/a" when there is none."""
    return "n/a" if value is None else f"{value:.3f}"


def _results_table(results: list[CheckResult], prefix: str, with_ci: bool = False) -> str:
    """Markdown table of the results whose check_id starts with `prefix`."""
    rows = [r for r in results if r.check_id.startswith(prefix)]
    if not rows:
        return "No results available.\n"

    header = "| Check id | Metric | Value |"
    divider = "|---|---|---|"
    if with_ci:
        header += " 95% interval |"
        divider += "---|"
    header += " Heuristic threshold | Status |"
    divider += "---|---|"

    lines = [header, divider]
    for r in rows:
        line = f"| {r.check_id} | {r.metric} | {_fmt(r.value)} |"
        if with_ci:
            low, high = r.evidence.get("ci_low"), r.evidence.get("ci_high")
            line += f" {_fmt(low)} to {_fmt(high)} |"
        line += f" {_fmt(r.threshold)} | {r.status} |"
        lines.append(line)
    return "\n".join(lines) + "\n"   # join glues the list items together with newlines


def build_model_card(
    model_name: str,
    model,
    model_version: str,
    train: AuditDataset,
    test: AuditDataset,
    results: list[CheckResult],
    config: AuditConfig,
) -> str:
    """Return the model card as Markdown text."""
    info = config.model_card_info
    classifier = model.named_steps["clf"] if hasattr(model, "named_steps") else model
    by_id = {r.check_id: r for r in results}   # lookup table: check id -> result

    parts = [f"# Model card: {model_name}\n"]
    parts.append(
        "Generated automatically by the audit runner. Numbers are copied from "
        "check results. Thresholds are configurable heuristics, not legal "
        "limits. This card is technical evidence, not legal advice.\n"
    )

    parts.append("## Model details\n")
    parts.append(
        f"- Name: {model_name}\n"
        f"- Version: {model_version}\n"
        f"- Model type: {type(classifier).__name__}\n"
        f"- Library: scikit-learn {sklearn.__version__}\n"
        f"- Card generated: {datetime.now(timezone.utc).date().isoformat()}\n"
        f"- Owner: {info.get('owner', PLACEHOLDER)}\n"
    )

    parts.append("## Intended use\n")
    parts.append(info.get("intended_use", PLACEHOLDER) + "\n")

    parts.append("## Out-of-scope use\n")
    parts.append(info.get("out_of_scope_use", PLACEHOLDER) + "\n")

    for heading, dataset in (("Training data", train), ("Evaluation data", test)):
        counts = dataset.y.astype(str).value_counts().to_dict()
        parts.append(f"## {heading}\n")
        parts.append(
            f"- Dataset: {dataset.name}\n"
            f"- Rows: {len(dataset.X)}\n"
            f"- Features: {dataset.X.shape[1]}\n"
            f"- Label counts: {counts}\n"
            f"- Favourable label: {dataset.positive_label}\n"
        )

    parts.append("## Performance\n")
    parts.append(_results_table(results, "ACC-", with_ci=True))

    parts.append("## Fairness\n")
    parts.append(
        "Sensitive attributes are derived from other columns (sex from "
        "personal_status, age group from age). See the limitations below.\n"
    )
    parts.append(_results_table(results, "FAIR-", with_ci=True))

    parts.append("## Robustness\n")
    parts.append(_results_table(results, "ROB-"))

    parts.append("## Explainability\n")
    explain = by_id.get("EXP-01")
    if explain is not None and explain.evidence.get("global_importance_share"):
        shares = explain.evidence["global_importance_share"]
        top = list(shares.items())[: config.shap_top_k]   # first k (already sorted largest first)
        parts.append(
            f"Most influential features by mean absolute SHAP value "
            f"(share of total, check EXP-01):\n"
        )
        parts.append(
            "\n".join(f"- {feature}: {_fmt(share)}" for feature, share in top) + "\n"
        )
        parts.append(
            f"Lowest rank correlation between reruns: {_fmt(explain.value)} "
            f"(status: {explain.status}).\n"
        )
    else:
        parts.append("No SHAP results available.\n")

    parts.append("## Record-keeping\n")
    parts.append(_results_table(results, "LOG-"))

    parts.append("## Human oversight\n")
    parts.append(info.get("human_oversight", PLACEHOLDER) + "\n")

    parts.append("## Limitations\n")
    parts.append(
        f"- The evaluation set has {len(test.X)} rows, so all figures carry wide "
        "uncertainty.\n"
        "- Sex is derived from personal_status, which mixes sex with marital "
        "status; results by sex are indicative only.\n"
        "- Robustness tests use simple synthetic disturbances, not adversarial "
        "attacks.\n"
        "- SHAP values describe the model's behaviour, not real-world causes.\n"
        "- A pass against a heuristic threshold is not evidence of legal "
        "compliance.\n"
    )

    return "\n".join(parts)


def _section_body(card_text: str, heading: str) -> str | None:
    """Text between `## heading` and the next `## ` heading. None if absent."""
    marker = f"## {heading}\n"
    start = card_text.find(marker)   # -1 when not found
    if start == -1:
        return None
    start += len(marker)
    end = card_text.find("\n## ", start)
    return card_text[start:] if end == -1 else card_text[start:end]


def check_model_card(card_text: str, config: AuditConfig) -> CheckResult:
    """Share of required sections that are present and fully filled in.

    Status:
        fail          a required section is missing or empty
        needs_review  all sections exist but some still hold the placeholder
        pass          every section is filled in
    """
    missing = []
    need_human_input = []
    for heading in REQUIRED_SECTIONS:
        body = _section_body(card_text, heading)
        if body is None or not body.strip():
            missing.append(heading)
        elif PLACEHOLDER in body:
            need_human_input.append(heading)

    n_complete = len(REQUIRED_SECTIONS) - len(missing) - len(need_human_input)
    value = n_complete / len(REQUIRED_SECTIONS)

    if missing:
        status = FAIL
    elif need_human_input:
        status = NEEDS_REVIEW
    else:
        status = PASS

    return CheckResult(
        check_id="DOC-01",
        requirement_ref=DOCUMENTATION,
        name="Model card completeness",
        metric="complete_section_fraction",
        value=value,
        threshold=1.0,
        status=status,
        evidence={
            "required_sections": list(REQUIRED_SECTIONS),
            "missing_sections": missing,
            "sections_needing_human_input": need_human_input,
        },
        notes=(
            "Checks that each section exists and has no placeholder. It does "
            "not judge whether the content is accurate or sufficient; that "
            "needs human review."
        ),
    )
