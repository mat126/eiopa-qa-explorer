import json

from eiopa_qa.news import MAX_TITLE, news, write_news

META = {"regulations": {"R2023_894": {"short": "ITS 2023/894 (reporting)"}}, "snapshot": {"acquired_on": "2026-12-21"},
        "source": {"page_url": "https://www.eiopa.europa.eu/"},
        "history": [{"acquired_on": "2026-12-20", "changes": {"answer_modified": [{"record_key": "1"}, {"record_key": "gone"}]}}]}


def rec(key, day, status="answered", q="Short question"):
    return {"record_key": key, "qa_id_raw": key, "answered_on": day, "status_detected": status, "question": q,
            "regulation_ids": ["R2023_894"], "primary_topic": "reporting"}


DATA = {"meta": META, "records": [rec("1", "2020-01-01"), rec("2", "2026-12-18", q="word </script> " * 40), rec("3", "2026-12-19", "rejected")]}


def test_news():
    n = news(DATA)
    assert [(i["anchor"], i["type"], i["date"]) for i in n["items"]] == [
        ("#qa/1", "modified", "2026-12-20"), ("#qa/2", "new", "2026-12-18"), ("#qa/1", "new", "2020-01-01")]
    assert n["updated"] == "2026-12-21" and n["items"][0]["about"] == "ITS 2023/894 (reporting)"
    assert len(n["items"][1]["title"]) <= MAX_TITLE and n["items"][1]["title"].endswith("…")


def test_file(tmp_path):
    f = tmp_path / "qa_data.js"
    f.write_text("/* Generated */\nwindow.QA_DATA = " + json.dumps(DATA) + ";\n", encoding="utf-8")
    js = write_news(f).read_text(encoding="utf-8")
    assert js.startswith('(window.NOVITA = window.NOVITA || {})["eiopa_qa"] = {') and "</" not in js
