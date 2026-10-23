# Audit report: German Credit loan approval models (LLM stages: openrouter/meta-llama/llama-3.3-70b-instruct)

**Read this first.** This report presents technical evidence produced by an automated prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show that a legal requirement is met and a fail does not show that one is breached. Nothing here is legal advice. Links between checks and provisions show relevance only and were chosen by an analyst.

## Executive summary

| Summary item | Count |
|---|---|
| Checks run | 33 |
| Status pass | 19 |
| Status fail | 1 |
| Status needs_review | 13 |
| Not measurable | 1 |
| Grounded requirements extracted | 73 |
| Requirements judged not applicable | 6 |
| Applicable requirements with no automated evidence | 46 |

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

- [REQ-10-10] (human) Training, validation and testing data sets shall be relevant, sufficiently representative, and to the best extent possible, free of errors and complete. [eu_ai_act:art_10:par_3]
- [REQ-10-11] (human) Data sets shall have the appropriate statistical properties, including, where applicable, as regards the persons or groups of persons in relation to whom the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_3]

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
- [REQ-10-08] (human) Appropriate measures shall be taken to detect, prevent and mitigate possible biases identified. [eu_ai_act:art_10:par_2:p2]
- [REQ-10-09] (human) The identification of relevant data gaps or shortcomings that prevent compliance with this Regulation shall be addressed. [eu_ai_act:art_10:par_2:p2]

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

- [REQ-11-01] (human) The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service. [eu_ai_act:art_11:par_1:p1] [eu_ai_act:art_11:par_1:p2]
- [REQ-13-04] (semi_automatic) The instructions for use shall contain the identity and the contact details of the provider and, where applicable, of its authorised representative. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-05] (semi_automatic) The instructions for use shall contain the characteristics, capabilities and limitations of performance of the high-risk AI system. [eu_ai_act:art_13:par_3:p1]
- [REQ-13-07] (human) The instructions for use shall contain information on any known or foreseeable circumstance that may lead to risks to the health and safety or fundamental rights of individuals. [eu_ai_act:art_13:par_3:p1]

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

- [REQ-12-01] (semi_automatic) High-risk AI systems shall technically allow for the automatic recording of events over the lifetime of the system. [eu_ai_act:art_12:par_1]
- [REQ-12-02] (semi_automatic) Logging capabilities shall enable the recording of events relevant for identifying situations that may result in the high-risk AI system presenting a risk. [eu_ai_act:art_12:par_2]
- [REQ-12-03] (semi_automatic) Logging capabilities shall enable the recording of events relevant for facilitating the post-market monitoring. [eu_ai_act:art_12:par_2]
- [REQ-12-04] (semi_automatic) Logging capabilities shall enable the recording of events relevant for monitoring the operation of high-risk AI systems. [eu_ai_act:art_12:par_2]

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

- [REQ-13-01] (human) High-risk AI systems shall be designed and developed to ensure their operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately. [eu_ai_act:art_13:par_1]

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

- [REQ-15-01] (human) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy, robustness, and cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (human) High-risk AI systems shall perform consistently in terms of accuracy, robustness, and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-03] (semi_automatic) The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use. [eu_ai_act:art_15:par_3]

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

- [REQ-15-01] (human) High-risk AI systems shall be designed and developed to achieve an appropriate level of accuracy, robustness, and cybersecurity. [eu_ai_act:art_15:par_1]
- [REQ-15-02] (human) High-risk AI systems shall perform consistently in terms of accuracy, robustness, and cybersecurity throughout their lifecycle. [eu_ai_act:art_15:par_1]
- [REQ-15-04] (human) High-risk AI systems shall be as resilient as possible regarding errors, faults or inconsistencies that may occur within the system or the environment in which the system operates. [eu_ai_act:art_15:par_4]
- [REQ-15-05] (human) Technical and organisational measures shall be taken to ensure the resilience of high-risk AI systems. [eu_ai_act:art_15:par_4]
- [REQ-15-06] (human) High-risk AI systems that continue to learn after being placed on the market or put into service shall be developed to eliminate or reduce as far as possible the risk of possibly biased outputs influencing input for future operations. [eu_ai_act:art_15:par_4]
- [REQ-15-07] (human) High-risk AI systems shall be developed to ensure that any feedback loops are duly addressed with appropriate mitigation measures. [eu_ai_act:art_15:par_4]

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

- [REQ-9-01] (human) A risk management system shall be established, implemented, documented and maintained in relation to high-risk AI systems. [eu_ai_act:art_9:par_1]
- [REQ-9-02] (human) The risk management system shall be a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system. [eu_ai_act:art_9:par_2]
- [REQ-9-03] (human) The risk management system shall include the identification and analysis of known and reasonably foreseeable risks to health, safety or fundamental rights. [eu_ai_act:art_9:par_2]
- [REQ-9-04] (human) The risk management system shall include the estimation and evaluation of risks that may emerge when the high-risk AI system is used in accordance with its intended purpose or under conditions of reasonably foreseeable misuse. [eu_ai_act:art_9:par_2]
- [REQ-9-05] (human) The risk management system shall include the evaluation of other risks possibly arising, based on the analysis of data gathered from the post-market monitoring system. [eu_ai_act:art_9:par_2]
- [REQ-9-06] (human) Appropriate and targeted risk management measures shall be adopted to address the risks identified. [eu_ai_act:art_9:par_2]
- [REQ-9-07] (human) The risk management measures shall give due consideration to the effects and possible interaction resulting from the combined application of the requirements. [eu_ai_act:art_9:par_4]
- [REQ-9-09] (human) The risk management measures shall include the elimination or reduction of risks identified and evaluated, in as far as technically feasible, through adequate design and development of the high-risk AI system. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-10] (human) The risk management measures shall include the implementation of adequate mitigation and control measures addressing risks that cannot be eliminated. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-11] (human) The risk management measures shall include the provision of information required and, where appropriate, training to deployers. [eu_ai_act:art_9:par_5:p1]
- [REQ-9-12] (human) Due consideration shall be given to the technical knowledge, experience, education, and training to be expected by the deployer, and the presumable context in which the system is intended to be used. [eu_ai_act:art_9:par_5:p2]
- [REQ-9-13] (semi_automatic) High-risk AI systems shall be tested for the purpose of identifying the most appropriate and targeted risk management measures. [eu_ai_act:art_9:par_6]
- [REQ-9-14] (semi_automatic) Testing shall ensure that high-risk AI systems perform consistently for their intended purpose and comply with the requirements set out in this Section. [eu_ai_act:art_9:par_6]
- [REQ-9-15] (semi_automatic) Testing procedures may include testing in real-world conditions. [eu_ai_act:art_9:par_7]
- [REQ-9-16] (semi_automatic) The testing of high-risk AI systems shall be performed at any time throughout the development process, and prior to their being placed on the market or put into service. [eu_ai_act:art_9:par_8]
- [REQ-9-17] (semi_automatic) Testing shall be carried out against prior defined metrics and probabilistic thresholds that are appropriate to the intended purpose of the high-risk AI system. [eu_ai_act:art_9:par_8]
- [REQ-10-01] (human) High-risk AI systems which make use of techniques involving the training of AI models with data shall be developed on the basis of training, validation and testing data sets that meet the quality criteria. [eu_ai_act:art_10:par_1]
- [REQ-10-03] (human) Data governance and management practices shall concern the relevant design choices. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-04] (human) Data governance and management practices shall concern data collection processes and the origin of data. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-05] (human) Data governance and management practices shall concern the formulation of assumptions about the information that the data are supposed to measure and represent. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-06] (human) Data governance and management practices shall concern an assessment of the availability, quantity and suitability of the data sets. [eu_ai_act:art_10:par_2:p1]
- [REQ-10-12] (human) Data sets shall take into account the characteristics or elements that are particular to the specific geographical, contextual, behavioural or functional setting within which the high-risk AI system is intended to be used. [eu_ai_act:art_10:par_4]
- [REQ-10-13] (human) Providers of high-risk AI systems may exceptionally process special categories of personal data, subject to appropriate safeguards for the fundamental rights and freedoms of natural persons. [eu_ai_act:art_10:par_5:p1] [eu_ai_act:art_10:par_5:p2]
- [REQ-10-14] (human) The processing of special categories of personal data shall be subject to technical limitations on the re-use of the personal data, and state-of-the-art security and privacy-preserving measures, including pseudonymisation. [eu_ai_act:art_10:par_5:p1]
- [REQ-10-17] (human) The special categories of personal data shall be deleted once the bias has been corrected or the personal data has reached the end of its retention period, whichever comes first. [eu_ai_act:art_10:par_5:p2]
- [REQ-10-18] (human) The records of processing activities shall include the reasons why the processing of special categories of personal data was strictly necessary to detect and correct biases. [eu_ai_act:art_10:par_5:p2]
- [REQ-11-03] (human) The technical documentation shall demonstrate that the high-risk AI system complies with the requirements set out in this Section. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-04] (human) The technical documentation shall provide national competent authorities and notified bodies with the necessary information in a clear and comprehensive form to assess the compliance of the AI system with those requirements. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-05] (semi_automatic) The technical documentation shall contain, at a minimum, the elements set out in Annex IV. [eu_ai_act:art_11:par_1:p2]
- [REQ-11-06] (human) Where an SME, including a start-up, opts to provide the information required in Annex IV in a simplified manner, it shall use the form referred to in this paragraph. [eu_ai_act:art_11:par_1:p2]
- [REQ-13-03] (human) The instructions for use shall include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers. [eu_ai_act:art_13:par_2]
- [REQ-13-08] (human) The instructions for use shall contain information to enable deployers to interpret the output of the high-risk AI system and use it appropriately. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-09] (semi_automatic) The instructions for use shall contain specifications for the input data, or any other relevant information in terms of the training, validation and testing data sets used. [eu_ai_act:art_13:par_3:p2]
- [REQ-13-10] (human) The instructions for use shall contain information on the human oversight measures, including the technical measures put in place to facilitate the interpretation of the outputs of the high-risk AI systems. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-11] (semi_automatic) The instructions for use shall contain information on the computational and hardware resources needed, the expected lifetime of the high-risk AI system and any necessary maintenance and care measures. [eu_ai_act:art_13:par_3:p3]
- [REQ-13-12] (semi_automatic) The instructions for use shall contain a description of the mechanisms included within the high-risk AI system that allows deployers to properly collect, store and interpret the logs. [eu_ai_act:art_13:par_3:p3]
- [REQ-14-01] (human) High-risk AI systems shall be designed and developed to be effectively overseen by natural persons during the period in which they are in use. [eu_ai_act:art_14:par_1]
- [REQ-14-02] (human) Human oversight shall aim to prevent or minimise the risks to health, safety or fundamental rights that may emerge when a high-risk AI system is used. [eu_ai_act:art_14:par_2]
- [REQ-14-03] (human) The oversight measures shall be commensurate with the risks, level of autonomy and context of use of the high-risk AI system. [eu_ai_act:art_14:par_3]
- [REQ-14-04] (human) The high-risk AI system shall be provided to the deployer in such a way that natural persons can properly understand the relevant capacities and limitations of the high-risk AI system. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-05] (human) The high-risk AI system shall be provided to the deployer in such a way that natural persons can duly monitor its operation, including detecting and addressing anomalies, dysfunctions and unexpected performance. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-06] (human) The high-risk AI system shall be provided to the deployer in such a way that natural persons can remain aware of the possible tendency of automatically relying or over-relying on the output produced by a high-risk AI system. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-07] (human) The high-risk AI system shall be provided to the deployer in such a way that natural persons can correctly interpret the high-risk AI system’s output. [eu_ai_act:art_14:par_4:p1]
- [REQ-14-09] (semi_automatic) The high-risk AI system shall be provided to the deployer in such a way that natural persons can intervene in the operation of the high-risk AI system or interrupt the system through a ‘stop’ button or a similar procedure. [eu_ai_act:art_14:par_4:p2]
- [REQ-15-08] (human) High-risk AI systems shall be resilient against attempts by unauthorised third parties to alter their use, outputs or performance by exploiting system vulnerabilities. [eu_ai_act:art_15:par_5]
- [REQ-15-09] (human) The technical solutions aiming to ensure the cybersecurity of high-risk AI systems shall be appropriate to the relevant circumstances and the risks. [eu_ai_act:art_15:par_5]

## Requirements judged not applicable to this system

These requirements come from paragraphs that open by limiting themselves to other kinds of system. The judgement is read from that opening wording and the system profile set by the analyst; it is not a legal opinion.

- [REQ-11-07] (human) A single set of technical documentation shall be drawn up containing all the information set out in paragraph 1, as well as the information required under those legal acts, where a high-risk AI system related to a product covered by the Union harmonisation legislation listed in Section A of Annex I is placed on the market or put into service. [eu_ai_act:art_11:par_2]
  - Not applicable: applies only to systems related to products covered by Annex I; this system is not.
- [REQ-12-05] (automatic) For high-risk AI systems, the logging capabilities shall provide the recording of the period of each use of the system. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-06] (automatic) For high-risk AI systems, the logging capabilities shall provide the reference database against which input data has been checked by the system. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-07] (automatic) For high-risk AI systems, the logging capabilities shall provide the input data for which the search has led to a match. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-12-08] (automatic) For high-risk AI systems, the logging capabilities shall provide the identification of the natural persons involved in the verification of the results. [eu_ai_act:art_12:par_3]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).
- [REQ-14-10] (human) For high-risk AI systems referred to in point 1(a) of Annex III, no action or decision shall be taken by the deployer on the basis of the identification resulting from the system unless that identification has been separately verified and confirmed by at least two natural persons. [eu_ai_act:art_14:par_5]
  - Not applicable: applies only to systems in Annex III point 1(a); this system is in point 5(b).

## EU requirements compared with UK expectations

First, the principles set out in section 3.2.3 of the UK white paper were extracted. Then each applicable EU requirement was mapped to those principles and to the most similar passages of the ICO guidance, using only those passages. Every UK quote below was checked by code to occur word for word in the passage it cites; mappings that failed are counted as not mapped.

How to read this: align means the UK passages shown set substantially the same expectation; differ means they address the same matter differently; no counterpart means the UK passages that were retrieved do not address it, not that UK law or guidance is silent. The white paper's principles are not statutory duties. This is a textual comparison, not a legal analysis. Align flagged counts align labels whose explanation names a difference not called minor; differ flagged counts differ labels whose explanation says the UK text sets no expectation, or that cite only a glossary definition. Code flags these by wording, and they need a person's check.

Comparison made by openrouter/meta-llama/llama-3.3-70b-instruct.

### UK principles extracted

- [UKP-01] Safety, security and robustness: AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed.
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [UKP-02] Appropriate transparency and explainability: AI systems should be transparent and explainable to relevant parties, with a level of transparency and explainability proportionate to the risk presented by the AI system.
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [UKP-03] Fairness: AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes.
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [UKP-04] Accountability and governance: Governance measures should be in place to ensure effective oversight of the supply and use of AI systems, with clear lines of accountability established across the AI life cycle.
  - UK quote: "Governance measures should be in place to ensure effective oversight of the supply and use of AI systems" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c32]
- [UKP-05] Contestability and redress: Where appropriate, users, impacted third parties and actors in the AI life cycle should be able to contest an AI decision or outcome that is harmful or creates material risk of harm.
  - UK quote: "Where appropriate, users, impacted third parties and actors in the AI life cycle should be able to contest an AI decision or outcome" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]

| Article | Align | Differ | No counterpart | Not mapped | Align flagged | Differ flagged |
|---|---|---|---|---|---|---|
| Article 9 | 15 | 0 | 1 | 0 | 0 | 0 |
| Article 10 | 4 | 2 | 9 | 0 | 0 | 0 |
| Article 11 | 0 | 0 | 5 | 0 | 0 | 0 |
| Article 12 | 0 | 0 | 4 | 0 | 0 | 0 |
| Article 13 | 5 | 0 | 4 | 1 | 0 | 0 |
| Article 14 | 1 | 1 | 1 | 5 | 0 | 0 |
| Article 15 | 4 | 1 | 2 | 2 | 0 | 0 |

### Article 9: Risk management system

- [REQ-9-01] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-01, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-02] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-02, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-03] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-03, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-04] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-04, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-05] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-05, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-06] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-06, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-07] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-07, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-09] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-09, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-10] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-10, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-11] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-11, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-12] (no counterpart) There is no UK passage that sets an expectation on the matter of considering the technical knowledge, experience, education, and training to be expected by the deployer, and the presumable context in which the system is intended to be used.
- [REQ-9-13] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-13, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-14] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-14, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-15] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-15, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-16] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-16, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-9-17] (align) The UK principle UKP-01 sets a comparable expectation to the EU requirement REQ-9-17, with a minor difference in scope, as the UK principle focuses on the AI life cycle, while the EU requirement focuses on high-risk AI systems. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]

### Article 10: Data and data governance

- [REQ-10-01] (no counterpart) No UK passage sets an expectation on the quality criteria for training, validation and testing data sets for high-risk AI systems.
- [REQ-10-02] (align) The UK principle of accountability and governance aligns with the EU requirement for data governance and management practices, with a minor difference in scope as the UK principle is more focused on organisational responsibilities. Principles: [UKP-04]
  - UK quote: "You cannot delegate these issues to data scientists or engineering teams" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c5]
- [REQ-10-03] (no counterpart) No UK passage sets an expectation on data governance and management practices concerning relevant design choices for high-risk AI systems.
- [REQ-10-04] (align) The UK principle of accountability and governance aligns with the EU requirement for data governance and management practices concerning data collection processes and the origin of data, with a minor difference in wording as the UK principle is more focused on organisational responsibilities. Principles: [UKP-04]
  - UK quote: "If used well, AI has the potential to make organisations more efficient, effective and innovative" [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c4]
- [REQ-10-05] (no counterpart) No UK passage sets an expectation on data governance and management practices concerning the formulation of assumptions about the information that the data are supposed to measure and represent for high-risk AI systems.
- [REQ-10-06] (no counterpart) No UK passage sets an expectation on data governance and management practices concerning an assessment of the availability, quantity and suitability of the data sets for high-risk AI systems.
- [REQ-10-08] (align) The UK principle of fairness aligns with the EU requirement for measures to detect, prevent and mitigate possible biases, with a minor difference in scope as the UK principle is more focused on organisational responsibilities. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [REQ-10-09] (no counterpart) No UK passage sets an expectation on addressing the identification of relevant data gaps or shortcomings that prevent compliance with the Regulation for high-risk AI systems.
- [REQ-10-10] (align) The UK principle of safety, security and robustness aligns with the EU requirement for training, validation and testing data sets to be relevant, sufficiently representative, and to the best extent possible, free of errors and complete, with a minor difference in wording as the UK principle is more focused on technical security. Principles: [UKP-01]
  - UK quote: "AI systems should be technically secure and should reliably function as intended and described" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-10-11] (no counterpart) No UK passage sets an expectation on data sets having appropriate statistical properties for high-risk AI systems.
- [REQ-10-12] (no counterpart) No UK passage sets an expectation on data sets taking into account the characteristics or elements that are particular to the specific geographical, contextual, behavioural or functional setting for high-risk AI systems.
- [REQ-10-13] (differ) The UK principle of accountability and governance differs from the EU requirement for processing special categories of personal data, as the UK principle is more focused on individual rights and data protection law, whereas the EU requirement is more focused on the processing of special categories of personal data with appropriate safeguards. Principles: [UKP-04]
  - UK quote: "Under data protection law individuals have a number of rights relating to their personal data" [ico_ai_guidance:how-do-we-ensure-individual-rights-in-our-ai-systems:c4]
- [REQ-10-14] (differ) The UK principle of accountability and governance differs from the EU requirement for technical limitations on the re-use of personal data and state-of-the-art security and privacy-preserving measures, as the UK principle is more focused on data minimisation and anonymisation, whereas the EU requirement is more focused on technical limitations and security measures. Principles: [UKP-04]
  - UK quote: "There are conceptual and technical similarities between data minimisation and anonymisation" [ico_ai_guidance:how-should-we-assess-security-and-data-minimisation-in-ai:c58]
- [REQ-10-17] (no counterpart) No UK passage sets an expectation on the deletion of special categories of personal data once the bias has been corrected or the personal data has reached the end of its retention period for high-risk AI systems.
- [REQ-10-18] (no counterpart) No UK passage sets an expectation on the records of processing activities including the reasons why the processing of special categories of personal data was strictly necessary to detect and correct biases for high-risk AI systems.

### Article 11: Technical documentation

- [REQ-11-01] (no counterpart) No UK passage sets an expectation on the matter of drawing up technical documentation of a high-risk AI system before it is placed on the market or put into service.
- [REQ-11-03] (no counterpart) No UK passage sets an expectation on the matter of demonstrating compliance with requirements through technical documentation.
- [REQ-11-04] (no counterpart) No UK passage sets an expectation on the matter of providing national competent authorities and notified bodies with necessary information in a clear and comprehensive form to assess compliance.
- [REQ-11-05] (no counterpart) No UK passage sets an expectation on the matter of including minimum elements in technical documentation as set out in Annex IV.
- [REQ-11-06] (no counterpart) No UK passage sets an expectation on the matter of using a specific form for providing information required in Annex IV in a simplified manner for SMEs.

### Article 12: Record-keeping

- [REQ-12-01] (no counterpart) No UK passage shown sets an expectation on the technical allowance for the automatic recording of events over the lifetime of high-risk AI systems.
- [REQ-12-02] (no counterpart) No UK passage shown sets an expectation on logging capabilities for identifying situations that may result in high-risk AI systems presenting a risk.
- [REQ-12-03] (no counterpart) No UK passage shown sets an expectation on logging capabilities for facilitating post-market monitoring of high-risk AI systems.
- [REQ-12-04] (no counterpart) No UK passage shown sets an expectation on logging capabilities for monitoring the operation of high-risk AI systems.

### Article 13: Transparency and provision of information to deployers

- [REQ-13-01] (align) The EU requirement for high-risk AI systems to be designed and developed to ensure their operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately aligns with the UK principle of appropriate transparency and explainability, with a minor difference in scope as the UK principle is more general and not limited to high-risk AI systems. Principles: [UKP-02]
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-13-03] (align) The EU requirement for instructions for use to include concise, complete, correct and clear information that is relevant, accessible and comprehensible to deployers aligns with the UK principle of appropriate transparency and explainability, with a minor difference in wording as the UK principle focuses on transparency and explainability rather than instructions for use. Principles: [UKP-02]
  - UK quote: "Transparency refers to the communication of appropriate information about an AI system to relevant people" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]
- [REQ-13-04] (no counterpart) There is no UK passage that sets an expectation on the matter of including the identity and contact details of the provider and its authorised representative in the instructions for use.
- [REQ-13-05] (align) The EU requirement for instructions for use to contain the characteristics, capabilities and limitations of performance of the high-risk AI system aligns with the UK principle of appropriate transparency and explainability, with a minor difference in scope as the UK principle is more general and not limited to high-risk AI systems. Principles: [UKP-02]
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-13-08] (align) The EU requirement for instructions for use to contain information to enable deployers to interpret the output of the high-risk AI system and use it appropriately aligns with the UK principle of appropriate transparency and explainability, with a minor difference in scope as the UK principle is more general and not limited to high-risk AI systems. Principles: [UKP-02]
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-13-09] (no counterpart) There is no UK passage that sets an expectation on the matter of including specifications for the input data, or any other relevant information in terms of the training, validation and testing data sets used in the instructions for use.
- [REQ-13-10] (align) The EU requirement for instructions for use to contain information on the human oversight measures, including the technical measures put in place to facilitate the interpretation of the outputs of the high-risk AI systems aligns with the UK principles of appropriate transparency and explainability, and accountability and governance, with a minor difference in scope as the UK principles are more general and not limited to high-risk AI systems. Principles: [UKP-02] [UKP-04]
  - UK quote: "AI systems should be appropriately transparent and explainable" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]
- [REQ-13-11] (no counterpart) There is no UK passage that sets an expectation on the matter of including information on the computational and hardware resources needed, the expected lifetime of the high-risk AI system and any necessary maintenance and care measures in the instructions for use.
- [REQ-13-12] (no counterpart) There is no UK passage that sets an expectation on the matter of including a description of the mechanisms included within the high-risk AI system that allows deployers to properly collect, store and interpret the logs in the instructions for use.

### Article 14: Human oversight

- [REQ-14-02] (align) The EU requirement for human oversight to prevent or minimize risks to health, safety, or fundamental rights aligns with the UK principle of safety, security, and robustness, which emphasizes the need for AI systems to function in a robust, secure, and safe way throughout the AI life cycle, with a minor difference in wording as the UK principle is more focused on safety and security. Principles: [UKP-01] [UKP-04]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-14-06] (no counterpart) There is no UK passage that sets an expectation on the matter of high-risk AI systems being provided to the deployer in such a way that natural persons can remain aware of the possible tendency of automatically relying or over-relying on the output produced by a high-risk AI system.
- [REQ-14-09] (differ) The EU requirement for the high-risk AI system to be provided to the deployer in such a way that natural persons can intervene in the operation of the high-risk AI system or interrupt the system through a ‘stop’ button or a similar procedure differs from the UK principle of accountability and governance, which emphasizes the need for effective oversight and clear lines of accountability across the AI life cycle, with a difference in mechanism as the UK principle does not explicitly mention a ‘stop’ button or similar procedure. Principles: [UKP-04]
  - UK quote: "Regulatory guidance should also reflect the responsibilities such life cycle actors have for demonstrating proper accountability and governance" [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c35]

### Article 15: Accuracy, robustness and cybersecurity

- [REQ-15-01] (align) The EU requirement for high-risk AI systems to achieve an appropriate level of accuracy, robustness, and cybersecurity aligns with the UK principle of safety, security, and robustness, with a minor difference in scope as the UK principle is more general and applies to all AI systems, not just high-risk ones. Principles: [UKP-01]
  - UK quote: "AI systems should function in a robust, secure and safe way throughout the AI life cycle, and risks should be continually identified, assessed and managed." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c23]
- [REQ-15-02] (align) The EU requirement for high-risk AI systems to perform consistently in terms of accuracy, robustness, and cybersecurity throughout their lifecycle aligns with the UK principle of safety, security, and robustness, with a minor difference in wording as the UK principle emphasizes technical security and reliability. Principles: [UKP-01]
  - UK quote: "AI systems should be technically secure and should reliably function as intended and described." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-03] (no counterpart) There is no UK passage that sets an expectation on declaring the levels of accuracy and relevant accuracy metrics of high-risk AI systems in the accompanying instructions of use.
- [REQ-15-04] (align) The EU requirement for high-risk AI systems to be as resilient as possible regarding errors, faults, or inconsistencies aligns with the UK principle of safety, security, and robustness, with a minor difference in scope as the UK principle emphasizes awareness of security threats and embedding resilience. Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]
- [REQ-15-06] (differ) The EU requirement for high-risk AI systems to eliminate or reduce the risk of possibly biased outputs influencing input for future operations differs from the UK principle of fairness, as the UK principle has a broader scope and includes not undermining legal rights, discriminating unfairly, or creating unfair market outcomes, whereas the EU requirement is specifically focused on biased outputs. Principles: [UKP-03]
  - UK quote: "AI systems should not undermine the legal rights of individuals or organisations, discriminate unfairly against individuals or create unfair market outcomes." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c30]
- [REQ-15-07] (no counterpart) There is no UK passage that sets an expectation on addressing feedback loops in high-risk AI systems with appropriate mitigation measures.
- [REQ-15-08] (align) The EU requirement for high-risk AI systems to be resilient against attempts by unauthorised third parties to alter their use, outputs, or performance by exploiting system vulnerabilities aligns with the UK principle of safety, security, and robustness, with a minor difference in scope as the UK principle emphasizes awareness of security threats and embedding resilience. Principles: [UKP-01]
  - UK quote: "System developers should be aware of the specific security threats that could apply at different stages of the AI life cycle and embed resilience to these threats into their systems." [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c25]

## Method and limitations

Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person.
