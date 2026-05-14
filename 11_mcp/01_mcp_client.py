"""
Model Context Protocol (MCP) — connecting Claude to external tools and data.

MCP is an open protocol that lets you expose tools/resources to Claude from
any server. The Claude API can connect to MCP servers in two ways:

  A) Via the API's mcp_servers parameter (remote MCP servers, API-managed)
  B) Via the Python SDK's MCP helpers (local servers, client-managed)

This file demonstrates approach A: using remote MCP servers via the API.
For approach B (local MCP with tool_runner), see the comments at the end.

Requirements for approach A: none beyond the anthropic SDK.
Requirements for approach B: pip install anthropic[mcp] mcp
"""

import sys
sys.path.insert(0, "..")
import json

from utils.client import get_client

client = get_client()

# ── A: Remote MCP server via API parameter ───────────────────────────────────
# The API connects to the MCP server on your behalf and exposes its tools
# to Claude. Claude can call them like regular tools.

# Example using a public MCP server (replace with your own):
# - GitHub: "https://api.githubcopilot.com/mcp/v1" (requires auth token)
# - Custom servers: any SSE or streamable-HTTP MCP endpoint

print("=== MCP via API mcp_servers parameter ===\n")
print("This example shows the API shape — replace the URL with a real MCP server.\n")

MCP_SERVER_URL = "https://your-mcp-server.example.com/mcp"  # replace with real URL

# Pseudo-demo (will fail without a real server — shows the API shape):
try:
    response = client.beta.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        mcp_servers=[
            {
                "type": "url",
                "url": MCP_SERVER_URL,
                "name": "my-tools",
                # "authorization_token": "Bearer YOUR_TOKEN"  # if auth required
            }
        ],
        messages=[{"role": "user", "content": "Use the available tools to help me."}],
        betas=["mcp-client-2025-04-04"],
    )
    for block in response.content:
        if block.type == "text":
            print(block.text)
except Exception as e:
    print(f"[Expected failure — no real server at {MCP_SERVER_URL}]")
    print(f"Error: {e}\n")


# ── B: Local MCP server with SDK helpers ─────────────────────────────────────
# The SDK can convert MCP tools/prompts/resources to Anthropic API format.
# This lets you run a local MCP server and use tool_runner for the agentic loop.

print("=== MCP via SDK helpers (local server) ===\n")
print("Requires: pip install anthropic[mcp] mcp")
print("Example usage shown below — install deps to run it.\n")

LOCAL_MCP_EXAMPLE = '''
import asyncio
import anthropic
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async_client = anthropic.AsyncAnthropic()

async def main():
    # Connect to a local MCP server (e.g., filesystem server)
    params = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as mcp:
            await mcp.initialize()

            # List available tools
            tools_result = await mcp.list_tools()
            print(f"MCP tools: {[t.name for t in tools_result.tools]}")

            # Build tool runner with MCP tools
            runner = async_client.beta.messages.tool_runner(
                model="claude-opus-4-6",
                max_tokens=1024,
                messages=[{"role": "user", "content": "List the files in /tmp"}],
                tools=[async_mcp_tool(t, mcp) for t in tools_result.tools],
            )
            async for message in runner:
                for block in message.content:
                    if hasattr(block, "text"):
                        print(block.text)

asyncio.run(main())
'''

print("Local MCP example code:")
print(LOCAL_MCP_EXAMPLE)

# ── C: Using MCP prompts and resources ───────────────────────────────────────
print("=== MCP Prompts & Resources ===\n")

MCP_PROMPT_EXAMPLE = '''
from anthropic.lib.tools.mcp import mcp_message, mcp_resource_to_content

# Use an MCP prompt template
prompt_result = await mcp.get_prompt(name="code-review")
messages = [mcp_message(m) for m in prompt_result.messages]

# Use an MCP resource as document context
resource = await mcp.read_resource(uri="file:///path/to/doc.txt")
content_block = mcp_resource_to_content(resource)

response = await async_client.beta.messages.create(
    model="claude-opus-4-6",
    max_tokens=1024,
    messages=[{
        "role": "user",
        "content": [content_block, {"type": "text", "text": "Summarize this."}]
    }]
)
'''

print(MCP_PROMPT_EXAMPLE)
print("MCP enables building modular, reusable tool ecosystems that work with any")
print("MCP-compatible client — not just Claude.")
