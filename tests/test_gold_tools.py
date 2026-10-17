"""Tests for the gold-standard helpers: templates, validator, timer and harness.

Everything runs in a temporary project folder (tmp_path); the real data/gold/
folder is never touched.
"""

import csv
import json
from datetime import datetime, timedelta

import pytest

from evaluation import harness, templates, timer, validate_gold
from evaluation.pipeline_eval import load_gold_checklist
from regulation_mapper.extract import ExtractionResult, Requirement, save_extraction


def requirement(rid, chunk, testability="human", grounded=True, problems=None):
    return Requirement(rid, f"text of {rid}", "eu_ai_act", "EU", "10", ["1"], [chunk], "q",
                       testability, "r", grounded, problems or [])


@pytest.fixture
def project(tmp_path):
    """A tiny project: three extracted requirements, two check results."""
    (tmp_path / "results").mkdir()
    save_extraction([ExtractionResult("ok", "10", "fake", [], [
        requirement("REQ-10-01", "eu_ai_act:art_10:par_1", "automatic"),
        requirement("REQ-10-02", "eu_ai_act:art_10:par_2", "human"),
        requirement("REQ-10-03", "eu_ai_act:art_10:par_3", "semi_automatic", grounded=False,
                    problems=["source_quote does not occur in the cited passages"]),
    ])], tmp_path / "results" / "requirements.json")
    (tmp_path / "results" / "audit_results.json").write_text(json.dumps({"results": [
        {"result_id": "m:A", "name": "Check A", "requirement_ref": "ref", "status": "pass", "evidence": {}},
        {"result_id": "m:B", "name": "Check B", "requirement_ref": "ref", "status": "fail", "evidence": {}},
    ]}), encoding="utf-8")
    (tmp_path / "results" / "applicability.json").write_text(json.dumps([
        {"requirement_id": "REQ-10-01", "applicable": True, "reason": "", "scope_chunk_id": ""},
        {"requirement_id": "REQ-10-02", "applicable": False, "reason": "x", "scope_chunk_id": "c"},
    ]), encoding="utf-8")
    return tmp_path


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_templates_have_one_row_per_id_and_empty_judgements(project):
    written = templates.generate(project)
    assert written == {"requirement_gold.csv": 3, "missed_requirements.csv": 15, "manual_audit.csv": 2,
                       "retrieval_questions.json": 15, "risk_cases.json": 10}
    gold = read(project / "data" / "gold" / "requirement_gold.csv")
    assert [r["requirement_id"] for r in gold] == ["REQ-10-01", "REQ-10-02", "REQ-10-03"]
    assert gold[0]["extracted_text"] == "text of REQ-10-01"
    assert all(not r[c] for r in gold for c in templates.REQUIREMENT_GOLD_JUDGEMENTS)
    # The extractor's own testability is not shown, to avoid anchoring.
    assert "automatic" not in (project / "data" / "gold" / "requirement_gold.csv").read_text(encoding="utf-8")
    manual = read(project / "data" / "gold" / "manual_audit.csv")
    assert [r["result_id"] for r in manual] == ["m:A", "m:B"] and not manual[0]["manual_status"]


def test_templates_never_overwrite_entries_without_force(project):
    templates.generate(project)
    path = project / "data" / "gold" / "manual_audit.csv"
    rows = read(path)
    rows[0]["manual_status"] = "pass"
    write(path, rows)
    assert "manual_audit.csv" not in templates.generate(project)        # skipped: has an entry
    assert read(path)[0]["manual_status"] == "pass"
    assert "manual_audit.csv" in templates.generate(project, force=True)


def test_validator_reports_invalid_values_and_unknown_ids(project):
    templates.generate(project)
    gold_path = project / "data" / "gold" / "requirement_gold.csv"
    rows = read(gold_path)
    rows[0].update(is_requirement="yes", correctly_stated="mostly", gold_testability="automatic", applies_to_system="yes")
    rows[1].update(requirement_id="REQ-99-99", is_requirement="no")
    write(gold_path, rows)
    manual_path = project / "data" / "gold" / "manual_audit.csv"
    manual = read(manual_path)
    manual[0].update(manual_status="ok", manual_value="high")
    write(manual_path, manual)

    report = validate_gold.validate(project)
    joined = " | ".join(report.errors)
    assert "correctly_stated = 'mostly'" in joined
    assert "REQ-99-99 is not in results/requirements.json" in joined
    assert "manual_status = 'ok'" in joined
    assert "manual_value 'high' is not a number" in joined
    # A row nobody has started is counted as not done, not reported as an error.
    assert report.not_done["requirement_gold.csv"] == 1


def test_validator_accepts_a_correct_file(project):
    templates.generate(project)
    path = project / "data" / "gold" / "requirement_gold.csv"
    rows = read(path)
    for row in rows:
        row.update(is_requirement="Yes", correctly_stated="partly", gold_testability="human", applies_to_system="no")
    write(path, rows)
    report = validate_gold.validate(project)
    assert not [e for e in report.errors if "requirement_gold" in e]


def test_timer_records_sessions_and_totals(project):
    t0 = datetime(2026, 10, 16, 9, 0)
    assert "Started" in timer.start("fairness", project, now=t0)
    assert "already running" in timer.start("again", project, now=t0)
    assert "running for 30.0" in timer.status(project, now=t0 + timedelta(minutes=30))
    assert "45.0 minutes" in timer.stop(project, now=t0 + timedelta(minutes=45))
    timer.start("logging", project, now=t0 + timedelta(hours=1))
    timer.stop(project, now=t0 + timedelta(hours=1, minutes=15))
    assert timer.total_minutes(project) == (60.0, 2)
    assert "No session is running" in timer.stop(project)


def test_harness_computes_precision_recall_and_agreement(project):
    templates.generate(project)
    gold_path = project / "data" / "gold" / "requirement_gold.csv"
    rows = read(gold_path)
    rows[0].update(is_requirement="yes", correctly_stated="yes", gold_testability="automatic", applies_to_system="yes")
    rows[1].update(is_requirement="yes", correctly_stated="partly", gold_testability="semi_automatic", applies_to_system="yes")
    rows[2].update(is_requirement="no")
    write(gold_path, rows)
    missed_path = project / "data" / "gold" / "missed_requirements.csv"
    missed = read(missed_path)
    missed[0].update(chunk_id="eu_ai_act:art_10:par_5", requirement_text="A missed duty.",
                     gold_testability="human", applies_to_system="yes")
    write(missed_path, missed)
    manual_path = project / "data" / "gold" / "manual_audit.csv"
    manual = read(manual_path)
    manual[0].update(manual_status="pass", agrees_with_reasoning="yes")
    manual[1].update(manual_status="needs_review", agrees_with_reasoning="partly")
    write(manual_path, manual)

    summary = harness.run_harness(project)
    req = summary["requirements_vs_gold"]
    assert req["n_judged"] == 3
    assert req["precision"] == pytest.approx(2 / 3)
    assert req["unsupported_rate"] == pytest.approx(1 / 3)
    assert req["recall"] == pytest.approx(2 / 3)                 # 2 found, 1 missed
    assert req["precision_grounded_only"] == pytest.approx(1.0)  # the ungrounded one was the wrong one
    assert req["testability"]["agreement"] == pytest.approx(0.5)
    assert req["applicability"]["agreement"] == pytest.approx(0.5)   # REQ-10-02 excluded by the filter, gold says yes
    assert summary["hallucination"]["single_run"]["hallucination_rate"] == pytest.approx(1 / 3)
    assert summary["manual_audit_agreement"]["agreement"] == pytest.approx(0.5)
    assert summary["manual_agrees_with_pipeline_reasoning"] == {"yes": 1, "partly": 1}
    assert (project / "results" / "evaluation" / "requirement_agreement.csv").exists()


def test_harness_without_any_gold_entries_reports_not_available(project):
    summary = harness.run_harness(project)
    assert "note" in summary["requirements_vs_gold"]
    assert summary["time"]["manual_minutes"] == 0.0


def test_passage_level_gold_from_the_new_files(project):
    templates.generate(project)
    rows = read(project / "data" / "gold" / "requirement_gold.csv")
    rows[0].update(is_requirement="yes", gold_testability="automatic")
    rows[1].update(is_requirement="no")
    write(project / "data" / "gold" / "requirement_gold.csv", rows)
    passages = {p["chunk_id"]: p for p in load_gold_checklist(project / "data" / "gold")}
    assert passages["eu_ai_act:art_10:par_1"] == {"chunk_id": "eu_ai_act:art_10:par_1", "contains_requirement": "yes", "gold_testability": "automatic"}
    assert passages["eu_ai_act:art_10:par_2"]["contains_requirement"] == "no"
    assert "eu_ai_act:art_10:par_3" not in passages               # not judged yet



# --- version 2 of the gold tools: blank JSON templates, samples, conflicts ---------

def test_json_templates_are_blank_and_validate_without_errors(project):
    templates.generate(project)
    questions = json.loads((project / "data" / "gold" / "retrieval_questions.json").read_text(encoding="utf-8"))
    cases = json.loads((project / "data" / "gold" / "risk_cases.json").read_text(encoding="utf-8"))
    assert all(q["question"] == "" and q["expected_chunk_ids"] == [] for q in questions["questions"])
    assert all(c["description"] == "" and c["expected_tier"] == "" for c in cases["cases"])
    report = validate_gold.validate(project)
    assert report.errors == []
    assert report.not_done["retrieval_questions.json"] == 15 and report.not_done["risk_cases.json"] == 10
    assert any("TEMPLATE" in w for w in report.warnings)


def test_partly_filled_json_entries_are_errors(project):
    templates.generate(project)
    path = project / "data" / "gold" / "retrieval_questions.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["questions"][0]["question"] = "A question with no expected passage?"
    path.write_text(json.dumps(data), encoding="utf-8")
    path = project / "data" / "gold" / "risk_cases.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["cases"][0]["description"] = "A sample system."
    data["cases"][0]["expected_tier"] = "very_risky"
    path.write_text(json.dumps(data), encoding="utf-8")
    errors = " | ".join(validate_gold.validate(project).errors)
    assert "RQ-01: no expected_chunk_ids" in errors
    assert "RC-01: expected_tier 'very_risky'" in errors


def test_samples_are_reproducible_label_free_subsets(project):
    first = templates.generate_samples(project, seed=7, n_requirements=2, n_checks=1)
    again = templates.generate_samples(project, seed=7, n_requirements=2, n_checks=1)
    assert first == again                                            # the seed fixes the draw
    req_ids = first[templates.REQUIREMENT_SAMPLE_FILE]
    assert len(req_ids) == 2 and set(req_ids) <= {"REQ-10-01", "REQ-10-02", "REQ-10-03"}
    sample = read(project / "data" / "gold" / templates.REQUIREMENT_SAMPLE_FILE)
    assert list(sample[0]) == templates.REQUIREMENT_GOLD_COLUMNS
    assert all(not r[c] for r in sample for c in templates.REQUIREMENT_GOLD_JUDGEMENTS)
    text = (project / "data" / "gold" / templates.REQUIREMENT_SAMPLE_FILE).read_text(encoding="utf-8")
    assert "automatic" not in text and "human" not in text           # no extractor testability
    checks = read(project / "data" / "gold" / templates.MANUAL_SAMPLE_FILE)
    assert list(checks[0]) == templates.MANUAL_SAMPLE_COLUMNS
    assert "requirement_ref" not in checks[0]                        # the pipeline's provision link is hidden
    assert len(checks) == 1 and not checks[0]["manual_status"]


def test_samples_never_overwrite_labels_without_force(project):
    templates.generate_samples(project, seed=7, n_requirements=2, n_checks=1)
    path = project / "data" / "gold" / templates.MANUAL_SAMPLE_FILE
    rows = read(path)
    rows[0]["manual_status"] = "pass"
    write(path, rows)
    rewritten = templates.generate_samples(project, seed=8, n_requirements=2, n_checks=1)
    assert templates.MANUAL_SAMPLE_FILE not in rewritten
    assert read(path)[0]["manual_status"] == "pass"


def test_conflicting_labels_in_template_and_sample_are_errors(project):
    templates.generate(project)
    templates.generate_samples(project, seed=7, n_requirements=3, n_checks=2)
    full_path = project / "data" / "gold" / "requirement_gold.csv"
    sample_path = project / "data" / "gold" / templates.REQUIREMENT_SAMPLE_FILE
    full, sample = read(full_path), read(sample_path)
    full[0].update(is_requirement="yes", correctly_stated="yes", gold_testability="human", applies_to_system="yes")
    match = next(r for r in sample if r["requirement_id"] == full[0]["requirement_id"])
    match.update(is_requirement="no")
    write(full_path, full)
    write(sample_path, sample)
    assert any("judged differently" in e for e in validate_gold.validate(project).errors)


def test_harness_uses_the_sample_and_estimates_recall(project):
    templates.generate(project)
    templates.generate_samples(project, seed=7, n_requirements=2, n_checks=1)
    path = project / "data" / "gold" / templates.REQUIREMENT_SAMPLE_FILE
    sample = read(path)
    sample[0].update(is_requirement="yes", correctly_stated="yes", gold_testability="human", applies_to_system="yes")
    sample[1].update(is_requirement="no")
    write(path, sample)
    missed_path = project / "data" / "gold" / "missed_requirements.csv"
    missed = read(missed_path)
    missed[0].update(chunk_id="eu_ai_act:art_10:par_5", requirement_text="A missed duty.",
                     gold_testability="human", applies_to_system="yes")
    write(missed_path, missed)

    req = harness.run_harness(project)["requirements_vs_gold"]
    assert req["n_judged"] == 2 and req["judged_from"] == {templates.REQUIREMENT_SAMPLE_FILE: 2}
    assert req["precision"] == pytest.approx(0.5)
    low, high = req["precision_ci95"]
    assert low < 0.5 < high                                       # a wide interval for n = 2
    assert "recall" not in req                                    # not a full count...
    # ...so recall is estimated: 0.5 x 3 extracted = 1.5 real, plus 1 missed.
    assert req["recall_estimated"] == pytest.approx(1.5 / 2.5)


def test_manual_comparison_reads_the_template_and_the_sample(project):
    from evaluation.pipeline_eval import compare_with_manual_audit

    templates.generate(project)
    templates.generate_samples(project, seed=7, n_requirements=2, n_checks=1)
    sample_path = project / "data" / "gold" / templates.MANUAL_SAMPLE_FILE
    sample = read(sample_path)
    sample[0]["manual_status"] = "Pass"                                 # case does not matter
    write(sample_path, sample)
    audit = json.loads((project / "results" / "audit_results.json").read_text(encoding="utf-8"))
    outcome = compare_with_manual_audit(audit, [project / "data" / "gold" / "manual_audit.csv", sample_path])
    assert outcome["n_compared"] == 1 and outcome["n_checks_total"] == 2
