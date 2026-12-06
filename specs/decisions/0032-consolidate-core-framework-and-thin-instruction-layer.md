---
status: "accepted"
date: 2026-12-06
decision-makers: ["framework-architect"]
---

# Consolidate Core Framework and Thin the Instruction Layer

## Context

Splitting orchestration, axioms, hooks, and skills across seven plugins on `dev` (`aops-debug`, `bayard`, `crew`, `ida`, `ida-telegram`, `sara`, `tools`) while duplicating guidance across 17 `.agents/rules/` files and seven `CORE.md` files caused circular `ida`/`crew` coupling, broken lint/hook tests, startup context dilution, and global aOps-governance leakage into unrelated projects.

## Decision

Adopt a three-plugin runtime seam and thin startup/rule files to required-assurance boundaries only, leaving the 23 axioms in `plugins/ida/skills/axioms/` untouched:

- **Core `ida` (merged `ida` + `crew` + `bayard` + `sara` + `craft`):** Single core plugin owning axioms, orchestration/review/craft/dispatch skills, workflows (`library`/`reify`), agent profiles, tracing, `auto-mode.json`, and the `HEARSAY_MODE`-toggleable gate, with a lean `plugins/ida/CORE.md` (<= 20 lines) and zero references to `tools` or `ida-telegram`.
- **Deleted standalone plugins (`aops-debug`, `bayard`, `crew`, `sara`):** Delete `crew` (folded into `ida`), `bayard` (`library`/`workflows`, `reify`, and `bayard.md` moved into `ida`), `sara` (`dispatch` moved into `ida`; standalone agent and hooks deleted), and `aops-debug` (debug-hook tracing plugin deleted).
- **Hookless standalone `tools`:** Optional domain skills only (`plugins/tools/CORE.md` and `plugins/tools/hooks/` deleted; zero hooks and zero startup injection).
- **Optional `ida-telegram`:** Channel bridge scoped to `clients = ["claude"]` (`build/marketplace.toml`), with zero leakage to `agy` or sessions omitting it.
- **Thin `.agents/` rules:** Keep only the 4 repo-local required-assurance/boundary rules (`enforcement-changes.md`, `headless-workers.md`, `rule-waivers.md`, `tests-verify-behaviour.md`) plus the 2-line governance trigger in `.agents/CORE.md`; move authoring/workflow practices into `plugins/ida/skills/library/workflows/wf-*.md` (selected via `## When to include`) and `craft`.

Rejected: status quo, prose trimming without fixing plugin coupling, and a monolithic single-package bundle (violates `Core is small; the rest is replaceable`).

## What would show it wrong

`plugins/ida/CORE.md` exceeds 20 lines or re-couples to `tools`/`ida-telegram`, workflow composers miss relocated `wf-*.md` practices, or an enforcement change merges without a recorded delivery/leakage check.

## History

- 2026-12-06: Proposed, implemented, and accepted on `refactor/slim` (PR #3867), superseding former ADR-0020 and transitioning [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) to `accepted`.
