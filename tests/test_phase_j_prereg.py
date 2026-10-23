"""The preregistration document and src/phase_j/settings.py must state the same design."""

from pathlib import Path

from phase_j import costs, settings, wordings

PREREG = Path(__file__).resolve().parents[1] / "docs" / "preregistration_phase_j.md"


def text() -> str:
    return PREREG.read_text(encoding="utf-8")


def test_models_and_core_settings_are_stated():
    doc = text()
    for model in settings.CLAUDE_MODELS:
        assert f"`{model}`" in doc
    assert f"Version {settings.PREREG_VERSION}, {settings.PREREG_DATE}" in doc
    assert f"Seed for every random step: {settings.SEED}" in doc
    assert f"{settings.COST_CAP_GBP:.0f} GBP" in doc
    assert f"{settings.GBP_PER_USD} GBP per USD" in doc
    assert f"safety factor of {settings.ESTIMATE_SAFETY_FACTOR}" in doc


def test_prices_and_token_assumptions_are_stated():
    doc = text()
    assert "Opus 5.5 4.00 / 20.00" in doc
    assert "Sonnet 5.5 2.00 / 10.00" in doc
    assert "Haiku 5.5 0.10 / 0.50" in doc
    for kind, tokens in settings.TOKENS.items():
        assert f"| {tokens['input']} | {tokens['output']} |" in doc, kind


def test_rule_cutoffs_and_sizes_are_stated():
    doc = text()
    assert f"p >= {settings.J4_V3_FAIL_PROBABILITY:.2f}" in doc
    assert f"p <= {settings.J4_V3_PASS_PROBABILITY:.2f}" in doc
    assert "100, 200, 500 and 1000 rows" in doc
    assert f"{settings.J4_REPEATS} repeats per size" in doc
    assert f"{settings.J4_BOOTSTRAP} resamples" in doc
    assert "cut-offs of 10, 20 and 30" in doc


def test_every_wording_block_and_hash_is_frozen_in_the_document():
    doc = text()
    for wording in settings.J1_WORDINGS:
        assert wordings.label_block(wording) in doc, wording
        assert f"| {wording} | `{wordings.wording_hash(wording)}` |" in doc


def test_paraphrases_change_only_the_label_block():
    reference = wordings.prompt_for("W0_reference")
    block = wordings.label_block("W0_reference")
    for wording in settings.J1_WORDINGS[1:]:
        prompt = wordings.prompt_for(wording)
        assert prompt != reference
        assert prompt.replace(wordings.label_block(wording), block) == reference


def test_preregistered_cost_figures_match_the_cost_model():
    doc = text()
    full = costs.total_gbp(costs.estimate(costs.full_plan()))
    plan, rows = costs.choose_plan(settings.CLAUDE_MODELS, ("W1_plain", "W3_terse"))
    assert f"estimated at {full:.2f} GBP" in doc
    assert plan.applied_steps == ["opus_repeats_3_to_1"]
    assert f"estimate of {costs.total_gbp(rows):.2f} GBP" in doc


def test_amendment_1_1_names_the_openrouter_models_and_estimates():
    doc = text()
    assert "## Amendment 1.1" in doc
    models = tuple(f"openrouter/{m}" for m in settings.OTHER_PROVIDERS["openrouter"][1])
    rows = costs.estimate(costs.full_plan(models))
    for model in models:
        usd = sum(r["usd"] for r in rows if r["model"] == model) * settings.ESTIMATE_SAFETY_FACTOR
        assert f"| `{model}` |" in doc and f"| {usd:.2f} |" in doc
    assert f"{settings.OPENROUTER_CAP_USD:.2f} USD" in doc
