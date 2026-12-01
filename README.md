# MCP-EVIDENCE

Controlled fixture dataset for MCP authorization and path-handling behavior.

## Layout
- schemas/     JSON Schema for records
- records/     signed observation records
- verifier/    independent verifier
- keys/        Ed25519 keypair (local only)
- fixtures/    controlled MCP servers (not yet)
- policies/    ground-truth policies (not yet)

## Verify a record
source .venv/bin/activate
python verifier/verify.py records/example.json
