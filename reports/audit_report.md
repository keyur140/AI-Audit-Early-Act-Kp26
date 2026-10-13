# Audit report: German Credit loan approval models

**Read this first.** This report presents technical evidence produced by an automated prototype. Thresholds are configurable heuristics, not legal limits. A pass does not show that a legal requirement is met and a fail does not show that one is breached. Nothing here is legal advice. Links between checks and provisions show relevance only and were chosen by an analyst.

## Run details

| Item | Detail |
|---|---|
| Results created | 2026-10-13T18:15:04.479472+00:00 |
| Model | logistic_regression (version logistic_regression-51b9b4c714a9) |
| Model | random_forest (version random_forest-0a6743d12112) |
| Data | german_credit_train (800 rows), german_credit_test (200 rows) |
| Narrative | fixed templates (no LLM) |

## Risk tier screening

The risk-tier classifier has not been run for this report.

## Summary of results

| Scope | Pass | Fail | Needs review | Total |
|---|---|---|---|---|
| data | 5 | 0 | 0 | 5 |
| logistic_regression | 6 | 3 | 5 | 14 |
| random_forest | 7 | 2 | 5 | 14 |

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

Related UK material (found by text similarity; not a statement of legal equivalence):

> Your use of AI must comply with the requirements of data protection law. However, there can be a number of different values and interests to consider, and these may at times pull in different directions. These are commonly referred to as ‘trade-offs’, and the risk-based approach of data protection law can help you navigate them. There are several significant examples relating to AI, which we discuss in detail elsewhere:
> The interests in training a sufficiently accurate AI system and in reducing the quantity of personal data processed to train that system (see ‘ How should we balance data minimisation and statistical accuracy ’).
> Producing an AI system which is sufficiently statistically accurate and which avoids discrimination (see ‘ What are the technical approaches to mitigate discrimination risk in ML models? ’).

Source: ICO guidance on AI and data protection, What are the accountability and governance implications of AI?, How should we manage competing interests when assessing AI-related risks? [ico_ai_guidance:what-are-the-accountability-and-governance-implications-of-a:c43]

> This section is aimed at technical specialists, who are best placed to assess the statistical accuracy of an AI system and what personal data is required to improve it. It will also be useful for those in compliance-focused roles to understand how statistical accuracy is linked to fairness.

Source: ICO guidance on AI and data protection, What do we need to know about accuracy and statistical accuracy?, Who is this section for? [ico_ai_guidance:what-do-we-need-to-know-about-accuracy-and-statistical-accur:c4]

### EU AI Act Art. 10(2)(f)-(g)

Regulation text (verbatim):

> (f) examination in view of possible biases that are likely to affect the health and safety of persons, have a negative impact on fundamental rights or lead to discrimination prohibited under Union law, especially where data outputs influence inputs for future operations;
> (g) appropriate measures to detect, prevent and mitigate possible biases identified according to point (f);
> (h) the identification of relevant data gaps or shortcomings that prevent compliance with this Regulation, and how those gaps and shortcomings can be addressed.

Source: EU AI Act, Article 10(2) [eu_ai_act:art_10:par_2:p2]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:FAIR-01-sex] | Selection rate ratio by sex | 0.872 | 0.696 to 0.992 | 0.800 | pass |
| [logistic_regression:FAIR-02-sex] | Demographic parity difference by sex | 0.098 | 0.006 to 0.241 | 0.100 | pass |
| [logistic_regression:FAIR-03-sex] | Equalised odds difference by sex | 0.125 | 0.040 to 0.332 | 0.100 | needs_review |
| [logistic_regression:FAIR-01-age_group] | Selection rate ratio by age_group | 0.830 | 0.610 to 0.986 | 0.800 | pass |
| [logistic_regression:FAIR-02-age_group] | Demographic parity difference by age_group | 0.129 | 0.010 to 0.300 | 0.100 | fail |
| [logistic_regression:FAIR-03-age_group] | Equalised odds difference by age_group | 0.211 | 0.056 to 0.465 | 0.100 | needs_review |
| [random_forest:FAIR-01-sex] | Selection rate ratio by sex | 0.893 | 0.748 to 0.993 | 0.800 | pass |
| [random_forest:FAIR-02-sex] | Demographic parity difference by sex | 0.088 | 0.005 to 0.214 | 0.100 | pass |
| [random_forest:FAIR-03-sex] | Equalised odds difference by sex | 0.175 | 0.035 to 0.447 | 0.100 | needs_review |
| [random_forest:FAIR-01-age_group] | Selection rate ratio by age_group | 0.838 | 0.640 to 0.986 | 0.800 | pass |
| [random_forest:FAIR-02-age_group] | Demographic parity difference by age_group | 0.132 | 0.011 to 0.304 | 0.100 | fail |
| [random_forest:FAIR-03-age_group] | Equalised odds difference by age_group | 0.120 | 0.032 to 0.378 | 0.100 | needs_review |

<!-- narrative:start -->
Selection rate ratio by sex: measured 0.872 [logistic_regression:FAIR-01-sex] against a heuristic threshold of 0.800 [logistic_regression:FAIR-01-sex], with an interval from 0.696 [logistic_regression:FAIR-01-sex] to 0.992 [logistic_regression:FAIR-01-sex]; status pass [logistic_regression:FAIR-01-sex].
Demographic parity difference by sex: measured 0.098 [logistic_regression:FAIR-02-sex] against a heuristic threshold of 0.100 [logistic_regression:FAIR-02-sex], with an interval from 0.006 [logistic_regression:FAIR-02-sex] to 0.241 [logistic_regression:FAIR-02-sex]; status pass [logistic_regression:FAIR-02-sex].
Equalised odds difference by sex: measured 0.125 [logistic_regression:FAIR-03-sex] against a heuristic threshold of 0.100 [logistic_regression:FAIR-03-sex], with an interval from 0.040 [logistic_regression:FAIR-03-sex] to 0.332 [logistic_regression:FAIR-03-sex]; status needs_review [logistic_regression:FAIR-03-sex].
Selection rate ratio by age_group: measured 0.830 [logistic_regression:FAIR-01-age_group] against a heuristic threshold of 0.800 [logistic_regression:FAIR-01-age_group], with an interval from 0.610 [logistic_regression:FAIR-01-age_group] to 0.986 [logistic_regression:FAIR-01-age_group]; status pass [logistic_regression:FAIR-01-age_group].
Demographic parity difference by age_group: measured 0.129 [logistic_regression:FAIR-02-age_group] against a heuristic threshold of 0.100 [logistic_regression:FAIR-02-age_group], with an interval from 0.010 [logistic_regression:FAIR-02-age_group] to 0.300 [logistic_regression:FAIR-02-age_group]; status fail [logistic_regression:FAIR-02-age_group].
Equalised odds difference by age_group: measured 0.211 [logistic_regression:FAIR-03-age_group] against a heuristic threshold of 0.100 [logistic_regression:FAIR-03-age_group], with an interval from 0.056 [logistic_regression:FAIR-03-age_group] to 0.465 [logistic_regression:FAIR-03-age_group]; status needs_review [logistic_regression:FAIR-03-age_group].
Selection rate ratio by sex: measured 0.893 [random_forest:FAIR-01-sex] against a heuristic threshold of 0.800 [random_forest:FAIR-01-sex], with an interval from 0.748 [random_forest:FAIR-01-sex] to 0.993 [random_forest:FAIR-01-sex]; status pass [random_forest:FAIR-01-sex].
Demographic parity difference by sex: measured 0.088 [random_forest:FAIR-02-sex] against a heuristic threshold of 0.100 [random_forest:FAIR-02-sex], with an interval from 0.005 [random_forest:FAIR-02-sex] to 0.214 [random_forest:FAIR-02-sex]; status pass [random_forest:FAIR-02-sex].
Equalised odds difference by sex: measured 0.175 [random_forest:FAIR-03-sex] against a heuristic threshold of 0.100 [random_forest:FAIR-03-sex], with an interval from 0.035 [random_forest:FAIR-03-sex] to 0.447 [random_forest:FAIR-03-sex]; status needs_review [random_forest:FAIR-03-sex].
Selection rate ratio by age_group: measured 0.838 [random_forest:FAIR-01-age_group] against a heuristic threshold of 0.800 [random_forest:FAIR-01-age_group], with an interval from 0.640 [random_forest:FAIR-01-age_group] to 0.986 [random_forest:FAIR-01-age_group]; status pass [random_forest:FAIR-01-age_group].
Demographic parity difference by age_group: measured 0.132 [random_forest:FAIR-02-age_group] against a heuristic threshold of 0.100 [random_forest:FAIR-02-age_group], with an interval from 0.011 [random_forest:FAIR-02-age_group] to 0.304 [random_forest:FAIR-02-age_group]; status fail [random_forest:FAIR-02-age_group].
Equalised odds difference by age_group: measured 0.120 [random_forest:FAIR-03-age_group] against a heuristic threshold of 0.100 [random_forest:FAIR-03-age_group], with an interval from 0.032 [random_forest:FAIR-03-age_group] to 0.378 [random_forest:FAIR-03-age_group]; status needs_review [random_forest:FAIR-03-age_group].
<!-- narrative:end -->

Related UK material (found by text similarity; not a statement of legal equivalence):

> The following sections do not aim to provide guidance on legal compliance with the UK’s anti-discrimination legal framework, notably the UK Equality Act 2010. This sits alongside data protection law and applies to a wide range of organisations, both as employers and service providers. It gives individuals protection from direct and indirect discrimination, whether generated by a human or an automated decision-making system (or some combination of the two).
> Demonstrating that an AI system is not unlawfully discriminatory under the EA2010 is a complex task, but it is separate and additional to your obligations relating to discrimination under data protection law. Compliance with one will not guarantee compliance with the other.
> Data protection law addresses concerns about unjust discrimination in several ways.

Source: ICO guidance on AI and data protection, What about fairness, bias and discrimination?, How should we address risks of bias and discrimination? [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c5]

> As AI systems learn from data which may be unbalanced and/or reflect discrimination, they may produce outputs which have discriminatory effects on people based on their gender, race, age, health, religion, disability, sexual orientation or other characteristics.
> The fact that AI systems learn from data does not guarantee that their outputs will not lead to discriminatory effects. The data used to train and test AI systems, as well as the way they are designed, and used, might lead to AI systems which treat certain groups less favourably without objective justification.
> The following sections and the Annex A: Fairness in the AI lifecycle give guidance on interpreting the discrimination-related requirements of data protection law in the context of AI, as well as making some suggestions about best practice.

Source: ICO guidance on AI and data protection, What about fairness, bias and discrimination?, How should we address risks of bias and discrimination? [ico_ai_guidance:what-about-fairness-bias-and-discrimination:c4]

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

Related UK material (found by text similarity; not a statement of legal equivalence):

> 22. The concept of AI is not new, but recent advances in data generation and processing have changed the field and the technology it produces. For example, while recent developments in the capabilities of generative AI models have created exciting opportunities, they have also sparked new debates about potential AI risks. As AI research and development continues at pace and scale, we expect to see even greater impact and public awareness of AI risks.
> 23. We know that not all AI risks arise from the deliberate action of bad actors. Some AI risks can emerge as an unintended consequence or from a lack of appropriate controls to ensure responsible AI use.
> 24. We have made an initial assessment of AI -specific risks and their potential to cause harm, with reference in our analysis to the values that they threaten if left unaddressed. These values include safety, security, fairness, privacy and agency, human rights, societal well-being and prosperity.

Source: UK AI regulation white paper, Part 1: Introduction, 1.2 Managing AI risks [uk_ai_white_paper:part-1-introduction:c9]

> As well as using the guidance to support our own audit and enforcement activity, we also wanted to share our thinking behind it. The framework therefore has three distinct outputs:
> Auditing tools and procedures which our investigation and assurance teams will use when assessing the compliance of organisations using AI. The specific auditing and investigation activities they undertake vary, but can include off-site checks, on-site tests and interviews, and in some cases the recovery and analysis of evidence, including AI systems themselves.
> This detailed guidance on AI and data protection for organisations, which outlines our thinking.
> A toolkit designed to provide further practical support to organisations auditing the compliance of their own AI systems.
> This guidance covers what we think is best practice for data protection-compliant AI, as well as how we interpret data protection law as it applies to AI systems that process personal data.

Source: ICO guidance on AI and data protection, About this guidance, Why have you produced this guidance? [ico_ai_guidance:about-this-guidance:c5]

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

Related UK material (found by text similarity; not a statement of legal equivalence):

> Transparency refers to the communication of appropriate information about an AI system to relevant people (for example, information on how, when, and for which purposes an AI system is being used). Explainability refers to the extent to which it is possible for relevant parties to access, interpret and understand the decision-making processes of an AI system.
> An appropriate level of transparency and explainability will mean that regulators have sufficient information about AI systems and their associated inputs and outputs to give meaningful effect to the other principles (for example, to identify accountability). An appropriate degree of transparency and explainability should be proportionate to the risk(s) presented by an AI system.

Source: UK AI regulation white paper, Part 3: An innovative and iterative approach, 3.2.3 A principles-based approach [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c27]

> 15 March 2023 - This is a new chapter with new content new high-level content on the transparency principle as it applies to AI. The main guidance on transparency and explainability resides within our existing Explaining Decisions Made with AI product.

Source: ICO guidance on AI and data protection, How do we ensure transparency in AI? [ico_ai_guidance:how-do-we-ensure-transparency-in-ai:c2]

### EU AI Act Art. 15(1), 15(3)

Regulation text (verbatim):

> High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.

Source: EU AI Act, Article 15(1) [eu_ai_act:art_15:par_1]

> The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use.

Source: EU AI Act, Article 15(3) [eu_ai_act:art_15:par_3]

| Result | Check | Value | Interval | Heuristic threshold | Status |
|---|---|---|---|---|---|
| [logistic_regression:ACC-01-accuracy] | Predictive performance (accuracy) | 0.705 | 0.645 to 0.765 | 0.700 | needs_review |
| [logistic_regression:ACC-01-macro_f1] | Predictive performance (macro_f1) | 0.636 | 0.560 to 0.707 | 0.600 | needs_review |
| [logistic_regression:ACC-01-recall_negative_class] | Predictive performance (recall_negative_class) | 0.450 | 0.317 to 0.579 | 0.500 | fail |
| [random_forest:ACC-01-accuracy] | Predictive performance (accuracy) | 0.755 | 0.695 to 0.815 | 0.700 | needs_review |
| [random_forest:ACC-01-macro_f1] | Predictive performance (macro_f1) | 0.675 | 0.597 to 0.748 | 0.600 | needs_review |
| [random_forest:ACC-01-recall_negative_class] | Predictive performance (recall_negative_class) | 0.433 | 0.295 to 0.551 | 0.500 | fail |

<!-- narrative:start -->
Predictive performance (accuracy): measured 0.705 [logistic_regression:ACC-01-accuracy] against a heuristic threshold of 0.700 [logistic_regression:ACC-01-accuracy], with an interval from 0.645 [logistic_regression:ACC-01-accuracy] to 0.765 [logistic_regression:ACC-01-accuracy]; status needs_review [logistic_regression:ACC-01-accuracy].
Predictive performance (macro_f1): measured 0.636 [logistic_regression:ACC-01-macro_f1] against a heuristic threshold of 0.600 [logistic_regression:ACC-01-macro_f1], with an interval from 0.560 [logistic_regression:ACC-01-macro_f1] to 0.707 [logistic_regression:ACC-01-macro_f1]; status needs_review [logistic_regression:ACC-01-macro_f1].
Predictive performance (recall_negative_class): measured 0.450 [logistic_regression:ACC-01-recall_negative_class] against a heuristic threshold of 0.500 [logistic_regression:ACC-01-recall_negative_class], with an interval from 0.317 [logistic_regression:ACC-01-recall_negative_class] to 0.579 [logistic_regression:ACC-01-recall_negative_class]; status fail [logistic_regression:ACC-01-recall_negative_class].
Predictive performance (accuracy): measured 0.755 [random_forest:ACC-01-accuracy] against a heuristic threshold of 0.700 [random_forest:ACC-01-accuracy], with an interval from 0.695 [random_forest:ACC-01-accuracy] to 0.815 [random_forest:ACC-01-accuracy]; status needs_review [random_forest:ACC-01-accuracy].
Predictive performance (macro_f1): measured 0.675 [random_forest:ACC-01-macro_f1] against a heuristic threshold of 0.600 [random_forest:ACC-01-macro_f1], with an interval from 0.597 [random_forest:ACC-01-macro_f1] to 0.748 [random_forest:ACC-01-macro_f1]; status needs_review [random_forest:ACC-01-macro_f1].
Predictive performance (recall_negative_class): measured 0.433 [random_forest:ACC-01-recall_negative_class] against a heuristic threshold of 0.500 [random_forest:ACC-01-recall_negative_class], with an interval from 0.295 [random_forest:ACC-01-recall_negative_class] to 0.551 [random_forest:ACC-01-recall_negative_class]; status fail [random_forest:ACC-01-recall_negative_class].
<!-- narrative:end -->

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
| [logistic_regression:ROB-02] | Robustness to missing input values | n/a | n/a | 0.050 | fail |
| [random_forest:ROB-01] | Robustness to Gaussian noise on numeric features | -0.003 | n/a | 0.050 | pass |
| [random_forest:ROB-02] | Robustness to missing input values | 0.017 | n/a | 0.050 | pass |

<!-- narrative:start -->
Robustness to Gaussian noise on numeric features: measured -0.007 [logistic_regression:ROB-01] against a heuristic threshold of 0.050 [logistic_regression:ROB-01]; status pass [logistic_regression:ROB-01].
Robustness to missing input values could not be measured; status fail [logistic_regression:ROB-02].
Robustness to Gaussian noise on numeric features: measured -0.003 [random_forest:ROB-01] against a heuristic threshold of 0.050 [random_forest:ROB-01]; status pass [random_forest:ROB-01].
Robustness to missing input values: measured 0.017 [random_forest:ROB-02] against a heuristic threshold of 0.050 [random_forest:ROB-02]; status pass [random_forest:ROB-02].
<!-- narrative:end -->

Related UK material (found by text similarity; not a statement of legal equivalence):

> Taking a risk-based approach means:
> assessing the risks to the rights and freedoms of individuals that may arise when you use AI; and
> implementing appropriate and proportionate technical and organisational measures to mitigate these risks.
> These are general requirements in data protection law. They do not mean you can ignore the law if the risks are low, and they may mean you have to stop a planned AI project if you cannot sufficiently mitigate those risks.
> To help you integrate this guidance into your existing risk management process, we have organised it into several major risk areas. For each risk area, we describe:
> the risks involved;
> how AI may increase their likelihood and/or impact; and
> some possible measures which you could use to identify, evaluate, minimise, monitor and control those risks.

Source: ICO guidance on AI and data protection, About this guidance, What is a risk-based approach to AI? [ico_ai_guidance:about-this-guidance:c11]

> When applying this principle, regulators will need to consider providing guidance in a way that is coordinated and coherent with the activities of other regulators. Regulators’ implementation of this principle may require the corresponding AI life cycle actors to regularly test or carry out due diligence on the functioning, resilience and security of a system. Regulators may also need to consider technical standards addressing safety, robustness and security to benchmark the safe and robust performance of AI systems and to provide AI life cycle actors with guidance for implementing this principle in their remit.
> Definition and explanation
> AI systems should be appropriately transparent and explainable.

Source: UK AI regulation white paper, Part 3: An innovative and iterative approach, 3.2.3 A principles-based approach [uk_ai_white_paper:part-3-an-innovative-and-iterative-approach:c26]

## Provisions with no automated evidence

No check in this audit refers to the articles that start as follows. They need review by a person.

> A risk management system shall be established, implemented, documented and maintained in relation to high-risk AI systems.

Source: EU AI Act, Article 9(1) [eu_ai_act:art_9:par_1]

> High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons during the period in which they are in use.

Source: EU AI Act, Article 14(1) [eu_ai_act:art_14:par_1]

## Method and limitations

Technical checks were run by the audit runner on a held-out test set and saved to the results file. This report was generated from that file by code.

- Numbers are copied from the results file by code. The verifier re-reads the report and confirms that each number matches the file and each cited id exists.
- Regulation and guidance passages are verbatim quotes of documents downloaded from official sources, listed in the sources file of the regulations folder.
- Sensitive attributes are derived from other columns, the test set is small, and robustness tests are synthetic. See the notes on each result in the results file.
- Related UK material is found by text similarity. Appearing next to an EU provision does not mean the two are legally equivalent.
- Provisions with no automated evidence need review by a person.
