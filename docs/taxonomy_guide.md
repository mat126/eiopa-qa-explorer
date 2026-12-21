# Taxonomy and classification rules

Everything is configured in `config/`. After a change, run the pipeline: every record is
classified again, and the report shows how many primary topics changed. Change
`classification_version` in `settings.json` when the rules change.

| File | Content |
|---|---|
| `taxonomy.json` | Macro topics: id, labels (EN/IT), pillar, subtopics, `generic` flag, `parent` (sub-modules of SCR) |
| `topic_mapping.json` | Official QA Topic values -> macro topics and subtopics |
| `regulations.json` | Atomic regulation references -> family, applicability, replacing act, pillar, macro evidence |
| `template_mapping.json` | Template codes (`S.26.01`, `S.26`, `FC`) -> macro topics; the most specific key wins |
| `article_mapping.json` | Article ranges of Delegated Regulation 2015/35 and Directive 2009/138/EC -> macro topics |
| `keywords_en.json` | Keyword dictionaries per macro topic and subtopic (regular expressions) |
| `query_synonyms_it.json` | Italian search terms -> English (search only, not classification) |
| `status_rules.json` | Rejection patterns and reasons |
| `extraction_rules.json` | Regular expressions for codes, articles, regulations, citations |
| `settings.json` | Weights, thresholds, 2019 migration window, source URLs |

## How the score is computed

Each piece of evidence has a weight (`settings.json` -> `classification.weights`):

| Evidence | Weight |
|---|---:|
| Official topic (specific / generic) | 0.95 / 0.60 |
| Template field (first macro topic of the template) | 0.90 |
| Template in the question / in background or answer | 0.75 / 0.55 |
| Article field / article in the question (only one mapped act among the references) | 0.85 / 0.60 |
| Validation rule found | 0.80 (Data Quality) |
| Taxonomy version found | 0.70 (Taxonomy) |
| Regulation | from `regulations.json` |
| Keywords | 0.15 per term (0.5 outside the question), at most 0.45 |

For each macro topic the strongest evidence of each method is combined with a noisy-OR:
`score = 1 - prod(1 - w)`. Generic topics (Reporting, Disclosure, Other) become primary only
when no specific topic reaches 0.5. Secondary topics need 0.5. Below 0.6 the record is flagged
for review: keywords alone (max 0.45) never pass.

## Precedence rules

Some rules of `docs/annotation_guide.md` decide the primary topic before the scores
(`settings.json` -> `classification.precedence`). They are checked in order on question and
background, only for Solvency II Q&As (other frameworks keep their own topic):

| Order | Primary topic | Fires on |
|---:|---|---|
| 1 | Data Quality | "validation" or a BV/EV code, and a validation rule found in the Q&A |
| 2 | Taxonomy | XBRL, filing rules or manual, instance documents, DPM, pure metric |
| 3 | Reporting | S.01.01/S.01.02, exemptions from reporting, semi-annual, deadlines, first submission |
| 4 | Group Solvency | group level/SCR/own funds/supervisor, consolidated group/method, method 1/2, intra-group |

Without a precedence rule, a module of the SCR is preferred to the SCR as a whole, and a generic
topic supported only by the regulation is replaced by a specific topic with score >= 0.3 and
flagged for review.

## Rules of thumb

- Add a template mapping before adding keywords: templates are the strongest signal.
- Keep keywords specific. Acronyms written in capitals are matched case-sensitively.
- `applicability` is `repealed` only when the replacement is certain; otherwise `to_verify`.
- After changing rules, look at `reports/` and at the held-out evaluation. Do not tune the rules
  on the `test` split of the manual validation set.
