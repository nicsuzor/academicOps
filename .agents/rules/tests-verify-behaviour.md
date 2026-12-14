---
trigger: always_on
description: Test executable behavior using tests/policy.toml inputs for plausible defects; markdown owes no tests.
---

## Tests verify behaviour

- **Outputs, not contents**: Test public interfaces, never internals, configs, or markdown (verify instructions via agent runs; specs via review).
- **Defect check**: Name a plausible bug first; test must fail when present (fixes need red-before-fix tests).
- **Banned defects**: Ban mirror, tautological, implementation-coupled tests, and one-off checks; rewrite or delete tests failing on valid edits.
- **Policy inputs**: Store test policy inputs (markers, exemptions, thresholds) in `tests/policy.toml` rather than Python literals, asserting derived behavior against real outputs.
- **Quality & hooks**: Keep tests single-behavior (AAA), hermetic (boundary doubles), and independently expected. Doubles serve code tests only -- never as evidence of framework or agent behavior, which comes only from the observed-trace store. Spawn hooks across environments and assert fail-closed exit (e.g., 127).
