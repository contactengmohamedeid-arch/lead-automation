import uuid

from ingestion.website import normalize_website
from pipeline import process_lead


def main():
    print("\n========== AI LEAD AUTOMATION DEMO ==========\n")

    # 1. Simulate a website form submission
    website_payload = {
        "full_name": "Alex Johnson",
        "email_address": f"alex_{uuid.uuid4().hex[:8]}@example.com",
        "phone_number": "01012345678",
        "message": (
            "We are a marketing company looking for an AI chatbot "
            "to automate customer support. Our budget is $3000, "
            "and we want to start next month. I am the marketing manager."
        ),
        "submission_id": f"DEMO-{uuid.uuid4().hex[:8]}"
    }

    print("[1] Incoming website lead received.")

    # 2. Normalize the incoming data
    incoming_lead = normalize_website(website_payload)

    print("[2] Lead normalized successfully.")

    # 3. Process the lead through the complete pipeline
    print("[3] Running AI qualification, scoring, CRM storage and routing...\n")

    lead = process_lead(incoming_lead)

    # 4. Display the results
    print("========== FINAL RESULTS ==========")

    print(f"Lead ID: {lead.id}")
    print(f"Name: {lead.contact.name}")
    print(f"Email: {lead.contact.email}")

    print(f"\nNeed: {lead.qualification.need}")
    print(f"Budget: {lead.qualification.budget}")
    print(f"Timeline: {lead.qualification.timeline}")

    print(f"\nLead Score: {lead.scoring.score.value}")
    print(f"Confidence: {lead.scoring.confidence}")

    print(f"\nFinal Status: {lead.status.value}")

    print("\nActivity History:")
    for event in lead.activity_history:
        print(f"- {event.event_type}: {event.description}")

    print("\n========== DEMO COMPLETED ==========\n")


if __name__ == "__main__":
    main()