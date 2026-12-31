<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:257DE0,50:6C5CE7,100:F47230&height=160&section=header&text=AI%20AUDIT%20ACT%20KP26&fontColor=ffffff&fontSize=44&desc=Auditing%20an%20AI%20system%20against%20the%20EU%20AI%20Act%2C%20compared%20with%20UK%20expectations&descSize=15&descAlignY=72" alt="AI AUDIT ACT KP26" width="100%"/>
</p>

**Release v1.0.1 on Zenodo:** [10.5281/zenodo.25635892](https://doi.org/10.5281/zenodo.25635892) (all versions: [10.5281/zenodo.25635254](https://doi.org/10.5281/zenodo.25635254))  
**Results deposit on OSF (not a preregistration):** [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S)  
**[Try the live demo](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/demo/)** · [Live page](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/) · [Wiki](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/wiki)

# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
*Conducted independently; not an official Brunel University London project.*  
**Contact:** KP26 Research Lab, kp26.research.lab@gmail.com · Built with [the KP26 Method](https://github.com/keyur140/kp26-method)

**Use of AI assistance:** The research idea, questions, design and every key decision are the author's. An AI assistant (Claude, by Anthropic) was used under the author's direction to help write and test code and to draft documents; the author reviewed all outputs and takes full responsibility for the work. Separately, the pipeline itself calls an LLM (`claude-opus-5-5` through the Anthropic API) to extract requirements, classify the risk tier and map EU requirements to UK expectations. Every LLM answer must quote the passage it cites word for word, and a checker rejects any report sentence with a number the code did not compute. Every gold judgement (tiers, expected passages, correctness and status labels) is the author's own; the wording of the retrieval questions and risk-case descriptions was drafted by the assistant and chosen by the author, a limitation recorded in [`docs/research_log.md`](docs/research_log.md) (decision D31, 2026-10-23).

**Licence:** code AGPL-3.0-only ([`LICENSE`](LICENSE)) or a paid commercial licence ([`COMMERCIAL.md`](COMMERCIAL.md)); documents, figures, results and the author's gold labels CC BY 4.0 ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). The regulation texts and the dataset keep their own terms ([`NOTICE.md`](NOTICE.md)). **Not legal advice.**

[![Zenodo DOI](https://img.shields.io/badge/Zenodo-10.5281%2Fzenodo.25635892-257de0)](https://doi.org/10.5281/zenodo.25635892)
[![OSF DOI](https://img.shields.io/badge/OSF-10.17605%2FOSF.IO%2F8AP4S-257de0)](https://doi.org/10.17605/OSF.IO/8AP4S)
![Status](https://img.shields.io/badge/results-frozen%20(dissertation--results--v1)-257de0)
![Python](https://img.shields.io/badge/python-3.11%2B-257de0)
[![Try the live demo](https://img.shields.io/badge/live%20demo-be%20the%20auditor-f47230)](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/demo/)
[![Read the guided tour](https://img.shields.io/badge/start%20here-guided%20tour-f47230)](docs/GUIDE.md)
[![tests](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/actions/workflows/tests.yml/badge.svg)](https://github.com/keyur140/AI-Audit-Early-Act-Kp26/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/ai-audit-act-kp26?label=PyPI&color=257de0)](https://pypi.org/project/ai-audit-act-kp26/)
[![Hugging Face Space](https://img.shields.io/badge/Hugging%20Face-Space-f47230)](https://huggingface.co/spaces/kp26-research-lab/ai-audit-early-act-kp26)
![Code licence](https://img.shields.io/badge/code-AGPL--3.0%20%2B%20commercial-00b894)
![Docs licence](https://img.shields.io/badge/docs%20%26%20data-CC%20BY%204.0-00b894)
![KP26](https://img.shields.io/badge/KP26%20Method-level%202%20(honest)-6c5ce7)
![EU AI Act](https://img.shields.io/badge/EU%20AI%20Act-Articles%209%E2%80%9315-f47230)
![LLM](https://img.shields.io/badge/LLM-Claude%20Opus%205.5-6c5ce7)
![ORCID](https://img.shields.io/badge/ORCID-0009--0008--5261--043X-a6ce39)

## 👋 Start here

| You are... | Read this |
|---|---|
| 🙂 **Anyone**, no computer knowledge needed | [The guided tour](docs/GUIDE.md), layer one: a few minutes, with pictures |
| 🎮 **Someone who would rather try it** | [The live demo](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/demo/): move the limits, guess against the program, try to fool the quote checker |
| 🎓 **A student, auditor or policy person** | [The guided tour](docs/GUIDE.md), layer two, then [what we claim and what we do not](docs/CLAIMS.md) |
| 🔬 **A reviewer or researcher** | [All results](docs/RESULTS.md), [how solid they are](docs/ROBUSTNESS.md), [attack tests](docs/ATTACKS.md), [how to repeat the study](REPRODUCE.md) |
| 💻 **A developer** | [Quick start](#quick-start) and [project layout](#project-layout) |

![How it works in seven steps](docs/img/how_it_works.png)

> ⚖️ **Which law?** The study read the EU AI Act as first published on 12 July 2024. Parts of it changed on 27 July 2026. Before you quote a duty as today's law, see [which law did we read?](docs/LAW_VERSION.md)

**The same in more detail.** Blue is ordinary code, orange is the language model, green is a person.

```mermaid
flowchart LR
    A["🏦 System under audit<br/>German Credit models<br/>+ operator's prediction log"]:::sys --> B["🔧 Audit runner<br/>data quality, accuracy,<br/>fairness, robustness,<br/>SHAP, logging, model card"]:::run
    R["📜 Official texts<br/>EU AI Act, UK white paper,<br/>ICO guidance (hashed)"]:::src --> C["📚 Regulation mapper<br/>chunks + embeddings,<br/>LLM extracts requirements<br/>and the risk tier"]:::llm
    C --> D["🇬🇧 EU to UK map<br/>align / differ /<br/>no counterpart,<br/>verbatim quotes"]:::llm
    B --> E["📝 Report<br/>numbers by code,<br/>every claim cited,<br/>verifier re-reads it"]:::rep
    C --> E
    D --> E
    E --> F["🧑‍⚖️ Evaluation<br/>against the author's labels,<br/>manual audit,<br/>planted faults"]:::eval
    classDef sys fill:#ffffff,stroke:#5f6b7a,color:#123
    classDef run fill:#257de0,stroke:#257de0,color:#fff
    classDef src fill:#ffffff,stroke:#5f6b7a,color:#123
    classDef llm fill:#f47230,stroke:#f47230,color:#fff
    classDef rep fill:#257de0,stroke:#257de0,color:#fff
    classDef eval fill:#00b894,stroke:#00b894,color:#fff
```

```mermaid
timeline
    title Project timeline (2026)
    13 Oct : Baseline models : Audit runner : Regulations downloaded and hashed
    16 Oct : Report, verifier, app : First real LLM runs : Version 2 (interval-based statuses)
    17 Oct : AI-drafted gold data withdrawn : Independent labelling set up
    23 Oct : Author's own gold labels : Risk classifier on the author's cases : Results frozen
    25 Dec : KP26 standards : Second checker and attack tests : Check against the changed law
```

---

## What it does, in one paragraph

The EU AI Act sets legal duties for high-risk AI systems (risk management, data governance, record keeping, transparency, human oversight, accuracy and robustness), but it sets almost no numbers, so an audit has to turn legal text into tests. This project builds and evaluates a prototype that does exactly that. It downloads the official texts, lets an LLM extract the concrete requirements of Articles 9 to 15 and decide the system's risk tier, quoting the passage behind every answer. It runs technical checks on a real credit-scoring model, maps every EU requirement to the UK's principles-based expectations, and writes an audit report in which code inserts every number and a verifier re-reads every claim. It then measures how far that automated audit can be trusted, against the author's own labels and a manual audit.

## In easy words

- **The problem:** checking an AI system against a law is slow, expert work, and the law rarely says "accuracy must be above X".
- **What we do:** a program reads the law, turns it into a checklist, tests the AI system against it and writes the report, showing its evidence at every step.
- **What we found:** the program is good at finding and quoting the requirements, but poor at judging which of them a machine can test. Its audit agrees only moderately with a human auditor, and it catches strong planted faults but often misses moderate ones. Every result, including the failures, is below.

<!-- kp26:results:start -->
## Results at a glance

*Rendered by `python tools/make_docs.py` from the frozen results (tag `dissertation-results-v1`). Every number below is traced to a named fact in [`docs/kp26/facts.json`](docs/kp26/facts.json); CI fails if one is typed or edited by hand. The full tables are in [`docs/RESULTS.md`](docs/RESULTS.md) and [`docs/results_chapter/`](docs/results_chapter/INDEX.md).*

| Stage | What was measured | Result | Verdict |
|---|---|---|---|
| 🔧 Technical audit | 33 check results on the data and 2 models (German Credit, 800 training and 200 test rows) | 19 pass · 13 needs review · 1 fail | 🟢 runs end to end |
| 📜 Requirement extraction | 120 requirements from Articles 9 to 15; precision on 40 that the author judged | **92.5%** (95% Wilson interval 80.1% to 97.4%) | 🟢 strong |
| 🧭 Reach of the tests | 110 requirements that apply to this system | 31 have some automated evidence · 79 need a person | 🟡 tests cover a part |
| 🔎 Grounding | Quotes that do not occur in the cited passage, over 5 runs | **0.0%** invented · 2.2% too short to verify | 🟢 strong |
| 🏷️ Testability labels | Agreement with the author on 37 requirements | 21.6% · Cohen's kappa **0.01** | 🔴 no better than chance |
| 📚 Retrieval | 7 gold questions over the Act | MRR **0.71** · right passage first 57% · in top three 86% | 🟡 mixed, few questions |
| 🇬🇧 EU beside UK | 110 requirements compared by the LLM, not checked by a person | 10 align · 74 differ · 26 no counterpart found | 🟡 depends on the prompt |
| ⚖️ Risk tier | 10 cases × 3 runs (Opus) | **70%** accuracy · 100% of cases identical across runs · 0% ungrounded | 🟡 mixed |
| 🧑‍⚖️ Against a manual audit | 10 checks that the author audited by hand | 60% agreement · kappa **0.45** · the author agreed with the reasoning on 8 of 10 | 🟡 moderate |
| 🧪 Planted faults | Biased sample and flipped labels, 20 runs per cell | strongest faults caught in 100% and 100% of runs; moderate faults often missed | 🟡 strong faults only |
| 📝 Prediction log faults | 5 broken-log scenarios | 5 caught · 0% false alarms on the clean log | 🟢 strong |
| ✍️ LLM narrative | Sentences rejected by the number checker, 5 runs | 16.8% rejected, all for a number the model wrote | 🟢 guard works |

**Is the evidence sound?** A second checker works the results out again with its own formulas. We also changed the evidence on purpose 1,144 times, one change at a time, and the content checks noticed 1,019: see [`docs/ATTACKS.md`](docs/ATTACKS.md).

**Against simple baselines** (chosen after the freeze, so context rather than a test): risk tier 70% against 40% for always giving the most common label · retrieval MRR 0.71 against 0.50 for keyword search · manual-audit agreement 60% against 50% · testability labels 21.6% against 62.2%, **worse than the baseline**. The question sets are small and the intervals wide: see [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md).

**Beside published work** (other data and rules, so not a ranking): risk level 70% here and 71% in a published AI Act benchmark (March 2026) · agreement with a person, kappa 0.45 here and weighted kappa 0.62 to 0.86 with three legal experts per text (February 2026). Seven sources with dates and links: [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md#second-beside-published-results).

![Exam results, one dot per answer](docs/img/exam_results.png)

![How well each stage did](docs/img/scoreboard.png)

![Each stage against a simple baseline](docs/img/benchmarks.png)

![Planted faults: share of runs in which each check fails](docs/img/seeded_faults.png)

More charts: [fairness](docs/img/fairness.png) · [reach of the tests](docs/img/coverage.png) · [EU beside UK](docs/img/uk_comparison.png) · [attack tests](docs/img/attacks.png) · [check results by status](docs/img/audit_status.png) · [requirements per article](docs/img/requirements_by_article.png) · [retrieval](docs/img/retrieval.png) · [agreement and kappa](docs/img/agreement_kappa.png) · [risk cases](docs/img/risk_cases.png)
<!-- kp26:results:end -->

## Check it yourself in one minute

You need Python and nothing else. No account, no key, no installation:

```bash
git clone https://github.com/keyur140/AI-Audit-Early-Act-Kp26 && cd AI-Audit-Early-Act-Kp26
python verify.py
```

It compares every file with its fingerprint, and a second program works out the results again with its own formulas. It must end with `ALL CHECKS PASSED`. More ways to check: [`REPRODUCE.md`](REPRODUCE.md).

## Quick start

**Python package:** `pip install ai-audit-act-kp26` ([PyPI](https://pypi.org/project/ai-audit-act-kp26/)). The package has its own version numbers, separate from the research releases; [what changed in each](packaging/PUBLISHING.md). Try it in the browser on the [Hugging Face Space](https://huggingface.co/spaces/kp26-research-lab/ai-audit-early-act-kp26).

For the full repository, Python 3.11 or newer. macOS or Linux:

```bash
git clone https://github.com/keyur140/AI-Audit-Early-Act-Kp26 && cd AI-Audit-Early-Act-Kp26
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt kp26kit
pytest                                          # the whole test suite, no API key needed
python -m kp26kit status freeze/FREEZE.json     # MATCHES_FREEZE: you have the frozen state of the study
streamlit run src/app/app.py                    # the app in your browser
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt kp26kit
$env:PYTHONPATH = "src"
```

The stages that call the LLM need an Anthropic API key. Copy [`.env.example`](.env.example) to `.env` and fill in `ANTHROPIC_API_KEY`. The `.env` file is git-ignored; never commit a key. Exact package versions of the last full test run are in [`requirements-lock.txt`](requirements-lock.txt).

## Run the pipeline

All commands run from the project root with the virtual environment active.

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
| 8. Generate the report | `python -m reporting` (add `--llm` for narrative sentences) | `reports/audit_report.md`, `.html`, `.pdf` |
| 9. Open the app | `streamlit run src/app/app.py` | browser page |
| 10. Run the evaluation | `python -m evaluation` (add `--llm` for the LLM stages) | `results/evaluation/` |
| 11. Rebuild the results chapter | `python -m evaluation.results_chapter` | `docs/results_chapter/` |
| 12. Rebuild the numbers and charts of all pages | `python tools/kp26_facts.py && python tools/attack_tests.py && python tools/kp26_facts.py && python tools/make_visuals.py && python tools/make_docs.py && python tools/make_docs_pdfs.py` | `docs/kp26/`, `docs/img/`, `docs/RESULTS.md` |

Step 2a stands in for the operator of a deployed system handing over its prediction log. The audit only reads that log; it never writes the log it checks. Notebooks 01 to 05 show each stage with explanations. Rerunning steps 6, 7 or 10 with `--llm` changes the frozen results: do it on a separate branch (see [Frozen state](#-frozen-state-and-how-to-check-it)).

## 🧊 Frozen state and how to check it

The frozen state of the study is the git tag **`dissertation-results-v1`**. [`freeze/FREEZE.json`](freeze/FREEZE.json) fingerprints, with SHA-256 and a Merkle root, every file that produced or holds a result: `src/`, `tests/`, `data/gold/`, `data/processed/`, `regulations/`, `results/`, `reports/`, `docs/results_chapter/`, `notebooks/`, `requirements.txt` and `pyproject.toml`. A file changed, removed or added in those folders shows up at once:

```bash
python verify.py                                 # everything below in one go, plus the second checker
python -m kp26kit status freeze/FREEZE.json      # MATCHES_FREEZE, or the list of what changed
python -m kp26kit verify . --strict              # every tracked file against SHA256SUMS.txt
python tools/make_docs.py --check                # every number on the rendered pages traced to a fact
```

CI runs all of them, the tests and the attack tests on every push. New experiments go on a branch, never on the frozen files.

## 📚 All documents

| Page | What it answers |
|---|---|
| 📄 [All main pages as PDF](docs/pdf/) | To read offline, print or share |
| [Guided tour](docs/GUIDE.md) | What is this, from easy words to the details |
| [Results](docs/RESULTS.md) · [Benchmarks](docs/BENCHMARKS.md) | What came out, is it better than a very simple method, and what did others publish? |
| [Claims](docs/CLAIMS.md) · [Robustness](docs/ROBUSTNESS.md) | What may I conclude, and how solid is it? |
| [Attack tests](docs/ATTACKS.md) · [Threat model](docs/THREAT_MODEL.md) | Would a mistake or a fake be noticed? |
| [The author's labels](docs/LABELS.md) | Who wrote the right answers, and how? |
| [Law version](docs/LAW_VERSION.md) | Is this still the law today? |
| [Repeat the study](REPRODUCE.md) · [Responsible use](RESPONSIBLE_USE.md) | How do I check it, and what must I not use it for? |
| [Audit report](reports/audit_report.md) | The report the program wrote |
| [Research log](docs/research_log.md) · [Decisions](DECISIONS.md) · [Deviations](DEVIATIONS.md) · [Issues](ISSUES.md) | How it was made, and what went wrong |

## Project layout

| Folder | What is there |
|---|---|
| `src/audit_runner/` | Technical checks: data quality, accuracy, fairness, robustness, explainability, record keeping, model card |
| `src/regulation_mapper/` | Download, parsing and chunking of the regulations, retrieval, requirement extraction, risk tier, EU to UK comparison |
| `src/reporting/` | Report templates, placeholders for numbers, optional narrative, verifier |
| `src/app/` | Streamlit front end |
| `src/evaluation/` | Evaluation harness, seeded faults, timer, results chapter |
| `data/gold/` | The author's own labels, explained in [`docs/LABELS.md`](docs/LABELS.md) (the `README.md` in that folder is an older state) |
| `data/processed/` | System profile, system description and model card facts |
| `regulations/` | Raw downloads (byte-identical, hashed in `raw/manifest.json`), clean chunks and `SOURCES.md` |
| `results/`, `reports/` | Frozen outputs; `v1/` folders keep version 1 for comparison; `withdrawn_ai_draft_gold/` keeps withdrawn results as a record |
| `docs/` | Research log, results chapter tables and figures, [`RESULTS.md`](docs/RESULTS.md), charts, KP26 facts and traces |
| `tools/`, `verify.py` | Facts, charts, rendered pages, second checker, attack tests, law check, PDFs, packaging, OSF deposit |
| `checks/` | Tests of the checkers themselves |
| `freeze/`, `SHA256SUMS.txt` | Freeze lock and file fingerprints |
| `docs/demo/` | The live demo: one page, its script, and the saved results it shows (made by `tools/make_demo.py`) |
| `osf/` | The text of the OSF deposit |
| `wiki/` | Pages for the GitHub wiki (synced by the `wiki-sync` workflow) |
| `tests/` | pytest tests for everything in `src/` |

## The KP26 habits in this project

| Habit | Here |
|---|---|
| 🧊 Freeze first | Results frozen at `dissertation-results-v1`; `freeze/FREEZE.json` and `kp26kit status` ([`DEVIATIONS.md`](DEVIATIONS.md): the plan itself was not frozen before the run) |
| 🎲 One master seed | `random_state` in `AuditConfig`, saved in every `audit_results.json`; sample seeds written in the research log |
| 🔏 Fingerprint everything | `SHA256SUMS.txt`, `freeze/FREEZE.json`, `regulations/raw/manifest.json`, model fingerprints in every run |
| 🧮 Code writes every number | Report numbers by placeholder (D19), results chapter by `evaluation.results_chapter`, README and `RESULTS.md` by `tools/make_docs.py` with a trace |
| ✅ Proof it works first | Planted faults with a clean control run, a pytest suite for every stage, the verifier on every report, attack tests on the evidence |
| 📢 Report everything | [`ISSUES.md`](ISSUES.md), [`DECISIONS.md`](DECISIONS.md), [`DEVIATIONS.md`](DEVIATIONS.md), withdrawn results kept and labelled |

The item-by-item score against the KP26 checklist, with a pointer for every item, is in [`docs/KP26_CHECKLIST.md`](docs/KP26_CHECKLIST.md).

## Limits

The prototype gives technical evidence, not a legal opinion. It was tested on one dataset of a thousand rows and one kind of system, every threshold is a heuristic, LLM answers cannot be pinned to a seed, the law has changed in part since ([`docs/LAW_VERSION.md`](docs/LAW_VERSION.md)), and the gold labels come from one person. **How the labels were made:** every judgement is the author's, but the AI assistant offered the wording of the retrieval questions, the risk-case descriptions and the options for the manual-audit criteria, from which the author chose; it also helped to write the notebook that measured the manual audit with those criteria. After seeing the Act's passages the author changed the expected tier of some risk cases; the status line of each file in `data/gold/` says which. The full register (L1 to L30) is in [`docs/research_log.md`](docs/research_log.md#limitations); open problems are in [`ISSUES.md`](ISSUES.md).

## Cite

See [`CITATION.cff`](CITATION.cff) (GitHub's "Cite this repository" button reads it).

> PATEL, K. S. (2026). *AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations* (version 1.0.1; results frozen at the tag `dissertation-results-v1`). KP26 Research Lab. https://doi.org/10.5281/zenodo.25635892

The finished results are also deposited on OSF: [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S).

---

<p align="center"><sub>AI AUDIT ACT KP26 · KEYUR SHAILESHKUMAR PATEL · KP26 Research Lab · 2026</sub></p>
