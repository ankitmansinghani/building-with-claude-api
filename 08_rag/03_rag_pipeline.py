"""
Full RAG pipeline: chunk → index → retrieve → generate.

This combines chunking (from 01_text_chunking.py) with BM25 retrieval
(from 02_bm25_search.py) into a complete question-answering system.

For semantic/embedding-based search, swap the BM25Retriever for a
vector store (e.g., using Voyage AI, OpenAI, or sentence-transformers).
"""

import sys
sys.path.insert(0, "..")
import re

from rank_bm25 import BM25Okapi
from utils.client import get_client

client = get_client()

# ── 1. Source documents ─────────────────────────────────────────────────────

DOCS = {
    "api_guide.txt": """
The Anthropic API uses REST over HTTPS. Authentication is via the x-api-key header.
The primary endpoint is POST /v1/messages. You set the model, max_tokens, and messages array.
Responses include a content array of blocks (text, tool_use, thinking) and a usage object
with input_tokens and output_tokens counts.

Rate limits depend on your tier. The default tier allows 500 RPM and 100K TPM.
You can check remaining quota in the response headers (x-ratelimit-remaining-requests,
x-ratelimit-remaining-tokens). When you hit a rate limit, the API returns HTTP 429.
The SDK retries automatically with exponential backoff (default max_retries=2).
""",
    "models.txt": """
Claude Opus 4.6 is Anthropic's most intelligent model. It supports adaptive thinking,
128K max output tokens, and a 200K context window (1M in beta). Best for complex reasoning,
coding, and agentic tasks. Costs $5/M input tokens and $25/M output tokens.

Claude Sonnet 4.6 balances speed and intelligence. It supports adaptive thinking and
has a 200K context window (1M in beta). Costs $3/M input and $15/M output tokens.

Claude Haiku 4.5 is the fastest and most cost-effective model. Ideal for simple tasks,
classification, and high-volume workloads. Costs $1/M input and $5/M output tokens.
All models support vision, tool use, streaming, and structured outputs.
""",
    "features.txt": """
Streaming: Use client.messages.stream() to receive tokens as they are generated.
This improves perceived latency in user-facing applications.

Tool use: Define tools with a JSON schema. Claude calls them when needed.
The SDK's tool runner handles the agentic loop automatically.

Prompt caching: Add cache_control: {type: "ephemeral"} to stable content.
Cache reads cost ~0.1x the normal input price. Write cost is ~1.25x.
Cache entries expire after 5 minutes by default; use ttl: "1h" for longer.

Batches API: Submit up to 100,000 requests asynchronously at 50% of standard prices.
Results are available for 29 days. Use for non-latency-sensitive bulk processing.
""",
}


# ── 2. Chunking ──────────────────────────────────────────────────────────────

def chunk_by_paragraph(text: str, source: str) -> list[dict]:
    chunks = []
    for para in text.split("\n\n"):
        para = para.strip()
        if len(para) > 30:
            chunks.append({"source": source, "text": para})
    return chunks


corpus: list[dict] = []
for filename, content in DOCS.items():
    corpus.extend(chunk_by_paragraph(content, filename))

print(f"Built corpus: {len(corpus)} chunks from {len(DOCS)} documents\n")


# ── 3. BM25 index ────────────────────────────────────────────────────────────

def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


bm25 = BM25Okapi([tokenize(c["text"]) for c in corpus])


def retrieve(query: str, top_k: int = 3) -> list[dict]:
    scores = bm25.get_scores(tokenize(query))
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    return [{"score": scores[i], **corpus[i]} for i in ranked[:top_k]]


# ── 4. Generate answer ───────────────────────────────────────────────────────

def answer(question: str, top_k: int = 3) -> str:
    chunks = retrieve(question, top_k)
    context = "\n\n".join(
        f"[Source: {c['source']}]\n{c['text']}" for c in chunks
    )

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        system=(
            "You are a helpful assistant. Answer questions using ONLY the provided context. "
            "If the answer is not in the context, say 'I don't have that information.'"
        ),
        messages=[
            {
                "role": "user",
                "content": f"<context>\n{context}\n</context>\n\n<question>{question}</question>"
            }
        ]
    )
    return next(b.text for b in response.content if b.type == "text")


# ── 5. Demo ──────────────────────────────────────────────────────────────────

QUESTIONS = [
    "What happens when I hit the rate limit?",
    "Which model should I use for bulk classification at lowest cost?",
    "How does prompt caching pricing work?",
    "Can I process thousands of requests at once?",
]

print("=== RAG Pipeline Q&A ===\n")
for q in QUESTIONS:
    retrieved = retrieve(q, top_k=2)
    print(f"Q: {q}")
    print(f"  Retrieved from: {[c['source'] for c in retrieved]}")
    print(f"  A: {answer(q)}\n")
