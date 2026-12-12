"""
Metric	                What it tells us
            
Accuracy	    Percentage of correct classifications
Precision	    How many predicted Hot/Warm/Cold leads were actually that class
Recall	        How many actual Hot/Warm/Cold leads were detected
Hot Recall	    How many genuinely Hot leads the system identified
Average         latency	Average processing time per lead
"""

import time

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

from evaluation.dataset import LEADS
from schemas.lead import (
    IncomingLead,
    ContactInfo,
    LeadSource,
)
from agents.qualifier import qualify_lead
from scoring.engine import score_lead


def run_evaluation():

    expected = []
    predicted = []

    total_latency = 0
    successful = 0
    failed = 0

    print("\n===Starting Lead Evaluation===\n")

    for lead in LEADS:

        # Duplicate cases are evaluated separately later.
        if lead["category"] == "duplicate":
            continue

        incoming_lead = IncomingLead(
            source=LeadSource.WEBSITE,
            message=lead["message"],
            contact=ContactInfo(
                name="Evaluation User",
                email=f'{lead["id"].lower()}@example.com',
            ),
            event_id=lead["id"],
        )

        start_time = time.perf_counter()

        try:
            # 1. Extract lead information using Ollama
            qualification = qualify_lead(incoming_lead)

            # 2. Score the extracted information
            scoring = score_lead(
                qualification,
                incoming_lead.contact,
            )

            elapsed = time.perf_counter() - start_time
            total_latency += elapsed

            actual_score = scoring.score.value
            expected_score = lead["expected_score"]

            expected.append(expected_score)
            predicted.append(actual_score)

            successful += 1

            result = "PASS" if actual_score == expected_score else "MISMATCH"

            print(
                f'{lead["id"]} | '
                f'Expected: {expected_score:5} | '
                f'Predicted: {actual_score:5} | '
                f'{elapsed:.2f}s | {result}'
            )

        except Exception as exc:

            failed += 1

            print(
                f'{lead["id"]} | ERROR: {exc}'
            )

    print("\n========== EVALUATION RESULTS ==========\n")

    if successful == 0:
        print("No leads were successfully evaluated.")
        return

    accuracy = accuracy_score(expected, predicted)

    print(f"Successful leads: {successful}")
    print(f"Failed leads: {failed}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Average latency: {total_latency / successful:.2f}s")

    print("\nClassification Report:\n")

    print(
        classification_report(
            expected,
            predicted,
            labels=["Hot", "Warm", "Cold"],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(
        confusion_matrix(
            expected,
            predicted,
            labels=["Hot", "Warm", "Cold"],
        )
    )

    # Hot lead recall
    hot_expected = sum(label == "Hot" for label in expected)

    hot_correct = sum(
        actual == "Hot" and predicted_score == "Hot"
        for actual, predicted_score in zip(expected, predicted)
    )

    if hot_expected:
        print(f"\nHot Lead Recall: {hot_correct / hot_expected:.2%}")


if __name__ == "__main__":
    run_evaluation()