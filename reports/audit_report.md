# Audit report: German Credit loan approval models

**Read this first.** This report presents technical evidence produced by an automated prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show that a legal requirement is met and a fail does not show that one is breached. Nothing here is legal advice. Links between checks and provisions show relevance only and were chosen by an analyst.

## Executive summary

| Summary item | Count |
|---|---|
| Checks run | 33 |
| Status pass | 17 |
| Status fail | 1 |
| Status needs_review | 15 |
| Not measurable | 1 |
| Grounded requirements extracted | 117 |
| Requirements judged not applicable | 7 |
| Applicable requirements with no automated evidence | 79 |

Results with status fail: [random_forest:ACC-01-recall_negative_class].

Results that could not be measured: [logistic_regression:ROB-02].

Results needing review: [logistic_regression:ACC-01-recall_negative_class], [logistic_regression:FAIR-01-sex], [logistic_regression:FAIR-02-sex], [logistic_regression:FAIR-03-sex], [logistic_regression:FAIR-01-age_group], [logistic_regression:FAIR-02-age_group], [logistic_regression:FAIR-03-age_group], [logistic_regression:DOC-01], [random_forest:FAIR-02-sex], [random_forest:FAIR-03-sex], [random_forest:FAIR-01-age_group], [random_forest:FAIR-02-age_group], [random_forest:FAIR-03-age_group], [random_forest:DOC-01].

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
| Results created | 2026-10-16T19:55:41.328284+00:00 |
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

> In addition to the high-risk AI systems referred to in paragraph 1, AI systems referred to in Annex III shall be considered to be high-risk.

Source: EU AI Act, Article 6(2) [eu_ai_act:art_6:par_2]

> Notwithstanding the first subparagraph, an AI system referred to in Annex III shall always be considered to be high-risk where the AI system performs profiling of natural persons.

Source: EU AI Act, Article 6(3) [eu_ai_act:art_6:par_3:p2]

> (a) AI systems intended to be used for the recruitment or selection of natural persons, in particular to place targeted job advertisements, to analyse and filter job applications, and to evaluate candidates;
> (b) AI systems intended to be used to make decisions affecting terms of work-related relationships, the promotion or termination of work-related contractual relationships, to allocate tasks based on individual behaviour or personal traits or characteristics or to monitor and evaluate the performance and behaviour of persons in such relationships.
> 5. Access to and enjoyment of essential private services and essential public services and benefits:
> (a) AI systems intended to be used by public authorities or on behalf of public authorities to evaluate the eligibility of natural persons for essential public assistance benefits and services, including healthcare services, as well as to grant, reduce, revoke, or reclaim such benefits and services;

Source: EU AI Act, Annex III [eu_ai_act:anx_III:p3]

> (b) the placing on the market, the putting into service or the use of an AI system that exploits any of the vulnerabilities of a natural person or a specific group of persons due to their age, disability or a specific social or economic situation, with the objective, or the effect, of materially distorting the behaviour of that person or a person belonging to that group in a manner that causes or is reasonably likely to cause that person or another person significant harm;
> (c) the placing on the market, the putting into service or the use of AI systems for the evaluation or classification of natural persons or groups of persons over a certain period of time based on their social behaviour or known, inferred or predicted personal or personality characteristics, with the social score leading to either or both of the following:

Source: EU AI Act, Article 5(1) [eu_ai_act:art_5:par_1:p2]

> (i) detrimental or unfavourable treatment of certain natural persons or groups of persons in social contexts that are unrelated to the contexts in which the data was originally generated or collected;
> (ii) detrimental or unfavourable treatment of certain natural persons or groups of persons that is unjustified or disproportionate to their social behaviour or its gravity;
> (d) the placing on the market, the putting into service for this specific purpose, or the use of an AI system for making risk assessments of natural persons in order to assess or predict the risk of a natural person committing a criminal offence, based solely on the profiling of a natural person or on assessing their personality traits and characteristics; this prohibition shall not apply to AI systems used to support the human assessment of the involvement of a person in a criminal activity, which is already based on objective and verifiable facts directly linked to a criminal activity;

Source: EU AI Act, Article 5(1) [eu_ai_act:art_5:par_1:p3]

## Summary of results

| Scope | Pass | Fail | Needs review | Total |
|---|---|---|---|---|
| data | 5 | 0 | 0 | 5 |
| logistic_regression | 5 | 0 | 9 | 14 |
| random_forest | 7 | 1 | 6 | 14 |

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

- [REQ-10-12] (human) Training, validation and testing data sets shall be relevant in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-13] (semi_automatic) Training, validation and testing data sets shall be sufficiently representative in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-14] (semi_automatic) Training, validation and testing data sets shall, to the best extent possible, be free of errors in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-15] (semi_automatic) Training, validation and testing data sets shall, to the best extent possible, be complete in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-16] (semi_automatic) Training, validation and testing data sets shall have appropriate statistical properties, including, where applicable, regarding the persons or groups of persons on whom the system is intended to be used. [eu_ai_act:art_10:par_3]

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
- [REQ-10-09] (semi_automatic) The data governance and management practices shall include examination of possible biases that are likely to affect health and safety, negatively impact fundamental rights, or lead to discrimination prohibited under Union law, especially where data outputs influence inputs for future operations. [eu_ai_act:art_10:par_2:p2]
- [REQ-10-10] (semi_automatic) Appropriate measures shall be taken to detect, prevent and mitigate the possible biases identified in the bias examination. [eu_ai_act:art_10:par_2:p2]
- [REQ-10-11] (human) The data governance and management practices shall identify relevant data gaps or shortcomings that prevent compliance with the Regulation and how they can be addressed. [eu_ai_act:art_10:par_2:p2]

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
| [logistic_regression:DOC-01] | Model card completeness | 0.667 | n/a | 1.000 | needs_review |
| [random_forest:DOC-01] | Model card completeness | 0.667 | n/a | 1.000 | needs_review |

<!-- narrative:start -->
Model card completeness: measured 0.667 [logistic_regression:DOC-01] against a heuristic threshold of 1.000 [logistic_regression:DOC-01]; status needs_review [logistic_regression:DOC-01].
Model card completeness: measured 0.667 [random_forest:DOC-01] against a heuristic threshold of 1.000 [random_forest:DOC-01]; status needs_review [random_forest:DOC-01].
<!-- narrative:end -->

Extracted requirements this evidence is relevant to:

- [REQ-11-01] (human) The technical documentation of a high-risk AI system must be drawn up before the system is placed on the market or put into service. [eu_ai_act:art_11:par_1:p1] [eu_ai_act:art_11:par_1:p2]
- [REQ-13-05] (human) The instructions for use shall contain the identity and contact details of the provider and, where applicable, of its authorised representative. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-07] (semi_automatic) The instructions for use shall state the level of accuracy, including its metrics, robustness and cybersecurity against which the system has been tested and validated and which can be expected. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-08] (human) The instructions for use shall state any known and foreseeable circumstances that may have an impact on the expected level of accuracy, robustness and cybersecurity. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-09] (human) The instructions for use shall state any known or foreseeable circumstance, related to use in accordance with the intended purpose or under reasonably foreseeable misuse, which may lead to risks to health and safety or fundamental rights. [eu_ai_act:art_13:par_3:p1]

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

- [REQ-12-01] (semi_automatic) The high-risk AI system must technically allow for the automatic recording of events (logs) over the lifetime of the system. [eu_ai_act:art_12:par_1]
- [REQ-12-02] (semi_automatic) The logging capabilities must enable the recording of events relevant for identifying situations that may result in the system presenting a risk within the meaning of Article 79(1) or in a substantial modification. [eu_ai_act:art_12:par_2]
- [REQ-12-03] (semi_automatic) The logging capabilities must enable the recording of events relevant for facilitating the post-market monitoring referred to in Article 72. [eu_ai_act:art_12:par_2]
- [REQ-12-04] (semi_automatic) The logging capabilities must enable the recording of events relevant for monitoring the operation of the high-risk AI system referred to in Article 26(5). [eu_ai_act:art_12:par_2]
- [REQ-12-05] (human) The level of traceability provided by the logging capabilities must be appropriate to the intended purpose of the system. [eu_ai_act:art_12:par_2]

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

- [REQ-13-01] (semi_automatic) High-risk AI systems shall be designed and developed so that their operation is sufficiently transparent to enable deployers to interpret the system's output and use it appropriately. [eu_ai_act:art_13:par_1]
- [REQ-13-02] (human) An appropriate type and degree of transparency shall be ensured with a view to achieving compliance with the relevant obligations of the provider and deployer set out in Section 3. [eu_ai_act:art_13:par_1]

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

- [REQ-15-01] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of robustness. [eu_ai_act:art_15:par_1]
- [REQ-15-03] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in accuracy, robustness and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-05] (human) The levels of accuracy of high-risk AI systems shall be declared in the accompanying instructions of use. [eu_ai_act:art_15:par_3]
- [REQ-15-06] (human) The relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use. [eu_ai_act:art_15:par_3]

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

- [REQ-15-01] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of robustness. [eu_ai_act:art_15:par_1]
- [REQ-15-03] (semi_automatic) High-risk AI systems shall be designed and developed to achieve an appropriate level of cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in accuracy, robustness and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-07] (semi_automatic) High-risk AI systems shall be as resilient as possible to errors, faults or inconsistencies within the system or its operating environment, including those arising from interaction with natural persons or other systems. [eu_ai_act:art_15:par_4]
- [REQ-15-08] (human) Technical and organisational measures shall be taken to ensure resilience against errors, faults or inconsistencies. [eu_ai_act:art_15:par_4]
- [REQ-15-09] (semi_automatic) High-risk AI systems that continue to learn after being placed on the market or put into service shall be developed to eliminate or reduce as far as possible the risk of biased outputs influencing input for future operations (feedback loops). [eu_ai_act:art_15:par_4]
- [REQ-15-10] (human) High-risk AI systems that continue to learn after deployment shall ensure that any feedback loops are duly addressed with appropriate mitigation measures. [eu_ai_act:art_15:par_4]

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

- [REQ-9-01] (human) A risk management system shall be established in relation to the high-risk AI system. [eu_ai_act:art_9:par_1]
- [REQ-9-02] (human) The risk management system shall be implemented. [eu_ai_act:art_9:par_1]
- [REQ-9-03] (human) The risk management system shall be documented. [eu_ai_act:art_9:par_1]
- [REQ-9-04] (human) The risk management system shall be maintained. [eu_ai_act:art_9:par_1]
- [REQ-9-05] (human) The risk management system shall be planned and run as a continuous iterative process throughout the entire lifecycle of the high-risk AI system. [eu_ai_act:art_9:par_2]
- [REQ-9-06] (semi_automatic) The risk management system shall be subject to regular systematic review and updating. [eu_ai_act:art_9:par_2]
- [REQ-9-07] (human) The known and reasonably foreseeable risks that the high-risk AI system can pose to health, safety or fundamental rights when used in accordance with its intended purpose shall be identified and analysed. [eu_ai_act:art_9:par_2]
- [REQ-9-08] (human) The risks that may emerge when the high-risk AI system is used in accordance with its intended purpose shall be estimated and evaluated. [eu_ai_act:art_9:par_2]
- [REQ-9-09] (human) The risks that may emerge under conditions of reasonably foreseeable misuse of the high-risk AI system shall be estimated and evaluated. [eu_ai_act:art_9:par_2]
- [REQ-9-10] (semi_automatic) Other possibly arising risks shall be evaluated based on analysis of data gathered from the post-market monitoring system. [eu_ai_act:art_9:par_2]
- [REQ-9-11] (human) Appropriate and targeted risk management measures shall be adopted to address the identified risks. [eu_ai_act:art_9:par_2]
- [REQ-9-12] (human) Risk management measures shall give due consideration to the effects and possible interaction resulting from the combined application of the requirements in this Section, aiming to minimise risks effectively while balancing implementation of the measures. [eu_ai_act:art_9:par_4]
- [REQ-9-13] (human) Risk management measures shall be such that the relevant residual risk associated with each hazard is judged to be acceptable. [eu_ai_act:art_9:par_5:p1] [eu_ai_act:art_9:par_5:p2]
- [REQ-9-14] (human) Risk management measures shall be such that the overall residual risk of the high-risk AI system is judged to be acceptable. [eu_ai_act:art_9:par_5:p1] [eu_ai_act:art_9:par_5:p2]
- [REQ-9-15] (human) Identified and evaluated risks shall be eliminated or reduced, as far as technically feasible, through adequate design and development of the high-risk AI system. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-16] (human) Where appropriate, adequate mitigation and control measures shall be implemented for risks that cannot be eliminated. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-17] (human) The information required pursuant to Article 13 shall be provided to deployers. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-18] (human) Where appropriate, training shall be provided to deployers. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-19] (human) When eliminating or reducing risks related to use, due consideration shall be given to the deployer's expected technical knowledge, experience, education and training, and to the presumable context of intended use. [eu_ai_act:art_9:par_5:p2]
- [REQ-9-20] (semi_automatic) The high-risk AI system shall be tested to identify the most appropriate and targeted risk management measures. [eu_ai_act:art_9:par_6]
- [REQ-9-21] (semi_automatic) Testing shall ensure that the high-risk AI system performs consistently for its intended purpose. [eu_ai_act:art_9:par_6]
- [REQ-9-22] (semi_automatic) Testing shall ensure that the high-risk AI system complies with the requirements set out in this Section. [eu_ai_act:art_9:par_6]
- [REQ-9-23] (automatic) The high-risk AI system shall be tested prior to being placed on the market or put into service. [eu_ai_act:art_9:par_8]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-9-24] (semi_automatic) Testing shall be performed, as appropriate, at any time throughout the development process. [eu_ai_act:art_9:par_8]
- [REQ-9-25] (automatic) Testing shall be carried out against prior defined metrics and probabilistic thresholds. [eu_ai_act:art_9:par_8]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-9-26] (human) The metrics and probabilistic thresholds used for testing shall be appropriate to the intended purpose of the high-risk AI system. [eu_ai_act:art_9:par_8]
- [REQ-9-27] (human) When implementing the risk management system, providers shall consider whether the high-risk AI system is likely to have an adverse impact on persons under the age of 18. [eu_ai_act:art_9:par_9]
- [REQ-9-28] (human) When implementing the risk management system, providers shall consider, as appropriate, whether the high-risk AI system is likely to have an adverse impact on other vulnerable groups. [eu_ai_act:art_9:par_9]
- [REQ-10-01] (human) High-risk AI systems that use training of AI models with data shall be developed on the basis of training, validation and testing data sets that meet the quality criteria of paragraphs 2 to 5 whenever such data sets are used. [eu_ai_act:art_10:par_1]
- [REQ-10-03] (human) The data governance and management practices shall cover the relevant design choices. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-04] (semi_automatic) The data governance and management practices shall cover data collection processes and the origin of data. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-05] (human) For personal data, the data governance and management practices shall cover the original purpose of the data collection. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-06] (semi_automatic) The data governance and management practices shall cover relevant data-preparation processing operations, such as annotation, labelling, cleaning, updating, enrichment and aggregation. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-07] (human) The data governance and management practices shall cover the formulation of assumptions, in particular about the information the data are supposed to measure and represent. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-08] (semi_automatic) The data governance and management practices shall include an assessment of the availability, quantity and suitability of the data sets that are needed. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-17] (semi_automatic) Data sets shall take into account, to the extent required by the intended purpose, characteristics or elements particular to the specific geographical, contextual, behavioural or functional setting in which the system is intended to be used. [eu_ai_act:art_10:par_4]
- [REQ-10-18] (human) Providers may process special categories of personal data for bias detection and correction only to the extent strictly necessary, and subject to appropriate safeguards for fundamental rights and freedoms. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-19] (human) Special categories of personal data may be processed for bias detection and correction only if this cannot be effectively fulfilled by processing other data, including synthetic or anonymised data. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-20] (semi_automatic) Special categories of personal data processed for bias detection and correction shall be subject to technical limitations on re-use. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-21] (semi_automatic) Special categories of personal data processed for bias detection and correction shall be subject to state-of-the-art security and privacy-preserving measures, including pseudonymisation. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-22] (semi_automatic) Special categories of personal data shall be secured, protected and subject to suitable safeguards, including strict controls and documentation of access, so that only authorised persons with appropriate confidentiality obligations have access. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-23] (semi_automatic) Special categories of personal data shall not be transmitted, transferred or otherwise accessed by other parties. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-24] (semi_automatic) Special categories of personal data shall be deleted once the bias has been corrected or the data has reached the end of its retention period, whichever comes first. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-25] (human) Records of processing activities shall include the reasons why processing special categories of personal data was strictly necessary to detect and correct biases. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-26] (human) Records of processing activities shall include why the bias detection and correction objective could not be achieved by processing other data. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-27] (human) For high-risk AI systems not using training of AI models, the requirements of paragraphs 2 to 5 shall be applied to the testing data sets. [eu_ai_act:art_10:par_6]
- [REQ-11-03] (human) The technical documentation must be drawn up so as to demonstrate that the high-risk AI system complies with the requirements set out in this Section. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-04] (human) The technical documentation must give national competent authorities and notified bodies the necessary information, in a clear and comprehensive form, to assess the AI system's compliance with the requirements. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-05] (semi_automatic) The technical documentation must contain, at a minimum, the elements set out in Annex IV. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-06] (human) Where an SME, including a start-up, opts to provide the Annex IV information in a simplified manner, it must use the simplified technical documentation form established by the Commission. [eu_ai_act:art_11:par_1:p2]
- [REQ-13-03] (human) High-risk AI systems shall be accompanied by instructions for use in an appropriate digital format or otherwise. [eu_ai_act:art_13:par_2]
- [REQ-13-04] (human) The instructions for use shall include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers. [eu_ai_act:art_13:par_2]
- [REQ-13-10] (human) Where applicable, the instructions for use shall describe the technical capabilities and characteristics of the system to provide information relevant to explain its output. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-11] (semi_automatic) When appropriate, the instructions for use shall state the system's performance regarding specific persons or groups of persons on which the system is intended to be used. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-12] (semi_automatic) When appropriate, the instructions for use shall include specifications for the input data, or any other relevant information on the training, validation and testing data sets used, taking into account the intended purpose. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-13] (human) Where applicable, the instructions for use shall include information to enable deployers to interpret the output of the system and use it appropriately. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-14] (human) The instructions for use shall describe the changes to the system and its performance pre-determined by the provider at the moment of the initial conformity assessment, if any. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-15] (human) The instructions for use shall describe the human oversight measures referred to in Article 14, including the technical measures put in place to facilitate the interpretation of outputs by deployers. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-16] (human) The instructions for use shall state the computational and hardware resources needed. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-17] (human) The instructions for use shall state the expected lifetime of the high-risk AI system. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-18] (human) The instructions for use shall describe any necessary maintenance and care measures, including their frequency and software updates, to ensure proper functioning of the system. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-19] (semi_automatic) Where relevant, the instructions for use shall describe the mechanisms included in the system that allow deployers to properly collect, store and interpret the logs in accordance with Article 12. [eu_ai_act:art_13:par_3:p3]
- [REQ-14-01] (semi_automatic) High-risk AI systems shall be designed and developed so that they can be effectively overseen by natural persons during the period in which they are in use. [eu_ai_act:art_14:par_1]
- [REQ-14-02] (semi_automatic) High-risk AI systems shall include appropriate human-machine interface tools that support effective oversight by natural persons. [eu_ai_act:art_14:par_1]
- [REQ-14-03] (human) Human oversight shall aim to prevent or minimise risks to health, safety or fundamental rights that may emerge when the system is used in accordance with its intended purpose or under conditions of reasonably foreseeable misuse. [eu_ai_act:art_14:par_2]
- [REQ-14-04] (human) Oversight measures shall be commensurate with the risks, level of autonomy and context of use of the high-risk AI system. [eu_ai_act:art_14:par_3]
- [REQ-14-05] (human) Oversight shall be ensured through measures built into the system by the provider (when technically feasible) before it is placed on the market or put into service, and/or through measures identified by the provider before market placement that are appropriate to be implemented by the deployer. [eu_ai_act:art_14:par_3]
- [REQ-14-06] (human) The system shall be provided to the deployer so that persons assigned oversight are enabled to properly understand its relevant capacities and limitations. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-07] (semi_automatic) The system shall be provided so that persons assigned oversight are able to duly monitor its operation, including detecting and addressing anomalies, dysfunctions and unexpected performance. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-08] (human) The system shall be provided so that persons assigned oversight are enabled to remain aware of the possible tendency toward automation bias (over-relying on the system's output). [eu_ai_act:art_14:par_4:p1]
- [REQ-14-09] (semi_automatic) The system shall be provided so that persons assigned oversight are enabled to correctly interpret the system's output, taking into account available interpretation tools and methods. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-10] (semi_automatic) The system shall be provided so that persons assigned oversight are able to decide, in any particular situation, not to use the system or to disregard, override or reverse its output. [eu_ai_act:art_14:par_4:p2]
- [REQ-14-11] (semi_automatic) The system shall allow persons assigned oversight to intervene in its operation or interrupt it through a 'stop' button or similar procedure that brings the system to a halt in a safe state. [eu_ai_act:art_14:par_4:p2]
- [REQ-15-11] (semi_automatic) High-risk AI systems shall be resilient against attempts by unauthorised third parties to alter their use, outputs or performance by exploiting system vulnerabilities. [eu_ai_act:art_15:par_5]
- [REQ-15-12] (human) Technical solutions for the cybersecurity of high-risk AI systems shall be appropriate to the relevant circumstances and risks. [eu_ai_act:art_15:par_5]
- [REQ-15-13] (semi_automatic) Technical solutions shall include, where appropriate, measures to prevent, detect, respond to, resolve and control for data poisoning attacks on the training data set. [eu_ai_act:art_15:par_5]
- [REQ-15-14] (semi_automatic) Technical solutions shall include, where appropriate, measures to prevent, detect, respond to, resolve and control for model poisoning attacks on pre-trained components used in training. [eu_ai_act:art_15:par_5]
- [REQ-15-15] (semi_automatic) Technical solutions shall include, where appropriate, measures to prevent, detect, respond to, resolve and control for adversarial examples or model evasion. [eu_ai_act:art_15:par_5]
- [REQ-15-16] (semi_automatic) Technical solutions shall include, where appropriate, measures to prevent, detect, respond to, resolve and control for confidentiality attacks. [eu_ai_act:art_15:par_5]

## Requirements judged not applicable to this system

These requirements come from paragraphs that open by limiting themselves to other kinds of system. The judgement is read from that opening wording and the system profile set by the analyst; it is not a legal opinion.

- [REQ-11-07] (human) Where a high-risk AI system related to a product covered by the Union harmonisation legislation listed in Section A of Annex I is placed on the market or put into service, a single set of technical documentation must be drawn up. [eu_ai_act:art_11:par_2]
  - Not applicable: applies only to systems related to products covered by Annex I; this system is not.
- [REQ-11-08] (human) The single set of technical documentation for such a product-related high-risk AI system must contain all the information set out in paragraph 1 as well as the information required under the applicable Union harmonisation legal acts. [eu_ai_act:art_11:par_2]
  - Not applicable: applies only to systems related to products covered by Annex I; this system is not.
- [REQ-12-06] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, the logging capabilities must record the period of each use of the system, including the start date and time and the end date and time of each use. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-07] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, the logging capabilities must record the reference database against which input data has been checked by the system. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-08] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, the logging capabilities must record the input data for which the search has led to a match. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-09] (automatic) For high-risk AI systems referred to in point 1(a) of Annex III, the logging capabilities must record the identification of the natural persons involved in the verification of the results, as referred to in Article 14(5). [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-14-12] (semi_automatic) For high-risk AI systems referred to in point 1(a) of Annex III, no action or decision shall be taken by the deployer on the basis of an identification from the system unless it has been separately verified and confirmed by at least two natural persons with the necessary competence, training and authority. This does not apply to law enforcement, migration, border control or asylum uses where Union or national law considers it disproportionate. [eu_ai_act:art_14:par_5]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).

## EU requirements compared with UK expectations

First, the principles set out in section 3.2.3 of the UK white paper were extracted. Then each applicable EU requirement was mapped to those principles and to the most similar passages of the ICO guidance, using only those passages. Every UK quote below was checked by code to occur word for word in the passage it cites; mappings that failed are counted as not mapped.

How to read this: align means the UK passages shown set substantially the same expectation; differ means they address the same matter differently; no counterpart means the UK passages that were retrieved do not address it, not that UK law or guidance is silent. The white paper's principles are not statutory duties. This is a textual comparison, not a legal analysis. Align flagged counts align labels whose explanation names a difference not called minor; differ flagged counts differ labels whose explanation says the UK text sets no expectation, or that cite only a glossary definition. Code flags these by wording, and they need a person's check.

Comparison made by claude-opus-5-5.

### UK principles extracted

- [UKP-01] Safety, security and robustness: AI systems should work in a robust, secure and safe way throughout their life cycle, with risks continually identified, assessed and managed.
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [UKP-02] Appropriate transparency and explainability: AI systems should share suitable information about how they are used and allow their decision-making to be understood, to a degree proportionate to the risks they present.
  - UK quote: "AI systems should be appropriately transparent and explainable." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [UKP-03] Fairness: AI systems should not undermine people's or organisations' legal rights, discriminate unfairly, or create unfair market outcomes, and regulators should describe what fairness means in their domains.
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [UKP-04] Accountability and governance: Governance measures should ensure effective oversight of how AI systems are supplied and used, with clear lines of accountability across the AI life cycle.
  - UK quote: "with clear lines of accountability established across the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c32]
- [UKP-05] Contestability and redress: Where appropriate, users, affected third parties and AI life cycle actors should be able to challenge harmful or risky AI decisions or outcomes through clear and accessible routes.
  - UK quote: "should be able to contest an AI decision or outcome that is harmful or creates material risk of harm" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]

| Article | Align | Differ | No counterpart | Not mapped | Align flagged | Differ flagged |
|---|---|---|---|---|---|---|
| Article 9 | 5 | 19 | 4 | 0 | 0 | 1 |
| Article 10 | 5 | 14 | 8 | 0 | 0 | 1 |
| Article 11 | 0 | 3 | 2 | 0 | 0 | 1 |
| Article 12 | 0 | 3 | 2 | 0 | 0 | 0 |
| Article 13 | 0 | 12 | 6 | 0 | 0 | 1 |
| Article 14 | 0 | 10 | 1 | 0 | 0 | 0 |
| Article 15 | 0 | 13 | 3 | 0 | 0 | 0 |

### Article 9: Risk management system

- [REQ-9-01] (differ) Both expect risk management to be set up for AI systems, but the ICO speaks of risk management policies within data protection guidance rather than a dedicated risk management system per high-risk AI system, a difference in scope and mechanism. Principles: [UKP-04]
  - UK quote: "ensure clear lines of accountability and effective risk management policies are in place from the outset" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c47]
- [REQ-9-02] (differ) The ICO expects risk mitigation measures to be implemented, but this concerns measures for data protection risks rather than implementing a defined risk management system, a difference in scope and mechanism. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-03] (differ) The white paper expects regulator guidance to reflect documentation of key life cycle decisions, which differs in scope from documenting the risk management system itself and in mechanism, since it is channelled through regulator guidance. Principles: [UKP-04]
  - UK quote: "providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-9-04] (differ) The ICO suggests re-assessing risk management practices when adopting AI, which differs in mechanism from an ongoing duty to maintain a risk management system.
  - UK quote: "may require you to re-assess your existing governance and risk management practices" [ico_ai_guidance:about-this-guidance:c11]
- [REQ-9-05] (align) Both expect continuous risk management throughout the AI life cycle; the minor difference is that the UK principle does not specify a planned, iterative system. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-06] (differ) The UK passages expect continual risk assessment and re-assessment of practices when adopting AI, but not regular systematic review and updating of a risk management system, a difference in mechanism. Principles: [UKP-01]
  - UK quote: "may require you to re-assess your existing governance and risk management practices" [ico_ai_guidance:about-this-guidance:c11]
- [REQ-9-07] (differ) Both expect risks to be identified and assessed, but the UK passages focus on rights and freedoms in a data protection context or risks generally, without reference to known and foreseeable risks to health, safety and fundamental rights under intended purpose, a difference in scope. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals that may arise when you use AI" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-08] (differ) The ICO describes possible measures to evaluate risks, but as optional good practice for data protection risks rather than a requirement to estimate and evaluate risks under intended use, a difference in strength and scope. Principles: [UKP-01]
  - UK quote: "some possible measures which you could use to identify, evaluate, minimise, monitor and control those risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-09] (no counterpart) None of the UK passages shown sets an expectation on evaluating risks arising from reasonably foreseeable misuse.
- [REQ-9-10] (differ) The ICO expects post-deployment monitoring outcomes to inform action, but only for statistical accuracy of hybrid systems rather than evaluating arising risks from a post-market monitoring system, a difference in scope.
  - UK quote: "You should use the outcomes of this monitoring to improve your system or decide to withdraw it" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-9-11] (align) Both expect appropriate measures to address identified risks; the minor difference is that the ICO frames the risks as those to individuals' rights and freedoms. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-12] (differ) The ICO expects balancing of trade-offs between competing interests, which differs in scope from considering the interaction of combined requirements when designing risk measures.
  - UK quote: "You need to make significant judgement calls when determining the appropriate trade-offs" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c47]
- [REQ-9-13] (differ) The ICO links proceeding to sufficient mitigation of risks, but has no judgement of acceptable residual risk for each hazard, a difference in mechanism.
  - UK quote: "they may mean you have to stop a planned AI project if you cannot sufficiently mitigate those risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-14] (differ) The ICO expects senior management sign-off of AI use against the organisation's risk appetite, which differs in mechanism from judging the overall residual risk of the system to be acceptable.
  - UK quote: "making sure that it is in line with your organisation’s risk appetite" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c47]
- [REQ-9-15] (differ) The white paper expects developers to build resilience into systems by design, but only against security threats rather than eliminating or reducing all identified risks, a difference in scope. Principles: [UKP-01]
  - UK quote: "embed resilience to these threats into their systems" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-9-16] (align) Both expect mitigation measures to be implemented for risks; the minor difference is that the ICO does not distinguish risks that cannot be eliminated. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-17] (differ) Both concern provision of information about AI systems, but the UK expects information for regulators and affected parties as regulators may require, not specified information to deployers, a difference in scope and mechanism. Principles: [UKP-02]
  - UK quote: "relevant life cycle actors may be asked to provide this information in the form and manner required by regulators" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-9-18] (no counterpart) The UK passages shown mention internal training requirements but set no expectation on providing training to deployers.
- [REQ-9-19] (no counterpart) None of the UK passages shown sets an expectation to consider deployers' knowledge, experience and context of use when reducing risks.
- [REQ-9-20] (differ) The white paper anticipates regulators may require testing of functioning and security, but not testing to identify the most appropriate risk measures, a difference in scope and strength. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-21] (align) Both expect AI systems to perform reliably for their intended purpose, supported by testing; the minor difference is that the UK links testing to this aim only through regulators' implementation of the principle. Principles: [UKP-01]
  - UK quote: "should reliably function as intended and described" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-9-22] (differ) The ICO expects testing and validation before sign-off against the organisation's own risk management policy, which differs in scope from testing compliance with a set of specified requirements.
  - UK quote: "only provide sign-off if AI systems are in line with the adopted risk management policy" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c54]
- [REQ-9-23] (align) Both expect testing before the system is deployed; the minor difference is that the ICO frames it as setting out responsibility for pre-deployment testing in risk management policies.
  - UK quote: "who is responsible for the testing and final validation of the system before it is deployed" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c54]
- [REQ-9-24] (differ) The ICO expects testing at all stages, but limited to validating assumptions rather than testing the system throughout development, a difference in scope.
  - UK quote: "it is important to test and validate your assumptions at all stages" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c14]
- [REQ-9-25] (differ) The ICO expects prioritisation of error types in statistical accuracy measures, but does not set an expectation of testing against prior defined metrics and probabilistic thresholds, a difference in mechanism.
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "You should prioritise avoiding certain kinds of error based on the severity and nature of the risks" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c14]
- [REQ-9-26] (differ) Both concern choosing appropriate measures, but the ICO ties accuracy measure priorities to the severity of risks rather than to the system's intended purpose, a difference in scope.
  - UK quote: "You should prioritise avoiding certain kinds of error based on the severity and nature of the risks" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c14]
- [REQ-9-27] (no counterpart) None of the UK passages shown sets an expectation to consider adverse impacts on persons under 18.
- [REQ-9-28] (differ) The white paper expects regulators' interpretations of fairness to include rules protecting vulnerable people, which differs in mechanism from providers considering impacts on vulnerable groups within risk management. Principles: [UKP-03]
  - UK quote: "Consumer and competition law, including rules protecting vulnerable consumers and individuals." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c32]

### Article 10: Data and data governance

- [REQ-10-01] (differ) Both set quality expectations for data sets used in AI, but the UK passage differs in scope: it is a good-practice expectation tied to fair processing of personal data and does not set out a full set of quality criteria for training, validation and testing data.
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-02] (differ) Both expect data governance practices fit for purpose, but the UK scope is narrower, focusing on identifying and rectifying inaccurate personal data rather than on governance of data sets appropriate to a system's intended purpose.
  - UK quote: "you need to review your data governance practices and systems to ensure they remain fit for purpose" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c22]
- [REQ-10-03] (differ) Both address recording key design decisions, but the UK mechanism differs: it is an example that regulator guidance may reflect under a general accountability principle, not a data-governance practice that must cover design choices. Principles: [UKP-04]
  - UK quote: "providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-10-04] (differ) Both concern data collection processes and origin, but the UK passage differs in strength and scope: it calls asking suppliers about collection methodologies 'useful' in a fairness context rather than requiring governance practices to cover them.
  - UK quote: "ask your dataset suppliers for information on data collection methodologies" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c34]
- [REQ-10-05] (differ) Both attend to the original purpose of personal data collection, but the UK scope is narrower, since it asks for a compatibility check only where data are reused to assess and improve potentially discriminatory AI, rather than requiring governance practices to cover the original purpose generally.
  - UK quote: "whether your new purpose is compatible with the original purpose" [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c47]
- [REQ-10-06] (differ) Both address data-preparation steps such as labelling, but the UK scope is narrower, limited to mitigating societal bias in labelling protocols rather than covering annotation, cleaning, updating, enrichment and aggregation.
  - UK quote: "help you identify and mitigate risks resulting from the inappropriate labelling of training data" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c38]
- [REQ-10-07] (differ) Both concern what the data are meant to represent, but the UK mechanism differs: it asks for an examination of which environmental dynamics to retain, not the formulation of assumptions about what the data measure and represent.
  - UK quote: "you should examine which of the underlying dynamics of the observed environment you want to retain" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-08] (differ) Both call for assessing what data are needed, but the UK scope differs: it is framed by purpose limitation and data minimisation and does not address the availability, quantity and suitability of data sets.
  - UK quote: "you should examine what data you need to collect in relation to your purposes" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c31]
- [REQ-10-09] (differ) Both expect biases in data sets to be identified, but the UK scope and strength differ: it is good-practice fairness guidance on statistical and societal bias and does not specifically address health and safety effects or feedback loops in which outputs influence future inputs. Principles: [UKP-03]
  - UK quote: "Domain expertise can help you identify statistical or societal biases that your datasets may include" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c34]
- [REQ-10-10] (align) Both expect measures to mitigate identified biases; the minor difference is that the UK frames this within data protection fairness and DPIA measures against discrimination risk. Principles: [UKP-03]
  - UK quote: "identifying the potential sources of bias at an early stage will help you design more effective mitigation approaches" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c34]
- [REQ-10-11] (differ) Both address identifying and correcting data shortcomings, but the UK scope is narrower, limited to factors causing inaccuracies in personal data rather than any data gaps that prevent compliance.
  - UK quote: "You should ensure any factors that may result in inaccuracies in personal data are corrected and the risk of errors is minimised" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c7]
- [REQ-10-12] (align) Both expect data to fit the intended purpose; the minor differences are wording ('adequate' rather than 'relevant') and the UK's personal-data scope.
  - UK quote: "Your data should be adequate for your intended purpose." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c31]
- [REQ-10-13] (align) Both expect data sets to be representative in view of the purpose; the minor difference is that the UK frames this within fair processing of personal data.
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-14] (align) Both expect data sets to be accurate and free of errors relative to purpose; the minor difference is wording, as the UK says 'accurate' with errors minimised rather than 'free of errors to the best extent possible'.
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-15] (align) Both expect data sets to be complete in view of the purpose; the minor difference is that the UK frames this within fair processing of personal data.
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-16] (differ) Both concern statistical soundness regarding persons, but the UK mechanism differs: it refers to appropriate statistical procedures for profiling rather than to statistical properties of the data sets themselves.
  - UK quote: "for the profiling of individuals as part of their technical measures" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c7]
- [REQ-10-17] (differ) Both address fitting the system to its deployment setting, but the UK mechanism differs: it relies on post-deployment reviews against population change rather than requiring data sets to reflect the specific geographical, contextual, behavioural or functional setting.
  - UK quote: "you should agree regular updates and reviews of statistical accuracy to guard against changing population data" [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c22]
- [REQ-10-18] (differ) Both permit special category data processing for addressing discrimination under conditions, but the UK mechanism differs: it relies on general Article 6 and Article 9 conditions, noting none is specific to bias assessment, rather than a dedicated strict-necessity and safeguards test.
  - UK quote: "In order to process it you need a lawful basis under Article 6, as well as a separate condition under Article 9" [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c26]
- [REQ-10-19] (no counterpart) No UK passage shown makes the processing of special category data for bias detection conditional on other data, such as synthetic or anonymised data, being insufficient.
- [REQ-10-20] (no counterpart) No UK passage shown sets technical limitations on re-use of special category data processed for bias detection.
- [REQ-10-21] (differ) Both expect security measures, but the UK scope is broader and less specific: it is a general system-security expectation that does not single out special category data or require state-of-the-art privacy-preserving measures such as pseudonymisation. Principles: [UKP-01]
  - UK quote: "AI systems should be technically secure and should reliably function as intended and described" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-10-22] (no counterpart) No UK passage shown sets access controls, access documentation or confidentiality obligations for special category data.
- [REQ-10-23] (no counterpart) No UK passage shown prohibits transmitting or transferring special category data to other parties, or giving them access.
- [REQ-10-24] (no counterpart) No UK passage shown requires deleting special category data once bias is corrected or its retention period ends; the erasure passages concern individual requests.
- [REQ-10-25] (no counterpart) No UK passage shown requires records explaining why processing special category data was strictly necessary for bias detection and correction.
- [REQ-10-26] (no counterpart) No UK passage shown requires records explaining why bias detection could not be achieved with other data.
- [REQ-10-27] (no counterpart) No UK passage shown sets expectations specifically for the testing data of systems that do not use model training.

### Article 11: Technical documentation

- [REQ-11-01] (differ) The UK accountability principle cites documentation of key decisions across the life cycle as an example that regulator guidance should reflect, but it sets no timing such as drawing it up before market placement or putting into service, which is a difference of strength and mechanism. Principles: [UKP-04]
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "by providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-11-03] (differ) Both link documentation to demonstrating proper conduct, but the UK passage offers documentation only as one example of demonstrating accountability and governance through regulator guidance, rather than a document drawn up to demonstrate compliance with defined requirements, a difference of scope and strength. Principles: [UKP-04]
  - UK quote: "responsibilities such life cycle actors have for demonstrating proper accountability and governance" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-11-04] (differ) Both aim for regulators to have enough information about AI systems to assess them, but the UK expectation comes through a transparency principle proportionate to risk, with information provided in the form regulators require, rather than through technical documentation for competent authorities and notified bodies, a difference of mechanism and scope. Principles: [UKP-02]
  - UK quote: "regulators have sufficient information about AI systems and their associated inputs and outputs" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-11-05] (no counterpart) None of the UK passages shown sets out a minimum list of required contents for technical documentation.
- [REQ-11-06] (no counterpart) None of the UK passages shown addresses a simplified documentation form for SMEs or start-ups.

### Article 12: Record-keeping

- [REQ-12-01] (differ) Both concern keeping records across the AI system's life cycle, but the UK passage frames documentation of key decisions as an example for regulator guidance on accountability, not a technical capability for automatic event logging, which is a difference in mechanism and strength. Principles: [UKP-04]
  - UK quote: "providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-12-02] (differ) Both aim at identifying risks arising from an AI system, but the UK principle sets a general expectation of continual risk identification without specifying logging capabilities as the means, which is a difference in mechanism. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-12-03] (no counterpart) None of the UK passages shown set an expectation that logs record events to facilitate post-market monitoring; the candidate ICO passages only describe the guidance's audit purpose, audience and structure.
- [REQ-12-04] (no counterpart) None of the UK passages shown set an expectation that logs record events for monitoring the system's operation; the candidate passages only describe the scope and structure of the ICO guidance.
- [REQ-12-05] (differ) Both call for a calibrated level of insight into an AI system, but the UK principle ties transparency and explainability to the risk presented rather than tying logging-based traceability to the intended purpose, which is a difference in scope and mechanism. Principles: [UKP-02]
  - UK quote: "An appropriate degree of transparency and explainability should be proportionate to the risk(s) presented by an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]

### Article 13: Transparency and provision of information to deployers

- [REQ-13-01] (differ) Both address making AI operation interpretable, but the UK sets a non-statutory principle scaled to risk and the state of the art for 'relevant parties' generally, rather than a design obligation aimed at enabling deployers to interpret output (difference in strength and scope). Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-02] (differ) Both call for an appropriate degree of transparency, but the UK ties it to risk and to giving regulators information to give effect to the other principles rather than to meeting specified provider and deployer obligations (difference in mechanism and strength). Principles: [UKP-02]
  - UK quote: "An appropriate degree of transparency and explainability should be proportionate to the risk(s) presented by an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-03] (differ) Both contemplate accompanying information about an AI system, but the UK leaves it to regulators whether and in what form (e.g. product labelling) to request it rather than requiring instructions for use with every system (difference in strength and mechanism). Principles: [UKP-02]
  - UK quote: "relevant life cycle actors may be asked to provide this information in the form and manner required by regulators, including through product labelling" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-13-04] (differ) Both consider that information should suit its audience, but the UK does not set quality criteria such as concise, complete, correct and clear for deployer-facing instructions and instead leaves information tailoring to context and standards (difference in scope and strength). Principles: [UKP-02]
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "recognising that consumers, users and regulators will require different information" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-13-05] (no counterpart) No UK passage shown sets an expectation that provider identity and contact details be supplied with an AI system.
- [REQ-13-07] (differ) Both concern accuracy metrics and testing, but the UK passages expect organisations to measure appropriate accuracy measures and test robustness and security internally rather than to state tested accuracy, robustness and cybersecurity levels in instructions (difference in mechanism). Principles: [UKP-01]
  - UK quote: "It is important to measure and prioritise the right ones." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c9]
- [REQ-13-08] (differ) Both concern circumstances that may undermine robustness and security, but the UK expects developers to be aware of threats and embed resilience rather than to disclose such circumstances in instructions for use (difference in mechanism). Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-13-09] (differ) Both concern foreseeable risks to safety and rights, but the UK principle expects risks to be identified, assessed and managed rather than disclosed to deployers in instructions, and does not mention reasonably foreseeable misuse (difference in mechanism and scope). Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-13-10] (differ) Both involve describing how a system produces its outputs, but the ICO places this in the controller's DPIA for personal data processing rather than in provider instructions to deployers (difference in mechanism and scope). Principles: [UKP-02]
  - UK quote: "explaining the logic of how the personal data inputs relate to the outputs affecting individuals" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c20]
- [REQ-13-11] (no counterpart) No UK passage shown sets an expectation to state a system's performance for specific persons or groups; bias measures are only mentioned as possible future guidance content.
- [REQ-13-12] (differ) Both concern information about system inputs, but the UK frames it as information available to regulators under a transparency principle rather than input and training data specifications given to deployers in instructions (difference in scope and mechanism). Principles: [UKP-02]
  - UK quote: "regulators have sufficient information about AI systems and their associated inputs and outputs" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-13] (differ) Both recognise that users need information to use a system appropriately, but the UK treats this as context-dependent explainability under a non-statutory principle and possible guidance rather than required content of instructions for use (difference in strength and mechanism). Principles: [UKP-02]
  - UK quote: "a lay person may need to understand the decision-making process only in order to use the vehicle safely" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c39]
- [REQ-13-14] (no counterpart) No UK passage shown addresses describing pre-determined changes to a system and its performance.
- [REQ-13-15] (differ) Both address technical measures supporting human interpretation and oversight, but the ICO expects organisations to design for meaningful human review in the automated decision-making context rather than to describe oversight measures in instructions for deployers (difference in mechanism and scope). Principles: [UKP-04]
  - UK quote: "consider the system requirements necessary to support a meaningful human review from the design phase" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-13-16] (no counterpart) No UK passage shown addresses stating computational and hardware resources needed.
- [REQ-13-17] (no counterpart) No UK passage shown sets an expectation to state a system's expected lifetime; the decommissioning passage only points to external advice.
- [REQ-13-18] (differ) Both concern measures to keep a system functioning properly, but the UK expects actors to adopt such measures under an accountability principle rather than to describe maintenance, frequency and updates in instructions for use (difference in mechanism). Principles: [UKP-04]
  - UK quote: "adopt appropriate measures to ensure the proper functioning, throughout their life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c33]
- [REQ-13-19] (no counterpart) No UK passage shown addresses mechanisms for deployers to collect, store and interpret system logs.

### Article 14: Human oversight

- [REQ-14-01] (differ) Both address designing AI systems so that humans can meaningfully oversee or review them, but the ICO asks organisations to 'consider' design requirements for human review of decisions about individuals, and the white paper speaks of governance oversight of supply and use, which differs in strength and scope from a design obligation for oversight during use. Principles: [UKP-04]
  - UK quote: "consider the system requirements necessary to support a meaningful human review from the design phase" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-14-02] (differ) Both point to interface design that supports human oversight, but the ICO frames it as something organisations should consider from the design phase for human review of decisions, a difference in strength and scope from an obligation that systems include such tools.
  - UK quote: "effective user-interface design to support human reviews and interventions" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-14-03] (differ) Both aim at managing risks from AI, but the UK principle sets a general risk-management expectation, and the ICO links human input to ensuring systems are used as intended, rather than making human oversight itself the means of preventing health, safety and fundamental-rights risks, including under foreseeable misuse; this is a difference of mechanism and scope. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-14-04] (differ) Both call for measures proportionate to risk and context, but the UK passages apply proportionality to principles and risk management generally, addressed to regulators and organisations, rather than specifically to oversight measures scaled to autonomy; this is a difference in scope.
  - UK quote: "You should ensure your approach fits both your organisation and the circumstances of your processing" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c9]
- [REQ-14-05] (differ) Both concern allocating oversight-related responsibilities across the supply chain and building measures into the system at design, but the UK passages do not assign built-in or deployer-implemented oversight measures to a provider before market placement; this is a difference of mechanism. Principles: [UKP-04]
  - UK quote: "clear expectations for regulatory compliance and good practice are placed on appropriate actors in the AI supply chain" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c33]
- [REQ-14-06] (differ) Both aim for overseers to understand the system, but the ICO relies on the using organisation's training and on senior management's understanding of risks, rather than on the system being provided so that overseers understand its capacities and limitations; this is a difference of mechanism. Principles: [UKP-02]
  - UK quote: "design and deliver appropriate training and support for human reviewers" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-14-07] (differ) Both involve monitoring in the context of human oversight, but the ICO focuses on organisations monitoring reviewers and their acceptance or override rates, rather than enabling overseers to monitor operation and detect anomalies, dysfunctions and unexpected performance; this is a difference of scope and mechanism.
  - UK quote: "You should also monitor the impact human reviewers have on the performance of your AI model" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c76]
- [REQ-14-08] (differ) Both address automation bias among human overseers, but the ICO addresses it through organisational risk policies for decision-support systems rather than through the system being provided so that overseers remain aware of it; this is a difference of mechanism.
  - UK quote: "your policies should specifically address additional risk factors such as automation bias and lack of interpretability" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c47]
- [REQ-14-09] (differ) Both support correct interpretation of outputs through interpretation and explanation tools, but the ICO makes developing such tools conditional ('if required') and frames it within human review of decisions, a difference in strength and scope. Principles: [UKP-02]
  - UK quote: "Assessing the interpretability requirements should be part of the design phase, allowing you to develop explanation tools as part of the system, if required" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c54]
- [REQ-14-10] (differ) Both expect overseers to be able to override AI outputs, but the ICO achieves this through the organisation giving staff authority and a supportive culture rather than through how the system is provided, and it does not address deciding not to use the system; this is a difference of mechanism and scope.
  - UK quote: "if necessary, override the AI system’s decision" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-14-11] (no counterpart) None of the UK passages shown sets an expectation that overseers can interrupt or halt a system in a safe state through a stop button or similar procedure.

### Article 15: Accuracy, robustness and cybersecurity

- [REQ-15-01] (differ) Both expect AI systems to reach a sufficient level of accuracy, but the ICO frames statistical accuracy as guidance for fair processing of personal data, not as a design obligation for high-risk systems, which is a difference in scope and mechanism.
  - UK quote: "Not all AI systems demonstrate a sufficient level of statistical accuracy to justify their use." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c19]
- [REQ-15-02] (differ) Both expect AI systems to be robust, but the UK sets this as a non-statutory cross-sectoral principle for all AI that regulators implement, not a design obligation for high-risk systems, which is a difference in strength and mechanism. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-03] (differ) Both expect AI systems to be technically secure, but the UK expectation is a non-statutory principle applied by regulators across all AI rather than a design obligation for high-risk systems, which is a difference in strength and mechanism. Principles: [UKP-01]
  - UK quote: "AI systems should be technically secure and should reliably function as intended and described" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-04] (differ) Both address reliable and secure performance across the life cycle, but the UK states only that regulators may need to introduce such measures and does not name accuracy, which is a difference in mechanism and scope. Principles: [UKP-01]
  - UK quote: "ensure that AI systems are technically secure and function reliably as intended throughout their entire life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-05] (differ) Both involve recording a system's accuracy, but the ICO expects internal documentation in a DPIA rather than declaration of accuracy levels in instructions of use, which is a difference in mechanism.
  - UK quote: "document in the DPIA how the project might compare human and algorithmic accuracy side-by-side" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c24]
- [REQ-15-06] (differ) Both involve documenting how accuracy is assessed, but the ICO expects documentation of accuracy trade-offs and methodology in a DPIA rather than declaring accuracy metrics in instructions of use, which is a difference in mechanism.
  - UK quote: "document the methodology and rationale for these" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c24]
- [REQ-15-07] (differ) Both concern system resilience, but the UK frames it as testing and due diligence that regulators may require and as resilience to security threats, not resilience to errors, faults or interaction inconsistencies, which is a difference in scope and mechanism. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-15-08] (differ) Both expect technical and organisational measures against risks such as human error, but the ICO focuses on documenting measures for the security and accuracy of personal data rather than resilience against system errors and faults generally, which is a difference in scope.
  - UK quote: "document any technical measures designed to reduce risks to the security and accuracy of personal data" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c27]
- [REQ-15-09] (differ) Both address biases from feedback loops in systems that keep learning, but the ICO expects ongoing monitoring during deployment rather than development designed to eliminate or reduce such risks, which is a difference in mechanism.
  - UK quote: "you need to monitor your AI system on an ongoing basis and track its performance throughout its deployment" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c73]
- [REQ-15-10] (differ) Both expect feedback-loop biases to be acted on after deployment, but the ICO relies on monitoring followed by improvement or withdrawal as guidance rather than requiring appropriate mitigation measures, which is a difference in mechanism and strength.
  - UK quote: "use the outcomes of this monitoring to improve your system or decide to withdraw it" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-15-11] (differ) Both expect resilience against security threats exploiting system vulnerabilities, but the UK expresses this as a non-statutory principle and as guidance to assess security risks rather than a binding resilience obligation for high-risk systems, which is a difference in strength and mechanism. Principles: [UKP-01]
  - UK quote: "embed resilience to these threats into their systems" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-12] (differ) Both expect measures proportionate to circumstances and risks, but the ICO ties them to risks to individuals' rights and freedoms under data protection rather than to the cybersecurity of high-risk AI systems, which is a difference in scope.
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-15-13] (no counterpart) No UK passage shown sets an expectation on measures against data poisoning attacks on training data; the passages only describe a code vulnerability example and general security assessment.
- [REQ-15-14] (no counterpart) No UK passage shown sets an expectation on measures against model poisoning of pre-trained components; the candidate passages only define terms or describe model inversion attacks.
- [REQ-15-15] (no counterpart) No UK passage shown sets an expectation on measures against adversarial examples or model evasion; the glossary passages only define related terms.
- [REQ-15-16] (differ) Both address attacks that reveal confidential information from models, but the ICO limits this to personal data and expects assessment and mitigation rather than measures to prevent, detect, respond to, resolve and control such attacks, which is a difference in scope and mechanism.
  - UK quote: "assess whether those models may contain personal data or are at risk of revealing it if attacked" [ico_ai_guidance:how-should-we-assess-security-and-data-minimisation-in-ai:c25]

## Method and limitations

Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person.
