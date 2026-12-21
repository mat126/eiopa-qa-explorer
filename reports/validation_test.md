# Validation report - split `test`

- Labels: `validation_sample.xlsx`; records evaluated: 50; generated 2026-12-21
- Intervals are 95% Wilson intervals: with few records they are wide.

| Measure | Value |
|---|---|
| Templates precision | 100.0% (49/49; 95% CI 92.7%-100.0%) |
| Templates recall | 100.0% (49/49; 95% CI 92.7%-100.0%) |
| Cells precision | 100.0% (6/6; 95% CI 61.0%-100.0%) |
| Cells recall | 66.7% (6/9; 95% CI 35.4%-87.9%) |
| Primary topic accuracy | 76.0% (38/50; 95% CI 62.6%-85.7%) |
| Primary topic, sub-module counted as parent | 76.0% (38/50; 95% CI 62.6%-85.7%) |
| Primary topic among the true topics | 96.0% (48/50; 95% CI 86.5%-98.9%) |
| Topics (multi-label) precision | 85.9% (85/99; 95% CI 77.7%-91.4%) |
| Topics (multi-label) recall | 85.0% (85/100; 95% CI 76.7%-90.7%) |
| Topics, exact set | 58.0% (29/50; 95% CI 44.2%-70.6%) |
| Status accuracy | 98.0% (49/50; 95% CI 89.5%-99.6%) |
| Applicability accuracy | 100.0% (47/47; 95% CI 92.4%-100.0%) |

## Review flag

Flagged: 9; flagged and wrong: 1; wrong but not flagged: 1.

## By regulation family

| Family | n | Primary accuracy | Primary among true topics |
|---|---|---|---|
| Reporting ITS | 21 | 71.4% | 95.2% |
| Delegated Regulation | 6 | 66.7% | 83.3% |
| EIOPA Guidelines | 4 | 50.0% | 100.0% |
| Solvency II Directive | 4 | 75.0% | 100.0% |
| Insurance Distribution | 4 | 100.0% | 100.0% |
| DORA | 4 | 100.0% | 100.0% |
| Other | 2 | 100.0% | 100.0% |
| Financial Conglomerates | 2 | 100.0% | 100.0% |
| PRIIPs | 1 | 100.0% | 100.0% |
| PEPP | 1 | 100.0% | 100.0% |
| Disclosure ITS | 1 | 0.0% | 100.0% |

## By classification method of the primary topic

| Methods | n | Primary accuracy | Primary among true topics |
|---|---|---|---|
| keywords + template_field + template_text | 12 | 58.3% | 91.7% |
| keywords + official_topic + regulation | 7 | 100.0% | 100.0% |
| keywords | 4 | 100.0% | 100.0% |
| (none) | 3 | 66.7% | 66.7% |
| template_field + template_text | 3 | 66.7% | 100.0% |
| keywords + official_topic + validation_question + validation_rule | 3 | 100.0% | 100.0% |
| article_field + article_text + keywords | 2 | 100.0% | 100.0% |
| keywords + regulation | 2 | 100.0% | 100.0% |
| template_text | 2 | 0.0% | 100.0% |
| keywords + template_text | 1 | 100.0% | 100.0% |
| article_field + keywords | 1 | 100.0% | 100.0% |
| article_field + article_text + keywords + official_topic | 1 | 100.0% | 100.0% |
| article_field + official_topic + reporting_mechanics | 1 | 0.0% | 100.0% |
| keywords + taxonomy_version + xbrl_question | 1 | 100.0% | 100.0% |
| official_topic + regulation + template_field + template_text | 1 | 100.0% | 100.0% |
| official_topic + regulation | 1 | 100.0% | 100.0% |
| keywords + official_topic + regulation + template_field | 1 | 100.0% | 100.0% |
| regulation | 1 | 100.0% | 100.0% |
| article_field + keywords + official_topic | 1 | 0.0% | 100.0% |
| regulation + reporting_mechanics | 1 | 0.0% | 100.0% |
| group_question + keywords + template_field + template_text | 1 | 100.0% | 100.0% |

## Confusion of the primary topic (true -> predicted)

| True | Predicted | n |
|---|---|---|
| reporting | investments | 2 |
| investments | other | 1 |
| balance_sheet | technical_provisions | 1 |
| investments | reporting | 1 |
| reporting | scr | 1 |
| market_risk | scr | 1 |
| reporting | own_funds | 1 |
| group_solvency | scr | 1 |
| market_risk | reporting | 1 |
| reporting | technical_provisions | 1 |
| taxonomy_xbrl | investments | 1 |
