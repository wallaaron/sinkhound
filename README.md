# Sinkhound

**A tested security-audit prompt for Claude Code, packaged as an agent. It reviews your codebase for security issues and backs each finding with a file and line trace and a suggested fix.**

![version](https://img.shields.io/badge/version-1.1.0-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![tested vs plain Claude](https://img.shields.io/badge/tested-vs%20plain%20Claude-blue)

Sinkhound traces every external input to every place it can do damage (the "sink"), audits every permission check, state transition, secret, dependency, and config file, then tries to disprove each finding before reporting it. What survives comes back with a file and line trace and a suggested fix you can verify.

## Why "Sinkhound"

In security analysis, data flows from a **source** (untrusted input) to a **sink** (a dangerous operation like a SQL query, shell command, or file write). Sinkhound hunts those paths down, including the multi-hop ones that cross files, services, background jobs, and databases.

## What it audits

| Area | Coverage |
|---|---|
| Input to sink tracing | Injection (SQL, NoSQL, command, template, LDAP, header), XSS, SSRF, path traversal, deserialization, open redirect, ReDoS, prompt injection into agent tools |
| Authentication and authorization | Route-by-route permission matrix, IDOR/BOLA, tenant isolation, mass assignment, JWT/OAuth/session flaws, inconsistent enforcement across REST, GraphQL, WebSocket, and jobs |
| State transitions | Workflow skipping, race conditions, TOCTOU, replay, idempotency, boundary values |
| Secrets and crypto | Hardcoded and committed secrets (including git history), secrets in logs, insecure fallbacks, weak crypto, non-constant-time comparisons |
| RSA exposure and post-quantum readiness | Full inventory of RSA in SSH, TLS chains, JWTs, signing, and key wrapping; flags missing forward secrecy and hardcoded algorithms; maps each to an Ed25519, ECDSA, or hybrid ML-KEM migration path |
| Dependencies and supply chain | Known CVEs with reachability, unpinned versions, install scripts, GitHub Actions script injection and `pull_request_target` risks |
| Configuration and infrastructure | CORS, CSP, cookies, debug modes, uploads, Docker, Kubernetes, Terraform and cloud IAM |

**Just want the prompt?** See [PROMPT.md](PROMPT.md): a short version you can paste into any AI coding tool.

## Do you need it? Sinkhound vs plain Claude

Honest answer: on Claude's top model, plain Claude found planted vulnerabilities about as well as Sinkhound. The prompt earned its place in three ways:

- **Cheaper models:** on Sonnet, Sinkhound found more issues and raised fewer false alarms in both tests.
- **Subtle bugs:** on a new app written for the test, Sinkhound caught a real role-escalation bug (an uppercase `ROLE` field bypassing a case-sensitive denylist) that plain Claude missed on both models.
- **Shows its work:** it lists what it ruled out and why, with the exact guard line, so a reviewer can check it.

It is 2 to 3 times slower. Full numbers, method and caveats: [examples/head-to-head/RESULTS.md](examples/head-to-head/RESULTS.md)

## Blind tests

**OWASP Juice Shop (third-party codebase).** Sinkhound audited the backend of [OWASP Juice Shop](https://github.com/juice-shop/juice-shop), a widely used intentionally vulnerable app, with the project's solutions and vulnerability markers removed first.

- **15 of 16** documented backend vulnerabilities found (19 of 20 coding challenges)
- **29 additional findings**, many matching other known Juice Shop flaws (template `eval`, XXE, zip slip, SSRF, hard-coded JWT key, payment logic)
- **14 of 14** spot-checked citations pointed at the exact file and lines

Full scorecard and method: [examples/juice-shop/RESULTS.md](examples/juice-shop/RESULTS.md)

**Seeded demo app.** `examples/vulnerable-app/` has 17 planted vulnerabilities and 4 decoys that look dangerous but are guarded. Sinkhound found **17 of 17**, dismissed **4 of 4** decoys, and reported no false positives. See the [report](examples/vulnerable-app/SINKHOUND_REPORT.md) and [scorecard](examples/vulnerable-app/EXPECTED.md).

## How it works

1. **Map** the system: frameworks, entry points, trust boundaries, data stores, deployment surface.
2. **Inventory** every source and every sink.
3. **Trace** sources to sinks across functions, files, services, queues, and stored data.
4. **Audit** authorization, state transitions, secrets, dependencies, and configuration.
5. **Deep Pass**: a mandatory second, adversarial pass that chains low-severity issues into high-severity ones and rechecks every guard for alternate paths. Repeats until nothing new turns up.
6. **Disprove**: every candidate is tested against upstream guards. Only reachable, unguarded issues are reported. Dismissed candidates are listed with the guard that stopped them.

## Install

Clone this repo, then copy the agent and slash command into your project (shared with your team through git) or into your user-level Claude Code config (available in every project).

```bash
git clone https://github.com/wallaaron/sinkhound.git

# Project-level
mkdir -p your-project/.claude/agents your-project/.claude/commands
cp sinkhound/.claude/agents/sinkhound.md your-project/.claude/agents/
cp sinkhound/.claude/commands/sinkhound.md your-project/.claude/commands/

# Or user-level
mkdir -p ~/.claude/agents ~/.claude/commands
cp sinkhound/.claude/agents/sinkhound.md ~/.claude/agents/
cp sinkhound/.claude/commands/sinkhound.md ~/.claude/commands/
```

Restart Claude Code, then run `/agents` to confirm Sinkhound is listed.

## Usage

From Claude Code in the root of the repo you want audited:

| Command | What it does |
|---|---|
| `/sinkhound` | Full audit of the whole repository |
| `/sinkhound summary` | Findings table with a fix per finding; best first step on large codebases |
| `/sinkhound diff` | Audits only what changed on your branch, tracing into the code it touches |
| `/sinkhound crypto` | Crypto Exposure Inventory and cryptography findings only |
| `/sinkhound src/payments` | Audits one path or component |

The full report is saved to `SINKHOUND_REPORT.md`.

You can also ask in plain language:

```
Use sinkhound to audit authorization across every API route.
```

### Using it outside Claude Code

Everything below the frontmatter in `.claude/agents/sinkhound.md` is a standalone system prompt. Paste it into the Claude API, Claude Projects, or any agent framework that gives the model file-reading and search tools.

## Report format

Each confirmed finding includes:

1. **Severity** (Critical, High, Medium, Low) with CVSS 3.1 vector and CWE
2. **Exact trace** from source to sink, every hop as `file:line` with the quoted code
3. **Attack vector and root cause**: preconditions, what the attacker controls, and the path to impact
4. **Concrete fix** as a diff against the real code, plus a verification test that proves the fix

Reports are written for defenders: they explain how each attack works without including working exploit payloads, so they are safe to share with the team fixing the code.

The report also includes an executive summary, attack chains, dependency findings, a Crypto Exposure Inventory (every RSA dependency with a migration path), dismissed candidates, unconfirmed leads, and a coverage ledger showing exactly what was and was not audited.

## Guardrails

- **Read-only.** Sinkhound does not edit, commit, or push. Tools are limited to `Read`, `Grep`, `Glob`, and `Bash` (for search, git history, and local audit tools).
- **No live attacks.** It never sends traffic to production, staging, or third-party systems.
- **No invented evidence.** Every finding cites a file and line it actually read.

## Customizing

Edit the frontmatter in `.claude/agents/sinkhound.md`:

- `model`: `opus` is recommended for depth. `sonnet` is faster and cheaper for scoped runs.
- `tools`: remove `Bash` for a strictly file-read-only audit.
- Add organization-specific rules (internal auth libraries, approved crypto, compliance scope such as PCI or SOC 2) as a new section in the prompt body.

## Limitations

Sinkhound is static analysis by a model. It does not replace dynamic testing, a penetration test, or human review for high-stakes releases. Runtime configuration it cannot see (secrets managers, WAF rules, cloud settings outside the repo) is flagged as an unconfirmed lead rather than assumed safe or unsafe.

On large codebases with many serious findings, a full detailed report can be stopped partway by Claude's safety systems. Sinkhound switches to the summary format above 25 findings; use `/sinkhound summary` first, then ask for full detail on specific findings a few at a time.

## Responsible use

Only run Sinkhound on code you own or are authorized to assess. Treat its reports as sensitive: they describe how to exploit your systems.

## Repository layout

```
.
├── .claude/
│   ├── agents/sinkhound.md      # Agent definition and system prompt
│   └── commands/sinkhound.md    # /sinkhound slash command
├── .github/ISSUE_TEMPLATE/      # Missed-finding and false-positive reports
├── examples/vulnerable-app/     # Seeded demo app, report, and answer key
├── examples/juice-shop/         # OWASP Juice Shop blind-test results
├── examples/ledgerly/           # New test app, answer key written first
├── examples/head-to-head/       # Sinkhound vs plain Claude results
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── SECURITY.md
```

## License

MIT. See [LICENSE](LICENSE).

## Author

Built by [Aaron Wall](https://linkedin.com/in/aaronmwall). Issues and pull requests welcome.
