# Update process

## Automatic update (GitHub Actions)

`.github/workflows/update.yml` runs on weekday mornings (06:17 UTC) and can be started by hand
from Actions -> Update from EIOPA -> Run workflow (tick *force* to download in any case). It:

1. checks the export headers (`check_source`) and downloads the file only if ETag or
   Last-Modified changed (an equal size alone is not enough);
2. runs the pipeline, which ignores a file with the same Q&As;
3. for a new snapshot only: runs the tests, commits `data/`, `reports/` and `web/` as
   `github-actions[bot]`, and publishes the web app with `pages.yml`.

Requests answered with HTTP 429 or 503 are retried after the wait the server asks for
(`Retry-After`, at most 2 minutes, 3 attempts). If the site still refuses (or answers 403), the
run fails and changes nothing: GitHub's servers share addresses, and the EIOPA site may limit
them. The failure is deliberate, so that the email from GitHub says the data was not updated
(from 25 to 30 December 2026 every scheduled run at 07:17 was refused, while a run started by
hand on 30 December at 08:31 went through). In that case, first run the workflow again by hand
(Actions → Update from EIOPA → Run workflow); if it is refused again, use the incoming folder
(below).

Any other failed check, download or pipeline run makes the workflow fail, and GitHub sends an
email to the repository owner. Nothing is committed in that case.

### File downloaded by hand (`data/incoming/`)

Put the downloaded export in `data/incoming/` (one `.xlsx`, any name) and push it, or upload it
on GitHub with *Add file -> Upload files*. The workflow starts on that push, runs the pipeline
and the tests on the file, and commits the new snapshot (the file moves to `data/raw/`); a file
with no new Q&As is removed. No Python or Git is needed on the computer that downloads the file.

In a public repository GitHub disables scheduled workflows after 60 days without activity: if
nothing has been committed for 45 days, the workflow commits the source check to keep the
schedule active. If it is disabled anyway, enable it again from the Actions tab.

The same steps can be run by hand: `python scripts/update_from_source.py` (add `--force` to
download even if the headers look unchanged).

## GitHub Pages

`.github/workflows/pages.yml` publishes `web/` when it changes on `main`, by hand, and after an
automatic update. To enable it: Settings -> Pages -> Source: GitHub Actions. To take the site
down: Settings -> Pages -> Unpublish site, and delete the workflow. The page asks search engines
not to index it (`noindex`) while publication is being decided.

## Publishing to a shared folder

`scripts/publish_local.ps1` publishes the web app to a folder (for example a network share), with
the page at the top level and the app files in a subfolder:

    <Destination>\
        EIOPA QA Explorer.html      the page to open
        Risorse\eiopa-qa-explorer\ css, js, assets, published.json

It runs `git pull` (fast-forward only), copies `web/` through a temporary folder so that nobody
opens a half-copied version, and writes the page with its relative paths pointing to the
subfolder. If the commit is the one already published, it does nothing (`-Force` to publish
anyway, `-NoPull` to skip the pull). It works with Windows PowerShell 5.1 and PowerShell 7:

    powershell -NoProfile -ExecutionPolicy Bypass -File scripts\publish_local.ps1 `
        -Destination "\\server\share\folder" -Tool eiopa-qa-explorer -Page "EIOPA QA Explorer.html"

Keep the command with the real destination in a local launcher named `*.local.cmd`: these files
are excluded from Git, so internal paths stay out of the public repository.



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

Before a manual run, pull the commits made by the automatic update (`git pull`).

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
