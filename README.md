# AI Audit Dissertation

MSc AI dissertation: **An LLM-Based Automated Framework for Auditing AI Systems Against EU AI Act and UK Regulatory Expectations.**

The project builds a prototype that runs technical checks on a machine-learning system, maps them to regulatory requirements with retrieval-augmented generation (RAG), and generates an audit report.

## Folder structure

| Folder | What goes there |
|---|---|
| `data/raw/` | Downloaded datasets, never edited (ignored by git) |
| `data/processed/` | Cleaned data |
| `data/gold/` | Your hand-made checklists and test questions for evaluation |
| `notebooks/` | Experiments: `01_baseline_model` to `04_evaluation` |
| `src/audit_runner/` | Technical checks (data quality, accuracy, fairness, robustness, explainability, logging, model card) |
| `src/regulation_mapper/` | RAG over the regulations and the risk classifier |
| `src/reporting/` | Report templates and generator |
| `src/app/` | Streamlit front end |
| `src/evaluation/` | Seeded-fault experiments and evaluation metrics |
| `regulations/` | Raw downloads, cleaned chunks and `SOURCES.md` for the EU AI Act, UK white paper and ICO guidance |
| `results/` | Output JSON, tables and figures |
| `reports/` | Generated audit reports |
| `docs/` | Research log and dissertation drafts |
| `tests/` | pytest tests for the code in `src/` |

## Set up (Python 3.11 or newer)

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the pipeline

All commands run from the project root with the virtual environment active. In PowerShell, set the import path once per session:

```powershell
$env:PYTHONPATH = "src"
```

| Step | Command | Output |
|---|---|---|
| 1. Train the models | run `notebooks/01_baseline_model.ipynb` | `results/models/*.joblib` |
| 2a. Simulate the operator's prediction log | `python -m audit_runner.simulate_deployment` | `results/deployment_logs/` |
| 2b. Run the technical checks | `python -m audit_runner` | `results/audit_results.json`, `reports/model_cards/` |
| 3. Download the regulations | `python -m regulation_mapper download` | `regulations/raw/`, `regulations/SOURCES.md` |
| 4. Split into chunks | `python -m regulation_mapper build` | `regulations/clean/*.jsonl` |
| 5. Build the search index | `python -m regulation_mapper index` | `data/processed/chroma/` |
| 6. Extract requirements (LLM) | `python -m regulation_mapper extract` | `results/requirements.json` |
| 7. Classify the risk tier (LLM) | `python -m regulation_mapper classify` | `results/risk_classification.json` |
| 8. Generate the report | `python -m reporting` | `reports/audit_report.md`, `.html`, `.pdf` |
| 9. Open the app | `streamlit run src/app/app.py` | browser page |
| 10. Run the evaluation | `python -m evaluation` (add `--llm` for the LLM stages) | `results/evaluation/` |

Steps 6 and 7 call the Anthropic API. Create a file named `.env` in the project root containing one line, `ANTHROPIC_API_KEY=...`. The file is git-ignored. Add `--llm` to step 8 to let the LLM write the report's narrative sentences.

Step 2a stands in for the operator of a deployed system handing over its prediction log. The audit only reads that log; it never writes the log it checks. Without it, the record-keeping check reports "not measurable".

Outputs from before the version 2 changes are kept in `reports/v1/` and `results/v1/`.

Run the tests with `pytest`.

Notebooks 01 to 04 show each stage with explanations. The first run of notebook 01 downloads the German Credit dataset from OpenML, so it needs an internet connection.

## Notes

- Never commit API keys. Put them in a `.env` file, which is git-ignored.
- Write a short entry in `docs/research_log.md` after each work session.
