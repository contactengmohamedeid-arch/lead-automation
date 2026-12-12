# python -m pytest tests/test_crm.py -v 
from schemas.lead import (
    LeadRecord,
    LeadSource,
    ContactInfo,
)

from crm.database import (
    initialize_db,
    save_lead,
    get_lead,
    get_all_leads,
)


def create_test_lead():
    return LeadRecord(
        id="lead-001",
        source=LeadSource.WEBSITE,
        source_event_id="event-001",
        original_message="I need an AI chatbot.",
        contact=ContactInfo(
            name="Alex",
            email="alex@example.com",
        ),
    )


def test_save_and_retrieve_lead(tmp_path):
    db_path = str(tmp_path / "test.db")

    lead = create_test_lead()

    initialize_db(db_path)

    saved = save_lead(lead, db_path)
    retrieved = get_lead(lead.id, db_path)

    assert saved is True
    assert retrieved is not None
    assert retrieved.id == lead.id
    assert retrieved.contact.email == "alex@example.com"


def test_duplicate_event_is_not_saved(tmp_path):
    db_path = str(tmp_path / "test.db")

    lead = create_test_lead()

    first_save = save_lead(lead, db_path)
    second_save = save_lead(lead, db_path)

    assert first_save is True
    assert second_save is False


def test_get_all_leads(tmp_path):
    db_path = str(tmp_path / "test.db")

    lead = create_test_lead()

    save_lead(lead, db_path)

    leads = get_all_leads(db_path)

    assert len(leads) == 1
    assert leads[0].id == lead.id

def test_cross_channel_duplicate(tmp_path):
    db_path = str(tmp_path / "test.db")

    # First lead comes from Instagram
    first_lead = LeadRecord(
        id="lead-001",
        source=LeadSource.INSTAGRAM,
        source_event_id="instagram-001",
        original_message="I need an AI chatbot.",
        contact=ContactInfo(
            name="Alex",
            email="alex@example.com",
        ),
    )

    # Same person contacts us through the website
    second_lead = LeadRecord(
        id="lead-002",
        source=LeadSource.WEBSITE,
        source_event_id="website-001",
        original_message="I am interested in an AI chatbot.",
        contact=ContactInfo(
            name="Alex",
            email="Alex@Example.com",
        ),
    )

    first_save = save_lead(first_lead, db_path)
    second_save = save_lead(second_lead, db_path)

    assert first_save is True
    assert second_save is False

    leads = get_all_leads(db_path)
    assert len(leads) == 1