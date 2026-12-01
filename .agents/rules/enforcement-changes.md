---
trigger: always_on
description: Run enforcement changes through enforcement.md; record them in the mechanism's MADR and the map, never as a log.
---

## Enforcement changes

- Default to instructions; run the options pass in `specs/enforcement/enforcement.md` before any mechanical enforcement (needs a spec and a decision history).
- When a mechanism changes trigger, surface or scope, in the same PR: read its decision record in `specs/decisions/` and rewrite it whole as current state, with the earlier position and the evidence that moved it in its History; and update its entry in `specs/ENFORCEMENT-MAP.md`. Never add a change entry to `enforcement.md`, which holds theory only.
- `specs/ENFORCEMENT-MAP.md` lists only the axioms in `plugins/crew/skills/axioms/`, never local rules, specs or workflows.
