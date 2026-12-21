import pytest

from eiopa_qa.status import RegulationResolver, StatusDetector, answer_date_reliable, applicability


@pytest.fixture(scope="module")
def det(cfg):
    return StatusDetector(cfg.status_rules)


@pytest.mark.parametrize("text", [
    "This question has been rejected because it does not relate to the consistent and effective application.",
    "The question has been rejected as the issue it deals with is sufficiently clear from the instructions.",
    "Question is rejected because it is an institution-specific question requiring bespoke advice",
    "The answer to the question can be found in the regulatory texts, the question is therefore rejected.",
    "Against this background, your questions have been rejected as they are of general nature.",
    "This Q&A has been rejected because it is not a Q&A but a suggestion.",
])
def test_rejected(det, text):
    assert det.detect(text)["status_detected"] == "rejected"


def test_mention_of_another_rejected_qa_is_not_a_rejection(det):
    text = 'Should the status of Q&A 3548 be reconsidered? No. Q&A 3548 was marked "Rejected" because...'
    assert det.detect(text)["status_detected"] == "answered"


def test_partial_and_two_part_rejections(det):
    assert det.detect("The first question is rejected because it is addressed in Article 68. "
                      "On the second question: yes.")["status_detected"] == "partially_rejected"
    # rejected, but explained anyway: stays rejected (official status), flagged as explained
    r = det.detect("This question is rejected as per regulatory Q&As, however please find the answer below: ...")
    assert r["status_detected"] == "rejected" and r["rejected_with_explanation"] is True
    r = det.detect("The question has been rejected as the issue is addressed in the ITS. EIOPA confirms that zero "
                   "should be reported.")
    assert r["status_detected"] == "rejected" and r["rejected_with_explanation"] is True
    assert det.detect("This question has been rejected because it is unclear.")["rejected_with_explanation"] is False
    both = ("The question has been rejected because the provisions are clearly specified in article 6. "
            "The second question has been rejected as it requires bespoke advice.")
    assert det.detect(both)["status_detected"] == "rejected"
    also = ("The first part of the question has been rejected as it is already addressed in Article 2(3). "
            "Regarding the second part, this also has been rejected.")
    assert det.detect(also)["status_detected"] == "rejected"


def test_no_answer_and_reasons(det):
    assert det.detect("")["status_detected"] == "no_answer"
    r = det.detect("This question has been rejected because the matter falls within the scope of Q&A 099.")
    assert r["rejection_reasons"] == ["already_answered_qa"]
    r = det.detect("This question has been rejected because it seeks bespoke advice.")
    assert r["rejection_reasons"] == ["bespoke_advice"]
    r = det.detect("This question has been rejected because it is not sufficiently clear.")
    assert "unclear" in r["rejection_reasons"]


def test_regulation_resolution_and_applicability(cfg):
    res = RegulationResolver(cfg.regulations)
    refs, unknown = res.resolve_all([
        "(EU) No 2015/2450 - templates for the submission of information to the supervisory authorities",
        "Revised Guidelines on valuation of technical provisions", "Other", "Something new"])
    assert [r["id"] for r in refs] == ["R2015_2450", "GL_TP_REVISED", "OTHER"]
    assert unknown == ["Something new"]
    assert res.resolve("Guidelines on recognition and valuation of assets and liabilities other than technical "
                       "provisions")["id"] == "GL_VAL_AL"          # 'other than' does not match 'Other'
    assert applicability([refs[0]]) == "repealed"
    in_force = res.resolve("(EU) 2023/894 - ITS with regard to the templates")
    assert applicability([in_force]) == "in_force"
    assert applicability([refs[0], in_force]) == "mixed"
    assert applicability([]) == "to_verify"


def test_migration_dates(cfg):
    rule = cfg.settings["migration_2019"]
    assert answer_date_reliable("2016-05-02", "2019-10-15", rule) is False
    assert answer_date_reliable("2019-06-02", "2019-10-15", rule) is True
    assert answer_date_reliable("2016-05-02", "2020-01-15", rule) is True


def test_fixture_statuses(by_raw_id):
    assert by_raw_id("3654")[0]["status_detected"] == "answered"
    assert by_raw_id("3404")[0]["status_detected"] == "rejected"          # first and second question rejected
    assert by_raw_id("2339")[0]["status_detected"] == "rejected"
    assert by_raw_id("2339")[0]["rejected_with_explanation"] is True
