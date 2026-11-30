# Contributing to Sinkhound

Thanks for helping make Sinkhound better. The most valuable contributions are the ones that change what it catches.

## High-value contributions

- **Missed vulnerabilities.** If Sinkhound missed a real issue, open an issue with a minimal code sample that reproduces the miss. Bonus points for adding it to `examples/vulnerable-app/` with an entry in `examples/vulnerable-app/EXPECTED.md`.
- **False positives.** If Sinkhound reported something that a guard actually prevents, open an issue showing the guard it overlooked.
- **New patterns.** Framework-specific sources, sinks, or guards (for example Django, Rails, Spring, Next.js, Go net/http) that should be in the methodology.

## Making changes to the prompt

1. Edit `.claude/agents/sinkhound.md`.
2. Run the agent on `examples/vulnerable-app/` and compare the result to `EXPECTED.md`.
3. In your pull request, include before and after results: what was found, what was missed, and any new false positives.

A change that improves one finding but adds false positives elsewhere will usually be sent back for revision.

## Style

- Plain, direct language. Every instruction should change the agent's behavior.
- Keep the report format stable so people can diff reports across runs.

## Code of conduct

Be respectful and assume good intent. Harassment of any kind is not tolerated.
