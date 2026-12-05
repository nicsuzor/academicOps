---
trigger: always_on
description: Run enforcement changes through enforcement.md; sync the mechanism's MADR and ENFORCEMENT-MAP.md.
---

## Enforcement changes

- Default to instructions; run the options pass in `specs/enforcement/enforcement.md` before any mechanical enforcement (needs a spec and a decision history).
- When a mechanism changes trigger, surface, or scope, in the same PR: rewrite its `specs/decisions/` record whole as current state (earlier position and moving evidence in `## History`) and update `specs/ENFORCEMENT-MAP.md`. Never add change entries to `enforcement.md` (theory only).
- `specs/ENFORCEMENT-MAP.md` lists only the axioms in `plugins/ida/skills/axioms/`, never local rules, specs, or workflows.
