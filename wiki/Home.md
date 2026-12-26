# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
*Conducted independently; not an official Brunel University London project.*  
**Contact:** KP26 Research Lab, kp26.research.lab@gmail.com  
**Release v1.0.1 on Zenodo:** [10.5281/zenodo.25635892](https://doi.org/10.5281/zenodo.25635892)  
**Results deposit on OSF (not a preregistration):** [10.17605/OSF.IO/8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S) · [Live page](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/)

**Use of AI assistance:** The research idea, questions, design and every key decision are the author's. An AI assistant (Claude, by Anthropic) was used under the author's direction to help write and test code and to draft documents; the author reviewed all outputs and takes full responsibility for the work. Every gold judgement is the author's own; some question and case wording was drafted by the assistant and chosen by the author (research log, 2026-10-23).

**New here? Read the [[guided tour|Guided-tour]].** It needs no computer knowledge. Would you rather try it? Open the [live demo](https://keyur140.github.io/AI-Audit-Early-Act-Kp26/demo/).

![How it works in seven steps](img/how_it_works.png)

## The question

Can an LLM-based pipeline turn the requirements of the EU AI Act into tests, run them on a real machine-learning system, compare them with the UK's principles-based expectations, and write an audit report that holds up against a human auditor?

## In easy words

- The program reads the law, turns it into a checklist, tests a credit-scoring model against it and writes the report, showing its evidence at every step.
- It is good at finding and quoting the requirements, poor at judging which of them a machine can test, and only moderately in line with a human auditor.
- Every result, including what did not work, is on the [[Results|Results]] page.

![Headline results](img/scoreboard.png)

**Which law?** The study read the EU AI Act as first published on 12 July 2024. Parts of it changed in July 2026: see `docs/LAW_VERSION.md` in the repository.

**Not legal advice.** The tool gives technical evidence about an AI system, not a compliance decision.
