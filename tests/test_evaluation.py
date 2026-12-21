import pandas as pd

from eiopa_qa.evaluation import agreement, check_labels, cohen_kappa, evaluate_labels, wilson


def _rec(key, primary, secondary=(), templates=(), cells=(), status="answered", review=False):
    return {"record_key": key, "primary_topic": primary, "secondary_topics": list(secondary),
            "templates_detected": list(templates), "templates_official": [], "cells_detected": list(cells),
            "status_detected": status, "applicability": "in_force", "review_required": review,
            "classification_score": 0.9, "classification_method": ["template_field"],
            "regulation_families": ["Reporting ITS"]}


def _labels(rows):
    cols = ["record_key", "split", "strata", "primary_topic_true", "topics_true", "templates_true",
            "cells_true", "status_true", "applicability_true"]
    return pd.DataFrame([dict(zip(cols, r)) for r in rows])


def test_wilson():
    lo, hi = wilson(85, 100)
    assert 0.76 < lo < 0.78 and 0.90 < hi < 0.92
    assert wilson(0, 0) == (None, None)


def test_check_labels():
    macros = {"investments", "reporting"}
    ok = _labels([["a", "dev", "", "investments", "investments;reporting", "S.06.02", "S.06.02 R0010/C0020", "answered", None]])
    assert check_labels(ok, macros) == []
    bad = _labels([["a", "dev", "", "invest", "x", "S0602", "R10/C20", "maybe", "never"]])
    assert len(check_labels(bad, macros)) == 6
    empty = _labels([["a", "dev", "", None, None, None, None, None, None]])
    assert check_labels(empty, macros) == []


def test_evaluate_labels():
    records = [
        _rec("1", "investments", ["reporting"], ["S.06.02"], ["S.06.02 R0010/C0020"]),
        _rec("2", "scr", ["market_risk"], ["S.26.01", "S.02.01"], ["R0100/C0010"], status="rejected"),
        _rec("3", "reporting", [], [], [], review=True),
    ]
    labels = _labels([
        ["1", "dev", "", "investments", "investments;reporting", "S.06.02.01.01", "R0010/C0020", "answered", None],
        ["2", "dev", "", "market_risk", "market_risk;scr", "S.26.01", "-", "rejected", None],
        ["3", "test", "", "data_quality", None, "-", "-", "answered", None],
    ])
    res = evaluate_labels(records, labels, split="dev", parents={"market_risk": "scr"})
    assert res["records"] == 2
    assert res["templates"]["precision"]["value"] == 0.667 and res["templates"]["recall"]["value"] == 1.0
    assert res["cells"]["precision"]["value"] == 0.5 and res["cells"]["recall"]["value"] == 1.0
    assert res["primary_topic"]["accuracy"]["value"] == 0.5
    assert res["primary_topic"]["primary_in_true_topics"]["value"] == 1.0
    assert res["status"]["accuracy"]["value"] == 1.0
    assert res["confusion"] == [["market_risk", "scr", 1]]
    full = evaluate_labels(records, labels, parents={"market_risk": "scr"})
    # record 2: primary "scr" is among its true topics, so it does not count as wrong here
    assert full["review_flag"] == {"flagged": 1, "flagged_and_wrong": 1, "wrong_and_not_flagged": 0}


def test_ficod_templates_compared_on_two_levels():
    records = [_rec("1", "financial_conglomerates", [], ["FC.07.01"])]
    labels = _labels([["1", "dev", "", "financial_conglomerates", None, "FC.07", "-", None, None]])
    res = evaluate_labels(records, labels)
    assert res["templates"]["recall"]["value"] == 1.0


def test_agreement():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == 1.0
    a = _labels([["1", "dev", "", "investments", None, None, None, None, None],
                 ["2", "dev", "", "scr", None, None, None, None, None]])
    b = _labels([["1", "dev", "", "investments", None, None, None, None, None],
                 ["2", "dev", "", "market_risk", None, None, None, None, None]])
    res = agreement(a, b)
    assert res["n"] == 2 and res["raw_agreement"]["value"] == 0.5 and res["disagreements"] == [["2", "scr", "market_risk"]]
