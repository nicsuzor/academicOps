---
status: "superseded by ADR-0032"
date: 2026-12-02
decision-makers: ["framework-architect"]
---

# Put workflows in their own plugin, bayard

## Context and Problem Statement

Procedure was spread through agent and skill instructions, so checking work meant re-judging it against prose. The user wants procedure in workflows, so a check becomes "was the proper process followed". Workflow assembly and the template library sat inside `crew`, shared with other jobs.

## Considered Options

- Keep `reify` and the template library in `crew` and add an agent.
- Move them into a plugin of their own, `bayard`, whose one agent alone assembles workflows.

## Decision Outcome

Superseded by [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md): `bayard`, `reify`, `library`, and universal workflow templates now reside inside the consolidated `ida` core plugin (`plugins/ida/`), eliminating the separate plugin boundary and circular dependency on `craft`.

### Consequences

- Good, because workflow composition and authoring (`reify`, `library`, `craft`) now sit in the single core `ida` plugin with zero cross-plugin coupling.
- Good, because templates remain discoverable from `$BAYARD_WORKFLOWS_DIR`, PKB, `.agents/templates/`, or `plugins/ida/skills/library/workflows/`.
- Bad, because `ida` now carries workflow orchestration alongside face-agent and hearsay responsibilities.

## History

- 2026-12-02: adopted as a trial; no prior record on this subject and no evidence yet.
- 2026-12-06: superseded by ADR-0032; bayard folded into ida in `7cd65297` and consolidated seam implemented on `refactor/slim` in PR #3867 (commits `0f31a519c` and `570d4fa64`; prior position: separate `bayard` plugin owning `reify` and `library` because one owner for workflows kept procedure in one place, creating a circular dependency on `crew:craft`; not measured).
