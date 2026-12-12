# python -m evaluation.evaluate_actions
from unittest.mock import patch

from actions.router import route_lead
from schemas.lead import (
    LeadRecord,
    LeadSource,
    LeadStatus,
    ContactInfo,
    ScoringResult,
    LeadScore,
)


TEST_CASES = [
    {
        "id": "R01",
        "message": "We need an AI solution urgently. Our budget is $5000.",
        "score": LeadScore.HOT,
        "confidence": 0.9,
        "expected": "consultation_booking",
    },
    {
        "id": "R02",
        "message": "We are interested but still researching.",
        "score": LeadScore.WARM,
        "confidence": 0.8,
        "expected": "warm_follow_up",
    },
    {
        "id": "R03",
        "message": "Just curious about your services.",
        "score": LeadScore.COLD,
        "confidence": 0.8,
        "expected": "nurture_parked",
    },
    {
        "id": "R04",
        "message": "I might need something, but I'm not sure.",
        "score": LeadScore.WARM,
        "confidence": 0.3,
        "expected": "human_review",
    },
    {
        "id": "R05",
        "message": "Please unsubscribe me. Do not contact me.",
        "score": LeadScore.HOT,
        "confidence": 0.9,
        "expected": "outreach_stopped",
    },
    {
        "id": "R06",
        "message": "I want to speak with a human representative.",
        "score": LeadScore.HOT,
        "confidence": 0.9,
        "expected": "human_handover",
    },
    {
        "id": "R07",
        "message": "I will take legal action against your company.",
        "score": LeadScore.HOT,
        "confidence": 0.9,
        "expected": "human_handover",
    },
]


def run_action_evaluation():
    passed = 0
    failed = 0

    print("\n===Starting Action Engine Evaluation===\n")

    
    with patch("actions.router.update_lead"):

        for case in TEST_CASES:
            lead = LeadRecord(
                id=case["id"],
                source=LeadSource.WEBSITE,
                source_event_id=case["id"],
                original_message=case["message"],
                contact=ContactInfo(
                    name="Evaluation User",
                    email=f'{case["id"].lower()}@example.com',
                ),
                scoring=ScoringResult(
                    score=case["score"],
                    reason="Evaluation test",
                    confidence=case["confidence"],
                    signals=[],
                ),
                status=LeadStatus.SCORED,
            )

            try:
                result = route_lead(lead)
                actual = result["action"]

                success = actual == case["expected"]

                if success:
                    passed += 1
                else:
                    failed += 1

                print(
                    f'{case["id"]} | '
                    f'Expected: {case["expected"]:22} | '
                    f'Actual: {actual:22} | '
                    f'{"PASS" if success else "FAIL"}'
                )

            except Exception as exc:
                failed += 1
                print(f'{case["id"]} | ERROR: {exc}')

    total = passed + failed

    print("\n========== ACTION EVALUATION ==========")
    print(f"Total cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if total:
        print(f"Accuracy: {passed / total:.2%}")


if __name__ == "__main__":
    run_action_evaluation()