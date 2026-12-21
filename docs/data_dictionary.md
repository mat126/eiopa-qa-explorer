# Data dictionary

One record per row of the EIOPA export. Files: `data/processed/qa_records.{json,parquet,xlsx}`
(all fields) and `web/assets/data/qa_data.js` (fields used by the web app).
Multi-valued fields are JSON lists (joined with `; ` in the Excel export).

**O** = official (as published by EIOPA, only whitespace normalised), **D** = derived by the pipeline.

## Identity and source

| Field | | Description |
|---|---|---|
| `record_key` | D | Internal stable key: the numeric ID when unique, otherwise ID + short hash of the question (`16-3f2a1c`); exact duplicates get `-2` |
| `qa_id_raw` | O | Question ID as in the source (`3633 - DORA 301`) |
| `qa_id` | D | Main numeric ID |
| `qa_id_aliases` | D | Other numeric IDs in the same cell |
| `qa_id_secondary` | D | Labelled IDs, normalised (`DORA301`, `FICOD12`) |
| `qa_title_official` | O | Title written after the ID (IDD and some other Q&As) |
| `id_collision` | D | The ID is shared with another record |
| `exact_duplicate` | D | Another row is identical in every field |
| `source_row` | D | Row of the source Excel file (header = row 1) |
| `source_file` | D | Snapshot in `data/raw/` |
| `source_hash`, `content_hash`, `metadata_hash` | D | SHA-256 of normalised content: all fields / question+background+answer / other fields |

## Official fields

| Field | | Description |
|---|---|---|
| `submitted_on`, `answered_on` | O | ISO dates |
| `regulation_reference` | O | Regulation Reference cell |
| `qa_topic` | O | QA Topic cell |
| `article` | O | Article cell (text) |
| `template` | O | Template cell |
| `question`, `background`, `answer` | O | Texts, whitespace normalised (XBRL examples kept as text) |
| `regulations` | D | Regulation Reference split into atomic references |
| `qa_topics` | D | QA Topic split into atomic topics |
| `articles_official` | D | Article cell parsed (`209-215`, `116(5)(6)`) |
| `templates_official` | D | Template cell parsed |

## Status, regulation and applicability

| Field | | Description |
|---|---|---|
| `regulation_ids` | D | Ids of `config/regulations.json` |
| `regulation_families` | D | Families (Reporting ITS, Delegated Regulation, DORA, ...) |
| `solvency_ii` | D | At least one Solvency II reference |
| `applicability` | D | `in_force`, `repealed`, `mixed`, `to_verify` |
| `replaced_by` | D | Act that replaced a repealed reference |
| `status_detected` | D | `answered`, `rejected`, `partially_rejected`, `no_answer` |
| `rejection_reasons` | D | `already_answered_qa`, `clear_from_rules`, `out_of_scope`, `bespoke_advice`, `unclear`, `other` |
| `status_evidence` | D | Field and offsets of the rejection sentence |
| `rejected_with_explanation` | D | Rejected, but the answer explains the point anyway ("EIOPA confirms that ...") |
| `answer_date_reliable` | D | False for the 2019 bulk migration (see `settings.json`) |

## Technical references (with evidence)

| Field | Description |
|---|---|
| `templates_detected` | Templates in the texts, 3-level (`S.06.02`) |
| `template_variants` | Full codes when written (`S.06.02.01.01`) |
| `rows_detected`, `columns_detected`, `dimensions_detected` | `R0010`, `C0020`, `Z0010` |
| `cells_detected` | Explicit row/column pairs, with the template when written next to them (`S.26.01 R0600/C0020`) |
| `template_codes` | Template-qualified single codes (`S.29.01 R0190`) |
| `articles_detected` | Articles cited in the texts (act not resolved) |
| `regulations_detected` | Regulation numbers cited (`2015/35`) |
| `cited_qa_ids` | Q&A identifiers cited (`2931`, `DORA30`) |
| `related_record_keys` | Cited Q&As resolved to record keys |
| `validation_rules` | `BV1243`, `EV52-2` |
| `taxonomy_versions` | `2.8.0` |
| `scope` | `individual`, `group`, `both` or empty |
| `frequency` | `quarterly`, `annual` |
| `evidence` | List of `{type, value, field, start, end}`; offsets refer to the normalised text |

## Classification

| Field | Description |
|---|---|
| `primary_topic` | Macro topic id (`config/taxonomy.json`) |
| `secondary_topics` | Other macro topics with score >= `secondary_min_score`, plus parents implied by sub-modules |
| `implied_topics` | Parents added because a sub-module is assigned (SCR for Market Risk) |
| `subtopics` | Subtopics from the mappings and keywords |
| `topic_scores` | Score per macro topic (noisy-OR of the evidence) |
| `classification_method` | Methods behind the primary topic: `official_topic`, `regulation`, `template_field`, `template_text`, `article_field`, `article_text`, `validation_rule`, `taxonomy_version`, `keywords`, precedence rules (`validation_question`, `xbrl_question`, `reporting_mechanics`, `group_question`), `manual` |
| `classification_score` | Score of the primary topic |
| `classification_evidence` | Every piece of evidence: method, weight, detail |
| `review_required` | Score below `review_below`, no evidence, or a generic topic supported only by the regulation |
| `pillar` | From the regulation when it defines it (reporting ITS -> Pillar III), otherwise from the primary topic |
| `keywords` | Dictionary terms found |
| `overrides_applied`, `review_notes` | Manual corrections |

## Monitoring

| Field | Description |
|---|---|
| `first_seen`, `last_seen`, `last_modified` | Snapshot dates |
| `record_version` | Incremented at every change of text or metadata |
| `change_type` | `initial`, `new`, `unchanged`, `answer_modified`, `metadata_modified` |
| `pipeline_version`, `classification_version` | From `settings.json` |
