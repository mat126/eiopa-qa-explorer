import json

import pandas as pd
import pytest

from eiopa_qa.compare import compare_snapshots, update_state
from eiopa_qa.normalize import SourceStructureError
from eiopa_qa.pipeline import run_pipeline
from eiopa_qa.validate import ValidationError


def _modified_copy(src, dst):
    """Second snapshot: one row removed, one answer changed, one whitespace-only change,
    one metadata change and one new Q&A."""
    df = pd.read_excel(src, dtype=object)
    removed_id = df.loc[0, "Question ID"]
    df = df.drop(index=0).reset_index(drop=True)
    df.loc[0, "EIOPA Answer"] = str(df.loc[0, "EIOPA Answer"]) + " EIOPA adds a clarification."
    df.loc[1, "Question"] = "  " + str(df.loc[1, "Question"]).replace(" ", "  ", 1) + "\n"
    df.loc[2, "QA Topic"] = "Own Funds (OF)"
    new = df.loc[3].copy()
    new["Question ID"] = 9999
    new["Question"] = "A brand new question on S.06.02"
    df = pd.concat([df, new.to_frame().T], ignore_index=True)
    df.to_excel(dst, index=False)
    return removed_id, df


def test_compare_basic():
    base = {"qa_id": 1, "question": "q", "background": "", "answer": "a", "content_hash": "c1",
            "metadata_hash": "m1", "regulation_reference": "x"}
    prev = [dict(base, record_key="1"), dict(base, record_key="2", qa_id=2, content_hash="c2")]
    curr = [dict(base, record_key="1", answer="a2", content_hash="c9"), dict(base, record_key="3", qa_id=3)]
    ch = compare_snapshots(prev, curr)
    assert ch["new"] == ["3"] and [x["record_key"] for x in ch["removed"]] == ["2"]
    assert ch["answer_modified"][0]["fields"] == ["answer"]
    assert ch["answer_modified"][0]["previous"]["answer"] == "a"


def test_rekeyed_record_is_matched_not_new():
    a = {"qa_id": 16, "question": "Question A", "background": "", "answer": "x", "content_hash": "c",
         "metadata_hash": "m"}
    prev = [dict(a, record_key="16")]
    curr = [dict(a, record_key="16-abc123")]                  # a new collision changed the key
    ch = compare_snapshots(prev, curr)
    assert ch["new"] == [] and ch["removed"] == [] and ch["rekeyed"] == [{"previous_key": "16", "record_key": "16-abc123"}]
    state = update_state({"16": {"first_seen": "2026-01-01", "record_version": 1}}, curr, ch, "2026-02-01")
    assert state["16-abc123"]["first_seen"] == "2026-01-01"


def test_end_to_end_two_snapshots(temp_repo, fixture_path, tmp_path):
    s1 = run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    assert s1["changes"] is None and s1["checks"]["passed"]
    n1 = s1["counts"]["records"]

    second = tmp_path / "second.xlsx"
    removed_id, _ = _modified_copy(fixture_path, second)
    s2 = run_pipeline(second, temp_repo, acquired_on="2026-12-08")
    c = s2["changes"]["counts"]
    assert c["new"] == 1 and c["removed"] == 1
    assert c["answer_modified"] == 1                    # the whitespace-only change is not reported
    assert c["metadata_modified"] == 1
    assert c["current"] == n1

    records = json.loads((temp_repo / "data/processed/qa_records.json").read_text(encoding="utf-8"))
    state = json.loads((temp_repo / "data/processed/state.json").read_text(encoding="utf-8"))
    mod = next(x["record_key"] for x in s2["changes"]["answer_modified"])
    assert state[mod]["record_version"] == 2 and state[mod]["last_modified"] == "2026-12-08"
    new = next(r for r in records if r["qa_id_raw"] == "9999")
    assert new["first_seen"] == "2026-12-08" and new["change_type"] == "new"
    removed_key = s2["changes"]["removed"][0]["record_key"]
    assert state[removed_key]["removed_on"] == "2026-12-08"            # history kept
    archive = json.loads((temp_repo / "data/history/removed_records.json").read_text(encoding="utf-8"))
    assert archive[0]["record_key"] == removed_key and archive[0]["answer"]
    runs = json.loads((temp_repo / "data/history/runs.json").read_text(encoding="utf-8"))
    assert len(runs) == 2 and runs[1]["changes_file"]
    assert len(list((temp_repo / "data/raw").glob("*.xlsx"))) == 2

    # the same snapshot again: no new run, same changes, same state
    s3 = run_pipeline(second, temp_repo, acquired_on="2026-12-09")
    assert s3["snapshot"]["already_present"]
    runs = json.loads((temp_repo / "data/history/runs.json").read_text(encoding="utf-8"))
    assert len(runs) == 2
    assert s3["changes"]["counts"] == s2["changes"]["counts"]
    assert json.loads((temp_repo / "data/processed/state.json").read_text(encoding="utf-8")) == state


def test_previous_snapshot_rebuilt_from_raw(temp_repo, fixture_path, tmp_path):
    """data/processed is not versioned: the comparison must work from data/raw alone."""
    run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    (temp_repo / "data/processed/qa_records.json").unlink()
    second = tmp_path / "second.xlsx"
    _modified_copy(fixture_path, second)
    s = run_pipeline(second, temp_repo, acquired_on="2026-12-08")
    c = s["changes"]["counts"]
    assert (c["new"], c["removed"], c["answer_modified"], c["metadata_modified"]) == (1, 1, 1, 1)


def test_overrides_survive_updates(temp_repo, fixture_path, tmp_path):
    run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    records = json.loads((temp_repo / "data/processed/qa_records.json").read_text(encoding="utf-8"))
    key = records[5]["record_key"]
    (temp_repo / "data/overrides/overrides.json").write_text(json.dumps(
        {"overrides": [{"record_key": key, "action": "set_primary", "value": "governance"}]}), encoding="utf-8")
    second = tmp_path / "second.xlsx"
    _modified_copy(fixture_path, second)
    s = run_pipeline(second, temp_repo, acquired_on="2026-12-08")
    records = json.loads((temp_repo / "data/processed/qa_records.json").read_text(encoding="utf-8"))
    r = next(x for x in records if x["record_key"] == key)
    assert r["primary_topic"] == "governance" and s["overrides"]["applied"] == 1


def test_changed_structure_blocks_the_run(temp_repo, tmp_path):
    bad = tmp_path / "bad.xlsx"
    pd.DataFrame({"Question ID": [1], "Question": ["x"]}).to_excel(bad, index=False)
    with pytest.raises(SourceStructureError):
        run_pipeline(bad, temp_repo, acquired_on="2026-12-01")
    assert not (temp_repo / "data/processed/qa_records.json").exists()


def test_failed_check_exports_nothing(temp_repo, fixture_path, monkeypatch):
    import eiopa_qa.pipeline as pl

    def broken(raw_df, records):
        return {"passed": False, "checks": [{"check": "x", "passed": False, "critical": True, "detail": "forced"}]}
    monkeypatch.setattr(pl, "run_checks", broken)
    with pytest.raises(ValidationError):
        run_pipeline(fixture_path, temp_repo, acquired_on="2026-12-01")
    assert not (temp_repo / "data/processed").exists()
    assert not (temp_repo / "web").exists()
