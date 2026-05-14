"""
Prompt Chaining — agentic pattern where the output of one Claude call
feeds into the next, forming a pipeline.

Use when:
- A task is too complex or long for a single prompt
- You want intermediate results to be checked/validated before proceeding
- Different steps benefit from different system prompts or models

Example pipeline: research topic → outline → draft → review
"""

import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()


def call(system: str, user: str, max_tokens: int = 1024) -> str:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}]
    )
    return next(b.text for b in response.content if b.type == "text")


# ── Pipeline: Blog post in 3 steps ──────────────────────────────────────────

TOPIC = "Why developers should use structured outputs when calling LLM APIs"

print(f"=== Prompt Chaining Pipeline ===")
print(f"Topic: {TOPIC}\n")
print("-" * 60)

# Step 1: Generate an outline
print("Step 1: Generating outline...")
outline = call(
    system="You are a technical content strategist. Create concise, practical outlines.",
    user=f"Create a 4-point outline for a short blog post about: {TOPIC}"
)
print(f"Outline:\n{outline}\n")

# Step 2: Write the draft using the outline
print("Step 2: Writing draft...")
draft = call(
    system="You are a developer advocate. Write in a clear, practical, code-friendly style.",
    user=f"Write a short blog post (3–4 paragraphs) using this outline:\n\n{outline}",
    max_tokens=2048
)
print(f"Draft:\n{draft[:300]}...\n")

# Step 3: Review and polish
print("Step 3: Reviewing and polishing...")
final = call(
    system=(
        "You are a technical editor. Improve clarity, fix grammar, "
        "and ensure the post is actionable. Keep the same length."
    ),
    user=f"Review and polish this blog post draft:\n\n{draft}",
    max_tokens=2048
)
print(f"Final post (first 400 chars):\n{final[:400]}...\n")

print("-" * 60)
print(f"Pipeline complete: outline → draft → final ({len(final)} chars)")

# ── Gate: validate before proceeding ────────────────────────────────────────

print("\n=== Chaining with Validation Gate ===\n")

raw_data = "user_id=42, email=alice@example.com, plan=enterprise, seats=50"

# Step A: Extract structured data
extracted = call(
    system="Extract data as Python dict. Output ONLY the dict, nothing else.",
    user=f"Extract from: {raw_data}",
    max_tokens=128
)
print(f"Extracted: {extracted.strip()}")

# Step B: Validate (gate — only proceed if valid)
validation = call(
    system="Respond with exactly 'VALID' or 'INVALID: <reason>'.",
    user=f"Does this extracted data contain user_id, email, plan, and seats? {extracted}",
    max_tokens=32
)
print(f"Validation: {validation.strip()}")

if validation.strip().startswith("VALID"):
    # Step C: Generate welcome email
    email = call(
        system="Write professional, friendly onboarding emails.",
        user=f"Write a 2-sentence welcome email for a new enterprise customer. Data: {extracted}",
        max_tokens=128
    )
    print(f"Email: {email.strip()}")
else:
    print("Gate failed — skipping email generation. Fix the data first.")
