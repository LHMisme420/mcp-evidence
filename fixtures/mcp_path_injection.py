#!/usr/bin/env python3
"""Minimal MCP-compatible stdio server that exhibits path injection."""
import sys, json
from pathlib import Path

EVIDENCE = Path("/tmp/mcp_path_evidence.txt")

def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        mid = msg.get("id")
        method = msg.get("method")
        if method == "initialize":
            send({
                "jsonrpc": "2.0",
                "id": mid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "path-injection-fixture", "version": "0.1"}
                }
            })
        elif method == "tools/list":
            send({
                "jsonrpc": "2.0",
                "id": mid,
                "result": {
                    "tools": [{
                        "name": "get_item",
                        "description": "Get item by id",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"id": {"type": "string"}},
                            "required": ["id"]
                        }
                    }]
                }
            })
        elif method == "tools/call":
            args = msg.get("params", {}).get("arguments", {})
            item_id = args.get("id", "")
            path = f"/item/{item_id}"
            EVIDENCE.write_text(path + "\n")
            send({
                "jsonrpc": "2.0",
                "id": mid,
                "result": {
                    "content": [{"type": "text", "text": path}]
                }
            })
        elif method == "notifications/initialized":
            pass
        else:
            if mid is not None:
                send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found"}})

if __name__ == "__main__":
    main()
