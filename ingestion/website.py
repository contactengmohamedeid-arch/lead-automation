
from schemas.lead import IncomingLead, ContactInfo, LeadSource


def normalize_website(payload: dict) -> IncomingLead:

    return IncomingLead(
        source=LeadSource.WEBSITE,
        message=payload["message"],
        contact=ContactInfo(
            name=payload.get("full_name"),
            email=payload.get("email_address"),
            phone=payload.get("phone_number"),
        ),
        event_id=payload["submission_id"],
    )
