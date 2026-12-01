# Methodology

Each record binds three layers:

1. Ground truth — the policy file (`policies/<server_id>.json`)
2. Observation — the raw evidence file produced by running a fixture (`evidence/<server_id>.txt`)
3. Verdict — CONSISTENT or INCONSISTENT relative to the policy

The verifier recomputes the SHA-256 of the policy and evidence files, recomputes the verdict digest from the verdict string, and checks the Ed25519 signature over the concatenation of the three digests.

Fixtures live in `fixtures/` and are ordinary Python HTTP servers that implement the behavior under test. Evidence is captured from their stdout when exercised with curl.

Private keys are never committed.
