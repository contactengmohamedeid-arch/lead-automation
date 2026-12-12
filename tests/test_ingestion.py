
from ingestion.instagram import normalize_instagram
from ingestion.website import normalize_website

from schemas.lead import LeadSource


def test_instagram_normalization():

    payload = {
        "username": "ahmed123",
        "text": "I need an AI chatbot",
        "email": "ahmed@gmail.com",
        "event_id": "ig_001",
    }

    lead = normalize_instagram(payload)

    assert lead.source == LeadSource.INSTAGRAM
    assert lead.contact.name == "ahmed123"
    assert lead.contact.email == "ahmed@gmail.com"
    assert lead.message == "I need an AI chatbot"


def test_website_normalization():

    payload = {
        "full_name": "Ahmed",
        "email_address": "ahmed@gmail.com",
        "message": "I need an AI chatbot",
        "submission_id": "web_001",
    }

    lead = normalize_website(payload)

    assert lead.source == LeadSource.WEBSITE
    assert lead.contact.name == "Ahmed"
    assert lead.contact.email == "ahmed@gmail.com"
    assert lead.message == "I need an AI chatbot"
