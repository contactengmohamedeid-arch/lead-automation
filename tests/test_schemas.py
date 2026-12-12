
# python -m pytest tests/test_schemas.py -v
import pytest

from pydantic import ValidationError

from schemas.lead import (
    LeadSource,
    LeadScore,
    LeadStatus,
    IncomingLead,
    QualificationData,
    ScoringResult,
    LeadRecord,
)


def test_incoming_lead():
    lead = IncomingLead(
        source="instagram",
        message="I need an AI chatbot",
        event_id="event_001",
    )

    assert lead.source == LeadSource.INSTAGRAM
    assert lead.message == "I need an AI chatbot"


def test_optional_qualification_fields():
    qualification = QualificationData(
        need="AI chatbot"
    )

    assert qualification.budget is None
    assert qualification.is_decision_maker is None


def test_invalid_confidence():
    with pytest.raises(ValidationError):
        ScoringResult(
            score="Hot",
            reason="Good potential",
            confidence=1.5,
        )


def test_invalid_score():
    with pytest.raises(ValidationError):
        ScoringResult(
            score="Very Hot",
            reason="Good potential",
            confidence=0.9,
        )


def test_lead_record_defaults():
    lead = LeadRecord(
        id="lead_001",
        source="website",
        source_event_id="event_001",
        original_message="Need an AI solution",
        contact={},
    )

    assert lead.status == LeadStatus.NEW
    assert lead.scoring is None
    assert lead.activity_history == []
