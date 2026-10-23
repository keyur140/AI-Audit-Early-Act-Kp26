"""Dry-run cost estimates and the preregistered degrade order.

The estimate counts every LLM call each experiment will make, per model,
multiplies by the token assumptions in settings.TOKENS and the published
prices, and applies the Batch API discount where an experiment uses it. The
total is multiplied by a safety factor and compared with the cap in pounds.

If the estimate is over the cap, the degrade steps in settings.DEGRADE_STEPS
are applied one at a time, in order, until it fits. Each applied step is a
documented deviation. If even the last tier is over the cap, only the
Haiku-only fallback runs (J4, J3, J2 and J1 on Haiku).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import settings

N_ARTICLES = 7          # Articles 9 to 15
N_RISK_CASES = 10       # Keyur's risk cases


@dataclass
class Plan:
    """How many repeats and runs each experiment gets, per model."""

    models: tuple[str, ...]
    j1_wordings: tuple[str, ...]
    j1_repeats: dict[str, int]
    j5_extraction_runs: int
    j5_risk_runs: int
    applied_steps: list[str] = field(default_factory=list)
    haiku_only_fallback: bool = False

    def j1_runs(self, model: str) -> int:
        return len(self.j1_wordings) * self.j1_repeats[model]


def full_plan(models: tuple[str, ...] = settings.CLAUDE_MODELS) -> Plan:
    """The design as preregistered, before any degrade step."""
    return Plan(
        models=models,
        j1_wordings=settings.J1_WORDINGS,
        j1_repeats={m: settings.J1_REPEATS for m in models},
        j5_extraction_runs=settings.J5_EXTRACTION_RUNS,
        j5_risk_runs=settings.J5_RISK_RUNS,
    )


def call_counts(plan: Plan, model: str) -> dict[str, dict[str, int]]:
    """{experiment: {call type: number of calls}} for one model."""
    return {
        # J1 reuses the fixed v2 principles, so it makes only mapping calls.
        "J1": {"mapping_call": plan.j1_runs(model) * N_ARTICLES},
        "J5": {
            "extraction_call": plan.j5_extraction_runs * N_ARTICLES,
            "risk_call": plan.j5_risk_runs * N_RISK_CASES + 1,    # + the system description
            "principles_call": 1,
            "mapping_call": N_ARTICLES,                            # one run, final wording
        },
        # J2, J3 and J4 make no LLM calls (J2 builds its altered quotes by code).
    }


def price(model: str, batch: bool) -> tuple[float, float]:
    input_price, output_price = settings.PRICES_USD_PER_MTOK[model]
    factor = settings.BATCH_DISCOUNT if batch else 1.0
    return input_price * factor, output_price * factor


def estimate(plan: Plan) -> list[dict]:
    """One row per experiment and model: calls, tokens and estimated USD (before the safety factor)."""
    rows = []
    for model in plan.models:
        for experiment, calls in call_counts(plan, model).items():
            batch = experiment == "J1" and settings.J1_USES_BATCH_API and model.startswith("claude-")
            input_price, output_price = price(model, batch)
            n_calls = sum(calls.values())
            input_tokens = sum(n * settings.TOKENS[kind]["input"] for kind, n in calls.items())
            output_tokens = sum(n * settings.TOKENS[kind]["output"] for kind, n in calls.items())
            usd = input_tokens * input_price / 1e6 + output_tokens * output_price / 1e6
            rows.append({
                "experiment": experiment, "model": model, "calls": n_calls, "batch_api": batch,
                "input_tokens": input_tokens, "output_tokens": output_tokens, "usd": round(usd, 4),
            })
    return rows


def total_gbp(rows: list[dict]) -> float:
    """Total with the safety factor, in pounds."""
    usd = sum(row["usd"] for row in rows) * settings.ESTIMATE_SAFETY_FACTOR
    return usd * settings.GBP_PER_USD


def apply_step(plan: Plan, step: str, closest_paraphrases: tuple[str, str]) -> Plan:
    """A copy of the plan with one degrade step applied."""
    repeats = dict(plan.j1_repeats)
    wordings = plan.j1_wordings
    extraction_runs = plan.j5_extraction_runs
    if step == "opus_repeats_3_to_1" and "claude-opus-5-5" in repeats:
        repeats["claude-opus-5-5"] = 1
    elif step == "sonnet_repeats_3_to_2" and "claude-sonnet-5-5" in repeats:
        repeats["claude-sonnet-5-5"] = 2
    elif step == "j5_extraction_runs_3_to_2":
        extraction_runs = 2
    elif step == "drop_two_closest_paraphrases":
        wordings = tuple(w for w in wordings if w not in closest_paraphrases)
    return Plan(plan.models, wordings, repeats, extraction_runs, plan.j5_risk_runs,
                plan.applied_steps + [step])


def choose_plan(models: tuple[str, ...], closest_paraphrases: tuple[str, str]) -> tuple[Plan, list[dict]]:
    """Apply degrade steps in order until the estimate fits the cap.

    Returns (plan, its estimate rows). If even the last tier is over the cap,
    the plan becomes the Haiku-only fallback: J1 on Haiku only and no J5.
    """
    plan = full_plan(models)
    rows = estimate(plan)
    for step in settings.DEGRADE_STEPS:
        if total_gbp(rows) <= settings.COST_CAP_GBP:
            return plan, rows
        plan = apply_step(plan, step, closest_paraphrases)
        rows = estimate(plan)
    if total_gbp(rows) <= settings.COST_CAP_GBP:
        return plan, rows
    haiku = "claude-haiku-5-5"
    fallback = Plan((haiku,), settings.J1_WORDINGS, {haiku: settings.J1_REPEATS}, 0, 0,
                    plan.applied_steps + ["haiku_only_fallback"], haiku_only_fallback=True)
    rows = [row for row in estimate(fallback) if row["experiment"] == "J1"]
    return fallback, rows
