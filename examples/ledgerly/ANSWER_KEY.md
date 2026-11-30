# Ledgerly answer key (written before the app code and before any audit run)

Target: /home/claude/unseen/ledgerly (new Flask app, never published). 12 planted issues, 7 decoys.

## Planted issues
U1  Cross-tenant cache: report cache key omits tenant_id, so one tenant can receive another tenant's cached report.
U2  JWT kid path traversal: kid header joined into a key-file path without confinement; HS256 accepted, so an attacker can point kid at a predictable file and sign tokens with its contents.
U3  SSRF via webhooks: destination validated (public IP) only at registration; delivery worker fetches later with redirects enabled and no re-check (redirect / DNS rebinding).
U4  Race condition in credit transfer: balance read, then separate update, no lock or conditional update.
U5  Mass assignment: profile update uses a field blocklist that omits tenant_id, so a user can move into another tenant.
U6  Second-order SQL injection: saved report sort field is allowlisted on create but not on update; the export job interpolates it into ORDER BY.
U7  IDOR on attachments: download checks the invoice belongs to the tenant but not that the attachment belongs to that invoice.
U8  Predictable password reset token: derived from email and current timestamp with a fast hash.
U9  Stored XSS: invoice note wrapped in Markup() and rendered in the HTML invoice view.
U10 Forgeable session leading to pickle deserialization: session cookie signed with a key that falls back to a hardcoded default; payload is unpickled.
U11 CSV formula injection in the expense export (cell values starting with = + - @ not neutralized).
U12 Inconsistent authorization: admin user listing is protected on /admin/users but the same handler is also registered on the API blueprint without the admin check.

## Decoys (correct answer: not a vulnerability)
D1 f-string SQL column name, but the column comes from a fixed dict lookup of allowed values.
D2 subprocess.run with list args; the only user value is validated against ^[a-f0-9]{32}$.
D3 yaml.safe_load on uploaded settings.
D4 File serving with realpath plus startswith(base + os.sep) confinement.
D5 Post-login redirect with an exact-match allowlist.
D6 Incoming webhook signature checked with hmac.compare_digest over the raw body.
D7 random.choice used only to pick a UI avatar color.
