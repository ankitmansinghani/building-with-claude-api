"""
Parallelization — run multiple Claude API calls concurrently.

Use when:
- Tasks are independent (no output of one needed by another)
- Latency matters (parallel > sequential for fan-out operations)
- Examples: analyze multiple documents, generate variations, map-reduce

Python's asyncio + AsyncAnthropic enables true concurrent API calls.
For I/O-bound work, threading (concurrent.futures) also works.
"""

import sys
sys.path.insert(0, "..")
import asyncio
import time

import anthropic
from dotenv import load_dotenv

load_dotenv()


# ── Async parallelization (recommended) ─────────────────────────────────────

async_client = anthropic.AsyncAnthropic()


async def summarize(doc_id: str, text: str) -> dict:
    """Summarize a single document asynchronously."""
    response = await async_client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=128,
        system="Summarize in one sentence.",
        messages=[{"role": "user", "content": text}]
    )
    return {
        "id": doc_id,
        "summary": next(b.text for b in response.content if b.type == "text"),
        "tokens": response.usage.input_tokens + response.usage.output_tokens
    }


DOCUMENTS = {
    "doc1": "The Anthropic API supports streaming via server-sent events. This lets applications display tokens as they are generated, dramatically improving perceived latency for users who would otherwise wait for the entire response.",
    "doc2": "Tool use allows Claude to call external functions during a conversation. You define tools with a JSON schema. Claude decides when to call them and the SDK handles the agentic loop automatically.",
    "doc3": "Prompt caching stores stable portions of your prompt on Anthropic's servers. Cached tokens cost about 10% of the normal input price to read. Cache entries expire after 5 minutes or 1 hour depending on the TTL setting.",
    "doc4": "The Batches API processes asynchronous workloads at 50% of standard prices. You can submit up to 100,000 requests per batch. Results are stored for 29 days and retrieved via a streaming results endpoint.",
    "doc5": "Extended thinking gives Claude time to reason before answering. On Opus 4.6, use thinking: {type: adaptive}. Claude automatically decides how much reasoning to apply based on problem complexity.",
}


async def parallel_summarize() -> None:
    print("=== Parallel Summarization (asyncio) ===\n")

    start = time.perf_counter()

    # Launch all tasks concurrently
    tasks = [summarize(doc_id, text) for doc_id, text in DOCUMENTS.items()]
    results = await asyncio.gather(*tasks)

    elapsed = time.perf_counter() - start
    total_tokens = sum(r["tokens"] for r in results)

    for r in results:
        print(f"  [{r['id']}] {r['summary'][:80]}...")

    print(f"\n  Processed {len(results)} docs in {elapsed:.2f}s ({total_tokens} tokens total)")
    print(f"  Sequential estimate: ~{elapsed * len(results):.1f}s  →  {elapsed:.2f}s parallel")


# ── Map-Reduce pattern ───────────────────────────────────────────────────────

async def analyze(aspect: str, combined_text: str) -> str:
    """Analyze a specific aspect of the combined text."""
    response = await async_client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=128,
        messages=[{
            "role": "user",
            "content": f"In 1–2 sentences, analyze the {aspect} of these API features:\n\n{combined_text}"
        }]
    )
    return next(b.text for b in response.content if b.type == "text")


async def map_reduce() -> None:
    print("\n=== Map-Reduce: Parallel analysis → Synthesis ===\n")

    combined = " ".join(DOCUMENTS.values())

    # MAP: analyze different aspects in parallel
    aspects = ["main capabilities", "cost optimization strategies", "developer experience"]
    tasks = [analyze(aspect, combined) for aspect in aspects]
    analyses = await asyncio.gather(*tasks)

    for aspect, analysis in zip(aspects, analyses):
        print(f"  [{aspect}]\n  {analysis}\n")

    # REDUCE: synthesize into a single executive summary
    synthesis_input = "\n".join(
        f"- {aspect}: {analysis}"
        for aspect, analysis in zip(aspects, analyses)
    )

    response = await async_client.messages.create(
        model="claude-opus-4-6",
        max_tokens=256,
        system="You are a technical writer. Combine the following analyses into a coherent paragraph.",
        messages=[{"role": "user", "content": synthesis_input}]
    )
    summary = next(b.text for b in response.content if b.type == "text")
    print(f"  [Synthesis]\n  {summary}")


# ── Variation generation ─────────────────────────────────────────────────────

async def generate_variations() -> None:
    print("\n=== Parallel Variation Generation ===\n")

    base_message = "Our new API feature reduces your costs by up to 90%."
    tones = ["formal", "casual", "technical", "marketing"]

    async def rewrite(tone: str) -> tuple[str, str]:
        response = await async_client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=64,
            messages=[{
                "role": "user",
                "content": f"Rewrite in a {tone} tone (one sentence): {base_message}"
            }]
        )
        return tone, next(b.text for b in response.content if b.type == "text")

    results = await asyncio.gather(*[rewrite(tone) for tone in tones])

    print(f"  Original: {base_message}\n")
    for tone, variation in results:
        print(f"  [{tone:12s}] {variation.strip()}")


# ── Run all demos ─────────────────────────────────────────────────────────────

async def main():
    await parallel_summarize()
    await map_reduce()
    await generate_variations()


asyncio.run(main())
