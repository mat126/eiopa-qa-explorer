import pytest

from eiopa_qa.extract import Extractor


@pytest.fixture(scope="module")
def ex(cfg):
    return Extractor(cfg.extraction_rules, cfg.regulations["known_numbers"])


def run(ex, question="", background="", answer="", templates_official=()):
    return ex.extract({"question": question, "background": background, "answer": answer,
                       "templates_official": list(templates_official)})


def test_templates_levels_and_case(ex):
    r = run(ex, "In s.23.01.04 and SR.25.01.01, see S. 06.02 and FC.07.01")
    assert r["templates_detected"] == ["S.23.01", "SR.25.01", "S.06.02", "FC.07.01"]
    assert "S.23.01.04" in r["template_variants"] and "SR.25.01.01" in r["template_variants"]


def test_evidence_points_to_the_source_passage(ex):
    q = "Regarding cell C0050 in S.14.01 please specify"
    r = run(ex, q)
    ev = next(e for e in r["evidence"] if e["type"] == "template")
    assert ev["field"] == "question" and q[ev["start"]:ev["end"]] == "S.14.01"


def test_fields_are_extracted_separately(ex):
    r = run(ex, question="See S.06.02", answer="See S.08.01")
    fields = {e["value"]: e["field"] for e in r["evidence"] if e["type"] == "template"}
    assert fields == {"S.06.02": "question", "S.08.01": "answer"}


def test_explicit_cells_only(ex):
    r = run(ex, "In S.26.01 the cell R0600/C0020 and C0070/R0200; elsewhere R0010 and C0030.")
    assert r["cells_detected"] == ["S.26.01 R0600/C0020", "S.26.01 R0200/C0070"]
    # rows and columns are not combined into cells
    assert "R0010/C0030" not in " ".join(r["cells_detected"])
    assert set(r["rows_detected"]) == {"R0600", "R0200", "R0010"}


def test_ranges_are_not_cells(ex):
    r = run(ex, "Include C0010/R0010-R0120 and C0030/R0130-R0140; see C0010-C0020/R0370 and "
                "R0010/C0010 to R0340/C0030, but R0270 / C0020 is a cell.")
    assert r["cells_detected"] == ["R0270/C0020"]


def test_template_qualified_codes(ex):
    r = run(ex, "S.29.01.R0190 equals S.08.01.C0130; also S.04.05 R0020 C0020")
    assert "S.29.01 R0190" in r["template_codes"] and "S.08.01 C0130" in r["template_codes"]
    assert "S.04.05 R0020/C0020" in r["cells_detected"]


def test_template_too_far_is_not_attached(ex):
    r = run(ex, "S.02.01 " + "x" * 200 + " R0010/C0010")
    assert r["cells_detected"] == ["R0010/C0010"]


def test_articles(ex):
    r = run(ex, "Articles 83 and 84, Articles 209 to 215, Art. 35(1), Article 105a and Article 3(21)(a).")
    assert r["articles_detected"] == ["83", "84", "209-215", "35(1)", "105a", "3(21)(a)"]
    r = run(ex, "Article 35, 2015/35 applies")
    assert r["articles_detected"] == ["35"]


def test_regulations(ex):
    r = run(ex, "Commission Delegated Regulation (EU) 2015/35 and Directive 2009/138/EC; see 2023/894. Year 2019/2020.")
    assert r["regulations_detected"] == ["2015/35", "2009/138", "2023/894"]


def test_cited_qas(ex):
    r = run(ex, answer="answered in Q&A 2931 and Q&As 1788, 1869; see Q&A DORA030 and answered in 3553 - European")
    assert r["cited_qa_ids"] == ["2931", "1788", "1869", "DORA30", "3553"]
    assert run(ex, answer="the Q&A process")["cited_qa_ids"] == []


def test_validation_rules_and_taxonomy(ex):
    r = run(ex, "Rules BV1219-6, EV52-2, BV 398 and BV-12 under Taxonomy 2.8.0; paragraph 8.5.2 is not a version")
    assert r["validation_rules"] == ["BV1219-6", "EV52-2", "BV398", "BV12"]
    assert r["taxonomy_versions"] == ["2.8.0"]


def test_scope_and_frequency(ex):
    assert run(ex, "At group level, method 2 applies")["scope"] == "group"
    assert run(ex, "homogeneous risk groups for the best estimate")["scope"] is None
    assert run(ex, "a group of assets")["scope"] is None
    assert run(ex, "For solo undertakings")["scope"] == "individual"
    assert run(ex, "x", templates_official=["S.32.01"])["scope"] == "group"
    assert run(ex, "In the quarterly and annual submission")["frequency"] == ["quarterly", "annual"]


def test_fixture_dora_citations_resolved(sample):
    _, records, _ = sample
    by_key = {r["record_key"]: r for r in records}
    citing = [r for r in records if "DORA" in r["regulation_families"] and r["related_record_keys"]]
    for r in citing:
        for k in r["related_record_keys"]:
            assert k in by_key and k != r["record_key"]
