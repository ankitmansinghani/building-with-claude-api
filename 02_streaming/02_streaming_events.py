import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

# --- Handling raw streaming events (content_block_start, delta, stop) ---
print("=== Raw Streaming Events ===")

with client.messages.stream(
    model="claude-opus-4-6",
    max_tokens=256,
    messages=[{"role": "user", "content": "List three benefits of streaming APIs."}]
) as stream:
    for event in stream:
        event_type = event.type
        if event_type == "message_start":
            print(f"[message_start] input_tokens={event.message.usage.input_tokens}")
        elif event_type == "content_block_start":
            print(f"[content_block_start] type={event.content_block.type}")
        elif event_type == "content_block_delta" and event.delta.type == "text_delta":
            print(event.delta.text, end="", flush=True)
        elif event_type == "content_block_stop":
            print()  # newline after block
        elif event_type == "message_delta":
            print(f"[message_delta] stop_reason={event.delta.stop_reason}, output_tokens={event.usage.output_tokens}")
        elif event_type == "message_stop":
            print("[message_stop]")

# --- Streaming with extended thinking (adaptive) ---
print("\n=== Streaming with Thinking ===")

with client.messages.stream(
    model="claude-opus-4-6",
    max_tokens=4096,
    thinking={"type": "adaptive"},
    messages=[{"role": "user", "content": "What is 17 * 23? Show your reasoning."}]
) as stream:
    for event in stream:
        if event.type == "content_block_start":
            block_type = event.content_block.type
            if block_type == "thinking":
                print("[thinking block started]")
            elif block_type == "text":
                print("[text block started]")
        elif event.type == "content_block_delta":
            if event.delta.type == "thinking_delta":
                print(event.delta.thinking, end="", flush=True)
            elif event.delta.type == "text_delta":
                print(event.delta.text, end="", flush=True)
        elif event.type == "content_block_stop":
            print()

    final = stream.get_final_message()
    print(f"\nTotal tokens — input: {final.usage.input_tokens}, output: {final.usage.output_tokens}")
