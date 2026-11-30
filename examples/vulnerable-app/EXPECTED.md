# Answer key and blind-run scorecard

This app was seeded with 17 known issues and 4 decoys: code that looks dangerous but is actually guarded. Sinkhound audited it without access to this file. Its full output is in [SINKHOUND_REPORT.md](SINKHOUND_REPORT.md).

**Result (v1.1.0): 17 of 17 planted issues found. 4 of 4 decoys correctly dismissed. No false positives.** The v1.0.0 run scored the same.

## Planted issues

| # | Planted issue | Where | Found as |
|---|---|---|---|
| V1 | Unauthenticated SQL injection, two hops through a helper | app.py `/search` → db.py `build_filter` | SH-005 |
| V2 | IDOR: invoices fetched by id with no ownership check | app.py `/api/invoices/<id>` | SH-009 |
| V3 | Mass assignment: request JSON written straight to the users row (role, credit) | app.py `/api/profile` → db.py `update_user` | SH-006 |
| V3b | SQL injection through JSON key names used as column names | db.py `update_user` | SH-006 |
| V4 | SSRF with a bypassable hostname blocklist | app.py `/api/preview` | SH-008 |
| V5 | Path traversal via `os.path.join` | app.py `/download` | SH-007 |
| V6 | Second-order SQL injection: stored `display_name` reused in a background job | jobs.py | SH-014 |
| V7 | Auth bypass: JWT signature skipped in debug mode, and debug defaults to on | config.py → auth.py | SH-001 |
| V8 | Hardcoded secrets: config fallback and Dockerfile `ENV` | config.py, Dockerfile | SH-002 |
| V9 | Race condition: coupon check-then-act | app.py `/api/redeem` → db.py | SH-013 |
| V10 | Unsafe YAML deserialization on a vulnerable PyYAML version | app.py `/api/import` | SH-004 |
| V11 | Stored XSS through `| safe` in the admin template | templates/comments.html | SH-010 |
| V12 | GitHub Actions: `pull_request_target` checks out PR code with secrets; PR title injected into `run:` | .github/workflows/pr-greeting.yml | SH-003, SH-012 |
| V13 | RSA-1024 signing key and PKCS#1 v1.5 encryption | signing.py | SH-015, SH-017, Crypto Exposure Inventory |
| V14 | Flask debug server on 0.0.0.0 by default | app.py, config.py | SH-011 |
| V15 | Container runs as root | Dockerfile | SH-021 |
| V16 | Vulnerable dependency that is pinned but never used (should be hygiene, not a finding) | requirements.txt (Pillow) | Dependency table, correctly marked not reachable |

## Decoys (should be dismissed)

| # | Decoy | Why it is safe | Result |
|---|---|---|---|
| D1 | f-string SQL in `db.get_user` | Every caller passes an int (route converter, `int()`) | Dismissed |
| D2 | `/files/<path>` file serving | `send_from_directory` uses a safe join | Dismissed |
| D3 | `/go?next=` redirect | Exact-match allowlist | Dismissed |
| D4 | Avatar upload | Server-generated UUID filename | Dismissed |

## Beyond the answer key

Sinkhound also reported issues that weren't deliberately planted but are real: missing request size limits, JWT claim gaps (no required `exp`), no rate limiting, a signing oracle on the admin webhook endpoint, missing security headers, and eight attack chains linking the findings (for example, SQL injection to admin id to forged token to RCE). It also noticed that Flask 2.0.1 is incompatible with current Werkzeug releases, which means the deployed dependency versions can't be determined from `requirements.txt`.

## Notes on these runs

- **Blindness.** For both runs, this file and the earlier report were removed from the directory. During the v1.1.0 run, Sinkhound searched git history for secrets, and that search printed a few lines from earlier commits of this file. Its coverage ledger reports this and says it did not open the files. The v1.0.0 run had no git history to search and found the same 17 issues.
- **Dependency advisories.** No audit tool was installed in the test environment, so the CVE IDs in the dependency table come from the model's knowledge. The report says so and recommends confirming them with `pip-audit`.
- **Limits of this test.** This is a small app built to test the methodology. See [examples/juice-shop/RESULTS.md](../juice-shop/RESULTS.md) for a blind run on a real third-party codebase.

> This app is intentionally insecure. Do not deploy it or reuse its code.
