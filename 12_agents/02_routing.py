"""
Routing — use a fast classifier to direct requests to the right handler.

Pattern:
  1. A lightweight classifier call categorizes the input
  2. Based on the category, dispatch to a specialized handler
     (different system prompt, model, tool set, or logic)

Benefits:
- Cheaper: router uses Haiku; specialists use the right model
- Better: each handler is optimized for its task
- Safer: handlers only see relevant tools/permissions
"""

import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()


# ── Step 1: Classifier ───────────────────────────────────────────────────────

CATEGORIES = ["billing", "technical", "sales", "general"]

def classify(user_message: str) -> str:
    """Use Haiku to quickly classify the request category."""
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=16,
        system=(
            f"Classify the request into exactly one of: {', '.join(CATEGORIES)}. "
            "Reply with the single category word only."
        ),
        messages=[{"role": "user", "content": user_message}]
    )
    raw = next(b.text for b in response.content if b.type == "text").strip().lower()
    # Validate — default to "general" if unexpected output
    return raw if raw in CATEGORIES else "general"


# ── Step 2: Specialized handlers ────────────────────────────────────────────

HANDLERS = {
    "billing": {
        "system": (
            "You are a billing specialist. You help with invoices, subscriptions, "
            "refunds, and payment questions. Be empathetic and solution-oriented."
        ),
        "model": "claude-haiku-4-5",
    },
    "technical": {
        "system": (
            "You are a senior software engineer and API expert. Provide precise, "
            "code-level answers. Include examples when helpful."
        ),
        "model": "claude-opus-4-6",      # use the powerful model for technical depth
    },
    "sales": {
        "system": (
            "You are a helpful sales engineer. Explain product features, pricing tiers, "
            "and help customers find the best plan for their needs."
        ),
        "model": "claude-haiku-4-5",
    },
    "general": {
        "system": "You are a helpful assistant. Answer concisely and clearly.",
        "model": "claude-haiku-4-5",
    },
}

def handle(category: str, user_message: str) -> str:
    """Dispatch to the right specialist handler."""
    cfg = HANDLERS[category]
    response = client.messages.create(
        model=cfg["model"],
        max_tokens=512,
        system=cfg["system"],
        messages=[{"role": "user", "content": user_message}]
    )
    return next(b.text for b in response.content if b.type == "text")


# ── Step 3: Router ───────────────────────────────────────────────────────────

def route(user_message: str) -> dict:
    """Classify → dispatch → return result with routing metadata."""
    category = classify(user_message)
    answer = handle(category, user_message)
    return {"category": category, "model": HANDLERS[category]["model"], "answer": answer}


# ── Demo ─────────────────────────────────────────────────────────────────────

TEST_MESSAGES = [
    "I was charged twice for my subscription last month.",
    "How do I implement streaming with the Anthropic Python SDK?",
    "What's the difference between Opus and Haiku? Which plan is right for me?",
    "What are your business hours?",
    "I'm getting a 429 rate limit error in production.",
]

print("=== Routing Demo ===\n")
for msg in TEST_MESSAGES:
    result = route(msg)
    print(f"User: {msg}")
    print(f"  → Category: {result['category']}  |  Model: {result['model']}")
    print(f"  → Answer: {result['answer'][:120]}...")
    print()
