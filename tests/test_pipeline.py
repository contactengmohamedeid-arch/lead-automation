# python -m pytest tests/test_pipeline.py -v
from schemas.lead import (
    IncomingLead,
    ContactInfo,
    LeadSource,
    LeadScore,
)

from pipeline import process_lead
from crm.database import get_all_leads


def test_complete_pipeline(monkeypatch, tmp_path):

    db_path = str(tmp_path / "pipeline.db")

    # Replace the database path for this test
    monkeypatch.setattr(
        "pipeline.save_lead",
        lambda lead: save_to_test_db(lead, db_path),
    )
    monkeypatch.setattr(
    "pipeline.route_lead",
    lambda lead: {"action": "test_action"}
)

    # Replace the real LLM call with predictable test data.
    def fake_qualify_lead(lead):

        from schemas.lead import QualificationData

        return QualificationData(
            need="AI chatbot",
            budget=2000,
            budget_currency="USD",
            timeline="next month",
            is_decision_maker=True,
            company="Example Company",
            contact=lead.contact,
        )

    monkeypatch.setattr(
        "pipeline.qualify_lead",
        fake_qualify_lead,
    )

    incoming_lead = IncomingLead(
        source=LeadSource.WEBSITE,
        event_id="pipeline-test-001",
        message="I need an AI chatbot for my company.",
        contact=ContactInfo(
            name="Alex",
            email="alex@example.com",
        ),
    )

    result = process_lead(incoming_lead)

    assert result.scoring.score == LeadScore.HOT
    assert result.qualification.need == "AI chatbot"
    assert result.status.value == "Scored"
    assert result.id is not None


def save_to_test_db(lead, db_path):
    from crm.database import save_lead

    return save_lead(lead, db_path)