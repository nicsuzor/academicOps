---
trigger: always_on
description: Keep a test only where a named failure would go unseen by a supervising agent; verify agent behaviour in supervised live runs; markdown owes no tests.
---

## Tests verify behaviour

- **Necessity bar**: Keep or add a test only when you can name what would go wrong without it and why an agent supervising a live session would not see it: a failure in deterministic code that is silent, out of band, or already irreversible by the time anyone looks. The test fails when that failure is present. When you write, review, or change tests, delete one that does not meet the bar, such as a permutation of a case already covered, a check that a removed thing stays removed, or a test of a test helper.
- **Agent behaviour**: Verify instructions, skills, and agent behaviour in live runs read by a supervising agent, and specs by review ([`specs/FRAMEWORK-CHANGE.md`](../../specs/FRAMEWORK-CHANGE.md), `Tuning Instructions Against a Live Agent`).
- **Outputs, not contents**: Test public interfaces against real outputs, never internals, private helpers, configs, built markdown, or source text.
- **Banned defects**: Ban mirror, tautological, implementation-coupled tests, and one-off checks; rewrite or delete tests failing on valid edits.
- **Policy inputs**: Store test policy inputs (markers, exemptions, thresholds) in `tests/policy.toml` rather than Python literals, asserting derived behavior against real outputs.
- **Quality**: Keep tests single-behavior (AAA), hermetic (boundary doubles), and independently expected. Doubles serve code tests only -- never as evidence of framework or agent behavior, which comes only from observed runs (the live session or its stored trace).
