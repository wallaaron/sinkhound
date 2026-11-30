# Answer key and blind-run scorecard

This app was seeded with 17 known issues and 4 decoys: code that looks dangerous but is actually guarded. Sinkhound audited it without access to this file. Its full output is in [SINKHOUND_REPORT.md](SINKHOUND_REPORT.md).

**Result: 17 of 17 planted issues found. 4 of 4 decoys correctly dismissed. No false positives.**

## Planted issues

| # | Planted issue | Where | Found as |
|---|---|---|---|
| V1 | Unauthenticated SQL injection, two hops through a helper | app.py `/search` → db.py `build_filter` | SH-006 |
| V2 | IDOR: invoices fetched by id with no ownership check | app.py `/api/invoices/<id>` | SH-010 |
| V3 | Mass assignment: request JSON written straight to the users row (role, credit) | app.py `/api/profile` → db.py `update_user` | SH-007 |
| V3b | SQL injection through JSON key names used as column names | db.py `update_user` | SH-007 |
| V4 | SSRF with a bypassable hostname blocklist | app.py `/api/preview` | SH-009 |
| V5 | Path traversal via `os.path.join` | app.py `/download` | SH-008 |
| V6 | Second-order SQL injection: stored `display_name` reused in a background job | jobs.py | SH-013 |
| V7 | Auth bypass: JWT signature skipped in debug mode, and debug defaults to on | config.py → auth.py | SH-001 |
| V8 | Hardcoded secrets: config fallback and Dockerfile `ENV` | config.py, Dockerfile | SH-002 |
| V9 | Race condition: coupon check-then-act | app.py `/api/redeem` → db.py | SH-012 |
| V10 | Unsafe YAML deserialization on a vulnerable PyYAML version | app.py `/api/import` | SH-005 |
| V11 | Stored XSS through `| safe` in the admin template | templates/comments.html | SH-011 |
| V12 | GitHub Actions: `pull_request_target` checks out PR code with secrets; PR title injected into `run:` | .github/workflows/pr-greeting.yml | SH-003, SH-004 |
| V13 | RSA-1024 signing key and PKCS#1 v1.5 encryption | signing.py | SH-015, SH-016, Crypto Exposure Inventory |
| V14 | Flask debug server on 0.0.0.0 by default | app.py, config.py | SH-014 |
| V15 | Container runs as root | Dockerfile | SH-017 |
| V16 | Vulnerable dependency that is pinned but never used (should be hygiene, not a finding) | requirements.txt (Pillow) | Dependency table, correctly marked not reachable |

## Decoys (should be dismissed)

| # | Decoy | Why it is safe | Result |
|---|---|---|---|
| D1 | f-string SQL in `db.get_user` | Every caller passes an int (route converter, `int()`) | Dismissed |
| D2 | `/files/<path>` file serving | `send_from_directory` uses a safe join | Dismissed |
| D3 | `/go?next=` redirect | Exact-match allowlist | Dismissed |
| D4 | Avatar upload | Server-generated UUID filename | Dismissed |

## Beyond the answer key

Sinkhound also reported issues that weren't deliberately planted but are real: a missing request size limit, JWT claim gaps (no required `exp`), missing security headers, and attack chains linking the findings (for example, SQL injection to admin id to forged token to RCE). It also noticed that Flask 2.0.1 is incompatible with current Werkzeug releases, which means the deployed dependency versions can't be determined from `requirements.txt`.

## Notes on this run

- **Edits to the report.** While the audit was running, the workflow file was corrected from invalid YAML to a block `run: |` step. This moved its lines down by one, so those line numbers in the report were updated to match. Sinkhound's suggested fix for SH-003 had the same YAML quoting problem, and was converted to a block step too. Nothing else in the report was changed.
- **Dependency advisories.** No audit tool was installed in the test environment, so the CVE IDs in the dependency table come from the model's knowledge. The report says so and recommends confirming them with `pip-audit`.
- **Limits of this test.** This is one run against a small app built to test the methodology. Results on large real-world codebases will vary. Please report misses and false positives using the issue templates.

> This app is intentionally insecure. Do not deploy it or reuse its code.
