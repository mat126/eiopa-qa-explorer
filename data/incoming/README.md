# Incoming export

Use this folder when the automatic download from EIOPA is refused.

1. Download `eiopa-qa.xlsx` from the EIOPA Q&A page (any file name is fine).
2. Put it here, one file at a time: with Git (`git add`, `commit`, `push`) or on GitHub with
   *Add file -> Upload files* while this folder is open.
3. The *Update from EIOPA* workflow runs the pipeline and the tests on it, commits the new
   snapshot (the file moves to `data/raw/`) and publishes the web app. If the file has no new
   Q&As, it is simply removed.
