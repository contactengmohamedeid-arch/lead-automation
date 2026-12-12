
from schemas.lead import IncomingLead, ContactInfo, LeadSource


def normalize_instagram(payload: dict) -> IncomingLead:

    return IncomingLead(
        source=LeadSource.INSTAGRAM,
        message=payload["text"],
        contact=ContactInfo(
            name=payload.get("username"),
            email=payload.get("email"),
            phone=payload.get("phone"),
        ),
        event_id=payload["event_id"],
    )
