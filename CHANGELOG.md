# Changelog

## Unreleased (2026-11-30)

- Head-to-head tests against plain Claude on Opus and Sonnet, on Juice Shop and on a new app (`examples/ledgerly/`). Results and caveats in `examples/head-to-head/RESULTS.md`.
- README reframed: Sinkhound is a tested prompt; on the top model plain Claude is a strong baseline.

## v1.1.0 (2026-11-30)

- Tested on a third-party codebase: OWASP Juice Shop backend, blind. Found 15 of 16 documented backend vulnerabilities plus 29 more. Results in `examples/juice-shop/RESULTS.md`.
- Reports are now written for defenders: each attack is explained in prose with no working exploit payloads, and verification tests use benign probe inputs.
- New `/sinkhound summary` mode, and automatic summary format above 25 findings, so large audits complete reliably.
- Demo app report regenerated with the new format (still 17 of 17, 4 of 4 decoys).

## v1.0.0 (2026-11-30)

First public release.

- Sinkhound agent (`.claude/agents/sinkhound.md`): source-to-sink tracing, authorization matrix, state transitions, secrets, dependencies and CI/CD, configuration and infrastructure, mandatory Deep Pass, and a disprove step before reporting.
- Crypto Exposure Inventory: every RSA dependency mapped to an Ed25519, ECDSA, or hybrid ML-KEM migration path.
- `/sinkhound` slash command with `diff`, `crypto`, and path scopes.
- `examples/vulnerable-app/`: a deliberately vulnerable Flask app, its answer key, and a real Sinkhound report from a blind run.
- SECURITY.md, CONTRIBUTING.md, and issue templates for missed findings and false positives.
