---
trigger: always_on
description: Run enforcement changes through enforcement.md; record them in the mechanism's MADR and the map, never as a log.
---

## Enforcement changes

- Default to instructions; run the options pass in `specs/enforcement/enforcement.md` before any mechanical enforcement (needs a spec and a decision history).
- When a mechanism changes trigger, surface or scope, in the same PR: record the decision in `specs/decisions/`, reading the mechanism's existing record first and superseding it per the ADR spec, and its entry in `specs/ENFORCEMENT-MAP.md`. Never add a change entry to `enforcement.md`, which holds theory only.
- `specs/ENFORCEMENT-MAP.md` lists only the axioms in `plugins/crew/skills/axioms/`, never local rules, specs or workflows.
