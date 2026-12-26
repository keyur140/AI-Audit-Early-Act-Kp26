# ai-audit-act-kp26

> **Not legal advice.** This is research software. It does not provide legal advice, does not certify compliance, and is not a substitute for qualified legal or regulatory advice. Outputs must be checked by a suitably qualified person before any reliance is placed on them.

An extracted Python package from [AI-Audit-Early-Act-Kp26](https://github.com/keyur140/AI-Audit-Early-Act-Kp26): an LLM-assisted pipeline that audits ML systems against duties in the EU AI Act, compared with UK principles.

## Status

- Research software, alpha. First release: 26 December 2026. What changed since is in the [changelog](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/CHANGELOG.md).
- **Use 0.1.2 or later.** In 0.1.0 and 0.1.1 a file was missing, so `python -m audit_runner` and `python -m reporting` did not start.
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

The plain install is enough for `audit_runner` and for `reporting --no-uk`. Indexing and searching the law needs the extra `retrieval`, and extracting, classifying and comparing need `llm` as well. The [README of the repository](https://github.com/keyur140/AI-Audit-Early-Act-Kp26#readme) has the steps in order.

## Licence

Code is offered under **AGPL-3.0-only** or a separate paid commercial licence; see `LICENSE` in the distribution and [COMMERCIAL.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/COMMERCIAL.md). Documentation and results in the source repository are under CC BY 4.0 where stated. See also [RESPONSIBLE_USE.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/RESPONSIBLE_USE.md).
