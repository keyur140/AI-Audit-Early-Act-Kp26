# ai-audit-act-kp26

> **Not legal advice.** This is research software. It does not provide legal advice, does not certify compliance, and is not a substitute for qualified legal or regulatory advice. Outputs must be checked by a suitably qualified person before any reliance is placed on them.

An extracted Python package from [AI-Audit-Early-Act-Kp26](https://github.com/keyur140/AI-Audit-Early-Act-Kp26): an LLM-assisted pipeline that audits ML systems against duties in the EU AI Act, compared with UK principles.

## Status

- Research software, alpha. First release: 26 December 2026. What changed since is in the [changelog](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/CHANGELOG.md).
- **Use 0.1.3 or later.** 0.1.0 and 0.1.1 did not start. In 0.1.2 the audit stopped with a `KeyError` for many models, and the report stopped with more than two.
- The law in the source repository was read as first published on 12 July 2024. Parts of the position changed on 27 July 2026, so check the current law, guidance and dates before use.
- Research results in the source repository are frozen separately; this package does not bundle frozen results, gold labels, notebooks, the Streamlit app, or regulation texts.

## Included packages

- `audit_runner` - audit execution
- `regulation_mapper` - regulation mapping
- `reporting` - report generation
- `evaluation` - only `evaluation.timings`, which the commands use to write down how long a step took

Excluded: `app`, the rest of `evaluation`, notebooks, data, results, reports and regulation source texts.

## Install

```bash
pip install ai-audit-act-kp26
```

This starts all three commands. Optional extras hold the embedding model, the LLM client and the libraries that only some steps use:

```bash
pip install "ai-audit-act-kp26[llm]"        # Anthropic client
pip install "ai-audit-act-kp26[retrieval]"  # sentence-transformers + chromadb
pip install "ai-audit-act-kp26[explain]"    # shap + lime
pip install "ai-audit-act-kp26[drift]"      # evidently
pip install "ai-audit-act-kp26[report]"     # charts, markdown and PDF helpers
pip install "ai-audit-act-kp26[scraping]"   # download and parse the law and guidance
pip install "ai-audit-act-kp26[all]"        # everything above
```

Requires Python 3.11 or later; tested on 3.11, 3.12 and 3.13. API keys, where a feature needs one, are supplied by the user through their own environment; never commit secrets.

## Use

The commands read and write in the folder you start them in, laid out as in the source repository (`data/`, `regulations/`, `results/`, `reports/`).

```bash
python -m regulation_mapper --help   # download, parse and search the law; extract and classify duties
python -m audit_runner               # check the models in results/models/ (reads the German Credit data from OpenML)
python -m reporting --help           # write the report from the saved results
```

### Your own models

`audit_runner` checks every `.joblib` file in `results/models/`. It is made for one data set, German Credit (OpenML `credit-g`), and each file has to hold a scikit-learn `Pipeline` trained on it, with two steps that have these names:

- `pre` prepares the columns: usually a `ColumnTransformer`. Filling gaps, scaling, one-hot and ordinal encoding, dropped or rare categories and columns passed through all work.
- `clf` is the model. Accuracy, fairness and robustness work for any classifier; explanations need a linear model or a tree ensemble that SHAP can read. For anything else, or for a step that mixes columns such as PCA, the explanation check says `needs_review` with the reason, and the rest of the audit goes on.

```python
from pathlib import Path

import joblib
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.datasets import fetch_openml
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

data = fetch_openml("credit-g", version=1, as_frame=True)
# The same split as the audit, so that it tests on rows the model has not seen.
X, _, y, _ = train_test_split(data.data, data.target, test_size=0.2, stratify=data.target, random_state=42)
prepare = ColumnTransformer([
    ("num", StandardScaler(), make_column_selector(dtype_include="number")),
    ("cat", OneHotEncoder(handle_unknown="ignore"), make_column_selector(dtype_exclude="number")),
])
model = Pipeline([("pre", prepare), ("clf", LogisticRegression(max_iter=1000))]).fit(X, y)

Path("results/models").mkdir(parents=True, exist_ok=True)
joblib.dump(model, "results/models/my_model.joblib")
```

Then run `python -m audit_runner` and `python -m reporting --no-uk` in the same folder. Only open `.joblib` files that you trust: loading one can run code.

### What each command needs

The plain install is enough for `audit_runner` and for `reporting --no-uk`. Indexing and searching the law needs the extra `retrieval`, and extracting, classifying and comparing need `llm` as well. The [README of the repository](https://github.com/keyur140/AI-Audit-Early-Act-Kp26#readme) has the steps in order.

## Licence

Code is offered under **AGPL-3.0-only** or a separate paid commercial licence; see `LICENSE` in the distribution and [COMMERCIAL.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/COMMERCIAL.md). Documentation and results in the source repository are under CC BY 4.0 where stated. See also [RESPONSIBLE_USE.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/RESPONSIBLE_USE.md).
