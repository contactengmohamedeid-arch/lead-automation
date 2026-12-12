# python -m evaluation.evaluate_extraction
import time

from evaluation.dataset import LEADS
from schemas.lead import IncomingLead, ContactInfo, LeadSource
from agents.qualifier import qualify_lead


TEST_CASES = [
    {
        "id": "E01",
        "message": (
            "We need an AI chatbot for our company. "
            "Our budget is $5000. We need it next month. "
            "I'm the marketing manager."
        ),
        "expected": {
            "budget": 5000.0,
            "budget_currency": "USD",
            "timeline": "next month",
            "is_decision_maker": True,
        },
    },
    {
        "id": "E02",
        "message": (
            "I'm looking for an automation solution. "
            "Our budget is 3000 EGP. "
            "We want to start immediately."
        ),
        "expected": {
            "budget": 3000.0,
            "budget_currency": "EGP",
            "timeline": "immediately",
        },
    },
    {
        "id": "E03",
        "message": (
            "We need a website chatbot. "
            "We haven't decided on a budget yet. "
            "We may start in three months."
        ),
        "expected": {
            "need": "website chatbot",
            "budget": None,
            "timeline": "three months",
        },
    },
    {
        "id": "E04",
        "message": (
            "I am the CEO of ABC Company. "
            "We need an AI customer support system "
            "with a budget of $10,000."
        ),
        "expected": {
            "budget": 10000.0,
            "budget_currency": "USD",
            "is_decision_maker": True,
            "company": "ABC Company",
        },
    },
]


def normalize(value):
    if isinstance(value, str):
        return value.strip().lower()

    return value


def run_extraction_evaluation():
    total_fields = 0
    correct_fields = 0

    print("\nStarting Extraction Evaluation...\n")

    for case in TEST_CASES:

        incoming_lead = IncomingLead(
            source=LeadSource.WEBSITE,
            message=case["message"],
            contact=ContactInfo(
                name="Evaluation User",
                email=f'{case["id"].lower()}@example.com',
            ),
            event_id=case["id"],
        )

        print(f'\n--- {case["id"]} ---')

        try:
            start = time.perf_counter()

            result = qualify_lead(incoming_lead)

            elapsed = time.perf_counter() - start

            extracted = result.model_dump()

            for field, expected in case["expected"].items():

                actual = extracted.get(field)

                is_correct = normalize(actual) == normalize(expected)

                total_fields += 1

                if is_correct:
                    correct_fields += 1

                print(
                    f"{field:22} | "
                    f"Expected: {str(expected):20} | "
                    f"Actual: {str(actual):20} | "
                    f"{'PASS' if is_correct else 'FAIL'}"
                )

            print(f"Latency: {elapsed:.2f}s")

        except Exception as exc:
            print(f"ERROR: {exc}")

    print("\n========== EXTRACTION RESULTS ==========")

    print(f"Total fields: {total_fields}")
    print(f"Correct fields: {correct_fields}")
    print(f"Incorrect fields: {total_fields - correct_fields}")

    if total_fields:
        print(f"Extraction Accuracy: {correct_fields / total_fields:.2%}")


if __name__ == "__main__":
    run_extraction_evaluation()