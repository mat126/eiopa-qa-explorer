# Roadmap

Status on 21 December 2026. The project is organised in blocks of work rather than in fixed
versions: each block is released when its checks pass.

| Block | Content | Status |
|---|---|---|
| 1. First release | Acquisition, normalisation, status, extraction, classification, monitoring, exports, web app | Done (0.1.0) |
| 2. Validation | Annotation guide, evaluation tools, manual validation set, rules revised on the dev split | Done (0.2.1); two open points carried over |
| 3. Semantic search and RAG export | Embeddings, related Q&As, natural-language search, export for RAG QRT | Planned |
| 4. Automation | Scheduled download, update and publication | In progress: workflows written, first runs on GitHub to verify |
| 5. AI enrichment | Titles, summaries and translations with an approved AI service | Optional |

## Block 1 - First release (done)

- Snapshot of the EIOPA export with date and hash; history of runs, changes and removed Q&As.
- Normalisation with stable record keys for shared or irregular Question IDs; conservation check
  of the official texts.
- Detected status (rejected, rejected with explanation, partially rejected), applicability of
  the regulations, reliability of the 2019 answer dates.
- Extraction of templates, cells, articles, regulations, cited Q&As, validation rules and
  taxonomy versions, with evidence.
- Multi-label classification from configuration files; review flag for uncertain cases.
- Static web app: Dashboard, Explorer, Monitor (English and Italian).

Snapshots so far: 18 December 2026 (2,812 Q&As) and 21 December 2026 (3 new Q&As).

## Block 2 - Validation (done)

| Step | Status |
|---|---|
| Content-level deduplication of snapshots, `check_source.py` | Done (0.1.1) |
| Annotation guide (`docs/annotation_guide.md`) | Done |
| Evaluation script with confidence intervals and agreement between annotators | Done (0.1.1) |
| 100 `dev` Q&As annotated | Done |
| Rules revised on the `dev` split | Done (0.2.0) |
| 50 `test` Q&As annotated by a second annotator | Done |
| 20 `dev` Q&As annotated again, for the agreement between annotators | Done (kappa 0.83) |
| Final measure on the `test` split, once | Done (classification 0.2.0) |
| Review of the applicability of the references marked "to verify" | Carried over |
| Article mapping of Directive 2009/138/EC checked against the text | Carried over |

Dev measures (optimistic: rules revised on the same split): primary topic 81%, primary topic
among the true topics 93%, templates 99.1%, cell precision 83.7%, status 100%.

Test measures (50 records, evaluated once): templates 100% / 100%, cells 100% / 67% (9 cells),
primary topic 76% (95% CI 63-86%), primary topic among the true topics 96%, topics multi-label
precision 86% and recall 85%, status 98%.

### Acceptance targets

| Measure | Target |
|---|---:|
| Preservation of records and official texts | 100% |
| Template extraction precision / recall | >= 98% / >= 95% (test: 100% / 100%, met) |
| Macro topic precision | >= 90% (test: 86%, not met) |
| Change detection | 100% on tests |
| Update errors not reported | 0 |

The targets are checked on the `test` split. Uncertain classifications are flagged, not forced.
The macro topic target is not met: improving it needs a new `test` sample, because the current
one has been used.

## Block 3 - Semantic search and RAG export (planned)

- Embeddings with `multilingual-e5-small` (as in RAG QRT), computed offline; browser search
  combining BM25 and embeddings.
- Related Q&As from embeddings, in addition to the Q&As cited in the texts.
- Classification of the Q&As still without a topic, measured against the block 2 baseline.
- Export for RAG QRT: one chunk per Q&A, with template and cell codes in the format of
  `qrt_rag.codes`, so the two projects can be joined on template + cell.

## Block 4 - Automation (in progress)

| Item | Status |
|---|---|
| Scheduled check and download with GitHub Actions (`update.yml`, `update_from_source.py`) | Written and tested locally; first run on GitHub to verify |
| Pipeline and tests run automatically; commit only for a new snapshot | Written |
| Publication of the web app on GitHub Pages (`pages.yml`) | Written; demo, `noindex`, final publication to be decided |
| Access to the EIOPA site from GitHub runners | First manual run refused (HTTP 429, 22/12): retries added; fallback via `data/incoming/`. Every scheduled run refused from 25/12: a refusal now makes the run fail (red, email) instead of a green run with a warning; a run started by hand later usually goes through |
| Internal publication (e.g. SharePoint), if the public site is not approved | To decide |

## Block 5 - AI enrichment (optional)

Titles, summaries and Italian translations, only with an approved AI service and always marked as
derived content.

## Out of scope

- Answers generated automatically from the Q&As.
- Any confidential or company data: the project uses public EIOPA material only.
- Definitive judgements on the legal validity of a Q&A.
