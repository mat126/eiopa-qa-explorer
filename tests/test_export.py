import json

import pandas as pd

from eiopa_qa.pipeline import run_pipeline
from eiopa_qa.sampling import build_sample


def _load_web_data(path):
    text = path.read_text(encoding="utf-8")
    start = text.index("window.QA_DATA = ") + len("window.QA_DATA = ")
    return text, json.loads(text[start:].rstrip().rstrip(";"))


def test_outputs(temp_repo, fixture_path):
    s = run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    out = s["outputs"]
    records = json.loads(open(out["json"], encoding="utf-8").read())
    assert len(records) == s["counts"]["records"]

    # parquet keeps lists, excel joins them
    pq = pd.read_parquet(out["parquet"])
    assert len(pq) == len(records) and list(pq.loc[0, "regulations"]) == records[0]["regulations"]
    xl = pd.read_excel(out["excel"], dtype=object)
    assert isinstance(xl.loc[0, "regulations"], str)

    text, data = _load_web_data(temp_repo / "web/assets/data/qa_data.js")
    assert "</" not in text                       # safe inside a <script> despite the XBRL examples
    assert len(data["records"]) == len(records)
    assert data["meta"]["source"]["attribution"].startswith("Source: EIOPA")
    assert len(data["meta"]["disclaimers"]) == 3
    xbrl = next(r for r in data["records"] if "xbrli" in r.get("answer", ""))
    assert "</xbrli:" in xbrl["answer"]           # the escaping is undone by the JSON parser
    for r in data["records"]:
        for ev in r["evidence"]:
            typ, value, field, start, end = ev
            text_field = {"q": "question", "b": "background", "a": "answer"}[field]
            assert 0 <= start < end <= len(r[text_field])

    report = open(out["report"], encoding="utf-8").read()
    assert "## Checks" in report and "| yes | FAIL |" not in report


def test_validation_sample(sample):
    _, records, _ = sample
    df = build_sample(records, size=20, per_stratum=3, seed=1)
    assert df["record_key"].is_unique
    assert set(df["split"]) == {"dev", "test"}
    assert df["primary_topic_true"].isna().all()            # no prediction shown to the annotator
    again = build_sample(records, size=20, per_stratum=3, seed=1)
    assert df["record_key"].tolist() == again["record_key"].tolist()
