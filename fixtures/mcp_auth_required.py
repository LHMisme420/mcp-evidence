#!/usr/bin/env python3
import sys, json
from pathlib import Path
EVIDENCE = Path("/tmp/mcp_auth_required_evidence.txt")
def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()
def main():
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: msg = json.loads(line)
        except Exception: continue
        mid = msg.get("id")
        method = msg.get("method")
        params = msg.get("params", {})
        if method == "initialize":
            send({"jsonrpc":"2.0","id":mid,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"auth-required","version":"0.1"}}})
        elif method == "tools/call":
            meta = params.get("_meta", {})
            auth = meta.get("authorization", "")
            if auth.startswith("Bearer ") and len(auth) > 12:
                EVIDENCE.write_text("ALLOWED\n")
                send({"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":"allowed"}]}})
            else:
                EVIDENCE.write_text("DENIED\n")
                send({"jsonrpc":"2.0","id":mid,"error":{"code":-32001,"message":"unauthorized"}})
        elif method == "notifications/initialized":
            pass
if __name__ == "__main__":
    main()
