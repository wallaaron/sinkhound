# vulnerable-app (intentionally insecure)

A small Flask app seeded with real-world vulnerability patterns, used to test Sinkhound.

**Do not deploy this app or reuse its code.** The workflow in `.github/workflows/` here is nested, so GitHub never runs it.

- [SINKHOUND_REPORT.md](SINKHOUND_REPORT.md): Sinkhound's full report from a blind run
- [EXPECTED.md](EXPECTED.md): the answer key and scorecard

## Try it yourself

From the repository root in Claude Code:

```
/sinkhound examples/vulnerable-app
```

Then compare your report with `EXPECTED.md`.
