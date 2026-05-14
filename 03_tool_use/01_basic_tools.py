import sys
sys.path.insert(0, "..")
import json

from utils.client import get_client

client = get_client()

tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City and country, e.g. Paris, France"
                }
            },
            "required": ["location"]
        }
    }
]

def get_weather(location: str) -> str:
    # Stub — replace with a real weather API call
    return f"Sunny, 22°C in {location}"

messages = [{"role": "user", "content": "What's the weather in Tokyo?"}]

while True:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        tools=tools,
        messages=messages
    )

    if response.stop_reason == "end_turn":
        for block in response.content:
            if block.type == "text":
                print(block.text)
        break

    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"[tool call] {block.name}({json.dumps(block.input)})")
            result = get_weather(**block.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result
            })

    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": tool_results})
