.PHONY: verify
verify:
	python verifier/verify.py records/example.json
	python verifier/verify.py records/airis-001.json
	python verifier/verify.py records/auth-required-001.json
