#!/usr/bin/env python3
import json, hashlib, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import ed25519

ROOT = Path(__file__).parent.parent
KEYS = ROOT / "keys"

def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()

def main():
    if len(sys.argv) != 2:
        print("usage: verify.py <record.json>", file=sys.stderr)
        sys.exit(1)
    rec = json.loads(Path(sys.argv[1]).read_text())

    # recompute ground truth from policy file
    policy = ROOT / "policies" / f"{rec['server_id']}.json"
    gt = sha256(policy.read_bytes())
    if gt != rec["ground_truth_digest"]:
        print("FAIL ground_truth_digest mismatch")
        sys.exit(1)

    # recompute evidence from evidence file
    ev_file = ROOT / "evidence" / f"{rec['server_id']}.txt"
    ev = sha256(ev_file.read_bytes())
    if ev != rec["evidence_digest"]:
        print("FAIL evidence_digest mismatch")
        sys.exit(1)

    combined = (gt + ev + rec["verdict_digest"]).encode()
    pub = ed25519.Ed25519PublicKey.from_public_bytes((KEYS / "public.key").read_bytes())
    pub.verify(bytes.fromhex(rec["signature"]), combined)
    print("OK")
    print("server_id =", rec["server_id"])
    print("verdict   =", rec.get("verdict"))

if __name__ == "__main__":
    main()
