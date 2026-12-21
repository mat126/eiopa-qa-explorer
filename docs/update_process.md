# Update process

Block 1 works with a file downloaded manually. Automatic download and scheduling are block 4.

0. Optional: `python scripts/check_source.py` tells whether the export has changed since the last
   check (exit code 0 = probably new, 1 = probably unchanged, 2 = cannot tell). It is only a hint.
1. Download `eiopa-qa.xlsx` from
   https://www.eiopa.europa.eu/sites/default/files/export_qa/eiopa-qa.xlsx?prefLang=en
2. Run `python scripts/run_pipeline.py --source eiopa-qa.xlsx` (add `--acquired-on YYYY-MM-DD`
   if the file was downloaded on another day).
3. Read the report in `reports/update_report_<date>_<hash>.md`.
4. Open `web/index.html` and check the Monitor.
5. Commit `data/raw/`, `data/history/`, `data/processed/state.json`, `data/processed/run_summary.json`,
   `reports/` and `web/assets/data/qa_data.js`.

## What the pipeline does

| Step | Behaviour |
|---|---|
| Snapshot | The file is copied to `data/raw/` with its date and hash. An identical file, or a file with the same Q&As as the latest snapshot, is not copied again and does not create a new run |
| Structure check | A missing column stops the run: nothing is written |
| Normalisation and checks | Record count, unique keys and text conservation are critical: if they fail, nothing is exported |
| Comparison | With the previous run, on record key, then on ID + question for re-keyed records. Whitespace-only changes are ignored |
| State | `first_seen`, `last_seen`, `last_modified`, `record_version`; removed records keep `removed_on` |
| History | `data/history/runs.json`, `changes_<date>_<hash>.json`, `removed_records.json` (texts of removed Q&As) |
| Overrides | `data/overrides/overrides.json` is applied after classification at every run |

| Event | Action |
|---|---|
| New Q&A | Inserted and classified |
| Text modified | New record version, previous text kept in the changes file |
| Metadata modified | Reclassified, change recorded |
| Q&A no longer in the export | Reported, text archived |
| Rules modified | Everything reclassified; the report counts changed primary topics |
| Source structure modified | Run stopped |

The datasets in `data/processed/` are not versioned: if they are missing, the previous
snapshot is rebuilt from its file in `data/raw/`.

## Manual corrections

```json
{"overrides": [
  {"record_key": "3646", "action": "set_primary", "value": "data_quality",
   "note": "validation question", "author": "MM", "date": "2026-12-21"}
]}
```

Actions: `add_topic`, `remove_topic`, `set_primary`, `add_subtopic`, `remove_subtopic`,
`set_status`, `set_applicability`, `add_template`, `remove_template`, `confirm`, `flag`.
Unmatched or invalid entries are listed in the report.

## Validation set (block 2)

`python scripts/build_validation_sample.py` writes `data/validation/validation_sample.xlsx`
(150 records, stratified, one third marked `test`). Annotate following `docs/annotation_guide.md`,
check the sheet with `python scripts/evaluate_validation.py --check-only`, then run
`python scripts/evaluate_validation.py --split dev`. Keep the `test` split for the final measure
only (`--split test`, once).
