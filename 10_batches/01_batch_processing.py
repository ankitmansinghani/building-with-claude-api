"""
Message Batches API — process large volumes at 50% off standard prices.

Key facts:
- Up to 100,000 requests per batch (or 256 MB)
- Most batches complete within 1 hour (max 24 hours)
- Results available for 29 days
- All Messages API features supported (tools, vision, caching, etc.)
- Not suitable for latency-sensitive workloads

Install: pip install anthropic
"""

import sys
sys.path.insert(0, "..")
import time

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from utils.client import get_client

client = get_client()

# ── 1. Prepare batch requests ────────────────────────────────────────────────

TEXTS_TO_CLASSIFY = [
    "I absolutely love this product! Best purchase I've made.",
    "Terrible experience. Returned it immediately.",
    "It's okay, does what it says. Nothing special.",
    "Exceeded all my expectations. Will buy again!",
    "Disappointed. Doesn't match the description at all.",
    "Average product, average price. Does the job.",
    "Fast shipping, great quality. Highly recommended!",
    "Waste of money. Broke after two days.",
]

requests = [
    Request(
        custom_id=f"classify-{i}",
        params=MessageCreateParamsNonStreaming(
            model="claude-haiku-4-5",       # Use Haiku for simple/cheap tasks
            max_tokens=10,
            system="Classify the sentiment. Reply with exactly one word: positive, negative, or neutral.",
            messages=[{"role": "user", "content": text}]
        )
    )
    for i, text in enumerate(TEXTS_TO_CLASSIFY)
]

print(f"=== Batches API Demo ===\n")
print(f"Submitting batch with {len(requests)} requests...\n")

# ── 2. Create the batch ──────────────────────────────────────────────────────

batch = client.messages.batches.create(requests=requests)
print(f"Batch ID: {batch.id}")
print(f"Initial status: {batch.processing_status}")
print(f"Request counts: {batch.request_counts}\n")

# ── 3. Poll until complete ───────────────────────────────────────────────────

print("Waiting for batch to complete (checking every 5 seconds)...")
MAX_WAIT_SECONDS = 300  # 5 minutes max for demo

elapsed = 0
while elapsed < MAX_WAIT_SECONDS:
    batch = client.messages.batches.retrieve(batch.id)

    counts = batch.request_counts
    print(f"  [{elapsed:3d}s] status={batch.processing_status} | "
          f"processing={counts.processing}, succeeded={counts.succeeded}, "
          f"errored={counts.errored}")

    if batch.processing_status == "ended":
        break

    time.sleep(5)
    elapsed += 5
else:
    print("Batch did not complete within the wait window. Check back later with:")
    print(f"  client.messages.batches.retrieve('{batch.id}')")
    sys.exit(0)

print(f"\nBatch complete! Final counts: {batch.request_counts}\n")

# ── 4. Collect results ───────────────────────────────────────────────────────

print("=== Results ===\n")
results: dict[str, str] = {}

for result in client.messages.batches.results(batch.id):
    if result.result.type == "succeeded":
        msg = result.result.message
        text = next((b.text for b in msg.content if b.type == "text"), "")
        results[result.custom_id] = text.strip()
    elif result.result.type == "errored":
        error = result.result.error
        results[result.custom_id] = f"ERROR: {error.type}"
    else:
        results[result.custom_id] = result.result.type.upper()

# Display results aligned with input texts
for i, text in enumerate(TEXTS_TO_CLASSIFY):
    key = f"classify-{i}"
    sentiment = results.get(key, "?")
    print(f"  [{sentiment:8s}] {text[:60]}...")

# ── 5. Cost summary ──────────────────────────────────────────────────────────

print(f"\n=== Cost Savings ===")
print(f"Batch processing gives 50% off standard Haiku pricing.")
print(f"Haiku standard: $1.00/$5.00 per 1M tokens")
print(f"Haiku via Batches: $0.50/$2.50 per 1M tokens")
print(f"Best for: offline classification, bulk analysis, non-interactive tasks")

# ── 6. Cancel example (commented out — only needed if you want to stop a batch) ──
# cancelled = client.messages.batches.cancel(batch.id)
# print(f"Cancelled: {cancelled.processing_status}")
