# EIOPA Q&A Explorer

Catalogue, search and monitoring of the **EIOPA Questions & Answers on regulation**
(Solvency II, DORA, IDD, PRIIPs, PEPP, IORP, FICOD).

EIOPA publishes its Q&As as a single Excel export of about 2,800 records. Almost half of
them have no official topic, the Question ID is not unique, the export has no status field,
and over a thousand records refer to acts that have since been repealed. This project turns
the export into a structured, searchable dataset and a static web app, using **deterministic
rules only** (no generative AI, no external services).

> **Unofficial tool.** Not endorsed by EIOPA. Q&As are not legally binding. Topics,
> references, status and applicability are derived automatically and may be wrong: always
> check the [official source](https://www.eiopa.europa.eu/tools-and-data/qa-regulation_en).

## What it does

| Step | Output |
|---|---|
| Acquisition | Dated, hashed snapshot of the Excel file in `data/raw/` |
| Normalisation | Parsed IDs (`3633 - DORA 301`, `Dora 262 - 3419`, IDs with titles), stable record keys for the 17 IDs shared by different Q&As, split multi-valued fields; texts preserved character by character |
| Status and applicability | Rejected / partially rejected Q&As detected from the wording of the answer, with the reason; applicability of the regulations (in force, repealed, to verify); answer dates of the 2019 bulk migration flagged as not reliable |
| Extraction | Templates, rows, columns, explicit cells, articles, regulations, cited Q&As, validation rules and taxonomy versions, each with the passage it comes from |
| Classification | Multi-label macro topics from the official topic, the regulation, the templates, the articles of the Delegated Regulation and the Directive, validation rules and keyword dictionaries; uncertain cases flagged for review |
| Monitoring | New, modified and removed Q&As between two snapshots; history is never deleted |
| Export | JSON, Parquet and Excel datasets; one JavaScript data file for the web app; update report |
| Web app | Dashboard, Explorer (BM25 search, combinable filters, CSV export) and Monitor; works offline, no CDN |

All business rules live in `config/` (taxonomy, mappings, regular expressions, weights) and can
be changed without touching the code.

## Results on the first snapshot (18 December 2026)

| Indicator | Value |
|---|---:|
| Q&As | 2,812 |
| Without official topic | 1,276 (1,268 classified automatically) |
| Rejected, detected from the answer | 380 + 1 partially |
| On repealed regulation | 1,109 |
| Answer date of the 2019 migration | 1,140 |
| Flagged for review | 119 |
| With templates found in the text | 1,207 |
| With explicit cells | 221 |

**Classification quality (development measure).** On the 799 Q&As whose official topic maps
to a specific macro topic, the classifier was run again *without* the official topic: the
primary topic matches the official one (or is a sub-module of it, e.g. Market Risk for SCR)
in 83.7% of cases, and at least one assigned topic matches in 87.4%. The configuration was
written while looking at this archive, so this is **not an independent test**.

**Manual validation.** The rules were revised on 100 `dev` records and then evaluated **once** on
50 held-out `test` records annotated by a second annotator following `docs/annotation_guide.md`
(95% Wilson intervals; with 50 records they are wide):

| Measure (test, n = 50) | Value |
|---|---:|
| Template extraction precision / recall | 100% / 100% (49 templates) |
| Cell precision / recall | 100% / 67% (9 cells) |
| Primary topic | 76% (95% CI 63-86%) |
| Primary topic among the true topics | 96% |
| Topics, multi-label precision / recall | 86% / 85% |
| Status | 98% |

Agreement between the two annotators on 20 `dev` records: 85% on the primary topic, Cohen's
kappa 0.83. Most primary-topic errors are on the boundary between "how to fill a template" and
"reporting mechanics" (rules 2 and 3 of the guide). Details in `reports/validation_test.md`.

## Quick start

```bash
pip install -r requirements.txt
# download eiopa-qa.xlsx from the EIOPA website, then:
python scripts/run_pipeline.py --source eiopa-qa.xlsx
# open web/index.html in a browser (no server needed)
```

Run the tests with `python -m pytest`. The search parity test needs Node.js.

| Script | Purpose |
|---|---|
| `scripts/run_pipeline.py` | Full pipeline on a downloaded export (`--acquired-on YYYY-MM-DD`, `--overrides`) |
| `scripts/compare_snapshots.py` | Compare two exports directly (`old.xlsx new.xlsx --out changes.json`) |
| `scripts/build_validation_sample.py` | Stratified annotation sheet for the manual validation set |
| `scripts/check_source.py` | Checks whether EIOPA has published a new export (HEAD request, nothing downloaded) |
| `scripts/evaluate_validation.py` | Evaluates the pipeline against the annotated sheet (`--split dev`, `--check-only`) |

## Repository layout

```text
config/        taxonomy, mappings, regular expressions, weights (JSON)
eiopa_qa/      Python package: acquire, ids, normalize, status, extract, classify,
               overrides, compare, evaluation, search, sampling, export, pipeline
scripts/       command-line entry points
web/           static web app (index.html, css/, js/, assets/data/qa_data.js)
data/raw/      source snapshots + manifest (versioned)
data/history/  runs, changes between snapshots, removed Q&As (versioned)
data/processed/ datasets (generated, not versioned)
data/overrides/ manual corrections that survive updates
reports/       update reports
docs/          data dictionary, taxonomy and annotation guides, update process, user guide, roadmap
tests/         pytest suite with fixtures taken from the real archive
```

Planned work and status: [docs/roadmap.md](docs/roadmap.md).

## Design choices

- **Official and derived data are separated** everywhere: in the datasets (official columns
  are kept as published) and in the web app (derived data in a dashed box labelled "not official").
- **Cells are explicit only.** Rows and columns found in the same Q&A are never combined.
- **Uncertain classifications are flagged, not forced.** Keyword-only evidence never exceeds
  the review threshold.
- **Search parity.** The browser search (`web/js/search.js`) and the Python one
  (`eiopa_qa/search.py`) give identical rankings, tested against `rank_bm25`.
- **Compatible with [RAG QRT](https://github.com/mat126/rag-qrt-SolvencyII).** Template and
  cell codes use the same format as `qrt_rag.codes`, so the two projects can be joined on
  template + cell.

## Data and licence

Source: EIOPA - European Insurance and Occupational Pensions Authority, https://eiopa.europa.eu/.
This tool has been drafted using material downloaded from the EIOPA website. EIOPA does not
endorse this publication and in no way is liable for copyright or other intellectual property
rights infringements nor for any damages caused to third parties through this publication.

The code is released under the MIT licence (see `LICENSE`). The EIOPA material in `data/` and
`web/assets/data/` remains subject to the [EIOPA legal notice](https://www.eiopa.europa.eu/legal-notice_en).
