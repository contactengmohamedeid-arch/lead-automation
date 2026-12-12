import json
from datetime import datetime, timezone
from pathlib import Path

ERROR_QUEUE_PATH = Path("data/error_queue.jsonl")


def save_failed_lead(
    lead_data: dict,
    error: str,
    stage: str,
) -> None:

    ERROR_QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)

    error_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "lead": lead_data,
        "error": error,
        "status": "pending",
    }

    with ERROR_QUEUE_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(error_record) + "\n")