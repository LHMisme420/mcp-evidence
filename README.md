# MCP-EVIDENCE

Minimal evidence-binding skeleton for MCP security observations.

## Records
- records/example.json — fix-path-001 — path_injection — INCONSISTENT
- records/airis-001.json — fix-airis-001 — authentication — INCONSISTENT

## Verify
python3 -m venv .venv
source .venv/bin/activate
pip install cryptography
python verifier/verify.py records/example.json
python verifier/verify.py records/airis-001.json

## Examples

### Path injection (fix-path-001)
Observation from a local run of mcp-openapi-proxy.
A tool with a single path parameter id was called with id="1/evil?injected=1".
Upstream received GET /item/1/evil?injected=1.
Policy required percent-encoding. Verdict: INCONSISTENT.

### Auth fail-open (fix-airis-001)
From airis-mcp-gateway.
When AIRIS_API_KEY is unset, OptionalBearerAuth allows unauthenticated requests to /mcp and /api.
The /process routes use a separate dependency that fails closed.
Observed: unauthenticated /mcp accepted. Verdict: INCONSISTENT.

## Layout
- schemas/   record schema
- policies/  ground-truth policy files
- evidence/  raw observation artifacts
- records/   signed records
- verifier/  independent verifier
- keys/      public key only
