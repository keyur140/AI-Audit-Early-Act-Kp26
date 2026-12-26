# ai-audit-act-kp26

> **Not legal advice.** This is research software. It does not provide legal advice, does not certify compliance, and is not a substitute for qualified legal or regulatory advice. Outputs must be checked by a suitably qualified person before any reliance is placed on them.

An extracted Python package from [AI-Audit-Early-Act-Kp26](https://github.com/keyur140/AI-Audit-Early-Act-Kp26): an LLM-assisted pipeline that audits ML systems against duties in the EU AI Act, compared with UK principles.

## Status

- Version `0.1.1` is published on PyPI; the first release, 0.1.0, was published on 26 December 2026 via trusted publishing.
- The law in the source repository was read as first published on 12 July 2024. Parts of the position changed on 27 July 2026, so check the current law, guidance and dates before use.
- Research results in the source repository are frozen separately; this package does not bundle frozen results, gold labels, notebooks, the Streamlit app, or regulation texts.

## Included packages

- `audit_runner` - audit execution
- `regulation_mapper` - regulation mapping
- `reporting` - report generation

Excluded: `app`, `evaluation`, notebooks, data, results, reports and regulation source texts.

## Install

```bash
pip install ai-audit-act-kp26
```

Optional extras keep heavy or networked dependencies out of the core install:

```bash
pip install "ai-audit-act-kp26[llm]"        # Anthropic client
pip install "ai-audit-act-kp26[retrieval]"  # sentence-transformers + chromadb
pip install "ai-audit-act-kp26[explain]"    # shap + lime
pip install "ai-audit-act-kp26[drift]"      # evidently
pip install "ai-audit-act-kp26[report]"     # charts, markdown and PDF helpers
pip install "ai-audit-act-kp26[all]"        # everything above
```

Requires Python 3.11 or later. API keys, where a feature needs one, are supplied by the user through their own environment; never commit secrets.

## Licence

Code is offered under **AGPL-3.0-only** or a separate paid commercial licence; see `LICENSE` in the distribution and [COMMERCIAL.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/COMMERCIAL.md). Documentation and results in the source repository are under CC BY 4.0 where stated. See also [RESPONSIBLE_USE.md](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/blob/main/RESPONSIBLE_USE.md).
