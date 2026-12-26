---
trigger: always_on
description: Default to instructions before any mechanical enforcement.
---

## Enforcement changes

- Default to instructions before adding any mechanical enforcement; every change to an axiom in `plugins/crew/rules/` or a local rule requires reviewing trigger, surface, and scope.
- Never add hooks that block by matching free text or mutable agent names, and never silently re-introduce removed mechanisms.
- Enforce framework process, never workflow substance; domain steps belong in workflow templates rather than enforced rules.
- Never encode custom scripts, bypasses, or silent fallbacks to local or cached data when an MCP server is disconnected; fail loudly and repair or track the broken server to done. Using another available tool that does the same job under the same authority, identity, and safeguards (e.g., `gh` CLI, `git` CLI, or GitHub MCP) is normal tool selection, not a workaround, unless a stated reason limits the route.
