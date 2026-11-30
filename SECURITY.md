# Security Policy

## Reporting a vulnerability in Sinkhound

If you find a way that Sinkhound itself could cause harm (for example, a prompt that leads it to modify files, leak secrets from an audited repo, or act outside its read-only scope), please report it privately using GitHub's **Report a vulnerability** button on the Security tab of this repository. Do not open a public issue.

Please include:
- What you observed and how to reproduce it
- The Claude Code version and model used
- Any repository content needed to trigger the behavior (minimized, with secrets removed)

You can expect an acknowledgment within 5 business days.

## Vulnerabilities found by Sinkhound in other projects

Sinkhound reports describe how to exploit the audited code. Treat them as confidential and follow the affected project's own disclosure policy. Only run Sinkhound on code you own or are authorized to assess.

## Intentionally vulnerable example

`examples/vulnerable-app/` is deliberately insecure test material. Do not deploy it or reuse its code.
