# Validation report - split `dev`

- Labels: `validation_sample.xlsx`; records evaluated: 100; generated 2026-12-21
- Intervals are 95% Wilson intervals: with few records they are wide.

| Measure | Value |
|---|---|
| Templates precision | 99.1% (108/109; 95% CI 95.0%-99.8%) |
| Templates recall | 99.1% (108/109; 95% CI 95.0%-99.8%) |
| Cells precision | 83.7% (36/43; 95% CI 70.0%-91.9%) |
| Cells recall | 97.3% (36/37; 95% CI 86.2%-99.5%) |
| Primary topic accuracy | 81.0% (81/100; 95% CI 72.2%-87.5%) |
| Primary topic, sub-module counted as parent | 81.0% (81/100; 95% CI 72.2%-87.5%) |
| Primary topic among the true topics | 93.0% (93/100; 95% CI 86.3%-96.6%) |
| Topics (multi-label) precision | 76.5% (173/226; 95% CI 70.6%-81.6%) |
| Topics (multi-label) recall | 85.2% (173/203; 95% CI 79.7%-89.4%) |
| Topics, exact set | 46.0% (46/100; 95% CI 36.6%-55.7%) |
| Status accuracy | 100.0% (100/100; 95% CI 96.3%-100.0%) |
| Applicability accuracy | - |

## Review flag

Flagged: 15; flagged and wrong: 3; wrong but not flagged: 4.

## By regulation family

| Family | n | Primary accuracy | Primary among true topics |
|---|---|---|---|
| Reporting ITS | 46 | 84.8% | 95.7% |
| Delegated Regulation | 14 | 85.7% | 92.9% |
| EIOPA Guidelines | 14 | 71.4% | 85.7% |
| DORA | 10 | 100.0% | 100.0% |
| Other | 5 | 20.0% | 60.0% |
| Disclosure ITS | 3 | 66.7% | 100.0% |
| Risk-Free Rates and technical information | 2 | 100.0% | 100.0% |
| Solvency II Directive | 2 | 50.0% | 100.0% |
| Financial Conglomerates | 2 | 100.0% | 100.0% |
| Insurance Distribution | 1 | 100.0% | 100.0% |
| PEPP | 1 | 100.0% | 100.0% |

## By classification method of the primary topic

| Methods | n | Primary accuracy | Primary among true topics |
|---|---|---|---|
| keywords + template_field + template_text | 12 | 100.0% | 100.0% |
| keywords + official_topic + regulation | 10 | 100.0% | 100.0% |
| regulation | 9 | 55.6% | 88.9% |
| keywords | 9 | 33.3% | 77.8% |
| keywords + validation_question + validation_rule | 8 | 75.0% | 87.5% |
| template_field + template_text | 8 | 100.0% | 100.0% |
| group_question + keywords + template_field + template_text | 4 | 100.0% | 100.0% |
| article_field + keywords | 3 | 100.0% | 100.0% |
| article_field + article_text + keywords | 3 | 100.0% | 100.0% |
| keywords + template_field | 3 | 66.7% | 100.0% |
| template_field | 3 | 33.3% | 66.7% |
| (none) | 3 | 66.7% | 66.7% |
| keywords + regulation | 2 | 50.0% | 100.0% |
| keywords + regulation + template_field + template_text | 2 | 100.0% | 100.0% |
| keywords + official_topic | 2 | 100.0% | 100.0% |
| official_topic + regulation + template_field + template_text | 2 | 100.0% | 100.0% |
| keywords + template_text | 1 | 100.0% | 100.0% |
| keywords + regulation + reporting_mechanics | 1 | 0.0% | 100.0% |
| article_field + article_text + keywords + official_topic + template_field + template_text | 1 | 100.0% | 100.0% |
| article_field + article_text + keywords + official_topic | 1 | 100.0% | 100.0% |
| group_question + official_topic | 1 | 100.0% | 100.0% |
| keywords + official_topic + template_field + template_text | 1 | 100.0% | 100.0% |
| article_field + article_text + keywords + template_field + template_text | 1 | 100.0% | 100.0% |
| keywords + official_topic + regulation + template_field + template_text | 1 | 100.0% | 100.0% |
| official_topic + regulation + reporting_mechanics | 1 | 100.0% | 100.0% |
| article_field + group_question + keywords + official_topic + regulation + template_field | 1 | 100.0% | 100.0% |
| keywords + official_topic + regulation + reporting_mechanics + template_field + template_text | 1 | 100.0% | 100.0% |
| keywords + official_topic + validation_question + validation_rule | 1 | 100.0% | 100.0% |
| group_question + keywords | 1 | 0.0% | 0.0% |
| keywords + official_topic + regulation + template_field | 1 | 100.0% | 100.0% |
| keywords + xbrl_question | 1 | 100.0% | 100.0% |
| xbrl_question | 1 | 100.0% | 100.0% |
| keywords + regulation + reporting_mechanics + template_field + template_text | 1 | 100.0% | 100.0% |

## Confusion of the primary topic (true -> predicted)

| True | Predicted | n |
|---|---|---|
| investments | reporting | 2 |
| balance_sheet | reporting | 1 |
| technical_provisions | reporting | 1 |
| investments | market_risk | 1 |
| underwriting_risk | scr | 1 |
| own_funds | data_quality | 1 |
| regulatory_changes | mcr | 1 |
| other | dora | 1 |
| counterparty_risk | other | 1 |
| reporting | investments | 1 |
| investments | group_solvency | 1 |
| other | iorp_pensions | 1 |
| other | insurance_distribution | 1 |
| balance_sheet | reinsurance | 1 |
| group_solvency | data_quality | 1 |
| investments | counterparty_risk | 1 |
| technical_provisions | disclosure | 1 |
| market_risk | balance_sheet | 1 |

## Agreement between annotators (primary topic)

n = 20; raw agreement 85.0% (17/20; 95% CI 64.0%-94.8%); Cohen's kappa 0.829

- 1571: investments / market_risk
- 2608: other / dora
- 897: underwriting_risk / reporting
