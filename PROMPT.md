# The prompt

A short security-audit prompt you can paste into Claude Code, Cursor or a similar AI coding tool with your project open. Every line comes from something a model missed during testing ([results](examples/head-to-head/RESULTS.md)).

It's a starting point, not a pen test. Only use it on code you're allowed to review. Suggestions welcome: open an issue.

```
Audit the code in this project for security issues.
1. Trace untrusted input (requests, uploads, queues, stored data) to anything dangerous it reaches: SQL, shell commands, file paths, outbound requests, templates, deserializers. Include data saved now and used later by background jobs.
2. Compare routes that reach the same data. If one has a permission check its twin (admin vs API, web vs background job) doesn't, report it.
3. Review login, password reset, sessions, tokens and passkeys step by step.
4. Look for races and money bugs: check-then-act, negative amounts, replayed requests.
5. Check config: hardcoded fallback secrets, debug defaults, internal pages anyone can reach (metrics, logs, health), and every allowlist's actual entries.
6. For any AI feature that takes actions, check that limits are enforced in code, not only in the prompt.
7. Check where randomness comes from. Tokens, keys, session IDs and reset links must use a cryptographic random generator, never Math.random, timestamps or hashes of predictable values.
8. Before reporting, try to prove each finding wrong. List what you dropped and why.
9. When you think you're done, do one more pass for flaws that only appear when two steps connect, and checks bypassed by case, encoding or type tricks.
10. For each real issue, give the severity, exact file and line, why it matters, and a fix.
11. List every place the code relies on RSA or other public-key crypto, with key size, whether the algorithm is hardcoded, and a path to Ed25519, ECDSA or hybrid post-quantum options.
No exploit code. Only report what you can point to in the code.
```

## Why step 11

Anthropic published research on new quantum algorithms for the lattice math behind ML-KEM and ML-DSA ([papers](https://github.com/anthropics/formal-math/tree/main/lattices)). It is not a practical threat to today's standards, and Anthropic and an outside group of cryptographers ([statement](https://cirg.org/statements/1/)) recommend continuing the move to post-quantum cryptography with hybrid setups and crypto that can be swapped quickly. Step 11 shows where your code stands.

Want the full agent with a detailed report format? See the [README](README.md).
