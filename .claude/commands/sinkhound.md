---
description: Run a Sinkhound security audit (full repo, a path, only the current branch's changes, crypto only, or a summary table)
argument-hint: "[summary | diff | crypto | path/to/scope]"
---

Use the sinkhound subagent to perform a security audit. Scope is determined by the argument: `$ARGUMENTS`

- No argument: audit the entire repository.
- `summary`: audit the entire repository (or the path given after `summary`), but return only the summary report: the findings table with a one-sentence fix per finding, the Crypto Exposure Inventory, and the dismissed candidates. Recommended first step on large codebases.
- `diff`: audit only the files changed on the current branch compared with the default branch (run `git diff --name-only $(git merge-base HEAD origin/HEAD 2>/dev/null || git merge-base HEAD main)...HEAD` to list them). Still trace each changed file's inputs and sinks into unchanged code, since vulnerabilities often span both.
- `crypto`: produce only the Crypto Exposure Inventory and any cryptography findings.
- Any other value: treat it as a path or component name and audit that scope, following data flows out of it where needed.

When the subagent returns, save its full report to `SINKHOUND_REPORT.md` in the repository root, then give me the executive summary and the findings table.
