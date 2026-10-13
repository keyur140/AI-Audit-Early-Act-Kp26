"""Smoke test for the Streamlit app: it must start and draw without an exception.

AppTest runs the app script in memory, with no browser and no server.
"""

from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    not (PROJECT_ROOT / "results" / "audit_results.json").exists(),
    reason="needs results/audit_results.json (run `python -m audit_runner`)",
)


def test_app_runs_without_errors():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(PROJECT_ROOT / "src" / "app" / "app.py"), default_timeout=120)
    app.run()
    assert not app.exception, [e.value for e in app.exception]
    assert app.title[0].value == "AI audit prototype"
    assert "not legal limits" in app.warning[0].value
    assert len(app.tabs) == 5
    # The three status counters add up to the number of results in the file.
    import json

    results = json.loads((PROJECT_ROOT / "results" / "audit_results.json").read_text(encoding="utf-8"))["results"]
    assert sum(int(metric.value) for metric in app.metric) == len(results)
