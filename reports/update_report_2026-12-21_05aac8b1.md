# EIOPA Q&A Explorer - update report

- Snapshot: `eiopa-qa_2026-12-21_05aac8b1.xlsx` (acquired 2026-12-21, sha256 `05aac8b153ed...`)
- Pipeline version: 0.2.0, classification version: 0.2.0
- Generated at: 2026-12-21T11:34:32+00:00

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
| rejected | 381 |
| partially_rejected | 0 |
| no_answer | 40 |
| without_official_topic | 1276 |
| without_official_topic_classified | 1268 |
| repealed_regulation | 1109 |
| answer_date_not_reliable | 1140 |
| review_required | 289 |
| id_collisions | 36 |
| exact_duplicates | 4 |
| with_templates_detected | 1208 |
| with_cells_detected | 196 |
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

Records whose primary topic changed since the previous run: 470

## Primary topic

| Macro topic | Records | Review required |
|---|---|---|
| Investments | 364 | 29 |
| Reporting | 363 | 126 |
| Technical Provisions | 310 | 17 |
| Group Solvency | 202 | 3 |
| SCR | 187 | 6 |
| Market Risk | 154 | 5 |
| ICT and Operational Resilience (DORA) | 141 | 1 |
| Underwriting Risk | 136 | 7 |
| Data Quality | 135 | 0 |
| Insurance Distribution (IDD) | 125 | 8 |
| Risk Free Rates | 121 | 3 |
| Balance Sheet | 92 | 3 |
| Reinsurance | 80 | 7 |
| Own Funds | 79 | 4 |
| Taxonomy | 58 | 8 |
| Counterparty Default Risk | 53 | 2 |
| Other | 35 | 35 |
| Financial Conglomerates | 32 | 0 |
| IORP and Pensions | 31 | 5 |
| Governance | 30 | 5 |
| PRIIPs | 26 | 0 |
| Disclosure | 19 | 8 |
| MCR | 18 | 5 |
| PEPP | 14 | 0 |
| Sustainable Finance | 9 | 1 |
| Regulatory Changes | 1 | 1 |

## Classification methods behind the primary topic

| Methods | Records |
|---|---|
| keywords + template_field + template_text | 457 |
| keywords + official_topic + regulation | 279 |
| keywords + regulation | 238 |
| template_field + template_text | 237 |
| regulation | 176 |
| article_field + article_text + keywords | 105 |
| article_field + keywords | 97 |
| keywords + official_topic | 93 |
| keywords + validation_question + validation_rule | 91 |
| keywords | 82 |
| keywords + template_text | 74 |
| keywords + template_field | 66 |
| template_field | 48 |
| official_topic + regulation | 44 |
| article_field + article_text | 42 |
| group_question + keywords | 40 |
| article_field | 39 |
| keywords + official_topic + validation_question + validation_rule | 36 |
| (none) | 35 |
| official_topic | 35 |
| article_field + keywords + official_topic | 29 |
| group_question + keywords + template_field + template_text | 29 |
| template_text | 28 |
| keywords + xbrl_question | 27 |
| official_topic + regulation + template_field + template_text | 24 |
| article_field + article_text + keywords + official_topic | 21 |
| group_question | 19 |
| keywords + official_topic + regulation + template_field + template_text | 18 |
| keywords + regulation + template_field + template_text | 17 |
| keywords + official_topic + regulation + template_field | 15 |
| keywords + taxonomy_version + xbrl_question | 15 |
| regulation + reporting_mechanics | 14 |
| official_topic + regulation + template_field | 11 |
| group_question + keywords + regulation | 11 |
| keywords + official_topic + regulation + reporting_mechanics | 10 |
| keywords + taxonomy_version | 9 |
| article_text + keywords + official_topic | 9 |
| regulation + template_field + template_text | 9 |
| article_text + keywords | 8 |
| keywords + official_topic + template_field + template_text | 8 |
| keywords + regulation + reporting_mechanics | 8 |
| keywords + regulation + reporting_mechanics + template_field + template_text | 8 |
| article_field + official_topic | 7 |
| official_topic + regulation + reporting_mechanics | 7 |
| xbrl_question | 7 |
| regulation + reporting_mechanics + template_field + template_text | 7 |
| official_topic + template_field + template_text | 6 |
| keywords + official_topic + regulation + reporting_mechanics + template_field + template_text | 6 |
| article_field + article_text + official_topic | 6 |
| official_topic + regulation + template_text | 6 |
| article_field + article_text + group_question + keywords + official_topic | 5 |
| keywords + official_topic + regulation + reporting_mechanics + template_text | 5 |
| article_field + article_text + group_question + keywords | 5 |
| keywords + official_topic + regulation + template_text | 5 |
| keywords + validation_rule | 5 |
| article_text | 4 |
| group_question + keywords + template_field | 4 |
| article_field + article_text + keywords + template_field | 4 |
| regulation + template_text | 4 |
| regulation + template_field | 3 |
| validation_question + validation_rule | 3 |
| group_question + keywords + official_topic + template_field + template_text | 3 |
| article_field + group_question + keywords + official_topic | 3 |
| group_question + template_field + template_text | 3 |
| official_topic + regulation + reporting_mechanics + template_field + template_text | 3 |
| group_question + keywords + official_topic + regulation | 3 |
| keywords + official_topic + template_text | 3 |
| official_topic + regulation + reporting_mechanics + template_text | 2 |
| article_field + keywords + official_topic + regulation | 2 |
| group_question + keywords + official_topic | 2 |
| article_field + article_text + keywords + template_field + template_text | 2 |
| article_text + official_topic | 2 |
| reporting_mechanics | 2 |
| article_field + official_topic + reporting_mechanics | 2 |
| article_field + group_question + keywords | 2 |
| article_field + article_text + keywords + official_topic + regulation + template_field | 1 |
| article_field + article_text + template_field | 1 |
| article_field + article_text + keywords + official_topic + template_text | 1 |
| article_field + article_text + keywords + regulation | 1 |
| keywords + official_topic + template_field | 1 |
| article_field + group_question + keywords + official_topic + regulation + template_field | 1 |
| article_field + keywords + official_topic + template_field + template_text | 1 |
| group_question + regulation | 1 |
| group_question + official_topic | 1 |
| official_topic + template_field | 1 |
| article_field + official_topic + regulation | 1 |
| keywords + reporting_mechanics | 1 |
| article_field + template_field | 1 |
| official_topic + template_text | 1 |
| keywords + official_topic + reporting_mechanics | 1 |
| article_field + article_text + keywords + official_topic + template_field + template_text | 1 |
| keywords + regulation + template_text | 1 |
| regulation + reporting_mechanics + template_text | 1 |
| keywords + regulation + reporting_mechanics + template_text | 1 |
| group_question + keywords + template_text | 1 |
| article_field + article_text + keywords + template_text | 1 |

## Evaluation on official topics (held out)

Records whose official QA Topic maps to a specific macro topic, classified again without the official topic. 'Primary accuracy': the predicted primary topic is one of the official macro topics or a sub-module of one (Market Risk for SCR); 'any-topic accuracy': at least one assigned topic is; 'coverage': a topic other than 'Other' is assigned. Development measure, not an independent test.

| Metric | Value |
|---|---|
| n | 802 |
| primary_accuracy | 0.837 |
| any_accuracy | 0.874 |
| coverage | 0.993 |
| review_rate | 0.102 |

By regulation family:

| Family | n | Primary accuracy | Any-topic accuracy | Coverage |
|---|---|---|---|---|
| Delegated Regulation | 315 | 0.787 | 0.851 | 0.987 |
| DORA | 119 | 0.933 | 0.933 | 1.0 |
| Reporting ITS | 68 | 0.779 | 0.838 | 1.0 |
| Insurance Distribution | 65 | 0.985 | 1.0 | 1.0 |
| Solvency II Directive | 52 | 0.538 | 0.558 | 0.981 |
| Risk-Free Rates and technical information | 45 | 0.978 | 1.0 | 1.0 |
| EIOPA Guidelines | 37 | 0.73 | 0.784 | 1.0 |
| Financial Conglomerates | 30 | 1.0 | 1.0 | 1.0 |
| PRIIPs | 23 | 1.0 | 1.0 | 1.0 |
| IORP and Pensions | 18 | 1.0 | 1.0 | 1.0 |
| PEPP | 15 | 1.0 | 1.0 | 1.0 |
| Other | 10 | 0.7 | 0.8 | 0.9 |
| Disclosure ITS | 2 | 1.0 | 1.0 | 1.0 |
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
