# Sinkhound vs plain Claude

Does a detailed security-audit prompt help, or does the model already know how to do this? These runs compare Sinkhound against plain Claude Code with no agent, skill or prompt beyond "audit this backend and list what you find in a table."

**Short answer:** on Claude's top model (Opus), plain Claude found the planted issues about as well as Sinkhound. On the cheaper Sonnet model, Sinkhound found more and raised fewer false alarms. Sinkhound also caught a real bug nobody planted, which plain Claude missed on both models, and it documents what it ruled out and why. It is 2 to 3 times slower.

## Setup

- **Same code, same answer key, same scope** for both. Both runs were read-only and could not see the answer key.
- **Plain Claude** was explicitly barred from using skills, slash commands or sub-agents, and reported that it used none.
- **One run per cell.** Results vary between runs, so treat these as early signals, not benchmarks.
- Run on 2026-11-30 with Claude Opus 5.5 and Claude Sonnet 5.5.

## Test 1: OWASP Juice Shop backend (well-known app)

Same stripped copy and 16-item answer key as [examples/juice-shop/RESULTS.md](../juice-shop/RESULTS.md). Juice Shop is widely published, so models have likely seen it during training, which makes this test easier for both.

| Model | Sinkhound | Plain Claude | Notes |
|---|---|---|---|
| Opus | 15 of 16 | 15 of 16 | Both missed the stale redirect-allowlist entries. |
| Sonnet | **12 of 16** | 11 of 16 | Sinkhound also caught the registration mass-assignment flaw. Plain Sonnet flagged a `$where` query in `routes/chat.ts` as injectable, but the input is converted with `Number()` first, so that is a false positive. |

## Test 2: Ledgerly (new app, never published)

[`examples/ledgerly/`](../ledgerly/) is a small multi-tenant Flask app written for this test, with 12 planted vulnerabilities and 7 decoys (code that looks dangerous but is guarded). The [answer key](../ledgerly/ANSWER_KEY.md) was written before the app code and before any run.

| Model | Sinkhound | Plain Claude | Notes |
|---|---|---|---|
| Opus | 12 of 12 | 12 of 12 | No clear false positives from either. |
| Sonnet | **12 of 12** | 11 of 12 | Plain Sonnet missed CSV formula injection and reported JWT RS256/HS256 algorithm confusion, which PyJWT blocks because it refuses PEM public keys as HMAC secrets (verified). |

**Unplanted bug found only by Sinkhound (both models):** the profile update blocks `role` with a case-sensitive denylist, but SQLite column names are case-insensitive, so sending `ROLE` sets the user's role to admin. Verified against SQLite.

**Decoys:** both Sinkhound runs explicitly listed all 7 decoys as dismissed, each with the file and line of the guard. Plain Claude does not produce a dismissed list unless asked.

## Time

| | Sinkhound | Plain Claude |
|---|---|---|
| Juice Shop, Opus | ~7 min | ~2 min |
| Juice Shop, Sonnet | ~2 min | ~36 s |
| Ledgerly, Opus | ~4 min | ~80 s |
| Ledgerly, Sonnet | ~80 s | ~30 s |

## What this means

- If you run audits with the top model, plain Claude is a strong baseline. Sinkhound mainly adds structure: ruled-out candidates with reasons, confidence levels, attack chains, a crypto inventory and verification tests.
- If you run audits with a faster, cheaper model, the prompt measurably helped in both tests.
- Re-test periodically. As models improve, more of this prompt may become unnecessary, which is a good thing.
