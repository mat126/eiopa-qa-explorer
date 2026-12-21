import pandas as pd
import pytest

from eiopa_qa.normalize import (SourceStructureError, comparable, normalize_text, parse_article_field,
                                parse_template_field, read_source, split_regulations, split_topics)
from eiopa_qa.validate import run_checks


def test_normalize_whitespace_only():
    raw = "Line\u00a0one\u200b \r\n\r\n\r\n  line\ttwo  "
    assert normalize_text(raw) == "Line one\n\nline two"
    assert comparable("a\n\n b") == "a b"


def test_xbrl_fragments_are_kept_as_text():
    s = '<xbrli:context id="c">\u00a0\u00a0<xbrli:entity>'
    assert normalize_text(s) == '<xbrli:context id="c"> <xbrli:entity>'


def test_missing_values():
    assert normalize_text(None) == "" and normalize_text(float("nan")) == ""


def test_split_regulations(cfg):
    v = ("(EU) No 2015/35 - supplementing Dir 2009/138/EC - taking up & pursuit of the business of "
         "Insurance and Reinsurance (SII), (EU) No 2009/138 - Solvency II Directive (Insurance and Reinsurance)")
    parts = split_regulations(v, cfg.regulations["split_pattern"])
    assert len(parts) == 2 and parts[1].startswith("(EU) No 2009/138")
    # commas inside a name do not split it
    v2 = "Guidelines on treatment of related undertakings, including participations"
    assert split_regulations(v2, cfg.regulations["split_pattern"]) == [v2]


def test_split_topics_with_commas_in_names(cfg):
    known = list(cfg.topic_mapping["topics"])
    v = ("IBIPs - Inducements - fees, commissions non-monetary benefits paid by third parties "
         "(Art. 29 para. 2 IDD), Cross-selling (Art. 24 IDD)")
    topics, unknown = split_topics(v, known)
    assert len(topics) == 2 and not unknown
    topics, unknown = split_topics("Reporting Templates, Brand new topic", known)
    assert topics == ["Reporting Templates"] and unknown == ["Brand new topic"]


def test_article_field():
    assert parse_article_field(35) == ["35"]
    assert parse_article_field(35.0) == ["35"]
    assert parse_article_field("83(4), 209 to 215, 116(5)(6); 117(3)") == ["83(4)", "209-215", "116(5)(6)", "117(3)"]
    assert parse_article_field(float("nan")) == []


def test_template_field(cfg):
    codes, bad = parse_template_field("S.06.02, SE.06.02, FC.01", cfg.extraction_rules["template_field_item"])
    assert codes == ["S.06.02", "SE.06.02", "FC.01"] and bad == []
    codes, bad = parse_template_field("S.06.02, see LOG", cfg.extraction_rules["template_field_item"])
    assert bad == ["SEELOG"]


def test_missing_column_stops(tmp_path, cfg):
    p = tmp_path / "bad.xlsx"
    pd.DataFrame({"Question ID": [1], "Question": ["x"]}).to_excel(p, index=False)
    with pytest.raises(SourceStructureError):
        read_source(p, cfg.settings["source"]["expected_columns"])


def test_conservation_checks_pass_on_fixture(sample):
    df, records, _ = sample
    res = run_checks(df, records)
    critical = [c for c in res["checks"] if c["critical"]]
    assert all(c["passed"] for c in critical), critical


def test_conservation_check_detects_lost_text(sample):
    df, records, _ = sample
    broken = [dict(r) for r in records]
    broken[0]["answer"] = broken[0]["answer"][:-5]
    res = run_checks(df, broken)
    assert not res["passed"]
