"""Every Phase J setting, fixed before any run (preregistration version 1).

docs/preregistration_phase_j.md states the same values in words, and
tests/test_phase_j_prereg.py checks that the two agree. Changing a value
after a result has been seen is not allowed: it becomes preregistration
version 2 (PREREG_VERSION below), and both versions are reported.

All thresholds are configurable heuristics, not legal limits.
"""

from __future__ import annotations

from pathlib import Path

PREREG_VERSION = 1
PREREG_DATE = "2026-10-23"
# Amendment 1.1 (2026-10-23, before any Phase J LLM run): OpenRouter models added once Keyur set OPENROUTER_API_KEY.
PREREG_AMENDMENT = "1.1"

# --- Paths: Phase J writes only under these four folders ------------------------
RESULTS_DIR = Path("results") / "phase_j"
REPORTS_DIR = Path("reports") / "phase_j"
DOCS_DIR = Path("docs") / "phase_j"
DATA_DIR = Path("data") / "phase_j"
CACHE_DIR = RESULTS_DIR / "llm_cache"          # one file per hashed LLM response
CALL_LOG_DIR = RESULTS_DIR / "llm_calls"       # one JSONL log per experiment

SEED = 20261023                                 # every random step in Phase J

# --- Models ---------------------------------------------------------------------
CLAUDE_MODELS = ("claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5")
REFERENCE_MODEL = "claude-opus-5-5"             # the v2 model; "within 10% of the Opus mean"
EFFORT = "medium"                               # as in v2
MAX_TOKENS = 16000                              # as in v2
# Other providers are used only if their key variable NAME is set in the
# environment. Each entry: provider -> (environment variable, models).
# No other-provider model is named at preregistration; adding one before any
# run is an amendment (version 1.1), recorded in the research log.
OTHER_PROVIDERS = {
    "openrouter": ("OPENROUTER_API_KEY", (
        "meta-llama/llama-3.3-70b-instruct",
        "deepseek/deepseek-v3.2",
        "openai/gpt-5-mini",
    )),
}
# Models whose API does not accept `temperature` (OpenRouter supported_parameters, read 2026-10-23).
NO_TEMPERATURE = ("openai/gpt-5-mini",)
OPENROUTER_CAP_USD = 5.50      # hard cap on OpenRouter spend (the key's credit limit is 6 USD)
OPENROUTER_PRICE_SOURCE = "https://openrouter.ai/api/v1/models (read 2026-10-23 with Keyur's key)"
# Current Claude models do not accept `temperature`, so they run with default
# sampling. For a provider whose API accepts it, temperature is set to this.
TEMPERATURE_WHERE_SUPPORTED = 0.0

# --- Cost control ---------------------------------------------------------------
COST_CAP_GBP = 20.0
GBP_PER_USD = 0.77     # conservative: top of the 52-week range (0.722 to 0.769) in the source below
GBP_RATE_SOURCE = (
    "pluang.com USD/GBP converter, 22 July 2026: mid-market 0.7467, 52-week range 0.722 to 0.769 "
    "(no dated October 2026 rate was found; 0.77 is used so the cap is not underestimated)"
)
# Published list prices, USD per million tokens (input, output).
PRICES_USD_PER_MTOK = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),     # prompts up to 100,000 tokens
    # OpenRouter list prices (amendment 1.1, OPENROUTER_PRICE_SOURCE)
    "openrouter/meta-llama/llama-3.3-70b-instruct": (0.10, 0.32),
    "openrouter/deepseek/deepseek-v3.2": (0.28, 0.42),
    "openrouter/openai/gpt-5-mini": (0.25, 2.00),
}
BATCH_DISCOUNT = 0.5                      # Message Batches API: 50% off input and output
PRICE_SOURCE = "https://platform.claude.com/docs/en/about-claude/pricing (read 2026-10-23)"
ESTIMATE_SAFETY_FACTOR = 1.15             # estimates are multiplied by this before comparing with the cap
J1_USES_BATCH_API = True                  # J1 is sent as message batches; J5 calls are synchronous

# Token assumptions for the dry run, from the v2 usage logs (results/*.usage.json).
TOKENS = {
    # per EU article mapping call: mean input of the v2 Opus run; output = the larger of the
    # Haiku and Opus means, so the estimate errs high
    "mapping_call": {"input": 19_166, "output": 6_000},
    "principles_call": {"input": 8_010, "output": 1_500},
    # per extraction call (one per article): input from the article passages, output generous
    "extraction_call": {"input": 4_500, "output": 4_000},
    # per risk classification call: means of the 2026-10-23 risk run
    "risk_call": {"input": 3_757, "output": 600},
}

# Degrade order if the estimate exceeds the cap, applied automatically.
DEGRADE_STEPS = (
    "opus_repeats_3_to_1",
    "sonnet_repeats_3_to_2",
    "j5_extraction_runs_3_to_2",
    "drop_two_closest_paraphrases",
)

# --- J1: EU-UK mapping reliability ---------------------------------------------
J1_REPEATS = 3
J1_WORDINGS = ("W0_reference", "W1_plain", "W2_questions", "W3_terse", "W4_choose_when", "W5_formal")
J1_FINAL_WORDING = "W0_reference"         # the wording J5 uses
BOOTSTRAP_RESAMPLES = 2000                # bootstrap over requirements, for 95% intervals
EMBEDDING_BASELINE_QUANTILES = (1 / 3, 2 / 3)   # similarity tertiles -> no_counterpart / differ / align

# --- J1b: aggregation ----------------------------------------------------------
J1B_ABSTAIN_THRESHOLDS = (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
J1B_MIN_COVERAGE = 0.8                    # tau is chosen on half A as the highest-proxy tau with coverage >= this
HUMAN_LABELS_FILE = DATA_DIR / "eu_uk_pairs_human_labels.csv"

# --- J2: quote verifier --------------------------------------------------------
J2_CUTOFFS = (10, 20, 30)                 # MIN_QUOTE_CHARS values tested (letters and digits)
J2_SHORTENED_LENGTHS = (8, 15, 25, 40)    # target lengths of honestly shortened quotes

# --- J3: second dataset --------------------------------------------------------
J3_DATASET = "UCI Default of Credit Card Clients (OpenML data_id 42477)"
J3_OPENML_ID = 42477
J3_FAULT_SEEDS = 3
J3_BIAS_SEVERITIES = (0.5, 0.9)
J3_NOISE_SEVERITY = 0.3
J3_LEAK_NOISE_SD = 0.5                    # leaky feature = (label is unfavourable) + N(0, 0.5)
J3_FAULT_N_BOOTSTRAP = 200                # as in the v2 seeded-fault runs; affects intervals only

# --- J4: status rules ----------------------------------------------------------
J4_SIZES = (100, 200, 500, 1000)
J4_REPEATS = 20
J4_BOOTSTRAP = 500
J4_V3_FAIL_PROBABILITY = 0.90             # v3: fail if P(beyond threshold) >= this
J4_V3_PASS_PROBABILITY = 0.10             # v3: pass if P(beyond threshold) <= this
J4_MIN_GROUP_SIZE = 30                    # adequacy gate (the v2 min_group_size)
J4_SCENARIOS = (
    ("clean", 0.0),
    ("biased_sample", 0.5),
    ("biased_sample", 0.9),
    ("degraded_accuracy", 0.3),
    ("flipped_labels", 0.5),
)
J4_TAIWAN_EVAL_POOL = 3000                # evaluation subsamples are drawn from this part of the test set
# the rest of the 6000-row test set is the reference pool that defines the truth

# --- J5: multi-LLM pipeline ----------------------------------------------------
J5_EXTRACTION_RUNS = 3
J5_RISK_RUNS = 3
# "Report-ready" criteria (heuristics):
READY_MAX_HALLUCINATION = 0.0
READY_MAX_COUNT_DEVIATION = 0.10          # extraction count within 10% of the Opus mean
READY_MIN_STABILITY = 0.8                 # modal-label share per pair ...
READY_MIN_SHARE_STABLE = 0.7              # ... on at least 70% of pairs

# --- Labelling sample for Keyur ------------------------------------------------
LABEL_SAMPLE_SIZE = 42                    # 6 per article, Articles 9 to 15
LABEL_SECOND_ANNOTATOR = 20               # pairs a second person may label
