import sys
sys.path.insert(0, "..")
import json

from utils.client import get_client

client = get_client()

# --- Define multiple tools ---
tools = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. Tokyo"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "get_population",
        "description": "Get the approximate population of a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "convert_currency",
        "description": "Convert an amount from one currency to another.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {"type": "number"},
                "from_currency": {"type": "string", "description": "ISO code, e.g. USD"},
                "to_currency": {"type": "string", "description": "ISO code, e.g. JPY"}
            },
            "required": ["amount", "from_currency", "to_currency"]
        }
    }
]

# Stub implementations
def get_weather(city: str) -> str:
    data = {"Tokyo": "Sunny, 24°C", "Paris": "Cloudy, 18°C", "New York": "Rainy, 15°C"}
    return data.get(city, f"Clear, 20°C in {city}")

def get_population(city: str) -> str:
    data = {"Tokyo": "13.96 million", "Paris": "2.16 million", "New York": "8.34 million"}
    return data.get(city, f"Approximately 2 million in {city}")

def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    rates = {"USD_JPY": 149.5, "USD_EUR": 0.92, "EUR_USD": 1.09}
    key = f"{from_currency}_{to_currency}"
    rate = rates.get(key, 1.0)
    converted = amount * rate
    return f"{amount} {from_currency} = {converted:.2f} {to_currency}"

TOOL_MAP = {
    "get_weather": get_weather,
    "get_population": get_population,
    "convert_currency": convert_currency,
}

# --- Agentic loop supporting parallel tool calls ---
messages = [
    {"role": "user", "content": "What's the weather and population of Tokyo? Also convert 100 USD to JPY."}
]

print("=== Multiple & Parallel Tool Use ===\n")

while True:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        tools=tools,
        messages=messages
    )

    tool_uses = [b for b in response.content if b.type == "tool_use"]

    if response.stop_reason == "end_turn" or not tool_uses:
        for block in response.content:
            if block.type == "text":
                print("Claude:", block.text)
        break

    # Execute all tool calls (may be parallel)
    tool_results = []
    for block in tool_uses:
        print(f"[tool call] {block.name}({json.dumps(block.input)})")
        result = TOOL_MAP[block.name](**block.input)
        print(f"[tool result] {result}")
        tool_results.append({
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": result
        })

    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": tool_results})

print()

# --- tool_choice: force a specific tool ---
print("=== Forced Tool Choice ===\n")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    tools=tools,
    tool_choice={"type": "tool", "name": "get_weather"},
    messages=[{"role": "user", "content": "Tell me something about Paris."}]
)

for block in response.content:
    if block.type == "tool_use":
        print(f"Forced tool: {block.name}({json.dumps(block.input)})")
