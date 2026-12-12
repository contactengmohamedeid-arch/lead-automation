# python -m evaluation.compare_prompts
import time

from evaluation.evaluate_extraction import TEST_CASES
from schemas.lead import IncomingLead, ContactInfo, LeadSource
from agents.qualifier import qualify_lead, OLLAMA_MODEL


PROMPT_VERSIONS = [
    "qualification_v1",
    "qualification_v2",
]


def normalize(value):
    if isinstance(value, str):
        return value.strip().lower()

    return value


def evaluate_prompt(prompt_version):

    total_fields = 0
    correct_fields = 0
    failed_cases = 0
    total_latency = 0

    print(f"\n========== {prompt_version} ==========\n")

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

        start = time.perf_counter()

        try:
            result = qualify_lead(
                incoming_lead,
                prompt_version=prompt_version,
            )

            latency = time.perf_counter() - start
            total_latency += latency

            extracted = result.model_dump()

            case_correct = 0

            for field, expected in case["expected"].items():

                actual = extracted.get(field)

                total_fields += 1

                if normalize(actual) == normalize(expected):
                    correct_fields += 1
                    case_correct += 1

            print(
                f'{case["id"]} | '
                f'{case_correct}/{len(case["expected"])} fields correct '
                f'| {latency:.2f}s'
            )

        except Exception as exc:

            failed_cases += 1

            print(
                f'{case["id"]} | ERROR: {exc}'
            )

    accuracy = (
        correct_fields / total_fields
        if total_fields else 0
    )

    successful_cases = len(TEST_CASES) - failed_cases

    average_latency = (
        total_latency / successful_cases
        if successful_cases else 0
    )

    return {
        "prompt": prompt_version,
        "accuracy": accuracy,
        "correct_fields": correct_fields,
        "total_fields": total_fields,
        "failed_cases": failed_cases,
        "average_latency": average_latency,
    }


def main():

    print(f"Model: {OLLAMA_MODEL}")

    results = []

    for version in PROMPT_VERSIONS:
        results.append(evaluate_prompt(version))

    print("\n========== PROMPT COMPARISON ==========\n")

    for result in results:

        print(f'Prompt: {result["prompt"]}')
        print(
            f'Accuracy: {result["accuracy"]:.2%} '
            f'({result["correct_fields"]}/{result["total_fields"]})'
        )
        print(f'Failed cases: {result["failed_cases"]}')
        print(
            f'Average latency: '
            f'{result["average_latency"]:.2f}s'
        )
        print()

    print("Comparison completed.")


if __name__ == "__main__":
    main()