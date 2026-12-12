# python -m pytest tests/test_actions.py -v
from schemas.lead import (
    LeadRecord,
    LeadSource,
    ContactInfo,
    ScoringResult,
    LeadScore,
)

from actions.router import route_lead


def test_hot_lead_action(monkeypatch):
    monkeypatch.setattr(
        "actions.router.update_lead",
        lambda lead: True,
    )

    lead = LeadRecord(
        id="hot-001",
        source=LeadSource.WEBSITE,
        source_event_id="event-hot",
        original_message="I need an AI chatbot.",
        contact=ContactInfo(email="alex@example.com"),
        scoring=ScoringResult(
            score=LeadScore.HOT,
            reason="Strong buying intent.",
            confidence=0.9,
        ),
    )

    result = route_lead(lead)

    assert result["action"] == "consultation_booking"


def test_opt_out_priority(monkeypatch):
    
    monkeypatch.setattr(
        "actions.router.update_lead",
        lambda lead: True,
    )

    lead = LeadRecord(
        id="opt-001",
        source=LeadSource.WEBSITE,
        source_event_id="event-opt",
        original_message="I need an AI chatbot. Please unsubscribe me.",
        contact=ContactInfo(),
        scoring=ScoringResult(
            score=LeadScore.HOT,
            reason="Clear business need and budget",
            confidence=0.9,
            signals=["need", "budget"]
        )
    )

    result = route_lead(lead)

    assert result["action"] == "outreach_stopped"
    assert result["status"] == "Opted-out"


def test_low_confidence_handover(monkeypatch):
    
    monkeypatch.setattr(
        "actions.router.update_lead",
        lambda lead: True,
    )

    lead = LeadRecord(
        id="review-001",
        source=LeadSource.WEBSITE,
        source_event_id="event-review",
        original_message="I might be interested.",
        contact=ContactInfo(),
        scoring=ScoringResult(
            score=LeadScore.WARM,
            reason="Insufficient information",
            confidence=0.3,
            signals=[]
        )
    )
        

    result = route_lead(lead)

    assert result["action"] == "human_review"