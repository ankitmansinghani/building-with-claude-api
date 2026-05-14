"""
Text chunking strategies for RAG (Retrieval-Augmented Generation).

Before sending documents to Claude, you need to split them into chunks
that fit within context limits and can be retrieved individually.
"""

import sys
sys.path.insert(0, "..")

SAMPLE_TEXT = """
The Anthropic API provides several powerful features for building AI applications.
Streaming allows you to display responses token by token, improving perceived latency.
Tool use lets Claude call external functions to fetch real-time data or perform actions.
Vision enables Claude to analyze images, charts, and PDFs.
Extended thinking gives Claude more time to reason through complex problems.
Prompt caching reduces costs by reusing stable context across multiple requests.

Rate limits are applied per API key and vary by tier. The default tier allows
500 requests per minute (RPM) and 100,000 tokens per minute (TPM). Higher tiers
are available for production workloads with greater throughput requirements.

Models available include Claude Opus 4.6 (most powerful), Claude Sonnet 4.6 (balanced),
and Claude Haiku 4.5 (fastest and most cost-effective). Each model has a 200K token
context window, with 1M context available in beta via a special header.

Pricing is per million tokens. Opus costs $5 input / $25 output per million tokens.
Sonnet costs $3 input / $15 output. Haiku costs $1 input / $5 output.
Prompt caching reduces input costs by up to 90% for cached portions.

The Batches API processes large volumes of requests asynchronously at 50% of
standard prices. Batches can contain up to 100,000 requests and complete within
24 hours, making them ideal for offline processing tasks.
"""


def chunk_fixed_size(text: str, chunk_size: int = 200, overlap: int = 40) -> list[str]:
    """Split text into fixed-size chunks with overlap (character-based)."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]


def chunk_by_paragraph(text: str) -> list[str]:
    """Split text by blank lines (paragraph boundaries)."""
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def chunk_by_sentence(text: str, sentences_per_chunk: int = 2) -> list[str]:
    """Split text into chunks of N sentences."""
    # Simple sentence splitter (for production use nltk or spacy)
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks = []
    for i in range(0, len(sentences), sentences_per_chunk):
        chunk = " ".join(sentences[i:i + sentences_per_chunk])
        if chunk:
            chunks.append(chunk)
    return chunks


def chunk_recursive(text: str, max_size: int = 300) -> list[str]:
    """Recursively split on separators: paragraphs → sentences → words."""
    if len(text) <= max_size:
        return [text.strip()] if text.strip() else []

    # Try paragraph split first
    if "\n\n" in text:
        parts = text.split("\n\n")
        result = []
        current = ""
        for part in parts:
            if len(current) + len(part) < max_size:
                current = (current + "\n\n" + part).strip()
            else:
                if current:
                    result.append(current)
                current = part.strip()
        if current:
            result.append(current)
        return result

    # Fall back to sentence split
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    result = []
    current = ""
    for sent in sentences:
        if len(current) + len(sent) < max_size:
            current = (current + " " + sent).strip()
        else:
            if current:
                result.append(current)
            current = sent
    if current:
        result.append(current)
    return result


# --- Demo ---
print("=== Chunking Strategies ===\n")

strategies = {
    "Fixed size (200 chars, 40 overlap)": chunk_fixed_size(SAMPLE_TEXT, 200, 40),
    "By paragraph": chunk_by_paragraph(SAMPLE_TEXT),
    "By sentence (2 per chunk)": chunk_by_sentence(SAMPLE_TEXT, 2),
    "Recursive (max 300 chars)": chunk_recursive(SAMPLE_TEXT, 300),
}

for name, chunks in strategies.items():
    print(f"--- {name} ---")
    print(f"  Chunks: {len(chunks)}")
    print(f"  Avg length: {sum(len(c) for c in chunks) / len(chunks):.0f} chars")
    print(f"  First chunk: \"{chunks[0][:80]}...\"")
    print()

# Best practice: add metadata to each chunk for retrieval
print("--- Chunks with metadata ---")
chunks = chunk_by_paragraph(SAMPLE_TEXT)
indexed_chunks = [
    {"id": i, "text": chunk, "char_count": len(chunk)}
    for i, chunk in enumerate(chunks)
]
for c in indexed_chunks[:2]:
    print(f"  [{c['id']}] ({c['char_count']} chars) {c['text'][:80]}...")
