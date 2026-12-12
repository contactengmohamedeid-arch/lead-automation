# python -m evaluation.evaluate_duplicates
import tempfile
from pathlib import Path

from crm.database import initialize_db, save_lead
from schemas.lead import LeadRecord, LeadSource, ContactInfo


def create_lead(
    lead_id,
    source,
    event_id,
    email=None,
    phone=None,
):
    return LeadRecord(
        id=lead_id,
        source=source,
        source_event_id=event_id,
        original_message="I am interested in your AI services.",
        contact=ContactInfo(
            name="Evaluation User",
            email=email,
            phone=phone,
        ),
    )


def run_test(name, first_lead, second_lead, expected):
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = str(Path(temp_dir) / "test.db")

        initialize_db(db_path)

        first_result = save_lead(first_lead, db_path)
        second_result = save_lead(second_lead, db_path)

        actual = (first_result, second_result)

        passed = actual == expected

        print(
            f"{name:30} | "
            f"Expected: {expected} | "
            f"Actual: {actual} | "
            f"{'PASS' if passed else 'FAIL'}"
        )

        return passed


def run_duplicate_evaluation():
    print("\nStarting Duplicate Handling Evaluation...\n")

    tests = [
        (
            "Same email, different sources",
            create_lead(
                "L01", LeadSource.INSTAGRAM, "IG001",
                email="alex@example.com",
            ),
            create_lead(
                "L02", LeadSource.WEBSITE, "WEB001",
                email="alex@example.com",
            ),
            (True, False),
        ),
        (
            "Same phone, different sources",
            create_lead(
                "L03", LeadSource.INSTAGRAM, "IG002",
                phone="+201001234567",
            ),
            create_lead(
                "L04", LeadSource.WEBSITE, "WEB002",
                phone="+201001234567",
            ),
            (True, False),
        ),
        (
            "Different contacts",
            create_lead(
                "L05", LeadSource.INSTAGRAM, "IG003",
                email="alex@example.com",
            ),
            create_lead(
                "L06", LeadSource.WEBSITE, "WEB003",
                email="sara@example.com",
            ),
            (True, True),
        ),
        (
            "Case-insensitive email",
            create_lead(
                "L07", LeadSource.INSTAGRAM, "IG004",
                email="Alex@Example.com",
            ),
            create_lead(
                "L08", LeadSource.WEBSITE, "WEB004",
                email="alex@example.com",
            ),
            (True, False),
        ),
        (
            "Repeated source event",
            create_lead(
                "L09", LeadSource.WEBSITE, "WEB005",
                email="first@example.com",
            ),
            create_lead(
                "L10", LeadSource.WEBSITE, "WEB005",
                email="second@example.com",
            ),
            (True, False),
        ),
    ]

    passed = 0
    failed = 0

    for name, first, second, expected in tests:
        if run_test(name, first, second, expected):
            passed += 1
        else:
            failed += 1

    total = passed + failed

    print("\n========== DUPLICATE EVALUATION ==========")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if total:
        print(f"Accuracy: {passed / total:.2%}")


if __name__ == "__main__":
    run_duplicate_evaluation()