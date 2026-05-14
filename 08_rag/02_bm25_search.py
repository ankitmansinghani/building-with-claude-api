"""
BM25 keyword search for RAG.

BM25 (Best Match 25) is a classic, effective retrieval algorithm that ranks
documents by term frequency with length normalization. No embeddings needed —
great for keyword-heavy queries and as a complement to semantic search.

Install: pip install rank-bm25
"""

import sys
sys.path.insert(0, "..")

from rank_bm25 import BM25Okapi
from utils.client import get_client

client = get_client()

# --- Build a small document corpus ---
DOCUMENTS = [
    "The Claude API supports streaming responses using server-sent events for real-time output.",
    "Tool use allows Claude to call external functions and retrieve live data during a conversation.",
    "Prompt caching reduces API costs by reusing stable context like system prompts and documents.",
    "Vision capabilities let Claude analyze images, screenshots, and PDF documents.",
    "Extended thinking gives Claude additional reasoning time for complex math and logic problems.",
    "The Batches API processes up to 100,000 requests asynchronously at 50% of standard prices.",
    "Rate limits are enforced per API key: requests per minute (RPM) and tokens per minute (TPM).",
    "Claude Opus 4.6 is the most powerful model; Haiku 4.5 is the fastest and cheapest.",
    "Multi-turn conversations require sending the full message history with each API request.",
    "Structured outputs constrain Claude to return valid JSON matching a schema you define.",
]


def tokenize(text: str) -> list[str]:
    """Simple whitespace + lowercase tokenizer."""
    import re
    return re.findall(r"\w+", text.lower())


# Build BM25 index
tokenized_corpus = [tokenize(doc) for doc in DOCUMENTS]
bm25 = BM25Okapi(tokenized_corpus)


def search(query: str, top_k: int = 3) -> list[tuple[float, str]]:
    """Return top_k (score, document) pairs for the query."""
    tokenized_query = tokenize(query)
    scores = bm25.get_scores(tokenized_query)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    return [(scores[i], DOCUMENTS[i]) for i, _ in ranked[:top_k]]


# --- Demo BM25 retrieval ---
queries = [
    "how to reduce API costs",
    "analyze images and PDFs",
    "process many requests in bulk",
    "conversation history management",
]

print("=== BM25 Keyword Search ===\n")
for query in queries:
    results = search(query, top_k=2)
    print(f"Query: \"{query}\"")
    for rank, (score, doc) in enumerate(results, 1):
        print(f"  [{rank}] (score={score:.3f}) {doc[:80]}...")
    print()


# --- RAG: retrieve then answer ---
print("=== BM25-Powered RAG ===\n")

user_question = "What options do I have to lower my API bill?"

retrieved = search(user_question, top_k=3)
context = "\n".join(f"- {doc}" for _, doc in retrieved)

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": f"""Answer the question using only the context below.

<context>
{context}
</context>

<question>{user_question}</question>"""
        }
    ]
)

print(f"Question: {user_question}\n")
print("Retrieved context:")
for score, doc in retrieved:
    print(f"  (score={score:.2f}) {doc[:80]}...")
print()
for block in response.content:
    if block.type == "text":
        print("Answer:", block.text)
