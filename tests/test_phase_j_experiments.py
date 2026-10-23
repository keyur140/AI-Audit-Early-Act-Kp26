"""Phase J: J1, J1b, J5 report, labelling sample, costs, tables and conclusion.

All LLM steps use fake clients; nothing calls an API, and nothing reads or
writes Keyur's gold labels (data/gold/).
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from phase_j import costs, settings

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Synthetic J1 labels: model B always says "differ"; model A varies by wording
# ---------------------------------------------------------------------------

def synthetic_labels() -> pd.DataFrame:
    rows = []
    for i in range(12):
        rid = f"REQ-9-{i:02d}"
        for model in ("model_a", "model_b"):
            for wording in ("W0_reference", "W1_plain", "W2_questions"):
                for repeat in (1, 2, 3):
                    if model == "model_b":
                        label = "differ"
                    else:
                        label = "align" if wording == "W0_reference" else ("no_counterpart" if i % 2 else "differ")
                    rows.append({"model": model, "wording": wording, "repeat": repeat, "article": "9",
                                 "requirement_id": rid, "label": label, "grounded": True, "align_flag": False,
                                 "weak_differ_flag": False, "similarity": 0.3 + 0.05 * i})
    return pd.DataFrame(rows)


def test_j1_analysis_on_synthetic_labels():
    from phase_j import j1_analysis as a

    df = synthetic_labels()
    cells = a.stability_by_cell(df)
    assert (cells["mean_modal_share"] == 1.0).all() and (cells["flip_rate"] == 0.0).all()
    split = a.disagreement_split(df, n_resamples=50).set_index("quantity")["estimate"]
    assert split["disagreement repeat_only"] == 0.0           # repeats never differ
    assert split["disagreement wording_only"] > 0.0           # model A changes with wording
    assert split["disagreement model_only"] > 0.0
    alphas = a.alphas(df).set_index("scope")["alpha"]
    assert alphas["within model model_b"] != alphas["within model model_b"] or alphas["within model model_b"] == 1.0
    stability = a.model_stability(df).set_index("model")["share_pairs_stable_0_8"]
    assert stability["model_b"] == 1.0 and stability["model_a"] < 0.8
    baseline = a.baseline_labels(df)
    assert set(baseline.unique()) <= {"align", "differ", "no_counterpart"}


def test_j1b_aggregation_and_human_accuracy(tmp_path):
    from phase_j import j1_analysis as a

    df = synthetic_labels()
    tables = a.aggregates(df)
    assert (tables["majority_of_3"]["model_b"] == "differ").all()
    curve = a.abstain_curve(df)
    assert set(curve["tau"]) == set(settings.J1B_ABSTAIN_THRESHOLDS)
    assert a.choose_tau(df)["model"].tolist() == ["model_a", "model_b"]
    labels = tmp_path / "labels.csv"
    assert a.read_human_labels(labels) is None                 # absent file: no accuracy columns
    pd.DataFrame({"pair_id": ["REQ-9-00"], "human_label": [""], "annotator": ["k"]}).to_csv(labels, index=False)
    assert a.read_human_labels(labels) is None                 # empty labels: still nothing
    pd.DataFrame({"pair_id": ["REQ-9-00", "REQ-9-01"], "human_label": ["differ", "Differ"],
                  "annotator": ["k", "k"]}).to_csv(labels, index=False)
    human = a.read_human_labels(labels)
    accuracy = a.human_accuracy(df, human)
    row = accuracy[(accuracy["aggregate"] == "majority_of_3") & (accuracy["model"] == "model_b")].iloc[0]
    assert row["accuracy"] == 1.0 and row["n"] == 2


# ---------------------------------------------------------------------------
# J1 fetching with a fake client
# ---------------------------------------------------------------------------

class FakeMapper:
    model = "claude-haiku-5-5"
    sampling = "default"

    def __init__(self):
        self.usage_log, self.last_raw, self.calls = [], None, 0

    def complete_json(self, system, user, schema):
        self.calls += 1
        self.usage_log.append({"model": self.model, "input_tokens": 100, "output_tokens": 10, "stop_reason": "end_turn"})
        return {"mappings": [{"requirement_id": "REQ-9-01", "label": "no_counterpart", "principle_ids": [],
                              "uk_chunk_ids": [], "uk_quote": "", "explanation": "Nothing shown sets it."}]}


def tiny_inputs():
    from phase_j.j1_mapping import ArticleInput
    from regulation_mapper.chunk import Chunk
    from regulation_mapper.extract import Requirement

    requirement = Requirement("REQ-9-01", "Keep a risk register.", "eu_ai_act", "EU", "9", ["1"],
                              ["eu_ai_act:art_9:par_1"], "A risk management system shall be established",
                              "human", "a process", True)
    uk = Chunk(chunk_id="ico:c1", source="ico_ai_guidance", jurisdiction="UK", section_type="section",
               article="x", paragraph="", title="t", text="Some guidance text.")
    return [ArticleInput("9", [requirement], [], [uk], {"REQ-9-01": ["ico:c1"]}, {"REQ-9-01": 0.4})]


def test_j1_fetch_then_labels_from_cache(tmp_path):
    from phase_j import j1_mapping as j1
    from phase_j.llm_layer import CallStore, SpendLedger

    plan = costs.Plan(("claude-haiku-5-5",), ("W0_reference", "W1_plain"), {"claude-haiku-5-5": 2}, 1, 1)
    store, ledger = CallStore(tmp_path / "c", tmp_path / "l"), SpendLedger(tmp_path / "s.json")
    inputs = tiny_inputs()
    assert len(j1.missing_requests(plan, "claude-haiku-5-5", inputs, store, ledger)) == 4
    fake = FakeMapper()
    j1.fetch(plan, inputs, store, ledger, use_batch=False, make_inner=lambda: fake)
    assert fake.calls == 4
    assert j1.missing_requests(plan, "claude-haiku-5-5", inputs, store, ledger) == []
    table = j1.labels_table(plan, inputs, store, ledger)
    assert len(table) == 4 and set(table["label"]) == {"no_counterpart"}
    j1.fetch(plan, inputs, store, ledger, use_batch=False, make_inner=lambda: fake)
    assert fake.calls == 4                                     # a rerun makes no new call


def test_repeat_counting_client_numbers_identical_calls(tmp_path):
    from phase_j.llm_layer import CallStore, RepeatCountingLLM, SpendLedger

    fake = FakeMapper()
    llm = RepeatCountingLLM("claude-haiku-5-5", "J5", CallStore(tmp_path / "c", tmp_path / "l"),
                            SpendLedger(tmp_path / "s.json"), make_inner=lambda: fake)
    llm.complete_json("S", "U", {})
    llm.complete_json("S", "U", {})
    assert fake.calls == 2 and llm.repeat == 2


# ---------------------------------------------------------------------------
# J5: per-model report generation and the comparison report
# ---------------------------------------------------------------------------

def test_j5_report_from_the_v2_opus_outputs_is_verified(tmp_path, monkeypatch):
    """The J5 report path, fed the v2 Opus outputs, gives a report the v2 verifier accepts."""
    import shutil

    from phase_j import j5_pipeline

    monkeypatch.setattr(settings, "RESULTS_DIR", tmp_path / "results_phase_j")
    monkeypatch.setattr(settings, "REPORTS_DIR", tmp_path / "reports_phase_j")
    model_dir = tmp_path / "results_phase_j" / "j5" / "claude-opus-5-5"
    model_dir.mkdir(parents=True)
    shutil.copy(ROOT / "results" / "requirements.json", model_dir / "requirements_run1.json")
    shutil.copy(ROOT / "results" / "uk_comparison.json", model_dir / "uk_comparison.json")
    shutil.copy(ROOT / "results" / "risk_classification.json", model_dir / "risk_classification.json")
    result = j5_pipeline.generate_model_report(ROOT, "claude-opus-5-5", retriever=None)
    assert result["ok"], result
    assert (tmp_path / "reports_phase_j" / "audit_report_claude-opus-5-5.pdf").exists()


def write_model_files(base: Path, model: str, count: int, hallucination: float, verifier_ok: bool):
    from phase_j.j5_pipeline import safe_name

    out = base / "results_phase_j" / "j5" / safe_name(model)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"run": [1, 2], "requirements": [count, count], "grounded": [count, count],
                  "hallucination_rate": [hallucination, hallucination],
                  "unverifiable_rate": [0.0, 0.0]}).to_csv(out / "extraction_runs.csv", index=False)
    (out / "risk_classifier_summary.json").write_text(json.dumps(
        {"n_runs": 2, "accuracy": {"mean": 0.7}, "share_of_cases_stable_across_runs": 1.0, "ungrounded_rate": 0.0}))
    (out / "status.json").write_text(json.dumps({"seconds": 12.5}))
    reports = base / "reports_phase_j"
    reports.mkdir(exist_ok=True)
    (reports / f"audit_report_{safe_name(model)}_verification.json").write_text(json.dumps(
        {"ok": verifier_ok, "errors": [] if verifier_ok else ["x"], "checked": {"citations": 10}}))


def test_comparison_report_decides_and_verifies(tmp_path, monkeypatch):
    from phase_j import j5_report
    from phase_j import llm_layer

    monkeypatch.setattr(settings, "RESULTS_DIR", tmp_path / "results_phase_j")
    monkeypatch.setattr(settings, "REPORTS_DIR", tmp_path / "reports_phase_j")
    monkeypatch.setattr(llm_layer, "available_models",
                        lambda: (["claude-opus-5-5", "claude-haiku-5-5"], {"openrouter": "not tested: no key"}))
    write_model_files(tmp_path, "claude-opus-5-5", 120, 0.0, True)
    write_model_files(tmp_path, "claude-haiku-5-5", 100, 0.02, True)
    stability = tmp_path / "results_phase_j" / "j1" / "analysis"
    stability.mkdir(parents=True)
    pd.DataFrame({"model": ["claude-opus-5-5", "claude-haiku-5-5"], "share_pairs_stable_0_8": [0.9, 0.5]}).to_csv(
        stability / "model_stability.csv", index=False)

    collected = j5_report.collect_metrics(tmp_path)
    assert collected["models"]["claude-opus-5-5"]["decision"] == "report-ready"
    haiku = collected["models"]["claude-haiku-5-5"]
    assert haiku["decision"] == "needs human review"
    assert haiku["criteria"] == {"hallucination": False, "verifier": True, "extraction_count": False,
                                 "uk_label_stability": False}
    markdown = j5_report.build_comparison_report(collected)
    assert "needs human review" in markdown and "not tested: no key" in markdown
    assert j5_report.verify_comparison_report(markdown, collected)["ok"]
    # A number that is not in the metrics is caught.
    assert not j5_report.verify_comparison_report(markdown + "\nAccuracy was 0.987.\n", collected)["ok"]


# ---------------------------------------------------------------------------
# Labelling sample, costs, J3 leak, tables and conclusion
# ---------------------------------------------------------------------------

def test_labelling_sample_shows_source_text_only():
    from phase_j.j1_mapping import ArticleInput
    from phase_j.labelling import pairs_table
    from regulation_mapper.chunk import Chunk
    from regulation_mapper.extract import Requirement

    eu = Chunk(chunk_id="eu:1", source="eu_ai_act", jurisdiction="EU", section_type="article", article="9",
               paragraph="1", title="t", text="EU passage text.")
    uk = Chunk(chunk_id="ico:1", source="ico_ai_guidance", jurisdiction="UK", section_type="section",
               article="x", paragraph="", title="t", text="UK passage text.")
    inputs = []
    for article, n in (("9", 8), ("10", 3)):
        reqs = [Requirement(f"REQ-{article}-{i:02d}", "model wording", "eu_ai_act", "EU", article, ["1"], ["eu:1"],
                            "EU passage", "human", "model rationale", True) for i in range(n)]
        inputs.append(ArticleInput(article, reqs, [], [uk], {r.requirement_id: ["ico:1"] for r in reqs},
                                   {r.requirement_id: 0.5 for r in reqs}))
    table = pairs_table(inputs, seed=1, size=8, chunks_by_id={"eu:1": eu, "ico:1": uk})
    assert len(table) == 8 and table["pair_id"].is_unique
    assert table["eu_article"].value_counts()["10"] == 3          # every pair of the small article
    text = table.to_csv()
    assert "model wording" not in text and "model rationale" not in text   # no model output
    assert pairs_table(inputs, seed=1, size=8, chunks_by_id={"eu:1": eu, "ico:1": uk}).equals(table)


def test_cost_fallback_is_haiku_only_when_even_the_last_tier_is_over_the_cap(monkeypatch):
    monkeypatch.setattr(settings, "COST_CAP_GBP", 0.01)
    plan, rows = costs.choose_plan(settings.CLAUDE_MODELS, ("W1_plain", "W3_terse"))
    assert plan.haiku_only_fallback and plan.models == ("claude-haiku-5-5",)
    assert plan.applied_steps[-1] == "haiku_only_fallback"
    assert {row["experiment"] for row in rows} == {"J1"}


def test_leaky_feature_carries_the_label():
    from audit_runner import AuditDataset
    from phase_j.j3_second_dataset import LEAK_COLUMN, add_leak

    data = AuditDataset(pd.DataFrame({"a": range(400)}), pd.Series(["default", "no_default"] * 200),
                        pd.DataFrame({"sex": ["male"] * 400}), positive_label="no_default", negative_label="default")
    leaky = add_leak(data, np.random.default_rng(0))
    correlation = np.corrcoef(leaky.X[LEAK_COLUMN], (data.y == "default").astype(float))[0, 1]
    assert correlation > 0.6


def test_tables_and_conclusion_from_the_committed_results(tmp_path, monkeypatch):
    from phase_j import tables

    monkeypatch.setattr(settings, "DOCS_DIR", tmp_path / "docs_phase_j")
    tables.write_all(ROOT)
    index = (tmp_path / "docs_phase_j" / "INDEX.md").read_text(encoding="utf-8")
    for item in ("TJ4-1", "FJ4-1", "TJ3-1", "TJ2-1"):
        assert f"| {item} |" in index
    conclusion = (tmp_path / "docs_phase_j" / "CONCLUSION.md").read_text(encoding="utf-8")
    assert "| C2. Quote grounding is a valid, measurable check |" in conclusion
    for heading in ("## Deviations from the preregistration", "## Limitations", "## What remains for a person"):
        assert heading in conclusion


def test_fmt_passes_text_through():
    from phase_j.j5_report import fmt

    assert fmt("high_risk", 0) == "high_risk"
    assert fmt(3, 3) == "3" and fmt(0.5, 2) == "0.50" and fmt(None) == "n/a"
