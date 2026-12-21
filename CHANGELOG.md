# Changelog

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
