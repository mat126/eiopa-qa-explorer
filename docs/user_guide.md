# User guide

Open `web/index.html` in a browser. No installation or server is needed; nothing is sent to
external services (searches stay in the browser).

## Dashboard

A notice under the header recalls that topics, status and applicability are assigned
automatically and may be wrong.

Headline numbers, distribution by regulation family and by primary topic, answers by year.
**Year and month of answer** filter the numbers and the charts (the panels on changes and on
classification quality always refer to the whole archive). With a year selected, the time
chart shows its 12 months and highlights the chosen month; with only a month, it shows that
month in every year. The period is kept in the address (`#dashboard?year=2025&month=3`).
Every number and bar opens the Explorer with the matching filter and the same period. In the
yearly chart, the orange part of 2019 is the date of the bulk migration of the old Q&As, not
the date of the answer. Each chart has a table view.

## Explorer

- **Search** in the texts (BM25). Italian terms are translated (`riserve tecniche` ->
  `technical provisions`). Typing an ID (`3681`, `DORA 301`) shows that Q&A.
- **Template filter**: `S.06.02` also matches `S.06.02.01.01`; `S.06` matches the whole family.
- **Filters** combine with AND between groups and OR within a group. Counts are computed on
  the other active filters.
- **Topic**: primary or secondary by default; tick "Primary topic only" to restrict.
- **Year and month of answer**: a range of years and, optionally, one month (in every selected
  year).
- **Export CSV**: all the results of the current selection, with the attribution line.
- The address bar keeps the search and the filters: a link can be shared.

## Q&A card

- **Official data** (solid line): fields of the EIOPA export, unchanged.
- **Question, background, answer** as published. Underlined: references found by the pipeline
  (hover for the type); cited Q&As are links; yellow: search terms and the rejection sentence.
- **Derived automatically - not official** (dashed box): topics with method and score, status,
  applicability, references, cited Q&As, monitoring history.
- "Check on the official EIOPA search page": the export has no link to each Q&A, so search the
  ID there.

## Monitor

Changes between the last two snapshots (choose earlier updates from the list): new Q&As,
text changes with a word-by-word comparison, metadata changes, Q&As no longer in the export
(their text stays visible). With a single snapshot only the latest answers are shown.

## Badges

| Badge | Meaning |
|---|---|
| ✕ Rejected / ◐ Partially rejected | Detected from the wording of the answer |
| ⚠ Repealed | The Q&A refers to an act that has been replaced |
| ? to review | Uncertain classification |
| ↻ modified | Text or metadata changed since the first snapshot |
| ⚠ next to a date | Date of the 2019 migration |
