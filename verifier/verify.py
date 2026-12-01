#!/usr/bin/env python3
import json, hashlib, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

KEYS = Path(__file__).parent.parent / "keys"

def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()

def load_pubkey():
    raw = (KEYS / "public.key").read_bytes()
    return ed25519.Ed25519PublicKey.from_public_bytes(raw)

def main():
    if len(sys.argv) != 2:
        print("usage: verify.py <record.json>", file=sys.stderr)
        sys.exit(1)
    rec = json.loads(Path(sys.argv[1]).read_text())
    for k in ("ground_truth_digest", "evidence_digest", "verdict_digest", "signature"):
        if k not in rec:
            print("FAIL missing", k)
            sys.exit(1)
    # recompute a simple combined digest over the three digests
    combined = (rec["ground_truth_digest"] + rec["evidence_digest"] + rec["verdict_digest"]).encode()
    expected = sha256(combined)
    print("combined digest:", expected)
    try:
        pub = load_pubkey()
        sig = bytes.fromhex(rec["signature"])
        pub.verify(sig, combined)
        print("OK signature valid")
    except Exception as e:
        print("FAIL signature:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
