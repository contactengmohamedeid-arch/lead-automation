# python -m pytest tests/test_scoring.py -v
from schemas.lead import QualificationData, ContactInfo, LeadScore
from scoring.engine import score_lead


def test_hot_lead():
    qualification = QualificationData(
        need="AI chatbot",
        budget=2000,
        timeline="next month",
        is_decision_maker=True,
        company=None,
    )

    contact = ContactInfo(
        name="Alex",
        email="alex@example.com",
    )

    result = score_lead(qualification, contact)

    assert result.score == LeadScore.HOT
    assert result.confidence == 5 / 6


def test_warm_lead():
    qualification = QualificationData(
        need="Website development",
        budget=None,
        timeline="within six months",
        is_decision_maker=True,
        company="Example Company",
    )

    contact = ContactInfo(
        email="alex@example.com",
    )

    result = score_lead(qualification, contact)

    assert result.score == LeadScore.WARM


def test_cold_lead():
    qualification = QualificationData(
        need=None,
        budget=None,
        timeline=None,
        is_decision_maker=None,
        company=None,
    )

    contact = ContactInfo()

    result = score_lead(qualification, contact)

    assert result.score == LeadScore.COLD
    assert result.confidence == 0


def test_missing_information_does_not_crash():
    qualification = QualificationData()

    contact = ContactInfo()

    result = score_lead(qualification, contact)

    assert isinstance(result, type(score_lead(
        QualificationData(),
        ContactInfo(),
    )))
    assert 0 <= result.confidence <= 1
