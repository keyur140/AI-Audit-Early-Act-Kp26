# Pipeline

```mermaid
flowchart LR
    A["System under audit"] --> B["Audit runner<br/>technical checks"]
    R["Official texts<br/>hashed downloads"] --> C["Regulation mapper<br/>requirements, risk tier"]
    C --> D["EU to UK map"]
    B --> E["Report<br/>numbers by code"]
    C --> E
    D --> E
    E --> F["Evaluation<br/>author's labels, manual audit, planted faults"]
```

| Stage | Package | What it does |
|---|---|---|
| Audit runner | `src/audit_runner/` | Data quality, accuracy, fairness, robustness, SHAP explanations, record keeping and a model card, on a logistic regression and a random forest |
| Regulation mapper | `src/regulation_mapper/` | Downloads the official texts, splits them into paragraph chunks, embeds them, extracts requirements with an LLM, classifies the risk tier, maps EU requirements to UK principles and ICO guidance |
| Reporting | `src/reporting/` | Fills report templates with numbers from code, adds an optional narrative and re-reads the report with a verifier |
| Evaluation | `src/evaluation/` | Compares every stage with the author's own labels, a manual audit and planted faults |
| App | `src/app/` | Streamlit front end |

Every LLM answer must quote the passage it cites word for word; a cited id must be among the passages shown. A check passes or fails only when its whole interval is on one side of its threshold; every threshold is a heuristic, not a legal limit.
