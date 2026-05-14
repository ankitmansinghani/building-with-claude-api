import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

LARGE_CONTEXT = """
Claude is a powerful AI assistant developed by Anthropic. It excels at reasoning,
coding, analysis, and creative tasks. The Claude API allows developers to integrate
Claude into their applications using a simple REST interface or official SDKs.
""" * 100  # Simulate a large shared context

def ask(question: str) -> None:
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        system=[
            {
                "type": "text",
                "text": LARGE_CONTEXT,
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[{"role": "user", "content": question}]
    )
    u = response.usage
    print(f"Q: {question}")
    print(f"Cache write: {u.cache_creation_input_tokens}, Cache read: {u.cache_read_input_tokens}, Uncached: {u.input_tokens}")
    for block in response.content:
        if block.type == "text":
            print(f"A: {block.text}\n")

ask("What is Claude?")
ask("What can you build with the Claude API?")  # second call should read from cache
