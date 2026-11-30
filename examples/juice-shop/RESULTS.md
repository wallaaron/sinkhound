# Blind test: OWASP Juice Shop backend

[OWASP Juice Shop](https://github.com/juice-shop/juice-shop) is a widely used, intentionally insecure web app for security training. Sinkhound v1.1.0 audited its Node.js/TypeScript backend without access to the project's published solutions.

**Result: found 15 of the 16 documented backend vulnerabilities (19 of 20 coding challenges), plus 29 additional findings. Every citation spot-checked was accurate.**

## Method

- **Target:** Juice Shop at commit `bbcf269` (2026-11-28). Scope: `server.ts`, `app.ts`, `routes/`, `lib/`, `models/` (115 files, about 9,500 lines), plus `package.json` and `config/default.yml` for context.
- **Answer key:** Juice Shop marks the exact vulnerable lines for its coding challenges with `vuln-code-snippet` comments. The 20 coding challenges inside the scope map to 16 distinct vulnerabilities. That list was saved outside the target before the run.
- **Making it blind:** before the run, the solution files (`SOLUTIONS.md`, `data/static/challenges.yml`, `data/static/codefixes/`, `test/`) were moved out of the tree, every `vuln-code-snippet` marker was removed, and every challenge identifier (such as `loginAdminChallenge`) was replaced with a neutral hash. The agent was told not to read outside the scope.
- **How it ran:** through the `/sinkhound` slash command, after installing Sinkhound from this GitHub repo using the README steps.

## Scorecard

| # | Documented vulnerability | Location | Found as |
|---|---|---|---|
| J1 | `/ftp` directory listing exposed | server.ts:292-293 | SH-040 |
| J2 | `/support/logs` access log listing exposed | server.ts:304-306 | SH-040, SH-015 |
| J3 | Reset-password rate limit keyed on a spoofable header | server.ts:376 | SH-032 |
| J4 | Product update endpoint has no authorization | server.ts:400 | SH-013 |
| J5 | Registration mass assignment lets users set their role | server.ts:548 | SH-004 |
| J6 | `/metrics` exposed without authentication | server.ts:769 | SH-040 |
| J7 | SQL injection in product search | routes/search.ts:23 | SH-002 |
| J8 | SQL injection in login | routes/login.ts:34 | SH-001 |
| J9 | Chatbot coupon limits enforced only by the prompt | routes/chat.ts:180-185 | SH-020 |
| J10 | NoSQL injection in review update | routes/updateProductReviews.ts:18-20 | SH-024 |
| J11 | Review update has no author check | routes/updateProductReviews.ts:16-18 | SH-024 |
| J12 | Passkey registration can overwrite another user's credential | routes/passkey.ts:142 | SH-021 |
| J13 | Passkey login issues a session without a verified signature | routes/passkey.ts:222 | SH-005 |
| J14 | Open redirect: allowlist uses substring matching | lib/insecurity.ts:136 | SH-027 |
| J15 | Deprecated crypto-donation URLs still on the redirect allowlist | lib/insecurity.ts:124-126 | **Missed** (SH-027 flags the allowlist logic, not these entries) |
| J16 | Passwords stored as unsalted MD5 | models/user.ts:73 | SH-033 |

## Beyond the answer key

Sinkhound reported 29 more issues. Many match other well-known Juice Shop vulnerabilities that are not part of the coding-challenge set: `eval` of the username during profile rendering, XXE in XML uploads, unsafe YAML parsing, sandboxed evaluation of B2B orders, `$where` NoSQL injection in order tracking, SSRF in profile image URLs, archive path traversal (zip slip), a hard-coded 1024-bit RSA JWT key, basket ownership flaws, negative-quantity and unpaid-wallet payment logic, and plaintext card numbers.

**Citation check:** 14 findings were spot-checked against the source. All 14 cited the correct file and lines.

**One false positive, caused by the test setup:** part of SH-021 says the passkey `expectedChallenge` option is misnamed. That was introduced by the identifier renaming described above, which also renamed this library option. The credential-overwrite part of SH-021 is real.

## Report size limit

On a codebase this size with this many critical findings, the full detailed report (every finding with trace, attack description, and diff) was stopped partway by Claude's safety filter in two attempts. The summary report below completed normally. As a result, v1.1.0 adds `/sinkhound summary` and switches to the summary format automatically above 25 findings. You can then ask for full detail on specific findings a few at a time.

## Summary report (as returned)

| ID | Severity | CWE | Title | Location | Fix |
|---|---|---|---|---|---|
| SH-001 | Critical | CWE-89 | Login query built by string interpolation | routes/login.ts:34 | Replace the raw query with `UserModel.findOne` or bound `replacements`. |
| SH-002 | Critical | CWE-89 | Product search query built by string interpolation | routes/search.ts:21-23 | Use bound replacements for the LIKE pattern and stop returning `error.parent`. |
| SH-003 | Critical | CWE-321, CWE-347 | Hard-coded 1024-bit RSA JWT key and outdated JWT verification with no algorithm allowlist | lib/insecurity.ts:21,52-56,186-192 | Load a rotated 2048+ bit or Ed25519 key from a secret store, upgrade `jsonwebtoken`/`express-jwt`, and pin `algorithms`. |
| SH-004 | Critical | CWE-915 | User registration binds the request body to the model, including `role` and `deluxeToken` | server.ts:438-452,521; models/user.ts:76-81 | Allowlist registration fields (email, password) and force `role: 'customer'` on create. |
| SH-005 | Critical | CWE-287 | Passkey login issues a session without requiring a verified assertion | routes/passkey.ts:196-222 | Return 401 unless `verification.verified` is true before calling `issuePasskeySession`. |
| SH-006 | Critical | CWE-22 | Archive extraction allows entry paths outside the upload directory | routes/fileUpload.ts:27-36 | Resolve each entry and require it to start with `path.resolve('uploads/complaints') + path.sep`; skip it otherwise. |
| SH-007 | High | CWE-94 | Username passed to `eval` during profile rendering | routes/userProfile.ts:57-65 | Remove the `eval` branch and pass the username to Pug as escaped data, never as template source. |
| SH-008 | High | CWE-502 | Uploaded YAML parsed with the full-schema `js-yaml` 3.x `load` | routes/fileUpload.ts:110-114 | Use `yaml.safeLoad` (or js-yaml 4 `load`) with a size limit, outside `vm`. |
| SH-009 | High | CWE-94 | B2B order data evaluated in the `notevil` sandbox | routes/b2bOrder.ts:19-23 | Parse order lines as JSON with a schema; do not evaluate them. |
| SH-010 | High | CWE-611 | XML parser has entity substitution, DTD loading and filesystem access enabled | lib/xml.ts:21-38; routes/fileUpload.ts:80-83 | Drop `XML_PARSE_NOENT`/`XML_PARSE_DTDLOAD`, do not register filesystem input providers, and do not echo parsed content in errors. |
| SH-011 | High | CWE-943 | MarsDB `$where` built from request parameters | routes/showProductReviews.ts:31-36; routes/trackOrder.ts:15-18 | Replace `$where` with field-equality queries on a type-coerced value. |
| SH-012 | High | CWE-918 | Server fetches arbitrary user-supplied URLs and stores the response publicly | routes/profileImageUrlUpload.ts:19-30 | Allowlist schemes and hosts, block private/link-local ranges after DNS resolution, disable redirects, and verify image content type. |
| SH-013 | High | CWE-862 | Product update endpoint has no authorization | server.ts:399-401 | Require an admin-role check on PUT/POST/DELETE `/api/Products`. |
| SH-014 | High | CWE-200 | Unauthenticated memories endpoint returns full user records | routes/memory.ts:24-25 | Require authentication and limit the included user attributes to `id` and `username`. |
| SH-015 | High | CWE-598, CWE-532 | Passwords sent in the query string are logged to publicly served access logs | routes/changePassword.ts:13-17; server.ts:304-306,360-368 | Move password change to a POST body and remove public access to `/support/logs`. |
| SH-016 | High | CWE-552 | Order confirmation PDFs written to a publicly listed directory | routes/order.ts:40-45 | Store order PDFs outside web-served paths and serve them through an owner-checked endpoint. |
| SH-017 | High | CWE-200, CWE-640 | Unauthenticated configuration endpoint exposes security-question answers | routes/appConfiguration.ts:11-15; config/default.yml:1053,1058 | Serve an explicit allowlist of client-safe config keys only. |
| SH-018 | High | CWE-639 | Basket read, checkout and coupon endpoints lack ownership checks; item add trusts a duplicate-key body | routes/basket.ts:18-19; routes/order.ts:34-35; routes/coupon.ts:13-24; routes/basketItems.ts:21-43 | Derive the basket ID from the authenticated session and parse the body with the standard JSON parser. |
| SH-019 | High | CWE-840 | Payment logic accepts negative quantities, unpaid wallet top-ups and unpaid deluxe upgrades | routes/basketItems.ts:94-95; routes/order.ts:148-150; routes/wallet.ts:23-28; routes/deluxe.ts:24-43 | Enforce positive integer quantities and amounts, require a completed payment before crediting, and reject unknown payment modes. |
| SH-020 | High | CWE-345, CWE-285 | Chatbot identity comes from an unverified token; tool limits enforced only by the prompt | routes/chat.ts:42-47,154-187,192 | Use the verified session, enforce coupon limits and order ownership in tool code, and accept only user-role messages from the client. |
| SH-021 | High | CWE-639, CWE-294 | Passkey registration can overwrite other users' credentials; expected challenge option misnamed (second part is a test-setup artifact, see above) | routes/passkey.ts:122-146,196-199 | Reject an existing `credentialID` owned by another user and pass `expectedChallenge` correctly. |
| SH-022 | Medium | CWE-285 | User listing endpoints require only authentication, not an admin role | server.ts:393,428; routes/authenticatedUsers.ts:12-29 | Add server-side admin-role middleware to admin data endpoints. |
| SH-023 | Medium | CWE-639, CWE-862 | Generated REST resources lack object-level and function-level authorization | server.ts:388-427,465-480 | Add owner/tenant scoping hooks to finale resources and deny unauthenticated writes. |
| SH-024 | Medium | CWE-943, CWE-639 | Review update accepts operator objects and lacks author check; review creation trusts the client-supplied author | routes/updateProductReviews.ts:17-20; routes/createProductReviews.ts:23-29 | Coerce the ID to a string, match on author from the session, require auth, and set the author server-side. |
| SH-025 | Medium | CWE-639 | Order ownership determined by a vowel-masked email | routes/orderHistory.ts:15-17; routes/dataExport.ts:22,33; routes/chat.ts:166-170 | Store and query orders by user ID. |
| SH-026 | Medium | CWE-345 | Coupons are unsigned encodings and campaign codes have no expiry check | lib/insecurity.ts:97-115; routes/order.ts:195-204 | Issue server-stored or HMAC-signed coupons with expiry and single-use tracking. |
| SH-027 | Medium | CWE-601 | Redirect allowlist uses substring matching | lib/insecurity.ts:133-139; routes/redirect.ts:15-18 | Compare the exact parsed URL (or origin and path) against the allowlist. |
| SH-028 | Medium | CWE-158 | File extension check runs before null-byte truncation | routes/fileServer.ts:26-32 | Reject names containing `%00` or NUL and validate the final name against an exact allowlist. |
| SH-029 | Medium | CWE-73 | Request body spread into template render options, including `layout` | routes/dataErasure.ts:103-126 | Pass only named, validated fields to `res.render`. |
| SH-030 | Medium | CWE-200 | Current-user endpoint returns arbitrary session fields and supports JSONP | routes/currentUser.ts:22-33,54-58 | Allowlist returnable fields and remove JSONP. |
| SH-031 | Medium | CWE-352 | Cookie-authenticated state-changing endpoints have no CSRF protection | routes/updateUserProfile.ts:17,38; lib/insecurity.ts:192 | Require bearer-token auth or a CSRF token, and set `SameSite=Strict` on the token cookie. |
| SH-032 | Medium | CWE-307 | No login rate limit; existing limiters keyed on a spoofable client IP | server.ts:372-377,488-491,633 | Configure `trust proxy` to the real hop count and rate-limit per account and IP on login, reset and 2FA. |
| SH-033 | Medium | CWE-916 | Passwords hashed with unsalted MD5 | lib/insecurity.ts:41; models/user.ts:72-74 | Use argon2id or bcrypt and rehash on next login. |
| SH-034 | Medium | CWE-613 | Server-side session map never expires or revokes tokens | lib/insecurity.ts:70-91,175-184 | Check `exp` on every lookup and revoke tokens on logout, password change and reset. |
| SH-035 | Medium | CWE-620 | Password change does not require the current password and uses GET | routes/changePassword.ts:13-51 | Use POST and always require and verify the current password. |
| SH-036 | Medium | CWE-79 | Stored fields saved with sanitization disabled, legacy regex, or outdated sanitize-html | models/product.ts:53-61; models/user.ts:47-67; models/feedback.ts:41-51; routes/saveLoginIp.ts:18-26 | Always apply a current sanitizer and encode output on render. |
| SH-037 | Medium | CWE-798 | Hard-coded HMAC key, cookie secret, wallet mnemonic and progress-code salts | lib/insecurity.ts:42; server.ts:319; routes/checkKeys.ts:10; routes/restoreProgress.ts:18,42,62 | Move secrets to a secret store, rotate them, and require auth for progress restore. |
| SH-038 | Medium | CWE-400 | Event-loop blocking and unbounded in-memory growth reachable without auth | routes/showProductReviews.ts:17-26; routes/b2bOrder.ts:23; routes/fileUpload.ts:114; routes/web3Wallet.ts:16; server.ts:738-757 | Remove busy-wait and synchronous evaluation, bound collections, and set upload size limits. |
| SH-039 | Low | CWE-209 | Development error handler enabled in all environments | server.ts:720; routes/search.ts:73 | Enable `errorhandler` only in development and return generic errors otherwise. |
| SH-040 | Low | CWE-548 | Public directory listings for ftp, keys, logs, infrastructure; public metrics | server.ts:271-309,714 | Remove `serveIndex` mounts and restrict metrics to an internal network. |
| SH-041 | Low | CWE-804 | Math CAPTCHA answer sent to the client; image CAPTCHA passes when none issued | routes/captcha.ts:24-31; routes/imageCaptcha.ts:52 | Keep answers server-side only and fail closed when no CAPTCHA exists. |
| SH-042 | Low | CWE-204 | Endpoints reveal whether an email is registered | routes/securityQuestion.ts:15-26; routes/passkey.ts:163-169 | Return uniform responses for unknown emails. |
| SH-043 | Low | CWE-1021, CWE-1004 | Wildcard CORS, no CSP, token cookie without HttpOnly/Secure/SameSite | server.ts:183-189; lib/insecurity.ts:192 | Restrict CORS origins, add a CSP, and set secure cookie flags. |
| SH-044 | Low | CWE-311 | Full card numbers stored in plaintext | models/card.ts:38-44 | Store only a payment-processor token and the last four digits. |
| SH-045 | Low | CWE-346 | WebAuthn RP ID and origin derived from request headers | routes/passkey.ts:31-34 | Configure RP ID and expected origin statically from `server.baseUrl`. |

### Crypto Exposure Inventory

| Location | Usage | Algorithm and key size | Recommended migration |
|---|---|---|---|
| lib/insecurity.ts:21,54 | Session JWT signing | RSA-1024, RS256, key hard-coded in source | Ed25519 (EdDSA) or ECDSA P-256 key from a secret store, with rotation and `kid` |
| lib/insecurity.ts:20,52,55 | Session JWT verification | RSA public key (`encryptionkeys/jwt.pub`); algorithm not pinned | Pin the single expected algorithm; upgrade the JWT libraries |
| lib/insecurity.ts:41 | Password hashing | MD5, unsalted | argon2id or bcrypt |
| lib/insecurity.ts:42 | Security-answer hashing | HMAC-SHA256, hard-coded key | argon2id per answer, or HMAC with a key from a secret store |
| lib/insecurity.ts:149-152 | Deluxe membership token | HMAC-SHA256 keyed with the RSA private key PEM | Dedicated random key from a secret store, or a server-side flag |
| lib/utils.ts:82-84 | CTF flag generation | HMAC-SHA1, key from `ctf.key` or env | HMAC-SHA256 |
| routes/passkey.ts:42-46 | WebAuthn ceremony tokens | HS256, 256-bit random per-process secret | Acceptable; keep it |
| routes/passkey.ts:38 | WebAuthn credential algorithms | EdDSA, ES256, RS256 | Prefer EdDSA/ES256; keep RS256 only for compatibility |
| server.ts:319 | Signed cookie secret | HMAC, hard-coded `'kekse'` | Random secret from a secret store |
| server.ts:132 | Transport | Plain HTTP server; TLS terminated elsewhere, if at all | TLS 1.3 at the edge with ECDHE, hybrid X25519MLKEM768 where supported |

### Dismissed candidates

- Path traversal in key, log and quarantine file serving: the slash check plus Express param decoding blocks separators (routes/keyServer.ts:13, routes/logfileServer.ts:13, routes/quarantineServer.ts:13). On Windows, backslash handling is an unconfirmed lead.
- Path traversal under `/infrastructure`: `path.normalize` on an absolute path, then a `startsWith` check (server.ts:274-275).
- Path traversal in code-fix lookup: only existing files in the fixes directory that start with the key are read (routes/vulnCodeFixes.ts:28-29,61,76).
- Path traversal in code-snippet lookup: `codeChallenges.has(key)` is checked before the key reaches any file path (routes/vulnCodeSnippet.ts:36,74-75).
- Chatbot product search injection: uses a parameterized Sequelize `Op.like` (routes/chat.ts:124-132).
- Chatbot review lookup injection: the ID is coerced with `Number` (routes/chat.ts:149).
- Profile image file upload type confusion: content sniffed with `file-type`, plus a fixed server-chosen filename (routes/profileImageFileUpload.ts:23-40).
- Memory image upload stored XSS: filename sanitized, extension taken from a mime allowlist, and `nosniff` is set (server.ts:187,748-755).
- Quantity resource updates: an invalid IP allowlist denies all requests (server.ts:461).
- Reset-password operator injection: no string operator aliases are configured on Sequelize (models/index.ts:34-43).
- Regex built from challenge keys: keys come from server files, not request input (lib/codingChallenges.ts:77-79).

> Marker removal left blank lines in place, so line numbers match upstream Juice Shop at commit `bbcf269`.
