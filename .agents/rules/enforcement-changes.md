---
trigger: always_on
description: Default to instructions before any mechanical enforcement.
---

## Enforcement changes

- Default to instructions before adding any mechanical enforcement; every change to a rule in `plugins/crew/rules/` or a local rule requires reviewing trigger, surface, and scope.
- Calibrate intervention proportionally (force, scope, frequency, and cost), advancing one step at a time and measuring a lighter change before escalating.
- Clarify or trim instructions before adding machinery; mechanical enforcement requires a prior spec, cited class-wide failure evidence (never one incident), and verification of delivery and leakage.
- Never add hooks that block by matching free text or mutable agent names, and never silently re-introduce removed mechanisms.
- Enforce framework process, never workflow substance; domain steps belong in workflow templates rather than enforced rules.
- Treat a breach of an existing rule as a compliance breach to fix at source, not a new failure class requiring a bespoke rule; report rule violations upward without silent waivers.
- Encode zero fallback routes or shell workarounds when a canonical MCP server is disconnected; fail loudly and repair the canonical route.
- Direct user instructions execute without re-ruling, subject to `data-boundaries` and `closure`.
