# Sinkhound

**A Claude Code subagent that runs a full, codebase-wide security audit and reports only vulnerabilities it can prove.**

Sinkhound traces every external input to every place it can do damage (the "sink"), audits every permission check, state transition, secret, dependency, and config file, then tries to disprove each finding before reporting it. What survives comes back with an exact file and line trace and a concrete fix.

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

## How it works

1. **Map** the system: frameworks, entry points, trust boundaries, data stores, deployment surface.
2. **Inventory** every source and every sink.
3. **Trace** sources to sinks across functions, files, services, queues, and stored data.
4. **Audit** authorization, state transitions, secrets, dependencies, and configuration.
5. **Deep Pass**: a mandatory second, adversarial pass that chains low-severity issues into high-severity ones and rechecks every guard for alternate paths. Repeats until nothing new turns up.
6. **Disprove**: every candidate is tested against upstream guards. Only reachable, unguarded issues are reported. Dismissed candidates are listed with the guard that stopped them.

## Install

Copy the agent file into your project or your user-level Claude Code config.

**Project-level (shared with your team via git):**
```bash
mkdir -p .claude/agents
cp .claude/agents/sinkhound.md /path/to/your-project/.claude/agents/
```

**User-level (available in every project):**
```bash
mkdir -p ~/.claude/agents
cp .claude/agents/sinkhound.md ~/.claude/agents/
```

Restart Claude Code or run `/agents` to confirm Sinkhound is listed.

## Usage

From Claude Code in the root of the repo you want audited:

```
Use the sinkhound agent to run a full security audit of this codebase.
```

Scoped runs:

```
Use sinkhound to build only the Crypto Exposure Inventory for this repo.
Use sinkhound to audit only the payments service and its background jobs.
Use sinkhound to audit authorization across every API route.
Use sinkhound to review the changes on this branch against main.
```

### Using it outside Claude Code

Everything below the frontmatter in `.claude/agents/sinkhound.md` is a standalone system prompt. Paste it into the Claude API, Claude Projects, or any agent framework that gives the model file-reading and search tools.

## Report format

Each confirmed finding includes:

1. **Severity** (Critical, High, Medium, Low) with CVSS 3.1 vector and CWE
2. **Exact trace** from source to sink, every hop as `file:line` with the quoted code
3. **Attack vector and root cause**, including preconditions and an example payload
4. **Concrete fix** as a diff against the real code, plus a verification test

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

## Responsible use

Only run Sinkhound on code you own or are authorized to assess. Treat its reports as sensitive: they describe how to exploit your systems.

## Repository layout

```
.
├── .claude/
│   └── agents/
│       └── sinkhound.md   # Agent definition and system prompt
├── LICENSE
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).

## Author

Built by [Aaron Wall](https://linkedin.com/in/aaronmwall). Issues and pull requests welcome.
