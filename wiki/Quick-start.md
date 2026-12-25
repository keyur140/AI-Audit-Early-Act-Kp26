# Quick start

Only want to check the study? Clone it and run `python verify.py`. You need Python and nothing else.

```bash
git clone https://github.com/keyur140/AI-Audit-Early-Act-Kp26 && cd AI-Audit-Early-Act-Kp26
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt "git+https://github.com/keyur140/kp26-method@v1.2.3"
pytest
python -m kp26kit status freeze/FREEZE.json
streamlit run src/app/app.py
```

The LLM stages need `ANTHROPIC_API_KEY` in a `.env` file (copy `.env.example`). Everything else, including the tests, runs without a key. The full list of pipeline commands is in the repository README.
