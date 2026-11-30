# Changelog

## v1.0.0 (2026-11-30)

First public release.

- Sinkhound agent (`.claude/agents/sinkhound.md`): source-to-sink tracing, authorization matrix, state transitions, secrets, dependencies and CI/CD, configuration and infrastructure, mandatory Deep Pass, and a disprove step before reporting.
- Crypto Exposure Inventory: every RSA dependency mapped to an Ed25519, ECDSA, or hybrid ML-KEM migration path.
- `/sinkhound` slash command with `diff`, `crypto`, and path scopes.
- `examples/vulnerable-app/`: a deliberately vulnerable Flask app, its answer key, and a real Sinkhound report from a blind run.
- SECURITY.md, CONTRIBUTING.md, and issue templates for missed findings and false positives.
