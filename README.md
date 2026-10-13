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
| `src/audit_runner/` | Technical checks (fairness, robustness, explainability, logging) |
| `src/regulation_mapper/` | RAG over the regulations and the risk classifier |
| `src/reporting/` | Report templates and generator |
| `src/app/` | Streamlit front end |
| `regulations/` | Cleaned text of the EU AI Act, UK guidance, ICO and NIST documents |
| `results/` | Output JSON, tables and figures |
| `reports/` | Generated audit reports |
| `docs/` | Research log and dissertation drafts |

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

## Run the first notebook

```bash
jupyter notebook notebooks/01_baseline_model.ipynb
```

Or open the folder in VS Code, open the notebook, and pick the `.venv` interpreter as the kernel. The first run downloads the German Credit dataset from OpenML, so it needs an internet connection.

## Notes

- Never commit API keys. Put them in a `.env` file, which is git-ignored.
- Write a short entry in `docs/research_log.md` after each work session.
