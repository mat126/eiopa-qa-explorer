from eiopa_qa.ids import assign_record_keys, build_id_index, parse_question_id


def test_integer_id():
    p = parse_question_id(3681)
    assert p["qa_id"] == 3681 and p["qa_id_raw"] == "3681" and p["qa_id_secondary"] == []


def test_float_id_from_excel():
    assert parse_question_id(3681.0)["qa_id"] == 3681


def test_dora_formats():
    assert parse_question_id("3633 - DORA 301")["qa_id_secondary"] == ["DORA301"]
    assert parse_question_id("3633 - DORA 301")["qa_id"] == 3633
    assert parse_question_id("3506 - DORA287")["qa_id_secondary"] == ["DORA287"]
    p = parse_question_id("Dora 262 - 3419")
    assert p["qa_id"] == 3419 and p["qa_id_secondary"] == ["DORA262"]
    assert parse_question_id("DORA030 - 2999")["qa_id_secondary"] == ["DORA30"]


def test_id_with_official_title():
    p = parse_question_id("1760 - Scope of the IDD in relation to captives and reinsurance undertakings")
    assert p["qa_id"] == 1760
    assert p["qa_title_official"].startswith("Scope of the IDD")


def test_title_with_numbers_and_aliases():
    p = parse_question_id("2931 - NACE 2.1")
    assert p["qa_id"] == 2931 and p["qa_title_official"] == "NACE 2.1"
    p = parse_question_id("1 - 2 - 3 - Definition of customer")
    assert p["qa_id"] == 1 and p["qa_id_aliases"] == [2, 3]


def _rec(raw, question, h):
    r = parse_question_id(raw)
    r.update(question=question, source_hash=h)
    return r


def test_collisions_and_duplicates_get_distinct_stable_keys():
    recs = [_rec(16, "Question A", "h1"), _rec(16, "Question B", "h2"), _rec(17, "Same", "h3"),
            _rec(17, "Same", "h3"), _rec(18, "Unique", "h4")]
    assign_record_keys(recs)
    keys = [r["record_key"] for r in recs]
    assert len(set(keys)) == len(keys)
    assert keys[4] == "18"                                   # unique ID -> plain key
    assert keys[0].startswith("16-") and keys[1].startswith("16-")
    assert keys[3] == keys[2] + "-2"                         # exact duplicate numbered
    assert recs[0]["id_collision"] and not recs[4]["id_collision"]
    assert recs[2]["exact_duplicate"] and not recs[0]["exact_duplicate"]
    # same input -> same keys (stable across runs)
    again = [_rec(16, "Question A", "h1"), _rec(16, "Question B", "h2")]
    assign_record_keys(again)
    assert again[0]["record_key"] == keys[0]


def test_id_index_includes_secondary_ids():
    recs = [_rec("3633 - DORA 301", "q", "a")]
    assign_record_keys(recs)
    idx = build_id_index(recs)
    assert idx["3633"] == idx["DORA301"] == ["3633"]


def test_fixture_collisions(by_raw_id):
    pair = by_raw_id("16")
    assert len(pair) == 2 and pair[0]["record_key"] != pair[1]["record_key"]
    dup = by_raw_id("1428")
    assert all(r["id_collision"] for r in dup)
