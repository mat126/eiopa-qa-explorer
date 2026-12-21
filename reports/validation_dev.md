# Validation report - split `dev`

- Labels: `validation_sample.xlsx`; records evaluated: 100; generated 2026-12-21
- Intervals are 95% Wilson intervals: with few records they are wide.

| Measure | Value |
|---|---|
| Templates precision | 99.1% (108/109; 95% CI 95.0%-99.8%) |
| Templates recall | 99.1% (108/109; 95% CI 95.0%-99.8%) |
| Cells precision | 70.6% (36/51; 95% CI 57.0%-81.3%) |
| Cells recall | 97.3% (36/37; 95% CI 86.2%-99.5%) |
| Primary topic accuracy | 66.0% (66/100; 95% CI 56.3%-74.5%) |
| Primary topic, sub-module counted as parent | 66.0% (66/100; 95% CI 56.3%-74.5%) |
| Primary topic among the true topics | 89.0% (89/100; 95% CI 81.4%-93.7%) |
| Topics (multi-label) precision | 74.7% (165/221; 95% CI 68.5%-79.9%) |
| Topics (multi-label) recall | 81.3% (165/203; 95% CI 75.4%-86.0%) |
| Topics, exact set | 41.0% (41/100; 95% CI 31.9%-50.8%) |
| Status accuracy | 98.0% (98/100; 95% CI 93.0%-99.4%) |
| Applicability accuracy | - |

## Review flag

Flagged: 13; flagged and wrong: 5; wrong but not flagged: 6.

## By regulation family

| Family | n | Primary accuracy | Primary among true topics |
|---|---|---|---|
| Reporting ITS | 46 | 65.2% | 89.1% |
| Delegated Regulation | 14 | 64.3% | 92.9% |
| EIOPA Guidelines | 14 | 50.0% | 78.6% |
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
| keywords + template_field + template_text | 24 | 79.2% | 100.0% |
| regulation | 12 | 41.7% | 91.7% |
| template_field + template_text | 11 | 72.7% | 72.7% |
| keywords + official_topic + regulation | 10 | 100.0% | 100.0% |
| keywords | 7 | 14.3% | 71.4% |
| keywords + template_field | 4 | 50.0% | 100.0% |
| keywords + official_topic | 3 | 66.7% | 100.0% |
| template_field | 3 | 33.3% | 66.7% |
| (none) | 3 | 66.7% | 66.7% |
| article_field + article_text + keywords | 2 | 100.0% | 100.0% |
| keywords + regulation | 2 | 50.0% | 100.0% |
| keywords + regulation + template_field + template_text | 2 | 100.0% | 100.0% |
| official_topic + regulation + template_field + template_text | 2 | 100.0% | 100.0% |
| article_field + keywords | 1 | 100.0% | 100.0% |
| template_text | 1 | 0.0% | 0.0% |
| article_field + article_text + keywords + official_topic + template_field + template_text | 1 | 100.0% | 100.0% |
| article_field + article_text + keywords + official_topic | 1 | 100.0% | 100.0% |
| keywords + official_topic + template_field | 1 | 0.0% | 100.0% |
| keywords + official_topic + template_field + template_text | 1 | 100.0% | 100.0% |
| article_field + keywords + official_topic | 1 | 0.0% | 100.0% |
| article_field + article_text + keywords + template_field + template_text | 1 | 100.0% | 100.0% |
| keywords + taxonomy_version | 1 | 0.0% | 0.0% |
| article_field + keywords + official_topic + regulation + template_field | 1 | 100.0% | 100.0% |
| keywords + official_topic + validation_rule | 1 | 100.0% | 100.0% |
| article_field + official_topic | 1 | 0.0% | 100.0% |
| keywords + official_topic + regulation + template_field | 1 | 100.0% | 100.0% |
| keywords + template_text | 1 | 0.0% | 0.0% |
| keywords + validation_rule | 1 | 100.0% | 100.0% |

## Confusion of the primary topic (true -> predicted)

| True | Predicted | n |
|---|---|---|
| market_risk | scr | 3 |
| technical_provisions | reporting | 2 |
| data_quality | investments | 2 |
| data_quality | technical_provisions | 2 |
| investments | reporting | 1 |
| balance_sheet | reporting | 1 |
| technical_provisions | own_funds | 1 |
| investments | market_risk | 1 |
| data_quality | balance_sheet | 1 |
| underwriting_risk | scr | 1 |
| regulatory_changes | mcr | 1 |
| group_solvency | own_funds | 1 |
| other | dora | 1 |
| reporting | taxonomy_xbrl | 1 |
| reporting | balance_sheet | 1 |
| reporting | technical_provisions | 1 |
| counterparty_risk | other | 1 |
| reporting | investments | 1 |
| other | iorp_pensions | 1 |
| other | insurance_distribution | 1 |
| balance_sheet | reinsurance | 1 |
| market_risk | reporting | 1 |
| taxonomy_xbrl | technical_provisions | 1 |
| group_solvency | scr | 1 |
| investments | counterparty_risk | 1 |
| technical_provisions | disclosure | 1 |
| taxonomy_xbrl | reporting | 1 |
| reporting | underwriting_risk | 1 |
| market_risk | balance_sheet | 1 |
