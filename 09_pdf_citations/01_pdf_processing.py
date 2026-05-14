"""
PDF processing with the Claude API.

Claude can read PDFs via:
  A) Base64-encoded document block (inline, no extra API needed)
  B) Files API (upload once, reuse across requests) — shown in 02_citations.py

This example uses approach A with a publicly available PDF.
"""

import sys
sys.path.insert(0, "..")
import base64
import urllib.request

from utils.client import get_client

client = get_client()

# Public domain PDF (a short US government document ~50KB)
PDF_URL = "https://www.w3.org/WAI/WCAG21/wcag-2.1.pdf"

print("Downloading sample PDF (this may take a moment)...")
try:
    with urllib.request.urlopen(PDF_URL, timeout=15) as resp:
        pdf_bytes = resp.read()
    print(f"Downloaded {len(pdf_bytes):,} bytes\n")
except Exception as e:
    # Fallback: create a minimal valid PDF in memory for demo purposes
    print(f"Download failed ({e}). Using a minimal synthetic PDF for demo.\n")
    # Minimal 1-page PDF with text content
    pdf_bytes = b"""%PDF-1.4
1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj
2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj
3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj
4 0 obj<</Length 120>>stream
BT /F1 12 Tf 72 720 Td
(Anthropic API Documentation) Tj 0 -20 Td
(Claude supports PDF analysis via base64 document blocks.) Tj
ET
endstream endobj
5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj
xref 0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000274 00000 n
0000000446 00000 n
trailer<</Size 6/Root 1 0 R>>
startxref 523
%%EOF"""

pdf_data = base64.standard_b64encode(pdf_bytes).decode("utf-8")

# ── Single question about the PDF ────────────────────────────────────────────
print("=== Ask a question about the PDF ===\n")

response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=512,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": pdf_data
                    },
                    "title": "Sample PDF Document"
                },
                {
                    "type": "text",
                    "text": "Briefly describe what this document is about in 2-3 sentences."
                }
            ]
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print(f"\nTokens used — input: {response.usage.input_tokens}, output: {response.usage.output_tokens}")

# ── Multiple questions (same PDF, different questions) ───────────────────────
print("\n=== Multiple questions about the same PDF ===\n")

questions = [
    "What are the main topics covered?",
    "What is the most important takeaway?",
]

for q in questions:
    resp = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document",
                        "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": pdf_data
                        }
                    },
                    {"type": "text", "text": q}
                ]
            }
        ]
    )
    answer = next(b.text for b in resp.content if b.type == "text")
    print(f"Q: {q}")
    print(f"A: {answer}\n")

print("Tip: for large PDFs or repeated use, upload via Files API to avoid re-sending base64 each time.")
