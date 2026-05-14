import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

print("Streaming response:")
print("-" * 40)

with client.messages.stream(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Write a short poem about APIs."}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)

final = stream.get_final_message()
print(f"\n\nTotal output tokens: {final.usage.output_tokens}")
