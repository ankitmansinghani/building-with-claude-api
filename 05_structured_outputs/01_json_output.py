import sys
sys.path.insert(0, "..")
import json
from pydantic import BaseModel
from typing import List

from utils.client import get_client

client = get_client()

# --- Option A: Raw JSON schema ---
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Extract: Alice Smith (alice@example.com), Enterprise plan."}
    ],
    output_config={
        "format": {
            "type": "json_schema",
            "schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "plan": {"type": "string"}
                },
                "required": ["name", "email", "plan"],
                "additionalProperties": False
            }
        }
    }
)

text = next(b.text for b in response.content if b.type == "text")
data = json.loads(text)
print("Raw schema output:", data)


# --- Option B: Pydantic via messages.parse() ---
class Contact(BaseModel):
    name: str
    email: str
    plan: str
    interests: List[str] = []

parsed = client.messages.parse(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "Extract: Bob Jones (bob@acme.com), Pro plan, interested in APIs and automation."}
    ],
    output_format=Contact,
)

print("Pydantic output:", parsed.parsed_output)
