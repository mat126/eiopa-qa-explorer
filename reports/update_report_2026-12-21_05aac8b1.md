# EIOPA Q&A Explorer - update report

- Snapshot: `eiopa-qa_2026-12-21_05aac8b1.xlsx` (acquired 2026-12-21, sha256 `05aac8b153ed...`)
- Pipeline version: 0.1.0, classification version: 0.1.0
- Generated at: 2026-12-21T09:36:29+00:00

## Checks

| Check | Critical | Result | Detail |
|---|---|---|---|
| record_count | yes | PASS | 2815 processed records for 2815 source rows |
| unique_record_keys | yes | PASS | 0 duplicated record keys |
| identifiers_present | yes | PASS | 0 records without any identifier |
| text_preserved_question | yes | PASS | 0 records whose visible text differs from the source |
| text_preserved_background | yes | PASS | 0 records whose visible text differs from the source |
| text_preserved_answer | yes | PASS | 0 records whose visible text differs from the source |
| dates_parsed | no | PASS | 0 records with a missing or unreadable date |
| regulations_known | no | PASS | 0 regulation references not in regulations.json |
| topics_known | no | PASS | 0 QA Topic values not in topic_mapping.json |
| templates_field_parsed | no | PASS | 0 unreadable items in the Template field |

## Archive

| Indicator | Value |
|---|---|
| records | 2815 |
| solvency_ii | 2425 |
| rejected | 380 |
| partially_rejected | 1 |
| no_answer | 40 |
| without_official_topic | 1276 |
| without_official_topic_classified | 1268 |
| repealed_regulation | 1109 |
| answer_date_not_reliable | 1140 |
| review_required | 119 |
| id_collisions | 36 |
| exact_duplicates | 4 |
| with_templates_detected | 1208 |
| with_cells_detected | 222 |
| with_cited_qas | 403 |

## Changes since the previous snapshot

| Change | Records |
|---|---|
| previous | 2812 |
| current | 2815 |
| new | 3 |
| removed | 0 |
| answer_modified | 0 |
| metadata_modified | 0 |
| unchanged | 2812 |

Records whose primary topic changed since the previous run: 0

## Primary topic

| Macro topic | Records | Review required |
|---|---|---|
| Investments | 398 | 10 |
| Reporting | 352 | 0 |
| SCR | 350 | 4 |
| Technical Provisions | 311 | 12 |
| Group Solvency | 143 | 4 |
| Own Funds | 143 | 4 |
| ICT and Operational Resilience (DORA) | 141 | 1 |
| Risk Free Rates | 129 | 3 |
| Insurance Distribution (IDD) | 125 | 8 |
| Balance Sheet | 124 | 2 |
| Market Risk | 99 | 4 |
| Underwriting Risk | 94 | 6 |
| Reinsurance | 81 | 2 |
| Data Quality | 58 | 0 |
| Other | 35 | 35 |
| Financial Conglomerates | 32 | 0 |
| IORP and Pensions | 31 | 4 |
| Governance | 30 | 4 |
| Counterparty Default Risk | 28 | 2 |
| PRIIPs | 26 | 0 |
| Disclosure | 25 | 8 |
| MCR | 20 | 4 |
| Taxonomy | 16 | 0 |
| PEPP | 14 | 0 |
| Sustainable Finance | 9 | 1 |
| Regulatory Changes | 1 | 1 |

## Classification methods behind the primary topic

| Methods | Records |
|---|---|
| keywords + template_field + template_text | 569 |
| template_field + template_text | 318 |
| keywords + official_topic + regulation | 284 |
| keywords + regulation | 251 |
| regulation | 236 |
| keywords + official_topic | 155 |
| keywords + template_field | 85 |
| official_topic | 84 |
| keywords + template_text | 80 |
| article_field + article_text + keywords | 76 |
| template_field | 55 |
| article_field + keywords | 50 |
| official_topic + regulation | 45 |
| keywords | 41 |
| article_field + keywords + official_topic | 38 |
| keywords + official_topic + validation_rule | 37 |
| template_text | 36 |
| (none) | 35 |
| article_field + article_text + keywords + official_topic | 28 |
| article_field + article_text | 27 |
| article_field | 26 |
| official_topic + regulation + template_field + template_text | 25 |
| keywords + official_topic + regulation + template_field + template_text | 20 |
| keywords + validation_rule | 20 |
| keywords + regulation + template_field + template_text | 19 |
| keywords + taxonomy_version | 15 |
| keywords + official_topic + regulation + template_field | 15 |
| article_text + keywords + official_topic | 14 |
| keywords + official_topic + template_field + template_text | 13 |
| regulation + template_field + template_text | 13 |
| article_field + official_topic | 11 |
| official_topic + regulation + template_field | 11 |
| official_topic + template_field + template_text | 9 |
| article_field + article_text + official_topic | 8 |
| keywords + official_topic + regulation + template_text | 7 |
| article_text + official_topic | 7 |
| official_topic + regulation + template_text | 6 |
| keywords + official_topic + template_field | 5 |
| regulation + template_text | 5 |
| article_field + article_text + keywords + template_field | 4 |
| article_text | 3 |
| regulation + template_field | 3 |
| article_field + article_text + keywords + template_field + template_text | 3 |
| keywords + official_topic + template_text | 3 |
| article_field + keywords + official_topic + regulation | 2 |
| article_text + keywords | 2 |
| official_topic + template_field | 2 |
| article_field + article_text + keywords + official_topic + template_field + template_text | 2 |
| article_field + article_text + keywords + official_topic + regulation + template_field | 1 |
| article_field + article_text + template_field | 1 |
| article_field + keywords + official_topic + template_text | 1 |
| article_field + article_text + keywords + official_topic + template_text | 1 |
| article_field + article_text + keywords + regulation | 1 |
| article_field + keywords + official_topic + regulation + template_field | 1 |
| taxonomy_version | 1 |
| article_field + keywords + official_topic + template_field + template_text | 1 |
| article_field + official_topic + regulation | 1 |
| official_topic + template_text | 1 |
| keywords + regulation + template_text | 1 |
| article_field + article_text + keywords + template_text | 1 |

## Evaluation on official topics (held out)

Records whose official QA Topic maps to a specific macro topic, classified again without the official topic. 'Primary accuracy': the predicted primary topic is one of the official macro topics or a sub-module of one (Market Risk for SCR); 'any-topic accuracy': at least one assigned topic is; 'coverage': a topic other than 'Other' is assigned. Development measure, not an independent test.

| Metric | Value |
|---|---|
| n | 802 |
| primary_accuracy | 0.812 |
| any_accuracy | 0.875 |
| coverage | 0.993 |
| review_rate | 0.108 |

By regulation family:

| Family | n | Primary accuracy | Any-topic accuracy | Coverage |
|---|---|---|---|---|
| Delegated Regulation | 315 | 0.797 | 0.851 | 0.987 |
| DORA | 119 | 0.933 | 0.933 | 1.0 |
| Reporting ITS | 68 | 0.456 | 0.838 | 1.0 |
| Insurance Distribution | 65 | 0.985 | 1.0 | 1.0 |
| Solvency II Directive | 52 | 0.577 | 0.577 | 0.981 |
| Risk-Free Rates and technical information | 45 | 1.0 | 1.0 | 1.0 |
| EIOPA Guidelines | 37 | 0.703 | 0.784 | 1.0 |
| Financial Conglomerates | 30 | 1.0 | 1.0 | 1.0 |
| PRIIPs | 23 | 1.0 | 1.0 | 1.0 |
| IORP and Pensions | 18 | 1.0 | 1.0 | 1.0 |
| PEPP | 15 | 1.0 | 1.0 | 1.0 |
| Other | 10 | 0.5 | 0.8 | 0.9 |
| Disclosure ITS | 2 | 0.5 | 1.0 | 1.0 |
| Sustainable Finance | 2 | 0.0 | 0.0 | 1.0 |
| Other Solvency II implementing acts | 1 | 1.0 | 1.0 | 1.0 |

## Template extraction agreement with the official Template field

Share of records with a 3-level code in the official Template field whose templates are also found in the text. It is an agreement measure, not a precision/recall: the text may legitimately cite other templates.

| Metric | Value |
|---|---|
| records_with_template_field | 1241 |
| records_with_3_level_code_in_field | 1224 |
| at_least_one_official_template_in_text | 0.845 |
| all_official_templates_in_text | 0.826 |
| records_with_templates_only_in_text | 157 |
