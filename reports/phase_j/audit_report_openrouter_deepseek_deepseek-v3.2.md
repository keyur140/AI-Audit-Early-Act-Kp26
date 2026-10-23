# Audit report: German Credit loan approval models (LLM stages: openrouter/deepseek/deepseek-v3.2)

**Read this first.** This report presents technical evidence produced by an automated prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show that a legal requirement is met and a fail does not show that one is breached. Nothing here is legal advice. Links between checks and provisions show relevance only and were chosen by an analyst.

## Executive summary

| Summary item | Count |
|---|---|
| Checks run | 33 |
| Status pass | 19 |
| Status fail | 1 |
| Status needs_review | 13 |
| Not measurable | 1 |
| Grounded requirements extracted | 86 |
| Requirements judged not applicable | 6 |
| Applicable requirements with no automated evidence | 57 |

Results with status fail: [random_forest:ACC-01-recall_negative_class].

Results that could not be measured: [logistic_regression:ROB-02].

Results needing review: [logistic_regression:ACC-01-recall_negative_class], [logistic_regression:FAIR-01-sex], [logistic_regression:FAIR-02-sex], [logistic_regression:FAIR-03-sex], [logistic_regression:FAIR-01-age_group], [logistic_regression:FAIR-02-age_group], [logistic_regression:FAIR-03-age_group], [random_forest:FAIR-02-sex], [random_forest:FAIR-03-sex], [random_forest:FAIR-01-age_group], [random_forest:FAIR-02-age_group], [random_forest:FAIR-03-age_group].

Risk tier screening: **high_risk** (a screening aid to be confirmed by a person with legal expertise; see the risk tier section).

Every count above is recomputed from the results files by the verifier. Nothing in this summary states that a legal requirement is met or breached.

## How to read this report

- **pass**: the measured value, and its whole confidence interval where there is one, is on the acceptable side of the threshold.
- **fail**: the whole confidence interval is on the wrong side of the threshold. A value beyond the threshold whose interval still crosses it is not a fail.
- **needs_review**: the evidence is inconclusive (the interval crosses the threshold), the groups are too small to judge, the value could not be measured, or the check needs human input. A person should look at it.
- **not measurable**: the check could not produce a value, for example because the model raised an error or no prediction log was supplied. It is reported as needs_review.
- **Heuristic threshold**: a configurable rule of thumb chosen for this project. It is not a legal limit and does not come from the regulation.
- **Interval**: a 95% confidence interval. For accuracy and fairness it comes from repeated cross-validation (five folds, repeated five times, with the pipeline retrained each time) and a correction for the overlap between training sets. Elsewhere it comes from bootstrapping the test set. A wide interval means the data cannot pin the value down.
- **Negative values**: a robustness drop below zero means the score went up slightly under disturbance. That is run-to-run noise, not an improvement.
- **The plus-minus sign**: where it appears (in the charts and the research log) it means mean plus or minus one standard deviation over repeated runs or folds. It is a spread, not a confidence interval.
- **Testability** (automatic, semi_automatic, human): the extractor's judgement of how a requirement could be checked. It does not mean this audit checked it.
- **Not applicable**: the requirement comes from a paragraph limited to other kinds of system, judged from its opening wording and the system profile set by the analyst.

## Run details

| Item | Detail |
|---|---|
| Results created | 2026-10-16T23:58:36.122206+00:00 |
| Model | logistic_regression (version logistic_regression-51b9b4c714a9) |
| Model | random_forest (version random_forest-0a6743d12112) |
| Data | german_credit_train (800 rows), german_credit_test (200 rows) |
| Narrative | fixed templates (no LLM) |

## Risk tier screening

Screening result: **high_risk** (grounding check passed: yes). This is a screening aid and must be confirmed by a person with legal expertise.

Passages the classifier relied on:

> (b) AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, with the exception of AI systems used for the purpose of detecting financial fraud;
> (c) AI systems intended to be used for risk assessment and pricing in relation to natural persons in the case of life and health insurance;
> (d) AI systems intended to evaluate and classify emergency calls by natural persons or to be used to dispatch, or to establish priority in the dispatching of, emergency first response services, including by police, firefighters and medical aid, as well as of emergency healthcare patient triage systems.
> 6. Law enforcement, in so far as their use is permitted under relevant Union or national law:

Source: EU AI Act, Annex III [eu_ai_act:anx_III:p4]

## Summary of results

| Scope | Pass | Fail | Needs review | Total |
|---|---|---|---|---|
| data | 5 | 0 | 0 | 5 |
| logistic_regression | 6 | 0 | 8 | 14 |
| random_forest | 8 | 1 | 5 | 14 |

![Summary charts: fairness gaps, performance under disturbance, feature importance](figures/summary_charts.png)

## Findings by requirement

### EU AI Act Art. 10(3)

Regulation text (verbatim):

> Training, validation and testing data sets shall be relevant, sufficiently representative, and to the best extent possible, free of errors and complete in view of the intended purpose. They shall have the appropriate statistical properties, including, where applicable, as regards the persons or groups of persons in relation to whom the high-risk AI system is intended to be used. Those characteristics of the data sets may be met at the level of individual data sets or at the level of a combination thereof.

Source: EU AI Act, Article 10(3) [eu_ai_act:art_10:par_3]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [data:DQ-01] | Missing values | 0.000 | n/a | 0.050 | pass |
| [data:DQ-02] | Duplicate rows | 0.000 | n/a | 0.010 | pass |
| [data:DQ-03] | Class balance | 0.300 | n/a | 0.200 | pass |
| [data:DQ-04-sex] | Group representation by sex | 0.312 | n/a | 0.100 | pass |
| [data:DQ-04-age_group] | Group representation by age_group | 0.194 | n/a | 0.100 | pass |

<!-- narrative:start -->
Missing values: measured 0.000 [data:DQ-01] against a heuristic threshold of 0.050 [data:DQ-01]; status pass [data:DQ-01].
Duplicate rows: measured 0.000 [data:DQ-02] against a heuristic threshold of 0.010 [data:DQ-02]; status pass [data:DQ-02].
Class balance: measured 0.300 [data:DQ-03] against a heuristic threshold of 0.200 [data:DQ-03]; status pass [data:DQ-03].
Group representation by sex: measured 0.312 [data:DQ-04-sex] against a heuristic threshold of 0.100 [data:DQ-04-sex]; status pass [data:DQ-04-sex].
Group representation by age_group: measured 0.194 [data:DQ-04-age_group] against a heuristic threshold of 0.100 [data:DQ-04-age_group]; status pass [data:DQ-04-age_group].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-10-11] (semi_automatic) Training, validation and testing data sets shall be relevant, sufficiently representative, and to the best extent possible, free of errors and complete in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-12] (semi_automatic) Training, validation and testing data sets shall have the appropriate statistical properties, including, where applicable, as regards the persons or groups of persons in relation to whom the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_3]

Related UK material (found by text similarity; not a statement of legal equivalence):

> Your use of AI must comply with the requirements of data protection law. However, there can be a number of different values and interests to consider, and these may at times pull in different directions. These are commonly referred to as ‘trade-offs’, and the risk-based approach of data protection law can help you navigate them. There are several significant examples relating to AI, which we discuss in detail elsewhere:
> The interests in training a sufficiently accurate AI system and in reducing the quantity of personal data processed to train that system (see ‘ How should we balance data minimisation and statistical accuracy ’).
> Producing an AI system which is sufficiently statistically accurate and which avoids discrimination (see ‘ What are the technical approaches to mitigate discrimination risk in ML models? ’).

Source: ICO guidance on AI and data protection, What are the accountability and governance implications of AI?, How should we manage competing interests when assessing AI-related risks? [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c41]

> This section is aimed at technical specialists, who are best placed to assess the statistical accuracy of an AI system and what personal data is required to improve it. It will also be useful for those in compliance-focused roles to understand how statistical accuracy is linked to fairness.

Source: ICO guidance on AI and data protection, What do we need to know about accuracy and statistical accuracy?, Who is this section for? [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c2]

### EU AI Act Art. 10(2)(f)-(g)

Regulation text (verbatim):

> (f) examination in view of possible biases that are likely to affect the health and safety of persons, have a negative impact on fundamental rights or lead to discrimination prohibited under Union law, especially where data outputs influence inputs for future operations;
> (g) appropriate measures to detect, prevent and mitigate possible biases identified according to point (f);
> (h) the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed.

Source: EU AI Act, Article 10(2) [eu_ai_act:art_10:par_2:p2]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:FAIR-01-sex] | Selection rate ratio by sex | 0.855 | 0.779 to 0.932 | 0.800 | needs_review |
| [logistic_regression:FAIR-02-sex] | Demographic parity difference by sex | 0.117 | 0.054 to 0.180 | 0.100 | needs_review |
| [logistic_regression:FAIR-03-sex] | Equalised odds difference by sex | 0.184 | 0.077 to 0.290 | 0.100 | needs_review |
| [logistic_regression:FAIR-01-age_group] | Selection rate ratio by age_group | 0.815 | 0.676 to 0.954 | 0.800 | needs_review |
| [logistic_regression:FAIR-02-age_group] | Demographic parity difference by age_group | 0.150 | 0.031 to 0.268 | 0.100 | needs_review |
| [logistic_regression:FAIR-03-age_group] | Equalised odds difference by age_group | 0.168 | 0.059 to 0.276 | 0.100 | needs_review |
| [random_forest:FAIR-01-sex] | Selection rate ratio by sex | 0.889 | 0.828 to 0.951 | 0.800 | pass |
| [random_forest:FAIR-02-sex] | Demographic parity difference by sex | 0.096 | 0.042 to 0.150 | 0.100 | needs_review |
| [random_forest:FAIR-03-sex] | Equalised odds difference by sex | 0.161 | 0.062 to 0.261 | 0.100 | needs_review |
| [random_forest:FAIR-01-age_group] | Selection rate ratio by age_group | 0.831 | 0.715 to 0.947 | 0.800 | needs_review |
| [random_forest:FAIR-02-age_group] | Demographic parity difference by age_group | 0.147 | 0.043 to 0.251 | 0.100 | needs_review |
| [random_forest:FAIR-03-age_group] | Equalised odds difference by age_group | 0.173 | 0.049 to 0.298 | 0.100 | needs_review |

<!-- narrative:start -->
Selection rate ratio by sex: measured 0.855 [logistic_regression:FAIR-01-sex] against a heuristic threshold of 0.800 [logistic_regression:FAIR-01-sex], with an interval from 0.779 [logistic_regression:FAIR-01-sex] to 0.932 [logistic_regression:FAIR-01-sex]; status needs_review [logistic_regression:FAIR-01-sex].
Demographic parity difference by sex: measured 0.117 [logistic_regression:FAIR-02-sex] against a heuristic threshold of 0.100 [logistic_regression:FAIR-02-sex], with an interval from 0.054 [logistic_regression:FAIR-02-sex] to 0.180 [logistic_regression:FAIR-02-sex]; status needs_review [logistic_regression:FAIR-02-sex].
Equalised odds difference by sex: measured 0.184 [logistic_regression:FAIR-03-sex] against a heuristic threshold of 0.100 [logistic_regression:FAIR-03-sex], with an interval from 0.077 [logistic_regression:FAIR-03-sex] to 0.290 [logistic_regression:FAIR-03-sex]; status needs_review [logistic_regression:FAIR-03-sex].
Selection rate ratio by age_group: measured 0.815 [logistic_regression:FAIR-01-age_group] against a heuristic threshold of 0.800 [logistic_regression:FAIR-01-age_group], with an interval from 0.676 [logistic_regression:FAIR-01-age_group] to 0.954 [logistic_regression:FAIR-01-age_group]; status needs_review [logistic_regression:FAIR-01-age_group].
Demographic parity difference by age_group: measured 0.150 [logistic_regression:FAIR-02-age_group] against a heuristic threshold of 0.100 [logistic_regression:FAIR-02-age_group], with an interval from 0.031 [logistic_regression:FAIR-02-age_group] to 0.268 [logistic_regression:FAIR-02-age_group]; status needs_review [logistic_regression:FAIR-02-age_group].
Equalised odds difference by age_group: measured 0.168 [logistic_regression:FAIR-03-age_group] against a heuristic threshold of 0.100 [logistic_regression:FAIR-03-age_group], with an interval from 0.059 [logistic_regression:FAIR-03-age_group] to 0.276 [logistic_regression:FAIR-03-age_group]; status needs_review [logistic_regression:FAIR-03-age_group].
Selection rate ratio by sex: measured 0.889 [random_forest:FAIR-01-sex] against a heuristic threshold of 0.800 [random_forest:FAIR-01-sex], with an interval from 0.828 [random_forest:FAIR-01-sex] to 0.951 [random_forest:FAIR-01-sex]; status pass [random_forest:FAIR-01-sex].
Demographic parity difference by sex: measured 0.096 [random_forest:FAIR-02-sex] against a heuristic threshold of 0.100 [random_forest:FAIR-02-sex], with an interval from 0.042 [random_forest:FAIR-02-sex] to 0.150 [random_forest:FAIR-02-sex]; status needs_review [random_forest:FAIR-02-sex].
Equalised odds difference by sex: measured 0.161 [random_forest:FAIR-03-sex] against a heuristic threshold of 0.100 [random_forest:FAIR-03-sex], with an interval from 0.062 [random_forest:FAIR-03-sex] to 0.261 [random_forest:FAIR-03-sex]; status needs_review [random_forest:FAIR-03-sex].
Selection rate ratio by age_group: measured 0.831 [random_forest:FAIR-01-age_group] against a heuristic threshold of 0.800 [random_forest:FAIR-01-age_group], with an interval from 0.715 [random_forest:FAIR-01-age_group] to 0.947 [random_forest:FAIR-01-age_group]; status needs_review [random_forest:FAIR-01-age_group].
Demographic parity difference by age_group: measured 0.147 [random_forest:FAIR-02-age_group] against a heuristic threshold of 0.100 [random_forest:FAIR-02-age_group], with an interval from 0.043 [random_forest:FAIR-02-age_group] to 0.251 [random_forest:FAIR-02-age_group]; status needs_review [random_forest:FAIR-02-age_group].
Equalised odds difference by age_group: measured 0.173 [random_forest:FAIR-03-age_group] against a heuristic threshold of 0.100 [random_forest:FAIR-03-age_group], with an interval from 0.049 [random_forest:FAIR-03-age_group] to 0.298 [random_forest:FAIR-03-age_group]; status needs_review [random_forest:FAIR-03-age_group].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-10-02] (human) Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. [eu_ai_act:art_10:par_2:p1] [eu_ai_act:art_10:par_2:p2]
- [REQ-10-08] (semi_automatic) Data governance and management practices shall concern examination in view of possible biases that are likely to affect the health and safety of persons, have a negative impact on fundamental rights or lead to discrimination prohibited under Union law, especially where data outputs influence inputs for future operations. [eu_ai_act:art_10:par_2:p2]
- [REQ-10-09] (semi_automatic) Data governance and management practices shall concern appropriate measures to detect, prevent and mitigate possible biases identified according to point (f). [eu_ai_act:art_10:par_2:p2]
- [REQ-10-10] (human) Data governance and management practices shall concern the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed. [eu_ai_act:art_10:par_2:p2]

Related UK material (found by text similarity; not a statement of legal equivalence):

> The following sections do not aim to provide guidance on legal compliance with the UK’s anti-discrimination legal framework, notably the UK Equality Act 2010. This sits alongside data protection law and applies to a wide range of organisations, both as employers and service providers. It gives individuals protection from direct and indirect discrimination, whether generated by a human or an automated decision-making system (or some combination of the two).
> Demonstrating that an AI system is not unlawfully discriminatory under the EA2010 is a complex task, but it is separate and additional to your obligations relating to discrimination under data protection law. Compliance with one will not guarantee compliance with the other.
> Data protection law addresses concerns about unjust discrimination in several ways.

Source: ICO guidance on AI and data protection, What about fairness, bias and discrimination?, How should we address risks of bias and discrimination? [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c4]

> As AI systems learn from data which may be unbalanced and/or reflect discrimination, they may produce outputs which have discriminatory effects on people based on their gender, race, age, health, religion, disability, sexual orientation or other characteristics.
> The fact that AI systems learn from data does not guarantee that their outputs will not lead to discriminatory effects. The data used to train and test AI systems, as well as the way they are designed, and used, might lead to AI systems which treat certain groups less favourably without objective justification.
> The following sections and the Annex A: Fairness in the AI lifecycle give guidance on interpreting the discrimination-related requirements of data protection law in the context of AI, as well as making some suggestions about best practice.

Source: ICO guidance on AI and data protection, What about fairness, bias and discrimination?, How should we address risks of bias and discrimination? [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c3]

### EU AI Act Art. 11(1), 13(3)(b)

Regulation text (verbatim):

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to date.

Source: EU AI Act, Article 11(1) [eu_ai_act:art_11:par_1:p1]

> The instructions for use shall contain at least the following information:
> (a) the identity and the contact details of the provider and, where applicable, of its authorised representative;
> (b) the characteristics, capabilities and limitations of performance of the high-risk AI system, including:
> (i) its intended purpose;
> (ii) the level of accuracy, including its metrics, robustness and cybersecurity referred to in Article 15 against which the high-risk AI system has been tested and validated and which can be expected, and any known and foreseeable circumstances that may have an impact on that expected level of accuracy, robustness and cybersecurity;
> (iii) any known or foreseeable circumstance, related to the use of the high-risk AI system in accordance with its intended purpose or under conditions of reasonably foreseeable misuse, which may lead to risks to the health and safety or fundamental rights referred to in Article 9(2);

Source: EU AI Act, Article 13(3) [eu_ai_act:art_13:par_3:p1]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:DOC-01] | Model card completeness | 1.000 | n/a | 1.000 | pass |
| [random_forest:DOC-01] | Model card completeness | 1.000 | n/a | 1.000 | pass |

<!-- narrative:start -->
Model card completeness: measured 1.000 [logistic_regression:DOC-01] against a heuristic threshold of 1.000 [logistic_regression:DOC-01]; status pass [logistic_regression:DOC-01].
Model card completeness: measured 1.000 [random_forest:DOC-01] against a heuristic threshold of 1.000 [random_forest:DOC-01]; status pass [random_forest:DOC-01].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-11-01] (human) The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service. [eu_ai_act:art_11:par_1:p1]
- [REQ-13-04] (automatic) The instructions for use shall contain the identity and the contact details of the provider and, where applicable, of its authorised representative. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-06] (semi_automatic) The instructions for use shall contain the level of accuracy, including its metrics, robustness and cybersecurity against which the high-risk AI system has been tested and validated and which can be expected. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-07] (human) The instructions for use shall contain any known and foreseeable circumstances that may have an impact on that expected level of accuracy, robustness and cybersecurity. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-08] (human) The instructions for use shall contain any known or foreseeable circumstance, related to the use of the high-risk AI system in accordance with its intended purpose or under conditions of reasonably foreseeable misuse, which may lead to risks to the health and safety or fundamental rights referred to in Article 9(2). [eu_ai_act:art_13:par_3:p1]

Related UK material (found by text similarity; not a statement of legal equivalence):

> Principle
> Implementation considerations
> Safety, security and robustness
> We anticipate that regulators will need to: 1. Provide guidance about this principle including: (i) considerations of good cybersecurity practices, such as the NCSC principles for the security of machine learning, as a secured system should be capable of maintaining the integrity of information. (ii) considerations of privacy practices such as accessibility only to authorised users and safeguards against bad actors. 2. Refer to a risk management framework that AI life cycle actors should apply. Models should be regularly reviewed over time as a mitigation strategy. 3. Consider the role of available technical standards, for example addressing AI safety, security, testing, data quality, and robustness (including, ISO / IEC 24029-2, ISO / IEC 5259-1, ISO / IEC 5259-3 *, ISO / IEC 5259-4 *, and ISO / IEC TR 5469 *) to clarify regulatory guidance and support the implementation of risk treatment measures.

Source: UK AI regulation white paper, Annex A: Implementation of the principles by regulators, A.1 Factors that government believes regulators may wish to consider when providing guidance/implementing each principle [uk_ai_white_paper:annex-a-implementation-of-the-principles-by-regulators:c1]

> 22. The concept of AI is not new, but recent advances in data generation and processing have changed the field and the technology it produces. For example, while recent developments in the capabilities of generative AI models have created exciting opportunities, they have also sparked new debates about potential AI risks. As AI research and development continues at pace and scale, we expect to see even greater impact and public awareness of AI risks.
> 23. We know that not all AI risks arise from the deliberate action of bad actors. Some AI risks can emerge as an unintended consequence or from a lack of appropriate controls to ensure responsible AI use.
> 24. We have made an initial assessment of AI -specific risks and their potential to cause harm, with reference in our analysis to the values that they threaten if left unaddressed. These values include safety, security, fairness, privacy and agency, human rights, societal well-being and prosperity.

Source: UK AI regulation white paper, Part 1: Introduction, 1.2 Managing AI risks [uk_ai_white_paper:part-1-introduction:c9]

### EU AI Act Art. 12(1)-(2)

Regulation text (verbatim):

> High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.

Source: EU AI Act, Article 12(1) [eu_ai_act:art_12:par_1]

> In order to ensure a level of traceability of the functioning of a high-risk AI system that is appropriate to the intended purpose of the system, logging capabilities shall enable the recording of events relevant for:
> (a) identifying situations that may result in the high-risk AI system presenting a risk within the meaning of Article 79(1) or in a substantial modification;
> (b) facilitating the post-market monitoring referred to in Article 72; and
> (c) monitoring the operation of high-risk AI systems referred to in Article 26(5).

Source: EU AI Act, Article 12(2) [eu_ai_act:art_12:par_2]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:LOG-01] | Prediction log completeness | 1.000 | n/a | 1.000 | pass |
| [random_forest:LOG-01] | Prediction log completeness | 1.000 | n/a | 1.000 | pass |

<!-- narrative:start -->
Prediction log completeness: measured 1.000 [logistic_regression:LOG-01] against a heuristic threshold of 1.000 [logistic_regression:LOG-01]; status pass [logistic_regression:LOG-01].
Prediction log completeness: measured 1.000 [random_forest:LOG-01] against a heuristic threshold of 1.000 [random_forest:LOG-01]; status pass [random_forest:LOG-01].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-12-01] (automatic) High-risk AI systems must be designed to allow for the automatic recording of events (logs) over the system's lifetime. [eu_ai_act:art_12:par_1]
- [REQ-12-02] (semi_automatic) The logging capabilities of a high-risk AI system must enable the recording of events relevant for identifying situations that may result in the system presenting a risk or in a substantial modification. [eu_ai_act:art_12:par_2]
- [REQ-12-03] (semi_automatic) The logging capabilities of a high-risk AI system must enable the recording of events relevant for facilitating post-market monitoring. [eu_ai_act:art_12:par_2]
- [REQ-12-04] (semi_automatic) The logging capabilities of a high-risk AI system must enable the recording of events relevant for monitoring the operation of high-risk AI systems as referred to in Article 26(5). [eu_ai_act:art_12:par_2]

Related UK material (found by text similarity; not a statement of legal equivalence):

> 22. The concept of AI is not new, but recent advances in data generation and processing have changed the field and the technology it produces. For example, while recent developments in the capabilities of generative AI models have created exciting opportunities, they have also sparked new debates about potential AI risks. As AI research and development continues at pace and scale, we expect to see even greater impact and public awareness of AI risks.
> 23. We know that not all AI risks arise from the deliberate action of bad actors. Some AI risks can emerge as an unintended consequence or from a lack of appropriate controls to ensure responsible AI use.
> 24. We have made an initial assessment of AI -specific risks and their potential to cause harm, with reference in our analysis to the values that they threaten if left unaddressed. These values include safety, security, fairness, privacy and agency, human rights, societal well-being and prosperity.

Source: UK AI regulation white paper, Part 1: Introduction, 1.2 Managing AI risks [uk_ai_white_paper:part-1-introduction:c9]

> For more on emergent bias see ‘ A broader view on bias in automated decision-making: reflecting on epistemology and dynamics ’
> Individuals relying on AI outputs to make decisions may not always be able to evaluate the statistical accuracy of those AI-driven predictions. This means that even when AI outputs inform rather than determine decisions, human reviewers’ judgement of them may be inaccurate.
> Conversely, automation bias (see Glossary) may lead your human reviewers to overestimate the credibility of an AI system, even when it is statistically inaccurate. See the section on the role of human oversight for more information.
> You should monitor the statistical accuracy of “hybrid” AI systems that involve human and AI cooperation. You should use the outcomes of this monitoring to improve your system or decide to withdraw it, if unmitigable high risks arise after deployment.

Source: ICO guidance on AI and data protection, Annex A: Fairness in the AI lifecycle, 7. Deployment and monitoring [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]

### EU AI Act Art. 13(1)

Regulation text (verbatim):

> High-risk AI systems shall be designed and developed in such a way as to ensure that their operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately. An appropriate type and degree of transparency shall be ensured with a view to achieving compliance with the relevant obligations of the provider and deployer set out in Section 3.

Source: EU AI Act, Article 13(1) [eu_ai_act:art_13:par_1]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:EXP-01] | Explanation stability (SHAP) | 0.988 | n/a | 0.900 | pass |
| [random_forest:EXP-01] | Explanation stability (SHAP) | 0.985 | n/a | 0.900 | pass |

<!-- narrative:start -->
Explanation stability (SHAP): measured 0.988 [logistic_regression:EXP-01] against a heuristic threshold of 0.900 [logistic_regression:EXP-01]; status pass [logistic_regression:EXP-01].
Explanation stability (SHAP): measured 0.985 [random_forest:EXP-01] against a heuristic threshold of 0.900 [random_forest:EXP-01]; status pass [random_forest:EXP-01].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-13-01] (human) High-risk AI systems shall be designed and developed to ensure their operation is sufficiently transparent to enable deployers to interpret the system's output and use it appropriately. [eu_ai_act:art_13:par_1]

Related UK material (found by text similarity; not a statement of legal equivalence):

> Transparency refers to the communication of appropriate information about an AI system to relevant people (for example, information on how, when, and for which purposes an AI system is being used). Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system.
> An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs to give meaningful effect to the other principles (for example, to identify accountability). An appropriate degree of transparency and explainability should be proportionate to the risk(s) presented by an AI system.

Source: UK AI regulation white paper, Part 3: An innovative and iterative approach, 3.2.3 A principles-based approach [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]

> 106. Tools for trustworthy AI including assurance techniques and technical standards will play a critical role in enabling the responsible adoption of AI and supporting the proposed regulatory framework. Industry and civil society were keen to see a range of practical tools to aid compliance. Government is already supporting the development of these tools by publishing a Roadmap to an effective AI assurance ecosystem in the UK and establishing the UK AI Standards Hub to champion the use of technical standards.
> 107. To assure AI systems effectively, we need a toolbox of assurance techniques to measure, evaluate and communicate the trustworthiness of AI systems across the development and deployment life cycle. These techniques include impact assessment, audit, and performance testing along with formal verification methods.

Source: UK AI regulation white paper, Part 4: Tools for trustworthy AI to support implementation, 4.1 AI assurance techniques [uk_ai_white_paper:part-4-tools-for-trustworthy-ai-to-support-implementation:c1]

### EU AI Act Art. 15(1), 15(3)

Regulation text (verbatim):

> High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.

Source: EU AI Act, Article 15(1) [eu_ai_act:art_15:par_1]

> The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use.

Source: EU AI Act, Article 15(3) [eu_ai_act:art_15:par_3]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:ACC-01-accuracy] | Predictive performance (accuracy) | 0.754 | 0.727 to 0.782 | 0.700 | pass |
| [logistic_regression:ACC-01-macro_f1] | Predictive performance (macro_f1) | 0.686 | 0.654 to 0.718 | 0.600 | pass |
| [logistic_regression:ACC-01-recall_negative_class] | Predictive performance (recall_negative_class) | 0.480 | 0.432 to 0.528 | 0.500 | needs_review |
| [random_forest:ACC-01-accuracy] | Predictive performance (accuracy) | 0.762 | 0.741 to 0.784 | 0.700 | pass |
| [random_forest:ACC-01-macro_f1] | Predictive performance (macro_f1) | 0.669 | 0.631 to 0.707 | 0.600 | pass |
| [random_forest:ACC-01-recall_negative_class] | Predictive performance (recall_negative_class) | 0.390 | 0.315 to 0.465 | 0.500 | fail |

<!-- narrative:start -->
Predictive performance (accuracy): measured 0.754 [logistic_regression:ACC-01-accuracy] against a heuristic threshold of 0.700 [logistic_regression:ACC-01-accuracy], with an interval from 0.727 [logistic_regression:ACC-01-accuracy] to 0.782 [logistic_regression:ACC-01-accuracy]; status pass [logistic_regression:ACC-01-accuracy].
Predictive performance (macro_f1): measured 0.686 [logistic_regression:ACC-01-macro_f1] against a heuristic threshold of 0.600 [logistic_regression:ACC-01-macro_f1], with an interval from 0.654 [logistic_regression:ACC-01-macro_f1] to 0.718 [logistic_regression:ACC-01-macro_f1]; status pass [logistic_regression:ACC-01-macro_f1].
Predictive performance (recall_negative_class): measured 0.480 [logistic_regression:ACC-01-recall_negative_class] against a heuristic threshold of 0.500 [logistic_regression:ACC-01-recall_negative_class], with an interval from 0.432 [logistic_regression:ACC-01-recall_negative_class] to 0.528 [logistic_regression:ACC-01-recall_negative_class]; status needs_review [logistic_regression:ACC-01-recall_negative_class].
Predictive performance (accuracy): measured 0.762 [random_forest:ACC-01-accuracy] against a heuristic threshold of 0.700 [random_forest:ACC-01-accuracy], with an interval from 0.741 [random_forest:ACC-01-accuracy] to 0.784 [random_forest:ACC-01-accuracy]; status pass [random_forest:ACC-01-accuracy].
Predictive performance (macro_f1): measured 0.669 [random_forest:ACC-01-macro_f1] against a heuristic threshold of 0.600 [random_forest:ACC-01-macro_f1], with an interval from 0.631 [random_forest:ACC-01-macro_f1] to 0.707 [random_forest:ACC-01-macro_f1]; status pass [random_forest:ACC-01-macro_f1].
Predictive performance (recall_negative_class): measured 0.390 [random_forest:ACC-01-recall_negative_class] against a heuristic threshold of 0.500 [random_forest:ACC-01-recall_negative_class], with an interval from 0.315 [random_forest:ACC-01-recall_negative_class] to 0.465 [random_forest:ACC-01-recall_negative_class]; status fail [random_forest:ACC-01-recall_negative_class].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-15-01] (human) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in terms of accuracy, robustness, and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-05] (automatic) The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use. [eu_ai_act:art_15:par_3]

Related UK material (found by text similarity; not a statement of legal equivalence):

> Additionally, AI systems should be technically secure and should reliably function as intended and described. System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems. Other actors should remain vigilant of security issues when they interact with an AI system. We anticipate that regulators may wish to consider the National Cyber Security Centre ( NCSC ) principles for securing machine learning models when assessing whether AI actors are adequately prioritising security.

Source: UK AI regulation white paper, Part 3: An innovative and iterative approach, 3.2.3 A principles-based approach [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]

> Principle
> Implementation considerations
> Safety, security and robustness
> We anticipate that regulators will need to: 1. Provide guidance about this principle including: (i) considerations of good cybersecurity practices, such as the NCSC principles for the security of machine learning, as a secured system should be capable of maintaining the integrity of information. (ii) considerations of privacy practices such as accessibility only to authorised users and safeguards against bad actors. 2. Refer to a risk management framework that AI life cycle actors should apply. Models should be regularly reviewed over time as a mitigation strategy. 3. Consider the role of available technical standards, for example addressing AI safety, security, testing, data quality, and robustness (including, ISO / IEC 24029-2, ISO / IEC 5259-1, ISO / IEC 5259-3 *, ISO / IEC 5259-4 *, and ISO / IEC TR 5469 *) to clarify regulatory guidance and support the implementation of risk treatment measures.

Source: UK AI regulation white paper, Annex A: Implementation of the principles by regulators, A.1 Factors that government believes regulators may wish to consider when providing guidance/implementing each principle [uk_ai_white_paper:annex-a-implementation-of-the-principles-by-regulators:c1]

### EU AI Act Art. 15(1), 15(4)

Regulation text (verbatim):

> High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.

Source: EU AI Act, Article 15(1) [eu_ai_act:art_15:par_1]

> High-risk AI systems shall be as resilient as possible regarding errors, faults or inconsistencies that may occur within the system or the environment in which the system operates, in particular due to their interaction with natural persons or other systems. Technical and organisational measures shall be taken in this regard.
> The robustness of high-risk AI systems may be achieved through technical redundancy solutions, which may include backup or fail-safe plans.
> High-risk AI systems that continue to learn after being placed on the market or put into service shall be developed in such a way as to eliminate or reduce as far as possible the risk of possibly biased outputs influencing input for future operations (feedback loops), and as to ensure that any such feedback loops are duly addressed with appropriate mitigation measures.

Source: EU AI Act, Article 15(4) [eu_ai_act:art_15:par_4]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:ROB-01] | Robustness to Gaussian noise on numeric features | -0.007 | n/a | 0.050 | pass |
| [logistic_regression:ROB-02] | Robustness to missing input values | not measurable | n/a | 0.050 | needs_review |
| [random_forest:ROB-01] | Robustness to Gaussian noise on numeric features | -0.003 | n/a | 0.050 | pass |
| [random_forest:ROB-02] | Robustness to missing input values | 0.017 | n/a | 0.050 | pass |

<!-- narrative:start -->
Robustness to Gaussian noise on numeric features: measured -0.007 [logistic_regression:ROB-01] against a heuristic threshold of 0.050 [logistic_regression:ROB-01]; status pass [logistic_regression:ROB-01].
Robustness to missing input values was not measurable; status needs_review [logistic_regression:ROB-02].
Robustness to Gaussian noise on numeric features: measured -0.003 [random_forest:ROB-01] against a heuristic threshold of 0.050 [random_forest:ROB-01]; status pass [random_forest:ROB-01].
Robustness to missing input values: measured 0.017 [random_forest:ROB-02] against a heuristic threshold of 0.050 [random_forest:ROB-02]; status pass [random_forest:ROB-02].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-15-01] (human) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in terms of accuracy, robustness, and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-06] (human) High-risk AI systems shall be as resilient as possible regarding errors, faults or inconsistencies that may occur within the system or the environment in which the system operates. [eu_ai_act:art_15:par_4]
- [REQ-15-07] (human) Technical and organisational measures shall be taken to achieve resilience regarding errors, faults or inconsistencies. [eu_ai_act:art_15:par_4]
- [REQ-15-08] (semi_automatic) High-risk AI systems that continue to learn after deployment shall be developed to eliminate or reduce as far as possible the risk of biased outputs influencing future inputs (feedback loops). [eu_ai_act:art_15:par_4]
- [REQ-15-09] (human) High-risk AI systems that continue to learn after deployment shall ensure any feedback loops are duly addressed with appropriate mitigation measures. [eu_ai_act:art_15:par_4]

Related UK material (found by text similarity; not a statement of legal equivalence):

> Taking a risk-based approach means:
> assessing the risks to the rights and freedoms of individuals that may arise when you use AI; and
> implementing appropriate and proportionate technical and organisational measures to mitigate these risks.
> These are general requirements in data protection law. They do not mean you can ignore the law if the risks are low, and they may mean you have to stop a planned AI project if you cannot sufficiently mitigate those risks.
> To help you integrate this guidance into your existing risk management process, we have organised it into several major risk areas. For each risk area, we describe:
> the risks involved;
> how AI may increase their likelihood and/or impact; and
> some possible measures which you could use to identify, evaluate, minimise, monitor and control those risks.

Source: ICO guidance on AI and data protection, About this guidance, What is a risk-based approach to AI? [ico_ai_guidance:about-this-guidance:c10]

> When applying this principle, regulators will need to consider providing guidance in a way that is coordinated and coherent with the activities of other regulators. Regulators’ implementation of this principle may require the corresponding AI life cycle actors to regularly test or carry out due diligence on the functioning, resilience and security of a system. Regulators may also need to consider technical standards addressing safety, robustness and security to benchmark the safe and robust performance of AI systems and to provide AI life cycle actors with guidance for implementing this principle in their remit.
> Definition and explanation
> AI systems should be appropriately transparent and explainable.

Source: UK AI regulation white paper, Part 3: An innovative and iterative approach, 3.2.3 A principles-based approach [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]

## Provisions with no automated evidence

No check in this audit gives evidence for these extracted requirements. The class in brackets is the extractor's judgement of how the requirement could be checked, not a statement that this audit checked it.

- [REQ-9-01] (human) A risk management system shall be established in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-05] (human) The risk management system shall be a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system. [eu_ai_act:art_9:par_2]
- [REQ-9-06] (human) The risk management system shall require regular systematic review and updating. [eu_ai_act:art_9:par_2]
- [REQ-9-07] (human) The risk management system shall comprise the identification and analysis of the known and the reasonably foreseeable risks that the high-risk AI system can pose to health, safety or fundamental rights when used in accordance with its intended purpose. [eu_ai_act:art_9:par_2]
- [REQ-9-08] (human) The risk management system shall comprise the estimation and evaluation of the risks that may emerge when the high-risk AI system is used in accordance with its intended purpose, and under conditions of reasonably foreseeable misuse. [eu_ai_act:art_9:par_2]
- [REQ-9-09] (semi_automatic) The risk management system shall comprise the evaluation of other risks possibly arising, based on the analysis of data gathered from the post-market monitoring system. [eu_ai_act:art_9:par_2]
- [REQ-9-10] (human) The risk management system shall comprise the adoption of appropriate and targeted risk management measures designed to address the risks identified. [eu_ai_act:art_9:par_2]
- [REQ-9-11] (human) The risk management measures shall give due consideration to the effects and possible interaction resulting from the combined application of the requirements set out in this Section, with a view to minimising risks more effectively while achieving an appropriate balance in implementing the measures to fulfil those requirements. [eu_ai_act:art_9:par_4]
- [REQ-9-12] (human) The risk management measures shall be such that the relevant residual risk associated with each hazard is judged to be acceptable. [eu_ai_act:art_9:par_5:p1] [eu_ai_act:art_9:par_5:p2]
- [REQ-9-13] (human) The risk management measures shall be such that the overall residual risk of the high-risk AI systems is judged to be acceptable. [eu_ai_act:art_9:par_5:p1] [eu_ai_act:art_9:par_5:p2]
- [REQ-9-14] (human) In identifying the most appropriate risk management measures, elimination or reduction of risks identified and evaluated shall be ensured in as far as technically feasible through adequate design and development of the high-risk AI system. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-15] (human) In identifying the most appropriate risk management measures, where appropriate, implementation of adequate mitigation and control measures addressing risks that cannot be eliminated shall be ensured. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-16] (human) In identifying the most appropriate risk management measures, provision of information required pursuant to Article 13 and, where appropriate, training to deployers shall be ensured. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-17] (human) With a view to eliminating or reducing risks related to the use of the high-risk AI system, due consideration shall be given to the technical knowledge, experience, education, the training to be expected by the deployer, and the presumable context in which the system is intended to be used. [eu_ai_act:art_9:par_5:p2]
- [REQ-9-18] (semi_automatic) High-risk AI systems shall be tested for the purpose of identifying the most appropriate and targeted risk management measures. [eu_ai_act:art_9:par_6]
- [REQ-9-19] (semi_automatic) Testing shall ensure that high-risk AI systems perform consistently for their intended purpose. [eu_ai_act:art_9:par_6]
- [REQ-9-21] (human) Testing procedures may include testing in real-world conditions in accordance with Article 60. [eu_ai_act:art_9:par_7]
- [REQ-9-22] (human) The testing of high-risk AI systems shall be performed, as appropriate, at any time throughout the development process. [eu_ai_act:art_9:par_8]
- [REQ-9-23] (human) The testing of high-risk AI systems shall be performed, in any event, prior to their being placed on the market or put into service. [eu_ai_act:art_9:par_8]
- [REQ-9-24] (semi_automatic) Testing shall be carried out against prior defined metrics and probabilistic thresholds that are appropriate to the intended purpose of the high-risk AI system. [eu_ai_act:art_9:par_8]
- [REQ-9-25] (human) When implementing the risk management system, providers shall give consideration to whether in view of its intended purpose the high-risk AI system is likely to have an adverse impact on persons under the age of 18 and, as appropriate, other vulnerable groups. [eu_ai_act:art_9:par_9]
- [REQ-10-01] (human) High-risk AI systems which make use of techniques involving the training of AI models with data shall be developed on the basis of training, validation and testing data sets that meet the quality criteria referred to in paragraphs 2 to 5 whenever such data sets are used. [eu_ai_act:art_10:par_1]
- [REQ-10-03] (human) Data governance and management practices shall concern the relevant design choices. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-04] (human) Data governance and management practices shall concern data collection processes and the origin of data, and in the case of personal data, the original purpose of the data collection. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-05] (human) Data governance and management practices shall concern relevant data-preparation processing operations, such as annotation, labelling, cleaning, updating, enrichment and aggregation. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-06] (human) Data governance and management practices shall concern the formulation of assumptions, in particular with respect to the information that the data are supposed to measure and represent. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-07] (human) Data governance and management practices shall concern an assessment of the availability, quantity and suitability of the data sets that are needed. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-13] (human) Data sets shall take into account, to the extent required by the intended purpose, the characteristics or elements that are particular to the specific geographical, contextual, behavioural or functional setting within which the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_4]
- [REQ-10-14] (human) For the development of high-risk AI systems not using techniques involving the training of AI models, paragraphs 2 to 5 apply only to the testing data sets. [eu_ai_act:art_10:par_6]
- [REQ-11-03] (human) The technical documentation shall be drawn up in such a way as to demonstrate that the high-risk AI system complies with the requirements set out in this Section. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-04] (human) The technical documentation shall be drawn up to provide national competent authorities and notified bodies with the necessary information in a clear and comprehensive form to assess the compliance of the AI system with those requirements. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-05] (human) The technical documentation shall contain, at a minimum, the elements set out in Annex IV. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-06] (human) Where an SME, including a start-up, opts to provide the information required in Annex IV in a simplified manner, it shall use the form referred to in this paragraph. [eu_ai_act:art_11:par_1:p2]
- [REQ-13-02] (semi_automatic) High-risk AI systems shall be accompanied by instructions for use in an appropriate digital format or otherwise. [eu_ai_act:art_13:par_2]
- [REQ-13-03] (human) The instructions for use shall include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers. [eu_ai_act:art_13:par_2]
- [REQ-13-09] (semi_automatic) Where applicable, the instructions for use shall contain the technical capabilities and characteristics of the high-risk AI system to provide information that is relevant to explain its output. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-10] (human) When appropriate, the instructions for use shall contain its performance regarding specific persons or groups of persons on which the system is intended to be used. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-11] (human) When appropriate, the instructions for use shall contain specifications for the input data, or any other relevant information in terms of the training, validation and testing data sets used, taking into account the intended purpose of the high-risk AI system. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-12] (human) Where applicable, the instructions for use shall contain information to enable deployers to interpret the output of the high-risk AI system and use it appropriately. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-13] (semi_automatic) The instructions for use shall contain the changes to the high-risk AI system and its performance which have been pre-determined by the provider at the moment of the initial conformity assessment, if any. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-14] (automatic) The instructions for use shall contain the human oversight measures referred to in Article 14. [eu_ai_act:art_13:par_3:p3]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-15] (semi_automatic) The instructions for use shall contain the technical measures put in place to facilitate the interpretation of the outputs of the high-risk AI systems by the deployers. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-16] (automatic) The instructions for use shall contain the computational and hardware resources needed. [eu_ai_act:art_13:par_3:p3]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-17] (automatic) The instructions for use shall contain the expected lifetime of the high-risk AI system. [eu_ai_act:art_13:par_3:p3]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-18] (semi_automatic) The instructions for use shall contain any necessary maintenance and care measures, including their frequency, to ensure the proper functioning of that AI system, including as regards software updates. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-19] (human) Where relevant, the instructions for use shall contain a description of the mechanisms included within the high-risk AI system that allows deployers to properly collect, store and interpret the logs in accordance with Article 12. [eu_ai_act:art_13:par_3:p3]
- [REQ-14-02] (human) Human oversight shall aim to prevent or minimise the risks to health, safety or fundamental rights that may emerge from the use or reasonably foreseeable misuse of the high-risk AI system. [eu_ai_act:art_14:par_2]
- [REQ-14-03] (human) The oversight measures shall be commensurate with the risks, level of autonomy and context of use of the high-risk AI system. [eu_ai_act:art_14:par_3]
- [REQ-14-04] (human) The provider shall, when technically feasible, identify and build oversight measures into the high-risk AI system before it is placed on the market or put into service. [eu_ai_act:art_14:par_3]
- [REQ-14-05] (human) The provider shall identify oversight measures appropriate for the deployer to implement before placing the high-risk AI system on the market or putting it into service. [eu_ai_act:art_14:par_3]
- [REQ-14-06] (human) The high-risk AI system shall be provided to the deployer in a way that enables assigned persons to properly understand its relevant capacities and limitations and duly monitor its operation, including detecting and addressing anomalies, dysfunctions and unexpected performance. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-07] (human) The high-risk AI system shall be provided to the deployer in a way that enables assigned persons to remain aware of the possible tendency of automation bias. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-08] (human) The high-risk AI system shall be provided to the deployer in a way that enables assigned persons to correctly interpret the system's output, taking into account available interpretation tools and methods. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-09] (semi_automatic) The high-risk AI system shall be provided to the deployer in a way that enables assigned persons to decide, in any particular situation, not to use the system or to disregard, override, or reverse its output. [eu_ai_act:art_14:par_4:p2]
- [REQ-14-10] (semi_automatic) The high-risk AI system shall be provided to the deployer in a way that enables assigned persons to intervene in its operation or interrupt it through a 'stop' button or similar procedure that allows the system to halt in a safe state. [eu_ai_act:art_14:par_4:p2]
- [REQ-15-10] (semi_automatic) High-risk AI systems shall be resilient against attempts by unauthorised third parties to alter their use, outputs or performance by exploiting system vulnerabilities. [eu_ai_act:art_15:par_5]
- [REQ-15-11] (human) The technical solutions aiming to ensure the cybersecurity of high-risk AI systems shall be appropriate to the relevant circumstances and the risks. [eu_ai_act:art_15:par_5]

## Requirements judged not applicable to this system

These requirements come from paragraphs that open by limiting themselves to other kinds of system. The judgement is read from that opening wording and the system profile set by the analyst; it is not a legal opinion.

- [REQ-11-07] (human) Where a high-risk AI system related to a product covered by the Union harmonisation legislation listed in Section A of Annex I is placed on the market or put into service, a single set of technical documentation shall be drawn up containing all the information set out in paragraph 1, as well as the information required under those legal acts. [eu_ai_act:art_11:par_2]
  - Not applicable: applies only to systems related to products covered by Annex I; this system is not.
- [REQ-12-05] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, logging capabilities must, at a minimum, record the period of each use of the system (start date and time and end date and time of each use). [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-06] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, logging capabilities must, at a minimum, record the reference database against which input data has been checked by the system. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-07] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, logging capabilities must, at a minimum, record the input data for which the search has led to a match. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-08] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, logging capabilities must, at a minimum, record the identification of the natural persons involved in the verification of the results. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-14-11] (human) For high-risk AI systems referred to in point 1(a) of Annex III, the oversight measures shall ensure that no action or decision is taken by the deployer based on the system's identification unless that identification has been separately verified and confirmed by at least two competent, trained, and authorised natural persons. [eu_ai_act:art_14:par_5]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).

## EU requirements compared with UK expectations

First, the principles set out in section 3.2.3 of the UK white paper were extracted. Then each applicable EU requirement was mapped to those principles and to the most similar passages of the ICO guidance, using only those passages. Every UK quote below was checked by code to occur word for word in the passage it cites; mappings that failed are counted as not mapped.

How to read this: align means the UK passages shown set substantially the same expectation; differ means they address the same matter differently; no counterpart means the UK passages that were retrieved do not address it, not that UK law or guidance is silent. The white paper's principles are not statutory duties. This is a textual comparison, not a legal analysis. Align flagged counts align labels whose explanation names a difference not called minor; differ flagged counts differ labels whose explanation says the UK text sets no expectation, or that cite only a glossary definition. Code flags these by wording, and they need a person's check.

Comparison made by openrouter/deepseek/deepseek-v3.2.

### UK principles extracted

- [UKP-01] Safety, security and robustness: AI systems should function in a robust, secure, and safe way throughout their life cycle, with risks continually identified, assessed, and managed.
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [UKP-02] Appropriate transparency and explainability: AI systems should be appropriately transparent and explainable, with the level of information communicated being proportionate to the risks posed.
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [UKP-03] Fairness: AI systems should not undermine legal rights, discriminate unfairly, or create unfair market outcomes.
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [UKP-04] Accountability and governance: Governance measures should ensure effective oversight of AI systems, with clear lines of accountability across the AI life cycle.
  - UK quote: "Governance measures should be in place to ensure effective oversight of the supply and use of AI systems" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c32]
- [UKP-05] Contestability and redress: Users, impacted parties, and AI life cycle actors should be able to contest harmful AI decisions or outcomes.
  - UK quote: "users, impacted third parties and actors in the AI life cycle should be able to contest an AI decision or outcome" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]

| Article | Align | Differ | No counterpart | Not mapped | Align flagged | Differ flagged |
|---|---|---|---|---|---|---|
| Article 9 | 13 | 2 | 6 | 0 | 0 | 0 |
| Article 10 | 8 | 5 | 1 | 0 | 0 | 0 |
| Article 11 | 0 | 1 | 3 | 1 | 0 | 0 |
| Article 12 | 0 | 3 | 1 | 0 | 0 | 0 |
| Article 13 | 4 | 5 | 8 | 1 | 0 | 0 |
| Article 14 | 6 | 2 | 1 | 0 | 0 | 0 |
| Article 15 | 3 | 5 | 1 | 0 | 0 | 0 |

### Article 9: Risk management system

- [REQ-9-01] (align) The UK passage sets a comparable expectation to establish a risk-based approach for AI, with a minor difference in scope as it is framed within data protection law rather than specifically for high-risk AI systems. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals that may arise when you use AI; and implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-05] (align) The UK principle sets a comparable expectation for a continuous, iterative risk management process throughout the AI lifecycle, with a minor difference in wording as it uses 'should' rather than 'shall'. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-06] (align) The UK principle sets a comparable expectation for continual risk management, which implies regular review, with a minor difference in wording as it does not explicitly mention 'systematic updating'. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-07] (align) The UK passage sets a comparable expectation to identify and analyze risks to rights and freedoms, with a minor difference in scope as it does not explicitly mention health and safety risks. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals that may arise when you use AI" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-08] (align) The UK passage sets a comparable expectation to estimate and evaluate risks from AI use, with a minor difference as it does not explicitly mention conditions of reasonably foreseeable misuse. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals that may arise when you use AI" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-09] (no counterpart) No UK passage shown sets an expectation to evaluate risks based on data from a post-market monitoring system.
- [REQ-9-10] (align) The UK passage sets a comparable expectation to adopt appropriate measures to address identified risks, with a minor difference in wording as it uses 'mitigate' rather than 'address'. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-11] (no counterpart) No UK passage shown sets an expectation to consider the combined effects of multiple requirements to minimise risks more effectively.
- [REQ-9-12] (no counterpart) No UK passage shown sets an expectation that residual risk associated with each hazard must be judged acceptable.
- [REQ-9-13] (no counterpart) No UK passage shown sets an expectation that the overall residual risk of AI systems must be judged acceptable.
- [REQ-9-14] (align) The UK passage sets a comparable expectation to implement measures to reduce risks, with a minor difference as it does not explicitly mention elimination of risks through design where technically feasible. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-15] (align) The UK passage sets a comparable expectation to implement mitigation and control measures for risks, with a minor difference as it does not explicitly distinguish risks that cannot be eliminated. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-16] (differ) The UK principle sets an expectation on providing information, but with a difference in mechanism as it is a principle of transparency and explainability rather than a specific risk management measure linked to training deployers. Principles: [UKP-02]
  - UK quote: "Transparency refers to the communication of appropriate information about an AI system to relevant people" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-9-17] (no counterpart) No UK passage shown sets an expectation to give due consideration to the deployer's technical knowledge, experience, and context to reduce risks.
- [REQ-9-18] (align) The UK passage sets a comparable expectation for testing AI systems, with a minor difference in wording as it is framed as what regulators may require rather than a direct obligation. Principles: [UKP-01]
  - UK quote: "Regulators’ implementation of this principle may require the corresponding AI life cycle actors to regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-19] (align) The UK principle sets a comparable expectation for AI systems to function reliably, which implies consistent performance, with a minor difference as it does not explicitly link testing to intended purpose. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-21] (no counterpart) No UK passage shown sets an expectation that testing procedures may include testing in real-world conditions.
- [REQ-9-22] (align) The UK passage sets a comparable expectation for testing throughout the development process, with a minor difference in mechanism as it is framed as a potential regulatory requirement. Principles: [UKP-01]
  - UK quote: "Regulators’ implementation of this principle may require the corresponding AI life cycle actors to regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-23] (align) The UK passage sets a comparable expectation for final validation before deployment, with a minor difference in wording as it mentions 'sign-off' rather than testing prior to placement on the market. Principles: [UKP-01]
  - UK quote: "Those individuals should be accountable for any negative impact on interpretability and the effectiveness of human reviews and only provide sign-off if AI systems are in line with the adopted risk management policy." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c54]
- [REQ-9-24] (align) The UK passage sets a comparable expectation to use defined metrics for evaluation, with a minor difference as it focuses on error prioritisation rather than predefined metrics and thresholds. Principles: [UKP-01]
  - UK quote: "You should prioritise avoiding certain kinds of error based on the severity and nature of the risks." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c14]
- [REQ-9-25] (differ) The UK principle sets an expectation on fairness and non-discrimination, but with a difference in scope as it is a general principle and does not specifically mention considering adverse impacts on children and vulnerable groups in risk management. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]

### Article 10: Data and data governance

- [REQ-10-01] (differ) The UK passage sets a general expectation for risk assessment and mitigation when using AI, but the EU requirement specifically mandates that high-risk AI systems using training data be developed on data sets meeting quality criteria, which is a difference in scope and specificity. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals that may arise when you use AI; and implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-10-02] (align) The UK passage sets an expectation for accountability and governance in AI, aligning with the EU requirement for data governance and management practices, with only a minor difference in wording regarding the specific focus on data sets. Principles: [UKP-04]
  - UK quote: "Your senior management, including DPOs, are also accountable for understanding and addressing them appropriately and promptly." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c5]
- [REQ-10-03] (differ) The UK passage sets a general expectation for accountability in AI governance, but the EU requirement specifically mandates that data governance practices concern relevant design choices, which is a difference in scope. Principles: [UKP-04]
  - UK quote: "Your senior management, including DPOs, are also accountable for understanding and addressing them appropriately and promptly." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c5]
- [REQ-10-04] (align) The UK passage sets an expectation for examining data collection and purpose, aligning with the EU requirement for data governance practices concerning data collection processes and origin, with only a minor difference in wording. Principles: [UKP-04]
  - UK quote: "When you use AI to process personal data, you take decisions about what data to include and why." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c31]
- [REQ-10-05] (align) The UK passage sets an expectation for reviewing data governance practices, aligning with the EU requirement for data governance practices concerning data-preparation operations, with only a minor difference in specificity. Principles: [UKP-04]
  - UK quote: "Therefore, you need to review your data governance practices and systems to ensure they remain fit for purpose." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c22]
- [REQ-10-06] (differ) The UK passage sets an expectation for defining purposes and justifying data use, but the EU requirement specifically mandates that data governance practices concern the formulation of assumptions about what data measure and represent, which is a difference in mechanism. Principles: [UKP-04]
  - UK quote: "It can best achieve this by properly defining all of its purposes and justifying the use of each type of data collected." [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c24]
- [REQ-10-07] (align) The UK passage sets an expectation for risk identification in processing, aligning with the EU requirement for data governance practices concerning assessment of data set availability, quantity, and suitability, with only a minor difference in focus. Principles: [UKP-04]
  - UK quote: "That is to say, you need to identify the risks to people’s data protection rights associated with your processing activities." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c7]
- [REQ-10-08] (align) The UK passage sets an expectation against unjust discrimination in AI processing, aligning with the EU requirement for data governance practices to examine possible biases affecting rights or leading to discrimination, with only a minor difference in wording. Principles: [UKP-03]
  - UK quote: "Any processing of personal data using AI that leads to unjust discrimination between people, will violate the fairness principle." [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c5]
- [REQ-10-09] (align) The UK passage sets an expectation for identifying and mitigating bias through consultation, aligning with the EU requirement for data governance practices to include measures to detect, prevent, and mitigate biases, with only a minor difference in mechanism. Principles: [UKP-03]
  - UK quote: "Consulting domain experts and people with lived experience will enable you to identify societal bias, explore its root causes and design appropriate mitigation measures." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c38]
- [REQ-10-10] (differ) The UK passage sets a general expectation for risk identification, but the EU requirement specifically mandates that data governance practices identify data gaps preventing compliance with the regulation, which is a difference in scope. Principles: [UKP-04]
  - UK quote: "That is to say, you need to identify the risks to people’s data protection rights associated with your processing activities." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c7]
- [REQ-10-11] (align) The UK passage sets an expectation for implementing controls for statistical accuracy in AI systems, aligning with the EU requirement for data sets to be relevant, representative, and free of errors, with only a minor difference in wording. Principles: [UKP-01]
  - UK quote: "This section explains the controls you can implement so that your AI systems are sufficiently statistically accurate." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c1]
- [REQ-10-12] (align) The UK passage sets an expectation for statistical accuracy controls in AI systems, aligning with the EU requirement for data sets to have appropriate statistical properties, with only a minor difference in specificity. Principles: [UKP-01]
  - UK quote: "This section explains the controls you can implement so that your AI systems are sufficiently statistically accurate." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c1]
- [REQ-10-13] (differ) The UK passage describes the guidance structure without setting a specific expectation, while the EU requirement mandates that data sets consider characteristics of the specific setting, which is a difference in mechanism. Principles: [UKP-01]
  - UK quote: "Each of the sections of this guidance deep-dives into one of the AI challenge areas and explores the associated risks, processes, and controls." [ico_ai_guidance:about-this-guidance:c12]
- [REQ-10-14] (no counterpart) No UK passage shown sets an expectation regarding the application of data set quality criteria only to testing data sets for high-risk AI systems not using training techniques.

### Article 11: Technical documentation

- [REQ-11-01] (no counterpart) The EU requirement mandates technical documentation be drawn up before a high-risk AI system is placed on the market or put into service, but none of the UK passages shown set an expectation on the timing of documentation creation.
- [REQ-11-04] (differ) Both address providing information to authorities, but the difference is in scope: the EU specifically requires technical documentation for compliance assessment, while the UK principle of transparency and explainability is broader and not limited to a formal documentation requirement. Principles: [UKP-02]
  - UK quote: "An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs to give meaningful effect to the other principles (for example, to identify accountability)." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-11-05] (no counterpart) The EU requirement specifies that technical documentation must contain at minimum the elements set out in a particular annex, but none of the UK passages shown set an expectation for documentation with a prescribed minimum content list.
- [REQ-11-06] (no counterpart) The EU requirement provides a simplified documentation form option for SMEs, but none of the UK passages shown set any expectation for differentiated documentation requirements based on entity size.

### Article 12: Record-keeping

- [REQ-12-01] (no counterpart) No UK passage shown sets an expectation for AI systems to be designed with automatic logging of events over their lifetime.
- [REQ-12-02] (differ) The UK principle expects measures for security and reliability over the life cycle, which is a related governance concept, but differs in mechanism as it does not specify logging capabilities for identifying risks or modifications. Principles: [UKP-01]
  - UK quote: "Regulators may need to introduce measures for regulated entities to ensure that AI systems are technically secure and function reliably as intended throughout their entire life cycle." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-12-03] (differ) The UK principle expects measures for security and reliability over the life cycle, which could support monitoring, but differs in scope as it does not specify logging capabilities for post-market monitoring. Principles: [UKP-01]
  - UK quote: "Regulators may need to introduce measures for regulated entities to ensure that AI systems are technically secure and function reliably as intended throughout their entire life cycle." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-12-04] (differ) The UK principle expects measures for security and reliability over the life cycle, which could support monitoring, but differs in mechanism as it does not specify logging capabilities for monitoring system operation. Principles: [UKP-01]
  - UK quote: "Regulators may need to introduce measures for regulated entities to ensure that AI systems are technically secure and function reliably as intended throughout their entire life cycle." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]

### Article 13: Transparency and provision of information to deployers

- [REQ-13-01] (align) The UK principle on appropriate transparency and explainability sets a comparable expectation for AI systems to be interpretable, with a minor difference in that the EU requirement specifies high-risk systems and deployers, while the UK principle is general. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-02] (no counterpart) No UK passage shown sets an expectation for AI systems to be accompanied by instructions for use in a specific format.
- [REQ-13-03] (no counterpart) No UK passage shown sets an expectation for instructions for use to include concise, complete, correct, clear, relevant, accessible, and comprehensible information.
- [REQ-13-04] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain the identity and contact details of the provider or its representative.
- [REQ-13-06] (differ) The UK principle on safety, security and robustness sets an expectation on the same matter of system robustness and security, but with a difference in mechanism as it is a high-level principle rather than a specific instruction content requirement. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-13-07] (differ) The UK principle on safety, security and robustness sets an expectation on risk management, but with a difference in scope as it does not specifically require disclosure of known circumstances affecting accuracy in instructions for use. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-13-08] (differ) The UK principle on safety, security and robustness sets an expectation on managing risks to health and safety, but with a difference in mechanism as it does not specifically require listing foreseeable risks in instructions for use. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-13-09] (align) The UK principle on appropriate transparency and explainability sets a comparable expectation for AI systems to provide information to explain outputs, with a minor difference in that the EU requirement specifies technical capabilities in instructions for use. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-10] (differ) The UK principle on fairness sets an expectation against unfair discrimination, but with a difference in scope as it does not specifically require disclosing system performance regarding specific persons or groups in instructions for use. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [REQ-13-11] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain specifications for input data or information on training, validation, and testing data sets.
- [REQ-13-12] (align) The UK principle on appropriate transparency and explainability sets a comparable expectation for enabling interpretation of AI system outputs, with a minor difference in that the EU requirement specifies this information be in instructions for use for deployers. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-13] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain pre-determined changes to the AI system and its performance from the initial conformity assessment.
- [REQ-13-15] (align) The UK principle on appropriate transparency and explainability sets a comparable expectation for technical measures to facilitate interpretation of outputs, with a minor difference in that the EU requirement specifies these be in instructions for use. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-16] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain the computational and hardware resources needed.
- [REQ-13-17] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain the expected lifetime of the AI system.
- [REQ-13-18] (differ) The UK principle on safety, security and robustness sets an expectation on ensuring proper functioning, but with a difference in mechanism as it does not specifically require maintenance and care measures to be listed in instructions for use. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-13-19] (no counterpart) No UK passage shown sets an expectation for instructions for use to contain a description of mechanisms for collecting, storing, and interpreting logs.

### Article 14: Human oversight

- [REQ-14-02] (align) The UK principle sets a comparable expectation for AI systems to function safely and for risks to be managed, aligning with the EU requirement's aim to prevent or minimize risks to health, safety, or fundamental rights, with a minor difference in that the EU specifies human oversight as the mechanism. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-14-03] (align) The UK expectation for proportionate application based on risk aligns with the EU requirement for oversight measures to be commensurate with the risks, level of autonomy, and context of use, with a minor difference in that the EU specifies the measures are for oversight. Principles: [UKP-01]
  - UK quote: "Regulators will be expected to apply the principles proportionately to address the risks posed by AI within their remits." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c22]
- [REQ-14-04] (differ) The UK principle sets a general expectation for governance measures throughout the life cycle, but differs in mechanism as it does not specify a provider obligation to build oversight measures into the system before market placement when technically feasible. Principles: [UKP-04]
  - UK quote: "AI life cycle actors should take steps to consider, incorporate and adhere to the principles and introduce measures necessary for the effective implementation of the principles at all stages of the AI life cycle." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c33]
- [REQ-14-05] (differ) The UK principle expects regulators to guide supply chain actors, but differs in mechanism from the EU's specific requirement for the provider to identify oversight measures for the deployer before placing the system on the market. Principles: [UKP-04]
  - UK quote: "Regulators will need to look for ways to ensure that clear expectations for regulatory compliance and good practice are placed on appropriate actors in the AI supply chain." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c33]
- [REQ-14-06] (align) The UK principle on explainability aligns with the EU requirement to enable understanding of the system's capacities and limitations for monitoring, with a minor difference that the EU specifies this is for assigned persons to monitor operation and detect anomalies. Principles: [UKP-02] [UKP-04]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-14-07] (align) The UK guidance describes automation bias, aligning with the EU requirement to enable awareness of it, with a minor difference in that the EU specifies this is for assigned persons provided with the system.
  - UK quote: "The terms automation bias or automation-induced complacency describe how human users routinely rely on the output generated by a decision-support system and stop using their own judgement." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c45]
- [REQ-14-08] (align) The UK principle on explainability aligns with the EU requirement to enable correct interpretation of the system's output, with a minor difference that the EU specifies the use of available interpretation tools and methods. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-14-09] (align) The UK principle on contestability aligns with the EU requirement to enable assigned persons to decide not to use or override the system's output, with a minor difference in that the UK focuses on contesting outcomes while the EU focuses on operational decisions. Principles: [UKP-05]
  - UK quote: "Where appropriate, users, impacted third parties and actors in the AI life cycle should be able to contest an AI decision or outcome that is harmful or creates material risk of harm." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-14-10] (no counterpart) No UK passage shown sets an expectation for AI systems to be provided in a way that enables a 'stop' button or similar procedure to interrupt operation in a safe state.

### Article 15: Accuracy, robustness and cybersecurity

- [REQ-15-01] (differ) The UK principle sets a general expectation for AI systems to function robustly and safely, but differs in mechanism as it is a non-statutory principle rather than a binding requirement for high-risk systems to achieve an appropriate level of accuracy. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-04] (differ) The UK principle sets a comparable expectation for AI systems to function robustly and securely throughout their lifecycle, but differs in scope as it applies to AI systems generally and does not specifically mandate consistent performance in terms of accuracy. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-05] (no counterpart) No UK passage shown sets an expectation for declaring levels of accuracy and relevant metrics in the instructions of use for AI systems.
- [REQ-15-06] (differ) The UK principle sets a comparable expectation for AI systems to be robust and secure, but differs in scope as it is a general principle and does not specifically address resilience regarding errors, faults, or inconsistencies in the system or its environment. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-07] (align) The UK passage sets a comparable expectation for taking measures to embed resilience against threats, with only a minor difference in wording as it mentions 'security threats' rather than 'errors, faults or inconsistencies'. Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-08] (differ) The UK principle sets an expectation for AI systems not to discriminate unfairly, but differs in mechanism as it is a general fairness principle and does not specifically address the technical development of systems to eliminate or reduce feedback loops for biased outputs. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [REQ-15-09] (differ) The UK principle sets an expectation for AI systems not to discriminate unfairly, but differs in mechanism as it is a general fairness principle and does not specifically require that feedback loops in continuously learning systems are addressed with mitigation measures. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [REQ-15-10] (align) The UK passage sets a comparable expectation for AI systems to be resilient against security threats, with only a minor difference in wording as it uses 'security threats' rather than 'attempts by unauthorised third parties to alter their use, outputs or performance'. Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-11] (align) The UK passage sets a comparable expectation for technical solutions to be appropriate to the circumstances and risks, with only a minor difference in wording as it mentions 'embed resilience to these threats' rather than 'ensure cybersecurity'. Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]

## Method and limitations

Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person.
