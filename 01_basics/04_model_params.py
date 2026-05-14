import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

# --- Temperature: controls randomness (0.0 = deterministic, 1.0 = creative) ---
print("=== Temperature Demo ===")

for temp in [0.0, 0.5, 1.0]:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=60,
        temperature=temp,
        messages=[{"role": "user", "content": "Give me one word to describe the sky."}]
    )
    text = next(b.text for b in response.content if b.type == "text")
    print(f"temperature={temp}: {text.strip()}")

# --- Stop sequences: halt generation at a specific string ---
print("\n=== Stop Sequences Demo ===")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=256,
    stop_sequences=["3."],
    messages=[{"role": "user", "content": "List five reasons to use the Claude API:\n1."}]
)
text = next(b.text for b in response.content if b.type == "text")
print(f"Stop reason: {response.stop_reason}")
print(f"Response (stopped before '3.'):\n1.{text}")

# --- max_tokens: cap output length ---
print("\n=== Max Tokens Demo ===")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=20,
    messages=[{"role": "user", "content": "Explain quantum computing in detail."}]
)
text = next(b.text for b in response.content if b.type == "text")
print(f"Stop reason: {response.stop_reason}")  # "max_tokens" because we capped it
print(f"Truncated response: {text}")
