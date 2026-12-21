"""Checks on the full archive snapshot stored in data/raw (skipped if absent)."""
import json
from pathlib import Path

import pytest

from eiopa_qa.normalize import read_source
from eiopa_qa.pipeline import process_records
from eiopa_qa.validate import run_checks

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def full(cfg):
    manifest = REPO / "data" / "raw" / "manifest.json"
    if not manifest.exists():
        pytest.skip("no snapshot in data/raw")
    snap = json.loads(manifest.read_text())["snapshots"][0]
    df, _ = read_source(REPO / "data" / "raw" / snap["file"], cfg.settings["source"]["expected_columns"])
    records, _ = process_records(df, cfg)
    return df, records


def test_all_records_and_texts_preserved(full):
    df, records = full
    res = run_checks(df, records)
    assert res["passed"], [c for c in res["checks"] if not c["passed"]]
    assert len(records) == len(df)


def test_every_regulation_and_topic_is_mapped(full):
    _, records = full
    assert not {u for r in records for u in r["regulations_unknown"]}
    assert not {u for r in records for u in r["qa_topics_unknown"]}
    assert not {u for r in records for u in r["templates_official_invalid"]}


def test_known_facts_of_the_first_snapshot(full):
    df, records = full
    if len(df) != 2812:
        pytest.skip("first snapshot facts")
    assert sum(not r["qa_topic"] for r in records) == 1276
    assert sum(r["id_collision"] for r in records) == 36
    assert sum(r["status_detected"] in ("rejected", "partially_rejected") for r in records) == 381
    assert sum("rejected" in r["answer"].lower() for r in records) == 384     # 3 mentions are not rejections
