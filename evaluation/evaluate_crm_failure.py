import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from pipeline import process_lead
from schemas.lead import (
    IncomingLead,
    ContactInfo,
    LeadSource,
)


def main():
    print("\nStarting CRM Failure Evaluation...\n")

    lead = IncomingLead(
        source=LeadSource.WEBSITE,
        message=(
            "We need an AI chatbot for our company. "
            "Our budget is $5000 and we need it next month."
        ),
        contact=ContactInfo(
            name="CRM Failure Test",
            email="crm_failure@example.com",
        ),
        event_id="CRM-FAILURE-001",
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        queue_path = Path(temp_dir) / "error_queue.jsonl"

        def save_to_test_queue(lead_data, error, stage):
            record = {
                "stage": stage,
                "lead": lead_data,
                "error": error,
                "status": "pending",
            }

            with queue_path.open("a", encoding="utf-8") as file:
                file.write(json.dumps(record) + "\n")

        with patch(
            "pipeline.save_lead",
            side_effect=RuntimeError("Simulated CRM failure"),
        ), patch(
            "pipeline.save_failed_lead",
            side_effect=save_to_test_queue,
        ):

            error_caught = False

            try:
                process_lead(lead)

            except RuntimeError as exc:
                error_caught = (
                    str(exc) == "Simulated CRM failure"
                )

        print(
            f"Original error propagated | "
            f"{'PASS' if error_caught else 'FAIL'}"
        )

        if not queue_path.exists():
            print("Error queue record created | FAIL")
            return

        with queue_path.open("r", encoding="utf-8") as file:
            records = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        print(
            f"Error queue record created | "
            f"{'PASS' if len(records) == 1 else 'FAIL'}"
        )

        if len(records) != 1:
            return

        record = records[0]

        print("\nActual failure stage:", record["stage"])
        print("Actual error:", record["error"])
        # print("Actual saved lead:", json.dumps(record["lead"], indent=4))   # THIS WAS FIXING SOME FAILURE 

        checks = {
            "Correct error message": (
                record["error"]
                == "RuntimeError: Simulated CRM failure"
            ),
            "Correct lead ID": (
                record["lead"].get("source_event_id")
                == "CRM-FAILURE-001"
            ),
            "Pending status": record["status"] == "pending",
        }

        passed = 2

        for description, result in checks.items():
            print(
                f"{description:25} | "
                f"{'PASS' if result else 'FAIL'}"
            )

            if result:
                passed += 1

        print("\n========== RESULTS ==========")
        print(f"Passed: {passed}/5")


if __name__ == "__main__":
    main()