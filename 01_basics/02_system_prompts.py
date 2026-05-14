import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    system="You are a concise technical assistant. Answer in bullet points only.",
    messages=[
        {"role": "user", "content": "What are the key features of the Claude API?"}
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)
