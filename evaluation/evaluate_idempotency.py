"""
This test will:
- Process the same lead twice.
- Use a temporary SQLite database.
- Verify that only one CRM record exists.
- Verify that routing happens only once.
- Verify that duplicates aren't added to the error queue.
"""
# python -m evaluation.evaluate_idempotency
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pipeline import process_lead, DuplicateLeadError
from crm.database import save_lead as real_save_lead
from crm.database import get_all_leads
from schemas.lead import (
    IncomingLead,
    ContactInfo,
    LeadSource,
    QualificationData,
)


def main():
    print("\nStarting Idempotency Evaluation...\n")

    with TemporaryDirectory() as temp_dir:

        db_path = str(Path(temp_dir) / "test_leads.db")

        lead = IncomingLead(
            source=LeadSource.WEBSITE,
            message="We need an AI chatbot for our company.",
            contact=ContactInfo(
                name="Idempotency Test",
                email="idempotency@example.com",
            ),
            event_id="IDEMPOTENCY-001",
        )

        qualification = QualificationData(
            need="AI chatbot",
            budget=5000,
            budget_currency="USD",
            timeline="next month",
            is_decision_maker=True,
            decision_maker_role="Manager",
            company="Test Company",
            location="Cairo",
            contact=lead.contact,
            missing_fields=[],
            clarifying_questions=[],
        )

        routing_calls = []
        error_queue_calls = []

        def save_to_test_db(lead_record):
            return real_save_lead(
                lead_record,
                db_path=db_path,
            )

        def fake_route(lead_record):
            routing_calls.append(lead_record.id)
            return {"action": "consultation_booking"}

        with patch(
            "pipeline.qualify_lead",
            return_value=qualification,
        ), patch(
            "pipeline.save_lead",
            side_effect=save_to_test_db,
        ), patch(
            "pipeline.route_lead",
            side_effect=fake_route,
        ), patch(
            "pipeline.save_failed_lead",
            side_effect=lambda **kwargs: error_queue_calls.append(kwargs),
        ):

            # First submission
            first_result = process_lead(lead)

            first_success = first_result is not None

            # Second submission
            duplicate_rejected = False

            try:
                process_lead(lead)

            except DuplicateLeadError:
                duplicate_rejected = True

            # Inspect actual database
            stored_leads = get_all_leads(db_path=db_path)

        checks = {
            "First submission processed": first_success,
            "Second submission rejected": duplicate_rejected,
            "Only one CRM record": len(stored_leads) == 1,
            "Only one routing action": len(routing_calls) == 1,
            "No error queue entry": len(error_queue_calls) == 0,
        }

        passed = 0

        for description, result in checks.items():
            print(
                f"{description:30} | "
                f"{'PASS' if result else 'FAIL'}"
            )

            if result:
                passed += 1

        print("\n========== RESULTS ==========")
        print(f"Passed: {passed}/{len(checks)}")

        if passed == len(checks):
            print("Idempotency test passed.")
        else:
            print("Idempotency test failed.")


if __name__ == "__main__":
    main()