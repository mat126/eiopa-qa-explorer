# Changelog

## Unreleased

- `web/assets/data/novita.js`: latest news in the format shared by the tools (`docs/news_format.md`),
  written at every update; `scripts/write_news.py` rebuilds it from the data already there.

- `pyproject.toml`: licence as an SPDX string (`license = "MIT"`, `license-files`), setuptools
  77 or later. The table form `{text = "MIT"}` is deprecated and setuptools stops accepting it
  from 18 February 2027, which would break the installs in the workflows.

- Update workflow: when the EIOPA site refuses the download (HTTP 429/503/403 after the retries),
  the run now fails, so that GitHub sends an email, instead of ending green with a warning that
  could be read as "up to date". All scheduled runs from 25 to 30 December 2026 were refused; a
  run started by hand on 30 December went through, so the message suggests that first.

- `scripts/publish_local.ps1 -Links "Label|file.html;..."`: buttons in the toolbar to other pages
  of the same shared folder (a readme, another tool), written at the `shared-links` placeholder of
  `web/index.html`. Without `-Links`, as on GitHub, the page has no such buttons.

- Web app in the HDI corporate colours. Verde HDI is used for accents, titles and the first chart
  series, and Verde Chiaro for the second; text is grigio antracite; the notice uses Rosso HDI,
  which the guidelines reserve for warnings; the font is Arial. No logo, since the repository is
  public. Light theme only (the guidelines have no dark variant): the theme button is removed.
  The two chart colours were checked for colour-blind separation; their contrast with white is
  below 3:1, which the legend, tooltips and table view compensate for.

- `scripts/publish_local.ps1`: publishes the web app to a shared folder (page at the top level,
  app files in `Risorse/<tool>/`, swap through a temporary folder, nothing done if already
  published). Local launchers `*.local.cmd` are excluded from Git.

- Web app: year and month of answer filter the Dashboard (figures and charts; the period is kept
  in the address and passed to the Explorer); month of answer in the Explorer filters; with a
  year selected the time chart shows its months.
- Web app: always-visible notice under the header: the classification is automatic and may be
  wrong.

- Automatic update: `.github/workflows/update.yml` (weekday mornings) and
  `scripts/update_from_source.py` (check, download, pipeline; the same command by hand).
- GitHub Pages: `.github/workflows/pages.yml`; the page is marked `noindex` while publication is
  being decided.
- HTTP 429/503 are retried after `Retry-After`; a refusal that persists ends the scheduled run
  with a warning (exit code 4 of `update_from_source.py`).
- `data/incoming/`: an export downloaded by hand and pushed there is processed by the same
  workflow (`update_from_source.py --source`).
- Tests: `tests/test_update.py` (update cycle, retries and local file against a local server).

## 0.2.1 - 2026-12-21 (block 2 closed)

Pipeline and classification unchanged (versions 0.2.0): the outputs of 0.2.0 stay valid.

- `docs/roadmap.md`: blocks of work, status and acceptance targets.
- The internal project document (`PROJECT_CONTEXT.md`) is no longer part of the repository.
- `.gitignore`: local development files excluded.
- Validation: 50 `test` records and 20 `dev` records (agreement) annotated by a second annotator;
  final measure on the `test` split in `reports/validation_test.md` (classification 0.2.0).
- `evaluate_validation.py` accepts cells with a 4-level template (`S.25.02.04 R0220/C0100`).

## 0.2.0 - 2026-12-21 (block 2, rules revised on the dev split)

Classification version 0.2.0. Rules of `docs/annotation_guide.md` confirmed by the project owner.

- Precedence rules (`settings.json` -> `classification.precedence`), Solvency II only: validation
  questions with a BV/EV rule -> Data Quality; XBRL and filing questions -> Taxonomy; reporting
  mechanics (S.01.01/S.01.02, exemptions, deadlines, semi-annual) -> Reporting; group questions
  (group level, consolidation, method 1/2, intra-group) -> Group Solvency.
- A module of the SCR (Market, Underwriting, Counterparty Default Risk) is preferred to the SCR
  as a whole as primary topic.
- A generic topic supported only by the regulation is flagged for review, and a specific topic
  with some evidence (>= 0.3) is preferred.
- Taxonomy versions found in the text weigh less (0.45): a mention is not a taxonomy question.
- Template mapping: S.29.02 -> Investments, S.29.03 and S.29.04 -> Technical Provisions.
- Ranges (`C0010/R0010-R0120`, `C0010-C0020/R0370`, `R0010/C0010 to R0340/C0030`) are no longer
  extracted as cells.
- Status: a rejection followed by an explanation ("EIOPA confirms that ...") stays `rejected`
  (the official status) and sets the new field `rejected_with_explanation`, shown in the web app;
  `partially_rejected` only when one part is rejected and another answered.
- Dev split (100 Q&As): primary topic 66% -> 81%, primary among the true topics 89% -> 93%,
  cell precision 70.6% -> 83.7%, status 98% -> 100%. Held-out official topics on the whole
  archive: 81.4% -> 83.7% (any topic 87.7% -> 87.4%).

## 0.1.1 - 2026-12-21 (block 2, tools and dev annotation)

- Snapshots are deduplicated on content: a regenerated export with the same Q&As does not create
  a new snapshot (fingerprint of the normalised records, compared with the latest snapshot).
- `scripts/check_source.py`: HEAD request on the EIOPA export (Last-Modified, ETag, size) to tell
  whether a new file is worth downloading.
- `docs/annotation_guide.md`: rules for the manual validation set.
- `scripts/evaluate_validation.py`: templates, cells, primary topic, multi-label topics, status and
  applicability against the manual labels, with 95% Wilson intervals, breakdowns by family and
  method, confusion table, error list and agreement between annotators (Cohen's kappa).
- Validation sheet: 100 `dev` records annotated by Claude (`annotator = claude`); the 50 `test`
  records are left to a human annotator. First dev measure in `reports/validation_dev.md`.
- Classification rules unchanged (classification version 0.1.0).

## 0.1.0 - 2026-12-21 (block 1, first release)

- Acquisition of the manually downloaded EIOPA export as a dated, hashed snapshot.
- Normalisation: Question ID parsing (DORA, FICOD, PRIIPs, SFDR numbering, IDs with official
  titles), stable record keys for shared IDs, multi-valued fields, whitespace-only text
  normalisation with a conservation check against the source.
- Detected status (answered, rejected, partially rejected, no answer) with rejection reasons;
  applicability of the regulations; reliability of the answer date (2019 migration).
- Extraction of templates, rows, columns, explicit cells, template-qualified codes, articles,
  regulations, cited Q&As, validation rules, taxonomy versions, scope and frequency, with evidence.
- Multi-label classification: official topic, regulation, Template field, templates in the text,
  articles of Delegated Regulation 2015/35 and Directive 2009/138/EC, validation rules, taxonomy
  versions, keywords; SCR sub-module hierarchy; review flag.
- Manual overrides, comparison between snapshots, monitoring state, history of removed Q&As.
- Exports (JSON, Parquet, Excel, web data file) and update report with checks and evaluation.
- Static web app: Dashboard, Explorer, Monitor, About; English and Italian; light and dark theme.
- Stratified validation sample builder; evaluation against manual labels.
- Test suite (69 tests) including Python / rank_bm25 / browser search parity.
