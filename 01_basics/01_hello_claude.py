import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Say hello and introduce yourself in one sentence."}
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print(f"\nStop reason: {response.stop_reason}")
print(f"Input tokens: {response.usage.input_tokens}")
print(f"Output tokens: {response.usage.output_tokens}")
