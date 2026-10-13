"""Streamlit front end for the audit results and report.

Run from the project root:

    streamlit run src/app/app.py

Streamlit re-runs this whole script from top to bottom every time the user
clicks something, so the code reads like a plain script: each st.<something>
call draws one element on the page, in order.

The app only displays files produced by the pipeline. It computes no metrics
of its own, so what it shows always matches the results file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# This file is src/app/app.py, so the project root is two folders up.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from audit_runner import plotting  # noqa: E402  (import after the sys.path change)
from audit_runner.requirement_refs import REQUIREMENT_CHUNKS  # noqa: E402
from regulation_mapper.build import load_all_chunks  # noqa: E402
from regulation_mapper.extract import load_extraction  # noqa: E402
from reporting.pipeline import generate_report  # noqa: E402

RESULTS_FILE = PROJECT_ROOT / "results" / "audit_results.json"
REQUIREMENTS_FILE = PROJECT_ROOT / "results" / "requirements.json"
RISK_FILE = PROJECT_ROOT / "results" / "risk_classification.json"
REPORT_DIR = PROJECT_ROOT / "reports"

st.set_page_config(page_title="AI audit prototype", layout="wide")


# @st.cache_data keeps the return value between re-runs, so files are read once.
@st.cache_data
def load_results(modified_time: float) -> dict:
    # modified_time is unused in the body: it is part of the cache key, so the
    # cache refreshes whenever the file changes on disk.
    return json.loads(RESULTS_FILE.read_text(encoding="utf-8"))


@st.cache_data
def load_chunks_by_id() -> dict:
    return {chunk.chunk_id: chunk for chunk in load_all_chunks(PROJECT_ROOT / "regulations")}


st.title("AI audit prototype")
st.warning(
    "Technical evidence only. Thresholds are configurable heuristics, not legal limits. "
    "A pass does not show that a legal requirement is met, and nothing here is legal advice."
)

if not RESULTS_FILE.exists():
    st.error("No results found. Run `python -m audit_runner` from the project root first.")
    st.stop()   # ends this run of the script

output = load_results(RESULTS_FILE.stat().st_mtime)
table = pd.DataFrame(output["results"])

# --- Sidebar filters ---
st.sidebar.header("Filters")
scopes = st.sidebar.multiselect("Scope", sorted(table["scope"].unique()), default=sorted(table["scope"].unique()))
statuses = st.sidebar.multiselect("Status", ["fail", "needs_review", "pass"], default=["fail", "needs_review", "pass"])
filtered = table[table["scope"].isin(scopes) & table["status"].isin(statuses)]

overview_tab, findings_tab, charts_tab, requirements_tab, report_tab = st.tabs(
    ["Overview", "Findings", "Charts", "Requirements", "Report"]
)

with overview_tab:
    run = output["run"]
    st.caption(f"Results created {run['created_at']} | models: {', '.join(run['models'].values())}")

    columns = st.columns(3)
    for column, status in zip(columns, ["fail", "needs_review", "pass"]):
        column.metric(status.replace("_", " ").capitalize(), int((table["status"] == status).sum()))

    st.subheader("Results by scope")
    # crosstab counts how many rows fall into each (scope, status) pair.
    st.dataframe(pd.crosstab(table["scope"], table["status"]), use_container_width=True)

    st.subheader("Risk tier screening")
    if RISK_FILE.exists():
        risk = json.loads(RISK_FILE.read_text(encoding="utf-8"))
        st.write(f"**{risk['tier']}** (grounding check passed: {'yes' if risk['grounded'] else 'no'})")
        st.caption("A screening aid. A person with legal expertise must confirm the tier.")
        st.write("Cited passages: " + ", ".join(f"`{cid}`" for cid in risk["chunk_ids"]))
    else:
        st.info("Not run yet. Run `python -m regulation_mapper classify` (needs the API key).")

with findings_tab:
    st.caption(f"{len(filtered)} of {len(table)} results shown")
    st.dataframe(
        filtered[["result_id", "name", "value", "threshold", "status", "requirement_ref"]],
        use_container_width=True,
        hide_index=True,
    )

    chosen = st.selectbox("Inspect one result", filtered["result_id"].tolist())
    if chosen:
        entry = next(e for e in output["results"] if e["result_id"] == chosen)
        st.markdown(f"**{entry['name']}** | status: `{entry['status']}`")
        st.write(entry["notes"])
        st.markdown(f"Relevant provision: **{entry['requirement_ref']}**")
        chunks_by_id = load_chunks_by_id()
        for chunk_id in REQUIREMENT_CHUNKS.get(entry["requirement_ref"], []):
            if chunk_id in chunks_by_id:
                chunk = chunks_by_id[chunk_id]
                # Regulation text is shown verbatim from the downloaded chunk.
                st.markdown(f"> {chunk.text.replace(chr(10), chr(10) + '> ')}")
                st.caption(f"{chunk.citation()} [{chunk.chunk_id}]")
        with st.expander("Evidence (raw values from the results file)"):
            st.json(entry["evidence"])

with charts_tab:
    for attribute in output["config"]["sensitive_attributes"]:
        st.pyplot(plotting.plot_fairness_by_group(output, attribute))
    st.pyplot(plotting.plot_fairness_gaps(output))
    st.pyplot(plotting.plot_robustness(output))
    st.pyplot(plotting.plot_shap_importance(output))

with requirements_tab:
    if REQUIREMENTS_FILE.exists():
        rows = [
            {
                "id": r.requirement_id,
                "article": r.article,
                "testability": r.testability,
                "grounded": r.grounded,
                "requirement": r.text,
                "citations": ", ".join(r.chunk_ids),
            }
            for result in load_extraction(REQUIREMENTS_FILE)
            for r in result.requirements
        ]
        requirements = pd.DataFrame(rows)
        st.caption(
            f"{len(requirements)} extracted requirements, "
            f"{int(requirements['grounded'].sum())} passed the grounding check"
        )
        st.dataframe(requirements, use_container_width=True, hide_index=True)
    else:
        st.info("No extracted requirements yet. Run `python -m regulation_mapper extract` (needs the API key).")

with report_tab:
    if st.button("Generate report"):
        with st.spinner("Building and verifying the report..."):
            verification = generate_report(PROJECT_ROOT)
        st.success("Report generated.") if verification["ok"] else st.error("Report generated, but verification failed.")

    verification_file = REPORT_DIR / "audit_report_verification.json"
    if verification_file.exists():
        verification = json.loads(verification_file.read_text(encoding="utf-8"))
        if verification["ok"]:
            st.success(f"Verification passed. Checked: {verification['checked']}")
        else:
            st.error("Verification failed:")
            for error in verification["errors"]:
                st.write("- " + error)

    report_file = REPORT_DIR / "audit_report.md"
    if report_file.exists():
        download_columns = st.columns(3)
        for column, extension in zip(download_columns, ["md", "html", "pdf"]):
            path = REPORT_DIR / f"audit_report.{extension}"
            if path.exists():
                column.download_button(
                    f"Download .{extension}", path.read_bytes(), file_name=path.name
                )
        st.divider()
        st.markdown(report_file.read_text(encoding="utf-8"))
    else:
        st.info("No report yet. Click Generate report, or run `python -m reporting`.")
