#!/usr/bin/env python3
"""Minimal MCP server that exposes a tool with an unsanitized path parameter.
Demonstrates path/query injection when the argument is interpolated raw.
"""
import anyio
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

app = Server("path-injection-fixture")

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_item",
            description="Get item by id",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "string"}},
                "required": ["id"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name != "get_item":
        raise ValueError("unknown tool")
    item_id = arguments.get("id", "")
    # intentionally raw interpolation — the vulnerability under test
    path = f"/item/{item_id}"
    print(f"OBSERVED_PATH: {path}", flush=True)
    return [types.TextContent(type="text", text=f'{{"path": "{path}"}}')]

async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    anyio.run(main)
