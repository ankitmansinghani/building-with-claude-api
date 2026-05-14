import sys
sys.path.insert(0, "..")

from utils.client import get_client

client = get_client()

# Uses a public image URL — replace with your own
IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png"

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {"type": "url", "url": IMAGE_URL}
                },
                {"type": "text", "text": "Describe what you see in this image."}
            ]
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)
