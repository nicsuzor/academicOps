---
status: "superseded by ADR-0032"
date: 2026-12-02
decision-makers: ["framework-architect"]
---

# Put workflows in their own plugin, bayard

## Context and Problem Statement

Procedure was spread through agent and skill instructions, so checking work meant re-judging it against prose. The framework keeps procedure in runtime-composed workflows so reviews ask whether the proper process was followed. Splitting workflow assembly (`reify` and `library`) into a separate `bayard` plugin created circular cross-plugin dependencies with `crew` (`dump`, `craft`, and role handoffs).

## Considered Options

- Keep `reify` and the template library in a separate `bayard` plugin alongside core orchestration.
- Fold workflow assembly and the template library into the core `ida` plugin (`ADR-0032`).

## Decision Outcome

**Superseded by [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md).** Workflow assembly (`reify`), template management (`library`), and `wf-*.md` workflows live inside `ida` rather than a standalone `bayard` plugin, removing cross-plugin coupling while preserving workflow-based procedural checks and offline template resolution.

### Consequences

- Good, because workflow composition, task skills, and axioms share one core plugin (`ida`) without cross-plugin circularity.
- Bad, because `ida` carries workflow assembly alongside orchestration rather than isolating it in its own package.

## History

- 2026-12-02: adopted as a trial ("a plugin of its own, bayard, because one owner for workflows keeps procedure in one place"); in-session assembly did one list call without PKB writes, worked via `BAYARD_WORKFLOWS_DIR` or bundled workflows, and left `crew` needing `bayard` while `bayard:library` depended on `crew:craft`; no prior record on this subject and no evidence yet.
- 2026-12-06: status changed to `superseded by ADR-0032`; commits `2510f0ae` and `7cd65297` dissolved the standalone `bayard` plugin and moved `library`, `reify`, and workflows into `ida`, eliminating the cross-plugin split under [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md) (not measured).
