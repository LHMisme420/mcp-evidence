# MCP-EVIDENCE

Signed, independently verifiable security observations for MCP.

Each record binds:
- a ground-truth policy
- raw evidence produced by a runnable MCP fixture
- a verdict (CONSISTENT or INCONSISTENT)

The verifier recomputes the digests from the raw files and checks the Ed25519 signature.

## Records
- records/example.json — path injection — INCONSISTENT
- records/airis-001.json — auth fail-open — INCONSISTENT
- records/auth-required-001.json — auth required and enforced — CONSISTENT

## Verify
python3 -m venv .venv
source .venv/bin/activate
pip install cryptography
make verify

## Fixtures
All evidence is produced by the MCP stdio servers in fixtures/:
- mcp_path_injection.py
- mcp_auth_failopen.py
- mcp_auth_required.py

## Layout
- fixtures/   runnable MCP servers
- policies/   ground-truth policies
- evidence/   raw observation artifacts
- records/    signed records
- verifier/   independent verifier
- keys/       public key only

## Signature format
The Ed25519 signature covers the concatenation of three digests:
ground_truth_digest + evidence_digest + verdict_digest

The verifier recomputes all three from the policy file, evidence file, and verdict string, then checks the signature over that exact concatenation.
