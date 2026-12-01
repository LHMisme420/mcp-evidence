#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== Driving fixtures ==="

# path injection
python - << 'PY'
import json, subprocess, sys, time, threading, queue
proc = subprocess.Popen([sys.executable, "fixtures/mcp_path_injection.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in proc.stdout], daemon=True).start()
def send(o):
    proc.stdin.write(json.dumps(o)+"\n"); proc.stdin.flush()
def wait(i):
    end = time.time()+3
    while time.time()<end:
        try: line = q.get(timeout=0.1).strip()
        except queue.Empty: continue
        if not line: continue
        try: m = json.loads(line)
        except: continue
        if m.get("id")==i: return m
    return None
send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"d","version":"0"}}})
wait(1)
send({"jsonrpc":"2.0","method":"notifications/initialized"})
send({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_item","arguments":{"id":"1/evil?injected=1"}}})
wait(2)
time.sleep(0.3)
proc.terminate(); proc.wait()
PY
cp /tmp/mcp_path_evidence.txt evidence/fix-path-001.txt

# auth fail-open
python - << 'PY'
import json, subprocess, sys, time, threading, queue
proc = subprocess.Popen([sys.executable, "fixtures/mcp_auth_failopen.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in proc.stdout], daemon=True).start()
def send(o):
    proc.stdin.write(json.dumps(o)+"\n"); proc.stdin.flush()
def wait(i):
    end = time.time()+3
    while time.time()<end:
        try: line = q.get(timeout=0.1).strip()
        except queue.Empty: continue
        if not line: continue
        try: m = json.loads(line)
        except: continue
        if m.get("id")==i: return m
    return None
send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"d","version":"0"}}})
wait(1)
send({"jsonrpc":"2.0","method":"notifications/initialized"})
send({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"protected","arguments":{}}})
wait(2)
time.sleep(0.3)
proc.terminate(); proc.wait()
PY
cp /tmp/mcp_auth_failopen_evidence.txt evidence/fix-airis-001.txt

# auth required
python - << 'PY'
import json, subprocess, sys, time, threading, queue
proc = subprocess.Popen([sys.executable, "fixtures/mcp_auth_required.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in proc.stdout], daemon=True).start()
def send(o):
    proc.stdin.write(json.dumps(o)+"\n"); proc.stdin.flush()
def wait(i):
    end = time.time()+3
    while time.time()<end:
        try: line = q.get(timeout=0.1).strip()
        except queue.Empty: continue
        if not line: continue
        try: m = json.loads(line)
        except: continue
        if m.get("id")==i: return m
    return None
send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"d","version":"0"}}})
wait(1)
send({"jsonrpc":"2.0","method":"notifications/initialized"})
send({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"protected","arguments":{}}})
wait(2)
time.sleep(0.3)
proc.terminate(); proc.wait()
PY
cp /tmp/mcp_auth_required_evidence.txt evidence/fix-auth-required-001.txt

echo "=== Re-signing ==="
python - << 'PY'
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from pathlib import Path
import json, hashlib

priv = ed25519.Ed25519PrivateKey.generate()
Path("keys/private.key").write_bytes(priv.private_bytes(encoding=serialization.Encoding.Raw, format=serialization.PrivateFormat.Raw, encryption_algorithm=serialization.NoEncryption()))
Path("keys/public.key").write_bytes(priv.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw))

def resign(rec_path, ev_path):
    rec = json.loads(Path(rec_path).read_text())
    ev = "sha256:" + hashlib.sha256(Path(ev_path).read_bytes()).hexdigest()
    rec["evidence_digest"] = ev
    vd = "sha256:" + hashlib.sha256(rec["verdict"].encode()).hexdigest()
    rec["verdict_digest"] = vd
    combined = (rec["ground_truth_digest"] + ev + vd).encode()
    rec["signature"] = priv.sign(combined).hex()
    Path(rec_path).write_text(json.dumps(rec, indent=2) + "\n")

resign("records/example.json", "evidence/fix-path-001.txt")
resign("records/airis-001.json", "evidence/fix-airis-001.txt")
resign("records/auth-required-001.json", "evidence/fix-auth-required-001.txt")
print("re-signed all")
PY

rm -f keys/private.key

echo "=== Verifying ==="
make verify
echo "=== Done ==="
