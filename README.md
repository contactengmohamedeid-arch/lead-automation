# AI-Powered Lead Automation System

An end-to-end lead automation system that captures leads from multiple sources, extracts structured information using a local Large Language Model, scores leads, stores them in a CRM, and routes them to appropriate actions.

## 1. Project Overview

This project automates the lead management workflow:

**Capture → Qualify → Store → Score → Act**

The system accepts leads from simulated Instagram and website sources, converts them into a common schema, uses an LLM to extract relevant information, and determines the next action based on lead quality, confidence, and safety rules.

## 2. Architecture

```text
Instagram Input ──┐
                  ├──> Ingestion
Website Input ────┘       |
                          v
                    Normalization
                          |
                          v
                  LLM Qualification
                    (Ollama)
                          |
                          v
                  Pydantic Validation
                          |
                          v
                    Lead Scoring
                          |
                          v
                    SQLite CRM
                          |
                          v
                    Action Router
                          |
           ┌──────────────┼──────────────┐
           v              v              v
       Hot Lead        Warm Lead      Cold Lead
       Booking         Follow-up       Nurture

       Safety checks and error handling apply throughout.
```

## 3. Main Features

- Multiple simulated lead input sources.
- Common lead schema using Pydantic.
- LLM-based information extraction using Ollama.
- Two qualification prompt versions for comparison.
- Structured output validation and retry handling.
- SQLite CRM storage.
- Duplicate detection across sources.
- Rule-based lead scoring.
- Hot, Warm, and Cold lead classification.
- Automated action routing.
- Opt-out handling and human escalation.
- Error queue for failed pipeline operations.
- Evaluation scripts for extraction, routing, reliability, and safety.
- End-to-end demonstration script.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| LLM Runtime | Ollama |
| Model | Llama 3.2 |
| Data Validation | Pydantic |
| Database | SQLite |
| Testing | Pytest |
| Evaluation Metrics | Scikit-learn |
| Configuration | Python dotenv |

## 5. Lead Scoring

The system uses a 100-point rule-based scoring rubric.

| Signal | Points |
|---|---:|
| Clear business need | 25 |
| Positive budget | 20 |
| Near-term timeline | 20 |
| Decision-maker | 20 |
| Company identified | 10 |
| Contact information | 5 |
| **Total** | **100** |

Classification thresholds:

- Hot: 70–100
- Warm: 40–69
- Cold: 0–39

The system also calculates a confidence score based on the completeness of extracted information. This represents evidence coverage, not a statistically calibrated probability.

## 6. Action Routing

| Condition | Action |
|---|---|
| Hot lead | Consultation booking |
| Warm lead | Follow-up |
| Cold lead | Nurture / park |
| Low confidence | Human review |
| Legal or sensitive complaint | Human handover |
| Human assistance requested | Human handover |
| Opt-out request | Stop outreach |

Safety and opt-out checks take priority over normal lead classification.

Note: Consultation booking and follow-up actions are currently simulated. Actual calendar booking and external messaging integrations are not implemented.

## 7. Project Structure

```text
lead-automation/
│
├── actions/
│   └── router.py
│
├── agents/
│   └── qualifier.py
│
├── crm/
│   ├── database.py
│   └── error_queue.py
│
├── docs/
│
├── evaluation/
│   ├── dataset.py
│   ├── run_evaluation.py
│   ├── evaluate_actions.py
│   ├── evaluate_safety.py
│   ├── evaluate_extraction.py
│   ├── evaluate_duplicates.py
│   ├── evaluate_idempotency.py
│   ├── evaluate_error_queue.py
│   ├── evaluate_pipeline_failure.py
│   ├── evaluate_crm_failure.py
│   └── compare_prompts.py
│
├── ingestion/
│   ├── instagram.py
│   └── website.py
│
├── schemas/
│   └── lead.py
│
├── scoring/
│   └── engine.py
│
├── tests/
│
├── pipeline.py
├── demo.py
├── .env.example
└── README.md
```

## 8. Setup

### Prerequisites

- Python 3.11 or later.
- Ollama installed.
- Llama 3.2 available locally.

### Install

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd lead-automation
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install pydantic requests python-dotenv pytest scikit-learn
```

Pull the model:

```bash
ollama pull llama3.2
```

Start Ollama if it is not already running:

```bash
ollama serve
```

Configure environment variables using `.env.example` as a reference.

## 9. Running the Project

### Run the End-to-End Demo

```bash
python demo.py
```

This demonstrates:

1. Receiving a simulated website lead.
2. Normalizing the incoming data.
3. Extracting qualification information using the LLM.
4. Calculating the lead score.
5. Saving the lead in the SQLite CRM.
6. Automatically routing the lead.
7. Displaying the final result and activity history.

### Run the Main Evaluation

```bash
python -m evaluation.run_evaluation
```

### Run Individual Evaluations

```bash
python -m evaluation.evaluate_actions
python -m evaluation.evaluate_safety
python -m evaluation.evaluate_extraction
python -m evaluation.evaluate_duplicates
python -m evaluation.evaluate_idempotency
python -m evaluation.evaluate_error_queue
python -m evaluation.evaluate_pipeline_failure
python -m evaluation.evaluate_crm_failure
python -m evaluation.compare_prompts
```

### Run Unit Tests

```bash
python -m pytest -v
```

## 10. Evaluation Results

The project includes separate evaluations for classification, extraction, routing, safety, duplicate handling, and failure scenarios.

### Main Classification Evaluation

Latest recorded evaluation:

| Metric | Result |
|---|---:|
| Processed non-duplicate leads | 27 |
| Accuracy | 77.78% |
| Average latency | 4.06 seconds |
| Hot precision | 83% |
| Hot recall | 100% |
| Warm recall | 38% |
| Cold recall | 93% |

The evaluation dataset contains Hot, Warm, Cold, ambiguous, safety-related, and noisy examples.

Hot lead recall reached 100%, meaning all Hot examples in this evaluation were correctly identified.

Warm classification remains the main weakness and an area for improvement.

Three duplicate cases were evaluated separately rather than included in the classification accuracy.

### Additional Evaluation Results

| Evaluation | Result |
|---|---:|
| Unit tests | 19/19 passed |
| Action routing | 7/7 passed |
| Duplicate handling | 5/5 passed |
| Extraction | 14/14 fields correct |
| Safety evaluation | 6/6 passed |
| Error queue | 5/5 passed |
| Pipeline failure handling | 6/6 passed |
| CRM failure handling | 5/5 passed |
| End-to-end idempotency | 5/5 passed |

### Prompt Comparison

Two qualification prompts were tested using four extraction examples.

Both achieved 14/14 correct fields.

- Prompt A average latency: 4.70 seconds.
- Prompt B average latency: 3.51 seconds.

This is a small comparison sample and should not be interpreted as proof of general performance superiority.

The main pipeline currently uses `qualification_v1`.

Evaluation results may vary between runs because LLM outputs are not completely deterministic.

## 11. Reliability and Safety

The system includes:

- Duplicate detection.
- Idempotency checks.
- LLM qualification error handling.
- CRM failure handling.
- JSONL error queue.
- Prompt-injection-oriented evaluation.
- Sensitive complaint escalation.
- Opt-out enforcement.
- Structured output validation.

The current error queue captures failures for investigation. Full automatic retry and recovery workflows are future improvements.

## 12. Limitations and Future Improvements

- Expand the evaluation dataset and improve Warm lead recall.
- Implement automatic error queue reprocessing.
- Introduce stronger transactional guarantees between CRM storage and action execution.
- Add production CRM and messaging integrations.
- Improve prompt-injection defenses through additional deterministic validation.
- Add monitoring, deployment, and rate limiting.

## 13. Data and Privacy

The evaluation dataset uses synthetic lead information. No real customer data is required to run the evaluation scripts.

Environment-specific configuration should be stored outside version control.

## 14. Acknowledgment

This project was developed as an AI Engineering assignment, with an emphasis on practical LLM integration, structured extraction, workflow automation, reliability, and evaluation.