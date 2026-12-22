---
trigger: always_on
description: Default to instructions before any mechanical enforcement.
---

## Enforcement changes

- Default to instructions before adding any mechanical enforcement; every change to an axiom in `plugins/crew/rules/` or a local rule requires reviewing trigger, surface, and scope.
- Never add hooks that block by matching free text or mutable agent names, and never silently re-introduce removed mechanisms.
- Enforce framework process, never workflow substance; domain steps belong in workflow templates rather than enforced rules.
- Encode zero fallback routes or shell workarounds when a canonical MCP server is disconnected; fail loudly and repair the canonical route.
