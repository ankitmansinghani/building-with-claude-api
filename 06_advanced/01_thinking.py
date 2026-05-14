import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=16000,
    thinking={"type": "adaptive"},
    messages=[
        {"role": "user", "content": "Solve step by step: if a train travels at 120 km/h and another at 80 km/h start 400 km apart heading toward each other, when do they meet?"}
    ]
)

for block in response.content:
    if block.type == "thinking":
        print(f"[thinking]\n{block.thinking}\n")
    elif block.type == "text":
        print(f"[answer]\n{block.text}")
