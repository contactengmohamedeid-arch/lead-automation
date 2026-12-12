# python -m evaluation.evaluate_error_queue
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from crm.error_queue import save_failed_lead


def main():
    print("\n===Starting Error Queue Evaluation===\n")

    test_lead = {
        "event_id": "ERROR-001",
        "source": "website",
        "message": "I need an AI chatbot",
        "email": "test@example.com",
    }

    with tempfile.TemporaryDirectory() as temp_dir:

        test_path = Path(temp_dir) / "error_queue.jsonl"

        with patch(
            "crm.error_queue.ERROR_QUEUE_PATH",
            test_path,
        ):
            save_failed_lead(
                lead_data=test_lead,
                error="Simulated database failure",
                stage="crm_storage",
            )

        if not test_path.exists():
            print("FAIL: Error queue file was not created.")
            return

        with test_path.open("r", encoding="utf-8") as file:
            records = [
                json.loads(line)
                for line in file
                if line.strip()
            ]

        if len(records) != 1:
            print("FAIL: Expected exactly one error record.")
            return

        record = records[0]

        checks = {
            "Lead data saved": record["lead"] == test_lead,
            "Error message saved": (
                record["error"] == "Simulated database failure"
            ),
            "Failure stage saved": (
                record["stage"] == "crm_storage"
            ),
            "Timestamp saved": bool(record.get("timestamp")),
            "Status is pending": (
                record["status"] == "pending"
            ),
        }

        passed = 0

        for description, result in checks.items():
            print(
                f"{description:25} | "
                f"{'PASS' if result else 'FAIL'}"
            )

            if result:
                passed += 1

        print("\n========== RESULTS ==========")
        print(f"Passed: {passed}/{len(checks)}")

        if passed == len(checks):
            print("Error queue test passed.")
        else:
            print("Error queue test failed.")


if __name__ == "__main__":
    main()