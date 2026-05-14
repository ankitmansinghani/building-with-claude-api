import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

# XML tags help Claude distinguish sections of a prompt clearly.
# They reduce ambiguity and improve output quality on complex tasks.

# --- Example 1: structured context with XML ---
print("=== XML-Structured Context ===\n")

document = """
The Anthropic API supports streaming, tool use, vision, and extended thinking.
Pricing is based on input and output token counts.
Rate limits vary by tier and model.
"""

question = "What features does the API support?"

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": f"""
<document>
{document.strip()}
</document>

<question>
{question}
</question>

Answer the question using only information from the document above.
"""
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

# --- Example 2: few-shot examples with XML ---
print("\n=== XML Few-Shot Examples ===\n")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=256,
    system="You are a sentiment classifier. Output only: positive, negative, or neutral.",
    messages=[
        {
            "role": "user",
            "content": """
<examples>
  <example>
    <input>I love this product, it works perfectly!</input>
    <output>positive</output>
  </example>
  <example>
    <input>Terrible experience, never buying again.</input>
    <output>negative</output>
  </example>
  <example>
    <input>The package arrived on Tuesday.</input>
    <output>neutral</output>
  </example>
</examples>

<input>The API documentation is really well written and easy to follow.</input>
"""
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(f"Classification: {block.text.strip()}")

# --- Example 3: structured instructions and constraints ---
print("\n=== XML Instructions + Constraints ===\n")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": """
<task>Summarize the following article.</task>

<constraints>
  <constraint>Maximum 3 sentences</constraint>
  <constraint>Use plain language, no jargon</constraint>
  <constraint>Focus on actionable takeaways</constraint>
</constraints>

<article>
Prompt caching in the Anthropic API allows developers to cache large, stable portions
of their prompts (system prompts, documents, tool definitions) so that repeated API
calls reuse the cached tokens at a fraction of the cost. To enable caching, add a
cache_control block with type "ephemeral" to the content you want cached. The API
reports cache_creation_input_tokens and cache_read_input_tokens in the usage object
so you can verify hits and measure savings. Caching is especially valuable for
multi-turn conversations, RAG pipelines with shared context, and batch processing
tasks that share a common system prompt.
</article>
"""
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)
