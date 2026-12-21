import pytest

from eiopa_qa.classify import Classifier, _is_acronym
from eiopa_qa.config import load_config
from eiopa_qa.extract import Extractor
from eiopa_qa.overrides import apply_overrides
from eiopa_qa.status import RegulationResolver


@pytest.fixture(scope="module")
def tools(cfg):
    return (Classifier(cfg), Extractor(cfg.extraction_rules, cfg.regulations["known_numbers"]),
            RegulationResolver(cfg.regulations))


def classify(tools, *, question="", answer="", regs=(), topics=(), templates=(), articles=(), use_official=True):
    clf, ex, res = tools
    rec = {"question": question, "background": "", "answer": answer, "qa_topics": list(topics),
           "templates_official": list(templates), "articles_official": list(articles)}
    refs, _ = res.resolve_all(list(regs))
    return clf.classify(rec, ex.extract(rec), refs, use_official=use_official)


DR = "(EU) No 2015/35 - supplementing Dir 2009/138/EC - taking up & pursuit of the business of Insurance and Reinsurance (SII)"
ITS = "(EU) 2023/894 - ITS with regard to the templates for the submission of information necessary for supervision"


def test_configuration_is_consistent():
    assert load_config().check() == []


def test_template_gives_the_specific_topic(tools):
    c = classify(tools, question="How to report CIUs in S.06.02?", regs=[ITS], templates=["S.06.02"])
    assert c["primary_topic"] == "investments"
    assert "reporting" in c["secondary_topics"]                  # generic topic kept as secondary
    assert "template_field" in c["classification_method"]
    assert c["pillar"] == "Pillar III"                           # from the reporting ITS


def test_generic_official_topic_is_not_primary(tools):
    c = classify(tools, question="Question on S.23.01", regs=[ITS], topics=["Reporting Templates"], templates=["S.23.01"])
    assert c["primary_topic"] == "own_funds"


def test_article_mapping_and_hierarchy(tools):
    c = classify(tools, question="Treatment of a fund under Article 169?", regs=[DR], articles=["169"])
    assert c["primary_topic"] == "market_risk"
    assert "scr" in c["secondary_topics"] and "scr" in c["implied_topics"]
    assert "Equity" in c["subtopics"]
    c = classify(tools, question="x", regs=[DR], articles=["199(1)"])
    assert c["primary_topic"] == "counterparty_risk"


def test_articles_ignored_when_act_is_ambiguous(tools):
    dir_ = "(EU) No 2009/138 - Solvency II Directive (Insurance and Reinsurance)"
    c = classify(tools, question="x", regs=[DR, dir_], articles=["169"])
    assert "market_risk" not in c["topic_scores"]


def test_validation_rules_give_data_quality(tools):
    c = classify(tools, question="Validation BV1243 fails for S.08.01", regs=[ITS], templates=["S.08.01"])
    assert "data_quality" in [c["primary_topic"]] + c["secondary_topics"]


def test_no_evidence_is_flagged_not_forced(tools):
    c = classify(tools, question="General question with nothing specific")
    assert c["primary_topic"] == "other" and c["review_required"]


def test_keywords_alone_are_flagged_for_review(tools):
    c = classify(tools, question="What about the risk margin?")
    assert c["primary_topic"] == "technical_provisions" and c["review_required"]


def test_acronyms_are_case_sensitive():
    assert _is_acronym("SCR") and _is_acronym("CIUs?") and _is_acronym("BV\\d{2,4}")
    assert not _is_acronym("best estimate") and not _is_acronym("LoBs?")


def test_acronym_does_not_match_lowercase_word(tools):
    c = classify(tools, question="the va-et-vient and ma words")      # 'VA', 'MA' acronyms only uppercase
    assert "risk_free_rates" not in c["topic_scores"]


def test_held_out_classification_without_official_topic(tools):
    c = classify(tools, question="Lapse risk shock", regs=[DR], topics=["Solvency Capital Requirement (SCR)"],
                 articles=["142"], use_official=False)
    assert "official_topic" not in c["classification_method"]
    assert c["primary_topic"] == "underwriting_risk"


def test_overrides(sample, cfg):
    _, records, _ = sample
    recs = [dict(r, secondary_topics=list(r["secondary_topics"]), subtopics=list(r["subtopics"]),
                 classification_method=list(r["classification_method"])) for r in records]
    key = recs[0]["record_key"]
    ov = [{"record_key": key, "action": "set_primary", "value": "governance", "note": "test"},
          {"record_key": key, "action": "add_topic", "value": "mcr"},
          {"record_key": "does-not-exist", "action": "confirm"},
          {"qa_id": 16, "action": "confirm"},
          {"record_key": key, "action": "add_topic", "value": "not_a_topic"}]
    rep = apply_overrides(recs, ov, set(cfg.macros))
    r = next(x for x in recs if x["record_key"] == key)
    assert r["primary_topic"] == "governance" and "mcr" in r["secondary_topics"]
    assert "manual" in r["classification_method"] and r["review_required"] is False
    assert rep["applied"] == 2 and len(rep["unmatched"]) == 1 and len(rep["ambiguous"]) == 1 and len(rep["invalid"]) == 1


DORA = "(EU) 2022/2554 - Digital Operational Resilience Act (DORA)"


def test_validation_question_has_data_quality_as_primary(tools):
    c = classify(tools, question="Validation BV1243 fails for S.08.01 when no LEI is available", regs=[ITS],
                 templates=["S.08.01"])
    assert c["primary_topic"] == "data_quality" and "investments" in c["secondary_topics"]
    # 'validation' without any rule code (e.g. internal model validation) does not fire
    c = classify(tools, question="Validation of the internal model under Article 241", regs=[DR], articles=["241"])
    assert c["primary_topic"] == "scr"


def test_module_preferred_to_official_scr(tools):
    c = classify(tools, question="Equity treatment of a fund", regs=[DR], topics=["Solvency Capital Requirement (SCR)"],
                 articles=["168"])
    assert c["primary_topic"] == "market_risk" and "scr" in c["secondary_topics"]


def test_precedence_does_not_apply_to_other_frameworks(tools):
    c = classify(tools, question="Is a joint audit at group level allowed for an ICT provider?", regs=[DORA])
    assert c["primary_topic"] == "dora"


def test_group_and_reporting_precedence(tools):
    c = classify(tools, question="Own funds at group level: is R0060 included?", regs=[ITS], templates=["S.23.01"])
    assert c["primary_topic"] == "group_solvency"
    c = classify(tools, question="Captives are exempted from reporting this template?", regs=[ITS], templates=["S.02.02"])
    assert c["primary_topic"] == "reporting"
    c = classify(tools, question="Market risk concentrations sub-module for a single name", regs=[DR], articles=["182"])
    assert c["primary_topic"] == "market_risk"


def test_generic_topic_from_regulation_only_is_flagged(tools):
    c = classify(tools, question="Should the best estimate and the risk margin include unit-linked contracts?", regs=[ITS])
    assert c["primary_topic"] == "technical_provisions" and c["review_required"]
    c = classify(tools, question="What should be reported here?", regs=[ITS])
    assert c["primary_topic"] == "reporting" and c["review_required"]
