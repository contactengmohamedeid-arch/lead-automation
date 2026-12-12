from datetime import datetime, timezone

from schemas.lead import LeadRecord, LeadStatus, ActivityEvent
from crm.database import update_lead


OPT_OUT_TERMS = [
    "unsubscribe",
    "stop contacting me",
    "don't contact me",
    "do not contact me",
    "remove me",
]

HUMAN_TERMS = [
    "speak to a human",
    "talk to a human",
    "speak to a person",
    "human representative",
    "real person",
]

SENSITIVE_TERMS = [
    "legal action",
    "lawsuit",
    "complaint",
    "fraud",
    "harassment",
    "abuse",
    "harassing",
]


def contains_any(message: str, terms: list[str]) -> bool:
    message = message.lower()
    return any(term in message for term in terms)


def route_lead(lead: LeadRecord) -> dict:
    """
    Select and execute a simulated business action.
    """

    message = lead.original_message

    score = lead.scoring.score
    confidence = lead.scoring.confidence

    # 1. Opt-out requests have the highest priority.
    if contains_any(message, OPT_OUT_TERMS):
        action = "outreach_stopped"
        description = "Customer requested no further contact."
        lead.status = LeadStatus.OPTED_OUT

    # 2. Human requests and sensitive messages.
    elif (contains_any( message, HUMAN_TERMS ) or contains_any( message, SENSITIVE_TERMS )):
        action = "human_handover"
        description = "Message requires human attention."
        lead.status = LeadStatus.HANDED_OVER

    # 3. Low-confidence qualification.
    elif confidence < 0.5:
        action = "human_review"
        description = "Insufficient qualification information."
        lead.status = LeadStatus.HANDED_OVER

    # 4. Hot leads.
    elif score.value == "Hot":
        action = "consultation_booking"
        description = (
            "Hot lead: simulated consultation booking conversation."
        )
        lead.status = LeadStatus.FOLLOW_UP_SENT

    # 5. Warm leads.
    elif score.value == "Warm":
        action = "warm_follow_up"
        description = ("Warm lead: simulated personalized follow-up.")
        lead.status = LeadStatus.FOLLOW_UP_SENT 

    # 6. Cold leads.
    else:
        action = "nurture_parked"
        description = "Cold lead: parked for future nurturing."
        lead.status = LeadStatus.SCORED

    # Record the decision in the activity history.
    lead.activity_history.append(
        ActivityEvent(
            event_type=action,
            description=description,
        )
    )

    lead.updated_at = datetime.now(timezone.utc)

    # Persist the updated CRM record.
    updated = update_lead(lead)

    if not updated:
        raise ValueError(f"Could not update lead {lead.id}")

    return {
        "lead_id": lead.id,
        "action": action,
        "status": lead.status.value,
        "description": description,
    }