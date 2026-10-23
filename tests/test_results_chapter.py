"""Tests for the results-chapter table and figure generator."""

import json

from evaluation.results_chapter import build


def test_empty_project_lists_everything_as_missing(tmp_path):
    chapter = build(tmp_path)
    index = (tmp_path / "docs" / "results_chapter" / "INDEX.md").read_text(encoding="utf-8")
    assert chapter.index == []
    assert "results/audit_results.json` not found" in index


def test_tables_come_straight_from_the_results_file(tmp_path):
    (tmp_path / "results").mkdir()
    audit = {
        "config": {"sensitive_attributes": []},
        "results": [
            {"result_id": "m:A", "scope": "m", "check_id": "A", "name": "Check A", "requirement_ref": "r",
             "value": 0.123456, "threshold": 0.1, "status": "fail",
             "evidence": {"ci_low": 0.11, "ci_high": 0.13, "held_out_test_value": 0.12}},
        ],
    }
    (tmp_path / "results" / "audit_results.json").write_text(json.dumps(audit), encoding="utf-8")
    try:
        build(tmp_path)
    except (KeyError, ValueError):
        pass   # charts need full results; the tables written before them are what is tested here
    table = (tmp_path / "docs" / "results_chapter" / "tables" / "T1.md").read_text(encoding="utf-8")
    assert "m:A" in table and "0.123" in table and "fail" in table
    counts = (tmp_path / "docs" / "results_chapter" / "tables" / "T2.csv").read_text(encoding="utf-8")
    assert "fail" in counts



def test_stale_tables_are_removed_and_withdrawn_results_noted(tmp_path):
    stale = tmp_path / "docs" / "results_chapter" / "tables"
    stale.mkdir(parents=True)
    (stale / "T16.md").write_text("an old table with withdrawn numbers", encoding="utf-8")
    build(tmp_path)
    assert not (stale / "T16.md").exists()
    index = (tmp_path / "docs" / "results_chapter" / "INDEX.md").read_text(encoding="utf-8")
    assert "## Withdrawn results" in index


def test_only_audit_sessions_count_as_manual_audit_time(tmp_path):
    from evaluation.results_chapter import _manual_audit_minutes

    log = tmp_path / "manual_audit_time.csv"
    log.write_text(
        "started,ended,minutes,label\n"
        "a,b,24.4,retrieval questions and risk cases\n"
        "a,b,10.0,manual audit sample\n",
        encoding="utf-8",
    )
    assert _manual_audit_minutes(log) == 10.0
    assert _manual_audit_minutes(tmp_path / "missing.csv") == 0.0
