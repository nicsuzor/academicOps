---
id: enforcement-axioms-ownership
title: Universal Axioms Ownership
type: spec
status: ready
tags: [enforcement, axioms, rules, build-sync]
---

# Universal Axioms Ownership

Defines the single canonical source, delivery surfaces, and fail-fast build/sync invariants for universal framework axioms.

## Single Canonical Source

- **Canonical home**: [`plugins/crew/rules/`](../../plugins/crew/rules/) organized by enforcement tier (`allow/`, `environment/`, `hard_deny/`, `soft_deny/`, `none/`), as `<tier>/<slug>.md`.
- **Owner reservation**: Universal axioms under `plugins/crew/rules/` are owned by the user and remain untouched unless the user directs revision (per [ADR 0015](../decisions/0015-reference-instructions-by-function.md)).
- **Required frontmatter**: Every axiom file carries `description` and `trigger: always_on` in YAML frontmatter (checked at build time by `flatten_rules` in [`build/tree.py`](../../build/tree.py), which fails the build on a missing field or unparseable frontmatter).
- **Local harness delivery**: Loaded by the harness as always-on rules at Turn 1 (never as lazy-loaded skills). Plugin builds flatten `plugins/crew/rules/<tier>/*.md` into each client's `rules/*.md` channel. `agy` loads that folder from the plugin; Claude Code does not, so there the files must also be copied to `~/.claude/rules/`, by the environment's setup script or the machine's own setup. For `crew` only, [`build/clients/claude.py`](../../build/clients/claude.py) (into built `crew-claude/agents/*.md`) and [`build/clients/agy.py`](../../build/clients/agy.py) (directly after `# Agent System Instructions` into customization-inheriting `crew-agy/agents/*.md` -- `james`, `pauli`, excluding `headless-bare` via `inheritCustomizations: false`) prepend the verbatim closing receiver-check paragraph from `plugins/crew/rules/none/do-one-thing.md` via the shared fail-closed helper in [`build/agents.py`](../../build/agents.py) unless an agent declares build-only `receiver_check: custom` (validated and stripped across `claude.py`, `agy.py`, and `openclaw.py`, e.g. `bayard.md` per [ADR 0011](../decisions/0011-receivers-send-back-unfaithful-briefs.md) and [ADR 0016](../decisions/0016-composition-uses-the-brief-only-to-select-workflows.md)).
- **`hearsay` MCP server delivery (`hearsay://rules/axioms`)**: Synced one-way at container build time from `plugins/crew/rules/` into the server's gitignored config rules directory, loaded at startup into the server's policy registry, and served as `hearsay://rules/axioms` with `<!-- axiom: <slug> -->` headers for `verify_claims` (see [mcp-server-instructions.md](../agents/mcp-server-instructions.md)).

## Hard Prohibitions and Fail-Fast Sync

1. **Never in `skills/`**: Universal axioms do NOT live under `plugins/<plugin>/skills/axioms/` or any other `skills/` directory, and no `axioms.jsonl` index is generated.
2. **Never duplicated in PKB**: PKB holds no authoritative copy of universal axioms.
3. **No build/sync fallbacks**: Sync scripts reading universal axioms MUST read exclusively from `plugins/crew/rules/` and fail non-zero if the directory is missing or empty--no fallback to legacy `crew-claude/` or `skills/axioms/`.
4. **Unique slugs across tiers**: Duplicate axiom filenames across enforcement subdirectories must fail the build.
5. **Strict metadata validation**: Required YAML frontmatter (`description`, `trigger: always_on`) must be validated strictly, failing the build on parse error or missing required fields.
