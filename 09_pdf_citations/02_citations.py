"""
Citations: Claude can return exact quotes from source documents.

When citations are enabled on a document block, Claude backs its claims
with specific excerpts — useful for RAG, research, and compliance use cases.

Citation blocks appear inline in the response content as "char_location"
or "page_location" references pointing back to the source document.
"""

import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

# A technical document to cite from
DOCUMENT_TEXT = """
The Anthropic API provides multiple pricing tiers. The default tier is suitable for
development and testing, with limits of 500 requests per minute (RPM) and 100,000
tokens per minute (TPM). Build tier 1 supports up to 1,000 RPM and 200,000 TPM,
while Build tier 2 allows 2,000 RPM and 400,000 TPM.

Prompt caching is one of the most effective cost optimization strategies. By adding
cache_control markers to stable content (system prompts, documents, tool definitions),
you can reduce input costs by up to 90% for cached portions. Cache entries are stored
for 5 minutes by default, with an option for 1-hour TTL.

The Batches API offers another major cost saving: 50% off standard prices for
asynchronous processing. Batches can contain up to 100,000 requests and results
are available for 29 days after batch completion. This is ideal for non-latency-
sensitive tasks like bulk classification or offline analysis.

Extended thinking enables Claude to reason more deeply before responding. On
Claude Opus 4.6, use thinking: {type: "adaptive"} — Claude will automatically
decide how much thinking to apply based on problem complexity, with no need to
set a fixed budget_tokens.
"""

print("=== Document Citations ===\n")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "text",
                        "media_type": "text/plain",
                        "data": DOCUMENT_TEXT
                    },
                    "title": "API Pricing & Features Guide",
                    "citations": {"enabled": True}
                },
                {
                    "type": "text",
                    "text": (
                        "What are the main ways to reduce Claude API costs? "
                        "Cite the document for each point."
                    )
                }
            ]
        }
    ]
)

# Citations appear as separate content blocks referencing source locations
for block in response.content:
    if block.type == "text":
        print(block.text)
    elif block.type == "citations":
        print(f"\n[Citations found: {len(block.citations)} references]")
        for i, citation in enumerate(block.citations, 1):
            print(f"  [{i}] chars {citation.start_char_index}–{citation.end_char_index}: "
                  f"\"{citation.cited_text[:80]}...\"")

# Check the raw content blocks for structured citation data
print("\n--- Raw content blocks ---")
for i, block in enumerate(response.content):
    print(f"  Block {i}: type={block.type}")
    if hasattr(block, "text"):
        print(f"    text preview: {block.text[:100]}")

print(f"\nInput tokens: {response.usage.input_tokens}")
print(f"Output tokens: {response.usage.output_tokens}")
print("\nTip: citations work with document blocks (text/plain, base64 PDF, file_id).")
print("They do NOT work with structured outputs (output_config.format).")
