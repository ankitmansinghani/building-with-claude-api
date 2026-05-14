import sys
sys.path.insert(0, "..")
import json

from utils.client import get_client

client = get_client()

# Prompt evaluation workflow:
# 1. Define the prompt under test
# 2. Generate (or define) a test dataset
# 3. Run each test case through the prompt
# 4. Grade each response with Claude as the judge
# 5. Report overall score

SYSTEM_PROMPT_UNDER_TEST = (
    "You are a helpful customer support agent for a software company. "
    "Answer questions politely and concisely. If you don't know, say so."
)

# --- Step 1: Test dataset ---
# Each item: user question + ideal_answer (ground truth for grading)
TEST_CASES = [
    {
        "question": "How do I reset my password?",
        "ideal": "Provide clear steps to reset a password, mentioning email or settings.",
    },
    {
        "question": "What is the refund policy?",
        "ideal": "Acknowledge the question and give a reasonable refund policy answer or offer to check.",
    },
    {
        "question": "How do I export my data as CSV?",
        "ideal": "Explain how to export data, mentioning the export/download feature.",
    },
    {
        "question": "Is there a free trial available?",
        "ideal": "Confirm whether a free trial exists and how to access it.",
    },
]


def run_prompt(question: str) -> str:
    """Run the prompt under test and return the response."""
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=256,
        system=SYSTEM_PROMPT_UNDER_TEST,
        messages=[{"role": "user", "content": question}]
    )
    return next(b.text for b in response.content if b.type == "text")


def grade_response(question: str, ideal: str, actual: str) -> dict:
    """Use Claude as a judge to grade the actual response vs the ideal."""
    grade_prompt = f"""You are an objective evaluator for customer support responses.

<question>{question}</question>
<ideal_answer>{ideal}</ideal_answer>
<actual_response>{actual}</actual_response>

Score the actual_response on a scale of 1-5 (5 = excellent, meets ideal, 1 = poor/irrelevant).
Also explain the score in one sentence.

Respond ONLY with valid JSON in this exact format:
{{"score": <1-5>, "reason": "<one sentence>"}}"""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=128,
        messages=[{"role": "user", "content": grade_prompt}]
    )
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text)


# --- Step 2-5: Run eval loop ---
print("=== Prompt Evaluation ===\n")
print(f"System prompt: \"{SYSTEM_PROMPT_UNDER_TEST[:80]}...\"\n")
print("-" * 60)

results = []
for i, test in enumerate(TEST_CASES, 1):
    print(f"\nTest {i}: {test['question']}")

    actual = run_prompt(test["question"])
    print(f"  Response: {actual[:100]}{'...' if len(actual) > 100 else ''}")

    grade = grade_response(test["question"], test["ideal"], actual)
    print(f"  Score: {grade['score']}/5 — {grade['reason']}")

    results.append({"question": test["question"], "score": grade["score"]})

# --- Summary ---
avg_score = sum(r["score"] for r in results) / len(results)
print(f"\n{'=' * 60}")
print(f"Average score: {avg_score:.1f}/5.0 across {len(results)} test cases")
print(f"Pass rate (score >= 4): {sum(1 for r in results if r['score'] >= 4)}/{len(results)}")
