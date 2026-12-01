# MCP-EVIDENCE

Minimal evidence-binding skeleton for MCP security observations.

## What is here
- One controlled policy (`policies/fix-path-001.json`)
- One raw observation (`evidence/fix-path-001.txt`)
- One signed record that binds both (`records/example.json`)
- A verifier that recomputes the digests from the raw files and checks the Ed25519 signature

## Verify
python3 -m venv .venv
source .venv/bin/activate
pip install cryptography
python verifier/verify.py records/example.json

## How the evidence was produced
The observation in `evidence/fix-path-001.txt` came from a local run of
mcp-openapi-proxy against a spec that declared a single path parameter id.

Calling the generated tool with id="1/evil?injected=1" produced the upstream request:

GET /item/1/evil?injected=1 HTTP/1.1

The policy required path parameters to be percent-encoded. The observed request
did not match, so the verdict is INCONSISTENT.

## Layout
- schemas/   record schema
- policies/  ground-truth policy files
- evidence/  raw observation artifacts
- records/   signed records
- verifier/  independent verifier
- keys/      public key only
