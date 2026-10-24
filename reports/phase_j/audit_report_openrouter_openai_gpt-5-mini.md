# Audit report: German Credit loan approval models (LLM stages: openrouter/openai/gpt-5-mini)

**Read this first.** This report presents technical evidence produced by an automated prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show that a legal requirement is met and a fail does not show that one is breached. Nothing here is legal advice. Links between checks and provisions show relevance only and were chosen by an analyst.

## Executive summary

| Summary item | Count |
|---|---|
| Checks run | 33 |
| Status pass | 19 |
| Status fail | 1 |
| Status needs_review | 13 |
| Not measurable | 1 |
| Grounded requirements extracted | 103 |
| Requirements judged not applicable | 6 |
| Applicable requirements with no automated evidence | 70 |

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

> In addition to the high-risk AI systems referred to in paragraph 1, AI systems referred to in Annex III shall be considered to be high-risk.

Source: EU AI Act, Article 6(2) [eu_ai_act:art_6:par_2]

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

- [REQ-10-11] (semi_automatic) Training, validation and testing data sets shall be relevant in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-12] (semi_automatic) Training, validation and testing data sets shall be sufficiently representative in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-13] (semi_automatic) Training, validation and testing data sets shall, to the best extent possible, be free of errors in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-14] (semi_automatic) Training, validation and testing data sets shall be complete in view of the intended purpose. [eu_ai_act:art_10:par_3]
- [REQ-10-15] (semi_automatic) Training, validation and testing data sets shall have the appropriate statistical properties, including, where applicable, with respect to the persons or groups of persons in relation to whom the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_3]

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

- [REQ-10-08] (semi_automatic) The data governance and management practices shall include examination in view of possible biases that are likely to affect the health and safety of persons, have a negative impact on fundamental rights or lead to discrimination prohibited under Union law. [eu_ai_act:art_10:par_2:p2]
- [REQ-10-09] (semi_automatic) The data governance and management practices shall include appropriate measures to detect, prevent and mitigate possible biases identified according to point (f). [eu_ai_act:art_10:par_2:p2]
- [REQ-10-10] (semi_automatic) The data governance and management practices shall include the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed. [eu_ai_act:art_10:par_2:p2]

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

- [REQ-11-01] (automatic) The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service. [eu_ai_act:art_11:par_1:p1] [eu_ai_act:art_11:par_1:p2]
- [REQ-13-05] (automatic) Include in the instructions for use the identity and the contact details of the provider and, where applicable, of its authorised representative. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-07] (semi_automatic) Include in the instructions for use the level of accuracy, including its metrics, robustness and cybersecurity referred to in Article 15 against which the high-risk AI system has been tested and validated and which can be expected, and any known and foreseeable circumstances that may have an impact on that expected level of accuracy, robustness and cybersecurity. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-08] (semi_automatic) Include in the instructions for use any known or foreseeable circumstance, related to use in accordance with its intended purpose or under reasonably foreseeable misuse, which may lead to risks to health and safety or fundamental rights referred to in Article 9(2). [eu_ai_act:art_13:par_3:p1]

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

- [REQ-12-01] (automatic) High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system. [eu_ai_act:art_12:par_1]
- [REQ-12-02] (semi_automatic) Logging capabilities shall enable the recording of events relevant for identifying situations that may result in the high-risk AI system presenting a risk within the meaning of Article 79(1) or in a substantial modification. [eu_ai_act:art_12:par_2]
- [REQ-12-03] (semi_automatic) Logging capabilities shall enable the recording of events relevant for facilitating the post-market monitoring referred to in Article 72. [eu_ai_act:art_12:par_2]
- [REQ-12-04] (semi_automatic) Logging capabilities shall enable the recording of events relevant for monitoring the operation of high-risk AI systems referred to in Article 26(5). [eu_ai_act:art_12:par_2]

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

- [REQ-13-01] (semi_automatic) Design and develop high-risk AI systems so that their operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately. [eu_ai_act:art_13:par_1]
- [REQ-13-02] (semi_automatic) Ensure an appropriate type and degree of transparency with a view to achieving compliance with the relevant obligations of the provider and deployer set out in Section 3. [eu_ai_act:art_13:par_1]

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

- [REQ-15-01] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of robustness. [eu_ai_act:art_15:par_1]
- [REQ-15-03] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in terms of accuracy, robustness and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-05] (semi_automatic) The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use. [eu_ai_act:art_15:par_3]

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

- [REQ-15-01] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of accuracy. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of robustness. [eu_ai_act:art_15:par_1]
- [REQ-15-03] (semi_automatic) High-risk AI systems shall be designed and developed so that they achieve an appropriate level of cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (semi_automatic) High-risk AI systems shall perform consistently in terms of accuracy, robustness and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-06] (semi_automatic) High-risk AI systems shall be as resilient as possible regarding errors, faults or inconsistencies that may occur within the system or the environment in which the system operates, in particular due to their interaction with natural persons or other systems. [eu_ai_act:art_15:par_4]
- [REQ-15-07] (semi_automatic) Technical and organisational measures shall be taken to ensure resilience against errors, faults or inconsistencies. [eu_ai_act:art_15:par_4]
- [REQ-15-08] (semi_automatic) High-risk AI systems that continue to learn after being placed on the market or put into service shall be developed so as to eliminate or reduce as far as possible the risk of possibly biased outputs influencing input for future operations (feedback loops). [eu_ai_act:art_15:par_4]
- [REQ-15-09] (semi_automatic) High-risk AI systems that continue to learn after deployment shall ensure that any feedback loops are duly addressed with appropriate mitigation measures. [eu_ai_act:art_15:par_4]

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

- [REQ-9-01] (human) Establish a risk management system in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-02] (human) Implement a risk management system in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-03] (semi_automatic) Document the risk management system in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-04] (human) Maintain the risk management system in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-05] (human) Plan and run the risk management system as a continuous iterative process throughout the entire lifecycle of a high-risk AI system. [eu_ai_act:art_9:par_2]
- [REQ-9-06] (human) Require regular systematic review and updating of the risk management system. [eu_ai_act:art_9:par_2]
- [REQ-9-07] (semi_automatic) Identify and analyse the known and the reasonably foreseeable risks that the high-risk AI system can pose to health, safety or fundamental rights when the high-risk AI system is used in accordance with its intended purpose. [eu_ai_act:art_9:par_2]
- [REQ-9-08] (semi_automatic) Estimate and evaluate the risks that may emerge when the high-risk AI system is used in accordance with its intended purpose and under conditions of reasonably foreseeable misuse. [eu_ai_act:art_9:par_2]
- [REQ-9-09] (semi_automatic) Evaluate other risks possibly arising based on the analysis of data gathered from the post-market monitoring system referred to in Article 72. [eu_ai_act:art_9:par_2]
- [REQ-9-10] (semi_automatic) Adopt appropriate and targeted risk management measures designed to address the risks identified pursuant to the identification and analysis step. [eu_ai_act:art_9:par_2]
- [REQ-9-11] (semi_automatic) Consider only those risks which may be reasonably mitigated or eliminated through the development or design of the high-risk AI system, or the provision of adequate technical information. [eu_ai_act:art_9:par_3]
- [REQ-9-12] (human) Give due consideration to the effects and possible interaction resulting from the combined application of the requirements set out in this Section when selecting risk management measures. [eu_ai_act:art_9:par_4]
- [REQ-9-13] (human) Select risk management measures with a view to minimising risks more effectively while achieving an appropriate balance in implementing the measures to fulfil those requirements. [eu_ai_act:art_9:par_4]
- [REQ-9-14] (semi_automatic) Ensure that the relevant residual risk associated with each hazard, as well as the overall residual risk of the high-risk AI system, is judged to be acceptable. [eu_ai_act:art_9:par_5:p1] [eu_ai_act:art_9:par_5:p2]
- [REQ-9-15] (semi_automatic) Eliminate or reduce risks identified and evaluated pursuant to paragraph 2 as far as technically feasible through adequate design and development of the high-risk AI system. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-16] (semi_automatic) Where appropriate, implement adequate mitigation and control measures addressing risks that cannot be eliminated. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-17] (semi_automatic) Provide the information required pursuant to Article 13 and, where appropriate, provide training to deployers. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-18] (human) Give due consideration to the technical knowledge, experience, education, the training to be expected by the deployer, and the presumable context in which the system is intended to be used when identifying risk management measures. [eu_ai_act:art_9:par_5:p2]
- [REQ-9-19] (semi_automatic) Test high-risk AI systems for the purpose of identifying the most appropriate and targeted risk management measures. [eu_ai_act:art_9:par_6]
- [REQ-9-20] (semi_automatic) Ensure testing demonstrates that high-risk AI systems perform consistently for their intended purpose. [eu_ai_act:art_9:par_6]
- [REQ-9-21] (semi_automatic) Ensure testing demonstrates that high-risk AI systems are in compliance with the requirements set out in this Section. [eu_ai_act:art_9:par_6]
- [REQ-9-22] (semi_automatic) Perform testing, as appropriate, at any time throughout the development process and in any event prior to placing the high-risk AI system on the market or putting it into service. [eu_ai_act:art_9:par_8]
- [REQ-9-23] (semi_automatic) Carry out testing against prior defined metrics and probabilistic thresholds that are appropriate to the intended purpose of the high-risk AI system. [eu_ai_act:art_9:par_8]
- [REQ-9-24] (human) When implementing the risk management system, give consideration to whether, in view of its intended purpose, the high-risk AI system is likely to have an adverse impact on persons under the age of 18 and, as appropriate, other vulnerable groups. [eu_ai_act:art_9:par_9]
- [REQ-10-01] (semi_automatic) If a high-risk AI system makes use of techniques involving the training of AI models with data, it must be developed on the basis of training, validation and testing data sets that meet the quality criteria set out in Article 10 paragraphs 2 to 5 whenever such data sets are used. [eu_ai_act:art_10:par_1]
- [REQ-10-02] (semi_automatic) Training, validation and testing data sets shall be subject to data governance and management practices appropriate for the intended purpose of the high-risk AI system. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-03] (semi_automatic) The data governance and management practices shall concern the relevant design choices. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-04] (semi_automatic) The data governance and management practices shall concern data collection processes and the origin of data, and in the case of personal data, the original purpose of the data collection. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-05] (semi_automatic) The data governance and management practices shall concern relevant data-preparation processing operations, such as annotation, labelling, cleaning, updating, enrichment and aggregation. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-06] (semi_automatic) The data governance and management practices shall concern the formulation of assumptions, in particular with respect to the information that the data are supposed to measure and represent. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-07] (semi_automatic) The data governance and management practices shall concern an assessment of the availability, quantity and suitability of the data sets that are needed. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-16] (semi_automatic) Data sets shall take into account, to the extent required by the intended purpose, characteristics particular to the specific geographical, contextual, behavioural or functional setting within which the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_4]
- [REQ-10-17] (semi_automatic) When providers exceptionally process special categories of personal data for bias detection and correction, they may do so only to the extent that it is strictly necessary for that purpose. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-18] (semi_automatic) When providers exceptionally process special categories of personal data for bias detection and correction, they must do so subject to appropriate safeguards for the fundamental rights and freedoms of natural persons. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-19] (semi_automatic) Before processing special categories of personal data for bias detection and correction, providers must ensure that the bias detection and correction cannot be effectively fulfilled by processing other data, including synthetic or anonymised data. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-20] (semi_automatic) Special categories of personal data processed for bias detection and correction must be subject to technical limitations on re-use and state-of-the-art security and privacy-preserving measures, including pseudonymisation. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-21] (semi_automatic) Special categories of personal data processed for bias detection and correction must be subject to measures ensuring they are secured, protected and subject to suitable safeguards, including strict controls and documentation of access, to avoid misuse and ensure only authorised persons have access with appropriate confidentiality obligations. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-22] (semi_automatic) Special categories of personal data processed for bias detection and correction must not be transmitted, transferred or otherwise accessed by other parties. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-23] (semi_automatic) Special categories of personal data processed for bias detection and correction must be deleted once the bias has been corrected or the personal data has reached the end of its retention period, whichever comes first. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-24] (semi_automatic) Records of processing activities must include the reasons why processing special categories of personal data was strictly necessary to detect and correct biases, and why that objective could not be achieved by processing other data. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-25] (semi_automatic) For the development of high-risk AI systems that do not use techniques involving the training of AI models, the requirements in paragraphs 2 to 5 apply only to the testing data sets. [eu_ai_act:art_10:par_6]
- [REQ-11-03] (semi_automatic) Technical documentation shall be drawn up in such a way as to demonstrate that the high-risk AI system complies with the requirements set out in this Section. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-04] (semi_automatic) Technical documentation shall be drawn up in such a way as to provide national competent authorities and notified bodies with the necessary information to assess the compliance of the AI system with those requirements. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-05] (human) Technical documentation shall be drawn up in a clear and comprehensive form. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-06] (semi_automatic) The technical documentation shall contain, at a minimum, the elements set out in Annex IV. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-07] (automatic) Where an SME, including a start-up, opts to provide the information required in Annex IV in a simplified manner, the SME shall use the simplified technical documentation form referred to in this paragraph. [eu_ai_act:art_11:par_1:p2]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-11-08] (semi_automatic) Notified bodies shall accept the simplified technical documentation form for the purposes of the conformity assessment. [eu_ai_act:art_11:par_1:p2]
- [REQ-13-03] (automatic) Accompany high-risk AI systems with instructions for use in an appropriate digital format or otherwise. [eu_ai_act:art_13:par_2]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-04] (semi_automatic) Ensure the instructions for use include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers. [eu_ai_act:art_13:par_2]
- [REQ-13-09] (semi_automatic) Where applicable, include in the instructions for use the technical capabilities and characteristics of the high-risk AI system to provide information that is relevant to explain its output. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-10] (semi_automatic) When appropriate, include in the instructions for use the system's performance regarding specific persons or groups of persons on which the system is intended to be used. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-11] (semi_automatic) When appropriate, include in the instructions for use specifications for the input data, or any other relevant information about the training, validation and testing data sets used, taking into account the intended purpose. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-12] (semi_automatic) Where applicable, include in the instructions for use information to enable deployers to interpret the output of the high-risk AI system and use it appropriately. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-13] (automatic) Include in the instructions for use the changes to the high-risk AI system and its performance which have been pre-determined by the provider at the moment of the initial conformity assessment, if any. [eu_ai_act:art_13:par_3:p2]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-14] (semi_automatic) Include in the instructions for use the human oversight measures referred to in Article 14, including the technical measures put in place to facilitate the interpretation of the outputs of the high-risk AI systems by the deployers. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-15] (automatic) Include in the instructions for use the computational and hardware resources needed, the expected lifetime of the high-risk AI system and any necessary maintenance and care measures, including their frequency, to ensure the proper functioning of that AI system, including as regards software updates. [eu_ai_act:art_13:par_3:p3]
  - Why there is no evidence: a program could check this, given the right records, but no check in this audit cites the same passage, and the records it would need (for example the provider's own test or release records) were not available to the audit.
- [REQ-13-16] (semi_automatic) Where relevant, include in the instructions for use a description of the mechanisms within the high-risk AI system that allow deployers to properly collect, store and interpret the logs in accordance with Article 12. [eu_ai_act:art_13:par_3:p3]
- [REQ-14-01] (semi_automatic) High-risk AI systems shall be designed and developed, including with appropriate human-machine interface tools, so that they can be effectively overseen by natural persons during the period in which they are in use. [eu_ai_act:art_14:par_1]
- [REQ-14-02] (semi_automatic) Human oversight shall aim to prevent or minimise the risks to health, safety or fundamental rights that may emerge when a high-risk AI system is used in accordance with its intended purpose or under conditions of reasonably foreseeable misuse. [eu_ai_act:art_14:par_2]
- [REQ-14-03] (human) The oversight measures shall be commensurate with the risks, level of autonomy and context of use of the high-risk AI system. [eu_ai_act:art_14:par_3]
- [REQ-14-04] (semi_automatic) Providers shall, when technically feasible, identify and build measures into the high-risk AI system before it is placed on the market or put into service. [eu_ai_act:art_14:par_3]
- [REQ-14-05] (semi_automatic) Providers shall identify, before placing the high-risk AI system on the market or putting it into service, measures that are appropriate to be implemented by the deployer. [eu_ai_act:art_14:par_3]
- [REQ-14-06] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to properly understand the relevant capacities and limitations of the high-risk AI system. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-07] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to be able to duly monitor its operation, including in view of detecting and addressing anomalies, dysfunctions and unexpected performance. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-08] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to remain aware of the possible tendency of automatically relying or over-relying on the output produced by a high-risk AI system (automation bias), in particular for systems used to provide information or recommendations for decisions to be taken by natural persons. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-09] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to correctly interpret the high-risk AI system’s output, taking into account the interpretation tools and methods available. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-10] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to decide, in any particular situation, not to use the high-risk AI system or to otherwise disregard, override or reverse the output of the high-risk AI system. [eu_ai_act:art_14:par_4:p2]
- [REQ-14-11] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons assigned human oversight are enabled, as appropriate and proportionate, to intervene in the operation of the high-risk AI system or interrupt the system through a 'stop' button or a similar procedure that allows the system to come to a halt in a safe state. [eu_ai_act:art_14:par_4:p2]
- [REQ-15-10] (semi_automatic) High-risk AI systems shall be resilient against attempts by unauthorised third parties to alter their use, outputs or performance by exploiting system vulnerabilities. [eu_ai_act:art_15:par_5]
- [REQ-15-11] (semi_automatic) The technical solutions aiming to ensure the cybersecurity of high-risk AI systems shall be appropriate to the relevant circumstances and the risks. [eu_ai_act:art_15:par_5]

## Requirements judged not applicable to this system

These requirements come from paragraphs that open by limiting themselves to other kinds of system. The judgement is read from that opening wording and the system profile set by the analyst; it is not a legal opinion.

- [REQ-11-09] (semi_automatic) Where a high-risk AI system related to a product covered by the Union harmonisation legislation listed in Section A of Annex I is placed on the market or put into service, a single set of technical documentation shall be drawn up containing all the information set out in paragraph 1, as well as the information required under those legal acts. [eu_ai_act:art_11:par_2]
  - Not applicable: applies only to systems related to products covered by Annex I; this system is not.
- [REQ-12-05] (automatic) For high-risk AI systems referred to in point 1 (a), of Annex III, the logging capabilities shall provide recording of the period of each use of the system (start date and time and end date and time of each use). [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-06] (automatic) For high-risk AI systems referred to in point 1 (a), of Annex III, the logging capabilities shall provide the reference database against which input data has been checked by the system. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-07] (automatic) For high-risk AI systems referred to in point 1 (a), of Annex III, the logging capabilities shall provide the input data for which the search has led to a match. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-08] (semi_automatic) For high-risk AI systems referred to in point 1 (a), of Annex III, the logging capabilities shall provide the identification of the natural persons involved in the verification of the results, as referred to in Article 14(5). [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-14-12] (semi_automatic) For high-risk AI systems referred to in point 1(a) of Annex III, measures referred to in paragraph 3 shall ensure that no action or decision is taken by the deployer on the basis of the identification resulting from the system unless that identification has been separately verified and confirmed by at least two natural persons with the necessary competence, training and authority. [eu_ai_act:art_14:par_5]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).

## EU requirements compared with UK expectations

First, the principles set out in section 3.2.3 of the UK white paper were extracted. Then each applicable EU requirement was mapped to those principles and to the most similar passages of the ICO guidance, using only those passages. Every UK quote below was checked by code to occur word for word in the passage it cites; mappings that failed are counted as not mapped.

How to read this: align means the UK passages shown set substantially the same expectation; differ means they address the same matter differently; no counterpart means the UK passages that were retrieved do not address it, not that UK law or guidance is silent. The white paper's principles are not statutory duties. This is a textual comparison, not a legal analysis. Align flagged counts align labels whose explanation names a difference not called minor; differ flagged counts differ labels whose explanation says the UK text sets no expectation, or that cite only a glossary definition. Code flags these by wording, and they need a person's check.

Comparison made by openrouter/openai/gpt-5-mini.

### UK principles extracted

- [UKP-01] Safety, security and robustness: AI systems should be designed and managed so they are safe, secure and robust throughout their life cycle, with risks continually identified, assessed and managed.
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [UKP-02] Appropriate transparency and explainability: AI systems should provide relevant information and understandable explanations to appropriate parties, with the level of transparency proportionate to the risks presented.
  - UK quote: "Transparency refers to the communication of appropriate information about an AI system to relevant people" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [UKP-03] Fairness: AI systems should not undermine legal rights or produce discriminatory or unfair outcomes, and actors should apply definitions of fairness appropriate to the system’s use and relevant law.
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [UKP-05] Contestability and redress: Users, impacted third parties and others should be able to contest harmful AI decisions or outcomes and regulators should clarify and promote accessible routes to contest and redress.
  - UK quote: "Where appropriate, users, impacted third parties and actors in the AI life cycle should be able to contest an AI decision or outcome that is harmful or creates material risk of harm." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]

| Article | Align | Differ | No counterpart | Not mapped | Align flagged | Differ flagged |
|---|---|---|---|---|---|---|
| Article 9 | 21 | 2 | 0 | 1 | 0 | 1 |
| Article 10 | 23 | 1 | 1 | 0 | 0 | 1 |
| Article 11 | 0 | 4 | 3 | 0 | 0 | 1 |
| Article 12 | 0 | 3 | 1 | 0 | 0 | 0 |
| Article 13 | 12 | 1 | 1 | 1 | 0 | 0 |
| Article 14 | 10 | 0 | 1 | 0 | 7 | 0 |
| Article 15 | 9 | 1 | 0 | 1 | 0 | 0 |

### Article 9: Risk management system

- [REQ-9-01] (align) The UK principle expressly requires risks to be continually identified, assessed and managed and the ICO guidance promotes a risk-based approach to assess and mitigate risks, with the minor difference that the UK material is principles-based and framed as proportionate guidance rather than the EU’s prescriptive high-risk legal requirement. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-02] (align) The ICO guidance requires implementing appropriate and proportionate measures to mitigate AI risks which maps to implementing a risk management system, with the minor difference that the UK framing emphasises proportionality and regulator-led guidance rather than the EU’s explicit high-risk legal duty. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-03] (align) The UK white paper and ICO guidance expect documentation of key decisions and governance arrangements throughout the AI lifecycle, with the minor difference that the UK presents this as regulatory guidance and good practice rather than the EU’s specific documented high-risk system requirement. Principles: [UKP-01]
  - UK quote: "providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-9-04] (align) The UK principle expects AI systems and their governance to operate robustly and safely throughout the life cycle (implying ongoing maintenance of risk management), with the minor difference that the UK approach is principles-based and proportionate rather than the EU’s prescriptive requirement. Principles: [UKP-01]
  - UK quote: "function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-05] (align) The UK explicitly frames risk management as continual across the AI lifecycle, matching the EU’s expectation of a continuous iterative process, with the minor difference that the UK sets a principles-based, proportionate expectation rather than a formal regulatory process. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-06] (align) The UK material contemplates regular testing and due diligence to manage AI risks, which corresponds to requiring regular systematic review and updating, with the minor difference that the UK leaves specifics to regulators and proportionate implementation rather than imposing the EU’s formal requirement mechanism. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-07] (align) The ICO and UK principle require assessing risks to individuals’ rights and to safety which aligns with identifying and analysing known and reasonably foreseeable risks to health, safety or fundamental rights, with the minor difference that UK material is framed as guidance and applies proportionately rather than as the EU’s explicit high-risk-system duty. Principles: [UKP-01]
  - UK quote: "assessing the risks to the rights and freedoms of individuals" [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-08] (align) The UK expects identification and assessment of risks across lifecycle, which covers evaluating risks under intended use and foreseeable misuse, with the minor difference that the UK passages do not explicitly use the phrase 'reasonably foreseeable misuse' and instead describe risk identification more generally. Principles: [UKP-01]
  - UK quote: "risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-09] (align) The ICO guidance requires monitoring system performance post-deployment and using monitoring outcomes to evaluate and improve or withdraw systems, which corresponds to evaluating risks arising from post-market monitoring data, with the minor difference that the EU refers to a specific Article 72 post-market monitoring system while the UK guidance describes monitoring practice without invoking that specific legal mechanism. Principles: [UKP-01]
  - UK quote: "use the outcomes of this monitoring to improve your system or decide to withdraw it" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-9-10] (align) The ICO guidance and UK principles require adopting appropriate and proportionate measures to address identified risks, with the minor difference that the UK emphasises proportionate, context-specific measures and regulator guidance rather than the EU’s specific prescriptive selection rules. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-11] (align) The ICO guidance directs consideration of options that reduce or eliminate identified risks through design or other measures, matching the EU requirement to consider risks reasonably mitigable by design or information, with the minor difference that the UK frames this as part of DPIA and governance processes rather than the EU’s specific scope wording. Principles: [UKP-01]
  - UK quote: "you should consider options to reduce the level of assessed risk further." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c26]
- [REQ-9-12] (align) The UK guidance requires identifying and assessing trade-offs and calls for coordinated regulator guidance where remits intersect, which aligns with giving due consideration to interactions between requirements when selecting measures, with the minor difference that the UK frames this as assessing trade-offs and coordination rather than the EU’s explicit cross-requirement interaction wording. Principles: [UKP-03] [UKP-01]
  - UK quote: "identify and assess any existing or potential trade-offs, when designing or procuring an AI system" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c43]
- [REQ-9-13] (align) The UK stresses choosing appropriate, proportionate measures to mitigate risks while balancing other considerations, which corresponds to selecting measures to minimise risk while achieving balance, with the minor difference that the UK emphasises proportionality and sectoral regulator judgment rather than the EU’s prescriptive selection criteria. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-14] (align) The ICO guidance requires having clear criteria and accountability for final trade-off decisions (which implies assessing acceptability of residual risk), aligning with the EU’s requirement to judge residual risks acceptable, with the minor difference that the UK guidance leaves acceptability judgements to organisations and regulators in a principles-based way rather than imposing the EU’s specific acceptability standard. Principles: [UKP-01]
  - UK quote: "have clear criteria and lines of accountability about the final trade-off decisions." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c43]
- [REQ-9-15] (align) The ICO and UK white paper advise reducing risks through design, resilience and technical measures where possible, aligning with eliminating or reducing risks as far as technically feasible, with the minor difference that the UK frames this as guidance and good practice rather than an explicit legally prescriptive feasibility obligation. Principles: [UKP-01]
  - UK quote: "you should consider options to reduce the level of assessed risk further." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c26]
- [REQ-9-16] (align) The ICO guidance requires implementing mitigation and control measures where needed, corresponding to implementing measures for risks that cannot be eliminated, with the minor difference that the UK emphasises proportionality and regulator discretion rather than the EU’s formulation. Principles: [UKP-01]
  - UK quote: "implementing appropriate and proportionate technical and organisational measures to mitigate these risks." [ico_ai_guidance:about-this-guidance:c10]
- [REQ-9-17] (align) The ICO guidance requires informing individuals about use of their data and emphasises training deployers/human reviewers, which aligns with providing information (Article 13-type transparency) and training to deployers, with the minor difference that the UK text frames these as existing data-protection obligations and practical guidance rather than quoting the EU Article reference. Principles: [UKP-02] [UKP-01]
  - UK quote: "Training your staff is pivotal to ensuring an AI system is considered partly automated." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c55]
- [REQ-9-19] (align) The UK expects regular testing and due diligence to assess and identify appropriate mitigations, aligning with testing to identify targeted risk measures, with the minor difference that the UK guidance leaves timing and specifics to regulators and proportionate implementation rather than the EU’s prescriptive formulation. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-20] (align) The ICO guidance requires monitoring statistical accuracy and using outcomes to improve or withdraw systems, which corresponds to ensuring testing demonstrates consistent performance for intended purpose, with the minor difference that the UK guidance emphasises monitoring and improvement as practical guidance rather than the EU’s specific testing mandate. Principles: [UKP-03] [UKP-01]
  - UK quote: "You should monitor the statistical accuracy of “hybrid” AI systems" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-9-21] (differ) The ICO materials describe auditing tools and guidance that regulators will use and advise organisations to incorporate DPIA processes, but they do not set out the EU-style prescriptive requirement that testing must demonstrate compliance with the specific Section’s regulatory requirements, so the difference is primarily one of mechanism and strength (UK: guidance and audit tools; EU: prescriptive compliance-testing obligation). Principles: [UKP-01] [UKP-02]
  - UK quote: "Auditing tools and procedures which our investigation and assurance teams will use when assessing the compliance of organisations using AI." [ico_ai_guidance:about-this-guidance:c4]
- [REQ-9-22] (align) The UK guidance contemplates testing throughout development and lifecycle and suggests regulators may require such testing prior to deployment, aligning with testing at any appropriate time and before placing on the market, with the minor difference that the UK leaves timing and specifics to regulators and proportionate implementation rather than imposing the EU’s explicit timing rule. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-9-23] (differ) The UK material recommends use of technical standards and guidance for evaluating systems but does not require carrying out testing against prior defined probabilistic thresholds, so the difference is one of mechanism and specificity (UK: standards-based guidance; EU: prescriptive metrics and probabilistic thresholds). Principles: [UKP-02]
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "refer businesses to existing technical standards on transparency (such as IEEE 7001-2021 ), as well as standards on bias mitigation" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c43]
- [REQ-9-24] (align) The UK material asks regulators and actors to consider safety and harms to vulnerable people and to apply sectoral protections for vulnerable consumers, aligning with giving consideration to impacts on under-18s and other vulnerable groups, with the minor difference that the UK passages refer to vulnerable groups generally and do not explicitly single out persons under 18 in the quoted guidance. Principles: [UKP-01] [UKP-03]
  - UK quote: "rules protecting vulnerable consumers and individuals" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c32]

### Article 10: Data and data governance

- [REQ-10-01] (align) The UK ICO guidance expects datasets to be accurate, complete and representative and subject to governance and data protection by design (comparable quality expectations), with the minor difference that the UK sets these out as risk-based/data-protection obligations and principles rather than restating the specific Article 10 legal criteria verbatim. Principles: [UKP-01] [UKP-03]
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-02] (align) The UK guidance requires appropriate governance, accountability and organisational measures for AI-related processing (comparable expectation), with the minor difference that the UK frames this via general accountability and risk-based data protection practice rather than the exact phrasing of the EU requirement. Principles: [UKP-01] [UKP-03]
  - UK quote: "Regardless of whether you are using AI, you should have accountability measures in place." [ico_ai_guidance:about-this-guidance:c11]
- [REQ-10-03] (align) The UK expects governance and management practices to address design-stage choices (comparable), with the minor difference that UK guidance situates this requirement within data protection by-design and risk-based guidance rather than the EU drafting about design choices. Principles: [UKP-01] [UKP-03]
  - UK quote: "Data protection by design and by default requires you to consider data protection issues at the design stage of your processing activities, and throughout the AI lifecycle." [ico_ai_guidance:how-do-we-ensure-fairness-in-ai:c12]
- [REQ-10-04] (align) The UK guidance requires consideration of data collection processes, origins and original purposes (comparable), with the minor difference that this is expressed through existing data protection principles (purpose limitation/data minimisation) rather than the EU text's specific formulation. Principles: [UKP-03]
  - UK quote: "The purpose limitation and data minimisation principles mean you have to be clear about the personal data you need to achieve your purpose, and only collect that data." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c31]
- [REQ-10-05] (align) The UK guidance explicitly covers pre-processing operations such as labelling and the need to address risks arising from them (comparable), with the minor difference that the UK frames these as practical guidance and examples within a data-protection/risk approach. Principles: [UKP-03]
  - UK quote: "identify and mitigate risks resulting from the inappropriate labelling of training data." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c38]
- [REQ-10-06] (align) The UK guidance expects consideration of the assumptions and constructs the data represent (comparable), with the minor difference that the UK presents this as part of fairness/design analysis within data protection guidance rather than the EU's specific wording on assumption formulation. Principles: [UKP-03]
  - UK quote: "examine which of the underlying dynamics of the observed environment you want to retain from within the data you have collected, and which you want to dispose of." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-07] (align) The UK expects organisations to assess availability, quantity and suitability of data and to justify what data is needed for purpose (comparable), with the minor difference that the UK frames this as necessity/justification under data protection rather than the EU formulation. Principles: [UKP-01] [UKP-03]
  - UK quote: "properly defining all of its purposes and justifying the use of each type of data collected" [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c24]
- [REQ-10-08] (align) The UK guidance requires examination of biases that could harm rights or lead to unjust discrimination (comparable), with the minor difference that the UK frames this within domestic fairness/data-protection and equality law interplay rather than the EU text's reference to Union law. Principles: [UKP-03]
  - UK quote: "Any processing of personal data using AI that leads to unjust discrimination between people, will violate the fairness principle." [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c5]
- [REQ-10-09] (align) The UK guidance requires appropriate measures to detect, prevent and mitigate bias (comparable), with the minor difference that the UK sets this out as practical guidance within a risk-based/data-protection framework. Principles: [UKP-03]
  - UK quote: "identifying the potential sources of bias at an early stage will help you design more effective mitigation approaches." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c34]
- [REQ-10-10] (align) The UK guidance expects identification of data gaps/shortcomings and actions to address them as part of governance and DPIA/accountability processes (comparable), with the minor difference that the UK locates this requirement in data-protection/DPIA practice rather than the EU's prescriptive regulatory wording. Principles: [UKP-01] [UKP-03]
  - UK quote: "review your data governance practices and systems to ensure they remain fit for purpose." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c22]
- [REQ-10-11] (align) The UK guidance requires that datasets be relevant/adequate for the intended purpose (comparable), with the minor difference that this is expressed via data protection purpose/adequacy principles rather than the EU Article formulation. Principles: [UKP-03]
  - UK quote: "Your data should be adequate for your intended purpose." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c31]
- [REQ-10-12] (align) The UK explicitly requires datasets to be sufficiently representative for the purpose (comparable), with the minor difference that the UK presents representativeness as part of fairness/data-protection good practice rather than restating the EU text. Principles: [UKP-03]
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-13] (align) The UK guidance requires efforts to ensure data accuracy and to rectify errors where necessary (comparable), with the minor difference that the UK frames this under data protection accuracy and rectification obligations. Principles: [UKP-03]
  - UK quote: "The more important it is that the personal data is accurate, the greater the effort you should put into checking its accuracy and, if necessary, taking steps to rectify it." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c12]
- [REQ-10-14] (align) The UK guidance requires datasets to be complete for their intended purpose (comparable), with the minor difference that this is expressed as a data-protection/fairness best-practice expectation rather than the EU regulatory clause. Principles: [UKP-03]
  - UK quote: "your datasets should be accurate, complete and representative of the purpose of the processing." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c32]
- [REQ-10-15] (align) The UK guidance requires appropriate statistical accuracy and monitoring (including for relevant groups) as part of fairness and accuracy practice (comparable), with the minor difference that the UK presents these as risk-based controls and monitoring rather than the EU's exact statutory phrasing. Principles: [UKP-01] [UKP-03]
  - UK quote: "controls you can implement so that your AI systems are sufficiently statistically accurate to ensure that the processing of personal data complies with the fairness principle." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c1]
- [REQ-10-16] (align) The UK guidance requires taking into account contextual, population and setting-specific characteristics when assessing data and risks (comparable), with the minor difference that the UK frames this under context-specific, risk-based guidance rather than an identical regulatory formulation. Principles: [UKP-01] [UKP-03]
  - UK quote: "the data protection implications of AI are heavily dependent on the specific use cases, the population they are deployed on, other overlapping regulatory requirements, as well as social, cultural and political considerations." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c4]
- [REQ-10-17] (align) The UK requires demonstrating necessity for processing (including special category data) and compliance with data-protection conditions (comparable), with the minor difference that the UK expresses this through existing UK GDPR necessity/condition tests rather than the EU's phrasing 'only to the extent strictly necessary.' Principles: [UKP-03]
  - UK quote: "the mere possibility that some data might be useful for a prediction is not by itself sufficient for the organisation to demonstrate that processing this data is necessary for building the model." [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c24]
- [REQ-10-18] (align) The UK requires appropriate safeguards when processing special category data and compliance with UK GDPR/DPA (comparable), with the minor difference that the UK frames safeguards under existing data protection law rather than the EU AI-specific text. Principles: [UKP-03]
  - UK quote: "you will need to ensure you comply with the requirements of Articles 9 and 10 of the UK GDPR, as well as the DPA 2018." [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c26]
- [REQ-10-19] (align) The UK guidance requires organisations to demonstrate necessity and consider alternatives (including privacy-preserving approaches) before processing sensitive data (comparable), with the minor difference that this is framed under UK GDPR necessity/data-minimisation guidance rather than the EU text's explicit pre-condition phrasing. Principles: [UKP-03]
  - UK quote: "the mere possibility that some data might be useful for a prediction is not by itself sufficient for the organisation to demonstrate that processing this data is necessary for building the model." [ico_ai_guidance:how-do-we-ensure-lawfulness-in-ai:c24]
- [REQ-10-20] (align) The UK guidance expects privacy-preserving measures (including pseudonymisation) and security protections for sensitive processing (comparable), with the minor difference that the UK situates these expectations within data-protection/security guidance rather than the EU's specific list of technical measures. Principles: [UKP-01] [UKP-03]
  - UK quote: "applying privacy-preserving techniques means that certain data used in ML systems is rendered pseudonymous or anonymous." [ico_ai_guidance:how-should-we-assess-security-and-data-minimisation-in-ai:c58]
- [REQ-10-21] (align) The UK requires legal conditions and appropriate technical and organisational measures (including security and documentation via DPIAs and governance) for processing sensitive data (comparable), with the minor difference that the UK relies on existing UK GDPR/DPA mechanisms rather than restating the EU's detailed access-control wording. Principles: [UKP-01] [UKP-03]
  - UK quote: "you must have an appropriate Article 9 or 10 condition for processing." [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c57]
- [REQ-10-22] (differ) The EU imposes a categorical expectation that special-category data used for bias correction must not be transmitted to other parties, whereas the UK guidance does not impose an absolute non-transmission rule but instead requires appropriate legal bases, minimisation and security/pseudonymisation measures, so the UK approach differs in strength and mechanism (more than a minor difference). Principles: [UKP-01] [UKP-03]
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "pseudonymisation is essentially a security and risk reduction technique, and data protection law still applies to personal data that has undergone pseudonymisation." [ico_ai_guidance:how-should-we-assess-security-and-data-minimisation-in-ai:c58]
- [REQ-10-23] (align) The UK guidance requires consideration of erasure/retention and implies deletion where appropriate (comparable to the EU requirement to delete special-category data once bias corrected or retention lapses), with the minor difference that the UK frames this via general erasure/retention and data-protection rights rather than the EU AI-specific retention clause. Principles: [UKP-03]
  - UK quote: "The erasure of one individual’s personal data from the training data is unlikely to affect your ability to fulfil the purposes of training an AI system" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c14]
- [REQ-10-24] (align) The UK requires documentation in DPIAs and records of chosen measures and their justification (comparable to the EU requirement to record why special-category processing was strictly necessary and why alternatives were insufficient), with the minor difference that the UK places this requirement within DPIA/data-protection practice rather than the EU AI text. Principles: [UKP-03]
  - UK quote: "you should record in your DPIA whether your chosen measure reduces or eliminates the risk in question." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c26]
- [REQ-10-25] (no counterpart) None of the UK passages shown address the specific point that where no training is used the dataset-quality requirements in paragraphs 2–5 apply only to testing data sets; the texts describe dataset splitting and data adequacy but do not state that limitation.

### Article 11: Technical documentation

- [REQ-11-01] (differ) The UK white paper expects organisations to provide documentation on key decisions throughout the AI system life cycle as part of accountability and contestability guidance, but this is a principles-based expectation implemented via regulator guidance (mechanism and strength) rather than a mandatory requirement explicitly to be drawn up before market placement, so the difference in mechanism and timing is more than minor. Principles: [UKP-05] [UKP-02]
  - UK quote: "providing documentation on key decisions throughout the AI system life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]
- [REQ-11-03] (differ) The UK expects sufficient transparency and explainability so regulators can obtain information about systems, but this is set out as a proportionate, principles-based expectation and guidance for regulators rather than a mandatory technical-documentation format to demonstrably prove compliance, so the difference in mechanism/strength is more than minor. Principles: [UKP-02] [UKP-05]
  - UK quote: "An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-11-04] (differ) UK passages envisage regulators may require sufficient information and greater explainability depending on risk, but they frame this as a proportionate, principles-based expectation addressed through regulator guidance (mechanism and strength) rather than a binding duty to produce technical documentation specifically for national competent authorities or notified bodies, so the difference is more than minor. Principles: [UKP-02]
  - UK quote: "An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-11-05] (differ) The UK expects information to be provided in forms and manners regulators require and distinguishes mandatory legal requirements from good-practice guidance, but it does not impose a specific mandatory duty stated here that technical documentation must be produced in a clear and comprehensive form for high-risk AI as an EU-style obligation, so the difference in strength and mechanism is more than minor. Principles: [UKP-02] [UKP-05]
  - Consistency flag: labelled differ, but the explanation or citation suggests the UK text sets no expectation.
  - UK quote: "provide this information in the form and manner required by regulators" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-11-06] (no counterpart) None of the UK passages shown set an expectation that technical documentation must contain, as a minimum, a specified list of elements equivalent to Annex IV; the ICO annex lists lifecycle stages but does not require the specific minimum annex elements.
- [REQ-11-07] (no counterpart) The UK passages shown do not set out any requirement or accepted simplified technical documentation form for SMEs or a mandated simplified format equivalent to the Annex IV simplification mentioned in the EU requirement.
- [REQ-11-08] (no counterpart) The UK passages shown do not state that any bodies (for example, notified bodies) must accept a simplified technical documentation form for conformity assessment, so there is no counterpart in the provided UK material.

### Article 12: Record-keeping

- [REQ-12-01] (no counterpart) None of the UK passages shown set an expectation that high-risk AI systems must technically allow automatic recording of events over the lifetime of the system; they discuss documentation, audits or guidance but do not require automatic lifetime logging.
- [REQ-12-02] (differ) The UK white paper expects regulators could introduce measures to ensure technical security and reliable functioning and the ICO guidance references audit/recovery activities, but they do not prescribe specific logging capabilities to identify situations causing risk or substantial modification; the difference is in mechanism and specificity (principles/guidance vs a prescriptive logging requirement) and is more than minor. Principles: [UKP-01]
  - UK quote: "Regulators may need to introduce measures for regulated entities to ensure that AI systems are technically secure and function reliably as intended throughout their entire life cycle." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-12-03] (differ) The UK materials expect regulators may require regular testing, due diligence and use of guidance/standards to support post-deployment oversight, but they do not mandate specific logging capabilities to facilitate post-market monitoring; the difference is in mechanism (testing/due diligence and guidance rather than mandated logging) and is more than minor. Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-12-04] (differ) The UK principle emphasises appropriate transparency and access to information and encourages documentation, guidance and standards to support monitoring of operation, but it does not mandate technical logging capabilities to record operational events; the difference is one of scope and mechanism (principles/guidance vs a prescriptive logging requirement) and is more than minor. Principles: [UKP-02]
  - UK quote: "Parties directly affected by the use of an AI system should also be able to access sufficient information about AI systems to be able to enforce their rights." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]

### Article 13: Transparency and provision of information to deployers

- [REQ-13-01] (align) The UK principle explicitly expects appropriate explainability so relevant parties can access, interpret and understand AI decision-making (similar to enabling deployers to interpret outputs); the minor difference is that the UK frames this as a proportionate, principles-based expectation across different audiences rather than a prescriptive technical duty in the same wording. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-02] (align) The UK expects an appropriate type and degree of transparency proportionate to risk to enable regulatory and other obligations to be met, which matches the EU requirement; the minor difference is that the UK expresses this through principles and regulator guidance rather than the EU's prescriptive phrasing. Principles: [UKP-02]
  - UK quote: "An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs to give meaningful effect to the other principles" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-03] (align) The UK expects relevant information about AI systems to be provided in an appropriate form or manner (for example product labelling), which aligns with the EU requirement to accompany systems with instructions for use; the difference is minor and procedural, since the UK leaves form/manner detail to regulators and guidance rather than using identical terminology. Principles: [UKP-02]
  - UK quote: "provide this information in the form and manner required by regulators, including through product labelling." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-13-04] (align) The UK requires that affected parties can access clear and sufficient information about AI systems (comparable to concise, relevant, accessible instructions for deployers); the difference is minor and stylistic, with the UK framing requirements as proportionate principles and guidance rather than reproducing the EU's specific adjectives. Principles: [UKP-02]
  - UK quote: "Parties directly affected by the use of an AI system should also be able to access sufficient information about AI systems to be able to enforce their rights." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-13-05] (no counterpart) None of the provided UK passages or principles explicitly require that instructions include the provider's identity and contact details, so there is no counterpart in the shown UK material.
- [REQ-13-07] (align) The ICO guidance expects documentation and testing of accuracy, metrics, robustness and monitoring of performance (comparable to including accuracy, metrics, robustness and foreseeable impacts in instructions); the difference is minor in mechanism because the UK frames this as proportionate monitoring and guidance/documentation rather than repeating the EU's specific instruction-content list. Principles: [UKP-01] [UKP-02]
  - UK quote: "you should implement monitoring, the frequency of which should be proportional to the impact an incorrect output may have on individuals." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c21]
- [REQ-13-09] (align) The UK guidance expects documentation of technical characteristics and how models are tested and updated to support transparency and explainability (comparable to including technical capabilities relevant to explaining outputs); the minor difference is that the UK presents this as part of accountability documentation and guidance rather than an identically worded instruction requirement. Principles: [UKP-02] [UKP-01]
  - UK quote: "how any models will be continuously tested and updated: how often, using what kinds of data, and how ongoing performance will be assessed." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c36]
- [REQ-13-10] (differ) The UK expects measurement of performance and consideration of fairness for different uses and legal compliance (related to reporting performance), but it does not expressly require including system performance regarding specific persons or groups within user instructions as stated by the EU, so the difference is one of scope/strength (more general and principle-based in the UK). Principles: [UKP-02] [UKP-03]
  - UK quote: "key evaluation metrics and loss functions, such as the trade-off between false positives and false negatives;" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c36]
- [REQ-13-11] (align) The ICO and white paper expect documentation about the data used for testing, validation and ongoing assessment (comparable to including input and training/validation/testing data specifications in instructions); the difference is minor because the UK expresses this as part of governance and documentation practices rather than duplicating the EU's exact instruction phrasing. Principles: [UKP-02] [UKP-01]
  - UK quote: "how any models will be continuously tested and updated: how often, using what kinds of data, and how ongoing performance will be assessed." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c36]
- [REQ-13-12] (align) The ICO guidance requires designing systems and interpretability tools to enable meaningful human review so deployers can interpret outputs and act appropriately, matching the EU requirement; the minor difference is the UK's emphasis on embedding interpretability into design and risk-based approval processes rather than identical instruction wording. Principles: [UKP-02]
  - UK quote: "consider the system requirements necessary to support a meaningful human review from the design phase." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-13-13] (align) The UK expects change policies and documentation about how systems will be updated and how performance is affected (comparable to including pre-determined changes and their performance impact in instructions); the difference is minor because the UK frames this as governance and change-policy documentation rather than an identically worded instruction-content requirement. Principles: [UKP-01] [UKP-02]
  - UK quote: "Your change policy procedures should take this into account from the outset." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c21]
- [REQ-13-14] (align) The ICO guidance requires specifying and embedding human oversight measures and technical supports for interpretability to enable meaningful human review (comparable to including human oversight measures in instructions); the minor difference is that the UK describes these as part of risk-based design, governance and guidance rather than repeating the EU's article-specific phrasing. Principles: [UKP-02] [UKP-05]
  - UK quote: "consider the system requirements necessary to support a meaningful human review from the design phase." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c34]
- [REQ-13-15] (align) The ICO material expects documenting deployment architecture, resource optimisation and update/testing practices (comparable to including computational/hardware resources, expected lifetime and maintenance in instructions); the difference is minor because the UK treats this as accountability documentation and guidance rather than using the exact 'instructions for use' wording. Principles: [UKP-01] [UKP-02]
  - UK quote: "architectural details of how models will be deployed, such as the choice of virtual machines, microservices, APIs." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c36]
- [REQ-13-16] (align) The ICO guidance expects documentation about how data and models are stored and architectural details to support accountability and audit (comparable to describing mechanisms to collect, store and interpret logs); the difference is minor since the UK frames this as part of governance, auditability and regulator guidance rather than an identically worded instruction requirement. Principles: [UKP-01] [UKP-05]
  - UK quote: "how the data and models are stored, such as the formats they are serialised and stored in, and local caching;" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c36]

### Article 14: Human oversight

- [REQ-14-01] (align) The UK guidance expects AI to be designed to support meaningful human oversight and to address issues like automation bias and interpretability, with the only minor difference being that the UK sets this as non‑statutory guidance/principles rather than a binding 'shall' requirement. Principles: [UKP-01] [UKP-02]
  - UK quote: "your policies should specifically address additional risk factors such as automation bias and lack of interpretability." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c47]
- [REQ-14-02] (align) The UK principle requires that risks to safety and related harms be identified, assessed and managed (including via human review), which is comparable to the EU aim to prevent or minimise risks to health, safety or fundamental rights and differs only in being framed as principles/guidance rather than a statutory 'shall'. Principles: [UKP-01]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-14-03] (align) The UK expressly requires measures to be proportionate to the risks, level of autonomy and context (described as proportionate efforts), with the only minor difference being that this is set out as principles/guidance rather than a binding obligation. Principles: [UKP-01] [UKP-02]
  - UK quote: "Your efforts should be proportionate to the risks the AI system you are considering to deploy poses to individuals." [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c43]
- [REQ-14-04] (align) The UK guidance expects relevant controls to be identified and embedded during scoping, design and development (i.e. before deployment), which is comparable to the EU requirement and differs only in being guidance/principles rather than a statutory 'shall'. Principles: [UKP-01] [UKP-02]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "you should have controls to mitigate automation bias in place from the start of the project, including the scoping and design phases as well as development and deployment." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c48]
- [REQ-14-05] (align) The UK materials expect providers and regulators to identify and document measures (for example due diligence or impact assessments) to manage deployment risks, which is comparable to the EU requirement and differs only in being set out as non‑statutory guidance and regulator expectations rather than a direct binding duty on providers. Principles: [UKP-01] [UKP-02] [UKP-05]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "Identifying appropriate supply chain management processes such as due diligence or AI impact assessments" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c42]
- [REQ-14-06] (align) The UK requires appropriate explainability so that relevant parties can access, interpret and understand system capabilities and limits, which maps to enabling natural persons assigned oversight, with the minor difference that the UK frames this as proportionate guidance rather than a prescriptive statutory obligation. Principles: [UKP-02]
  - UK quote: "Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-14-07] (align) The UK guidance expects deployers to monitor hybrid systems' operation and use monitoring outcomes to improve or withdraw systems, which corresponds to enabling oversight to detect anomalies and unexpected performance and differs only in being guidance rather than a binding technical requirement. Principles: [UKP-01] [UKP-02]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "You should monitor the statistical accuracy of “hybrid” AI systems that involve human and AI cooperation." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-14-08] (align) The UK guidance explicitly warns about automation bias and requires controls and design measures to keep reviewers aware and mitigate over‑reliance, which aligns with the EU's requirement and differs only in being guidance/principles rather than a statutory 'shall'. Principles: [UKP-01] [UKP-02]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "automation bias (see Glossary) may lead your human reviewers to overestimate the credibility of an AI system" [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-14-09] (align) The UK expects interpretability requirements to be assessed in design so explanation tools support correct interpretation of outputs, which is comparable to the EU provision and differs only in that the UK sets this as guidance/proportionate requirements rather than a binding mandate. Principles: [UKP-02]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "Assessing the interpretability requirements should be part of the design phase, allowing you to develop explanation tools as part of the system" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c54]
- [REQ-14-10] (align) The UK guidance requires that human reviewers have authority and confidence to override AI outputs and that organisational culture supports this, which aligns with enabling natural persons to disregard or override outputs and differs only in legal form (guidance/principle vs statutory 'shall'). Principles: [UKP-01] [UKP-02]
  - Consistency flag: labelled align, but the explanation names a difference not called minor.
  - UK quote: "human reviewers have the authority to override the output generated by the AI system and they are confident that they will not be penalised for so doing." [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c56]
- [REQ-14-11] (no counterpart) None of the provided UK passages sets an expectation about providing deployers with a 'stop' button or a specific interrupt procedure to bring a system to a halt in a safe state, so there is no counterpart in the shown material.

### Article 15: Accuracy, robustness and cybersecurity

- [REQ-15-01] (align) The UK guidance expects organisations to ensure AI systems are sufficiently statistically accurate and to assess their effectiveness (comparable to requiring an appropriate level of accuracy); the difference is minor and chiefly one of framing and scope (UK links accuracy assessment to data-protection/fairness and risk-based decision-making rather than repeating a high-risk-specific mandatory formulation). Principles: [UKP-01] [UKP-03]
  - UK quote: "You should assess the merits of using a particular AI system in light of consideration of its effectiveness in making statistically accurate, and therefore valuable, predictions." [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c19]
- [REQ-15-02] (align) The UK white paper explicitly expects AI systems to be robust throughout their life cycle, which matches the EU requirement for appropriate robustness; the difference is minor (UK expresses this as a principles-based expectation applied proportionately by regulators). Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-03] (align) The UK expects AI systems to be technically secure and to embed security considerations, which corresponds to the EU cybersecurity design requirement; the difference is minor (the UK presents this as a principles-based expectation supported by guidance for regulators and technical specialists). Principles: [UKP-01]
  - UK quote: "AI systems should be technically secure and should reliably function as intended and described." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-04] (align) The UK expects life-cycle actors to test and carry out due diligence to ensure functioning, resilience and security throughout the life cycle, matching the EU requirement for consistent performance across lifecycle; the difference is minor (UK sets this out as a proportionate, principles-based approach implemented via regulator guidance and testing practices). Principles: [UKP-01]
  - UK quote: "regularly test or carry out due diligence on the functioning, resilience and security of a system." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-15-05] (differ) The UK expects relevant information to be provided to affected parties (including via product labelling) and transparency to be proportionate to risk, which addresses disclosure of information about systems but differs more than minorly in mechanism and strength because the UK frames disclosure as principle-based/regulator-driven (not an explicit mandatory requirement to declare specific accuracy levels and metrics in instructions of use). Principles: [UKP-02]
  - UK quote: "provide this information in the form and manner required by regulators, including through product labelling." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c28]
- [REQ-15-06] (align) The UK guidance expects developers to embed resilience to errors, faults and security threats into systems, comparable to the EU requirement for resilience regarding errors and interactions; the difference is minor (UK presents this as a principles-based expectation with regulator guidance rather than a verbatim high-risk legal mandate). Principles: [UKP-01]
  - UK quote: "embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-08] (align) The UK guidance recognises and requires monitoring and mitigation of feedback-loop-induced biases in learning systems, matching the EU expectation to reduce biased outputs feeding future operations; the difference is minor (UK emphasises ongoing monitoring and mitigation as part of fairness guidance rather than the EU's specific phrasing to 'eliminate or reduce as far as possible'). Principles: [UKP-03]
  - UK quote: "feedback loops can give rise to biases that you may not have detected in the development and model validation stages." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c73]
- [REQ-15-09] (align) The UK guidance requires monitoring post-deployment and using monitoring outcomes to improve or withdraw systems where risks (including feedback loops) cannot be mitigated, which corresponds to the EU requirement to address feedback loops with mitigation measures; the difference is minor (UK frames this as guidance and decision-making rather than an identically worded statutory duty). Principles: [UKP-03]
  - UK quote: "You should use the outcomes of this monitoring to improve your system or decide to withdraw it, if unmitigable high risks arise after deployment." [ico_ai_guidance:annex-a-fairness-in-the-ai-lifecycle:c75]
- [REQ-15-10] (align) The UK guidance expects actors to assess AI systems for security risks (including vulnerabilities that could be exploited to alter outputs), aligning with the EU requirement for resilience against unauthorised attempts to alter systems; the difference is minor (UK describes assessment and mitigation in a risk‑based, guidance-led way rather than repeating an identical high-risk resilience mandate). Principles: [UKP-01]
  - UK quote: "Whether AI systems are built in-house, externally, or a combination of both, you will need to assess them for security risks." [ico_ai_guidance:how-should-we-assess-security-and-data-minimisation-in-ai:c13]
- [REQ-15-11] (align) The UK expects technical solutions and standards proportionate to the risks to benchmark safe and secure AI performance, comparable to the EU requirement that technical cybersecurity solutions be appropriate to circumstances and risks; the difference is minor (UK frames this through standards and proportionate, principles-based regulator guidance). Principles: [UKP-01]
  - UK quote: "technical standards addressing safety, robustness and security to benchmark the safe and robust performance of AI systems" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]

## Method and limitations

Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person.
