import sys
sys.path.insert(0, "..")
import base64
import urllib.request

from utils.client import get_client

client = get_client()

# Download a sample image to encode as base64
# (replace with open("your_image.png", "rb") for a local file)
IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png"

print("Downloading sample image...")
with urllib.request.urlopen(IMAGE_URL) as response:
    image_bytes = response.read()

image_data = base64.standard_b64encode(image_bytes).decode("utf-8")
print(f"Encoded {len(image_bytes)} bytes to base64 ({len(image_data)} chars)\n")

# --- Single image via base64 ---
print("=== Single Image (base64) ===")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": image_data
                    }
                },
                {"type": "text", "text": "Describe this image in one sentence."}
            ]
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

# --- Multiple images in one message ---
print("\n=== Multiple Images ===")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "I'm showing you the same image twice. Confirm they look identical."},
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": "image/png", "data": image_data}
                },
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": "image/png", "data": image_data}
                }
            ]
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print(f"\nInput tokens used: {response.usage.input_tokens}")
print("Tip: use source.type='url' to avoid base64 overhead when the image is publicly accessible.")
