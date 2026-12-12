"""
pipeline orchestration : the orchestrator controls the workflow, but each component remains responsible for its own job.

"""

import uuid

from schemas.lead import (
    IncomingLead,
    LeadRecord,
    ActivityEvent,
    LeadStatus,
)

from agents.qualifier import qualify_lead
from crm.database import save_lead
from scoring.engine import score_lead
from crm.error_queue import save_failed_lead
from actions.router import route_lead

class DuplicateLeadError(Exception):
    pass


def process_lead(incoming_lead: IncomingLead) -> LeadRecord:
    """
    Process one incoming lead through the complete pipeline.

    Steps:
    1. Generate a unique internal lead ID.
    2. Qualify the lead using the LLM.
    3. Score the lead using Python rules.
    4. Create the final CRM record.
    5. Save the record in SQLite.
    6. Route the lead to the appropriate action.
    """

    lead_id = str(uuid.uuid4())

    stage = "qualification"
    lead_record = None
    saved = False

    try:

        # 1. Qualify the lead
        qualification = qualify_lead(incoming_lead)

        # 2. Score the lead
        stage = "scoring"

        scoring = score_lead(
            qualification,
            incoming_lead.contact,
        )

        # 3. Create activity history
        activity = ActivityEvent(
            event_type="lead_qualified",
            description=(
                f"Lead qualified and classified as "
                f"{scoring.score.value}."
            ),
            model_version="ollama:llama3.2",
            prompt_version="qualification_v1",
        )

        # 4. Build CRM record
        lead_record = LeadRecord(
            id=lead_id,
            source=incoming_lead.source,
            source_event_id=incoming_lead.event_id,
            original_message=incoming_lead.message,
            contact=qualification.contact,
            qualification=qualification,
            scoring=scoring,
            status=LeadStatus.SCORED,
            activity_history=[activity],
        )

        # 5. Save lead
        stage = "database"

        saved = save_lead(lead_record)

        if not saved:
            raise DuplicateLeadError("Duplicate lead detected")

        # 6. Route lead
        stage = "routing"

        route_result = route_lead(lead_record)

        return lead_record

    except DuplicateLeadError:
        raise

    except Exception as exc:

        # Choose the most complete available lead data
        if lead_record is not None:
            lead_data = lead_record.model_dump(mode="json")
        else:
            lead_data = incoming_lead.model_dump(mode="json")

        # Save the failure for later investigation
        try:
            save_failed_lead(
                lead_data=lead_data,
                error=f"{type(exc).__name__}: {exc}",
                stage=stage,
            )

        except Exception as queue_error:
            print(f"Failed to save error queue record: {queue_error}")

        raise
