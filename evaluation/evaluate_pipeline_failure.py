# python -m evaluation.evaluate_pipeline_failure 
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
    print("\n===Starting Pipeline Failure Evaluation===\n")

    lead = IncomingLead(
        source=LeadSource.WEBSITE,
        message="I need an AI chatbot for my company.",
        contact=ContactInfo(
            name="Failure Test",
            email="failure@example.com",
        ),
        event_id="FAILURE-001",
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        queue_path = Path(temp_dir) / "error_queue.jsonl"

        with patch(
            "pipeline.qualify_lead",
            side_effect=RuntimeError("Simulated Ollama failure"),
        ), patch(
            "pipeline.save_failed_lead",
            wraps=lambda lead_data, error, stage: (
                save_to_test_queue(
                    queue_path,
                    lead_data,
                    error,
                    stage,
                )
            ),
        ):

            error_caught = False

            try:
                process_lead(lead)

            except RuntimeError as exc:
                error_caught = (
                    str(exc) == "Simulated Ollama failure"
                )

        print(
            f"Original error propagated | "
            f"{'PASS' if error_caught else 'FAIL'}"
        )

        if not queue_path.exists():
            print("Error queue created       | FAIL")
            return

        with queue_path.open("r", encoding="utf-8") as file:
            records = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        queue_created = len(records) == 1

        print(
            f"Error queue record created | "
            f"{'PASS' if queue_created else 'FAIL'}"
        )

        if not queue_created:
            return

        record = records[0]
        print("\nExpected error:", repr("Simulated Ollama failure"))
        print("Actual error:  ", repr(record["error"]))
        checks = {
            "Correct failure stage": record["stage"] == "qualification",
            "Correct error message": (
                record["error"] == "RuntimeError: Simulated Ollama failure"
            ),
            "Correct lead ID": (
                record["lead"].get("event_id") == "FAILURE-001"
            ),
            "Pending status": record["status"] == "pending",
        }

        passed = 0

        for description, result in checks.items():
            print(
                f"{description:25} | "
                f"{'PASS' if result else 'FAIL'}"
            )

            if result:
                passed += 1

        total = passed + 2

        print("\n========== RESULTS ==========")
        print(f"Passed: {total}/{len(checks) + 2}")


def save_to_test_queue(path, lead_data, error, stage):
    from datetime import datetime, timezone

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "lead": lead_data,
        "error": error,
        "status": "pending",
    }

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    main()