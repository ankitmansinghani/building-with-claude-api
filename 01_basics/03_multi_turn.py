import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

messages = []

def chat(user_message: str) -> str:
    messages.append({"role": "user", "content": user_message})
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=messages
    )
    assistant_text = next(b.text for b in response.content if b.type == "text")
    messages.append({"role": "assistant", "content": assistant_text})
    return assistant_text

print(chat("My name is Alice and I love Python."))
print()
print(chat("What's my name and what do I love?"))
