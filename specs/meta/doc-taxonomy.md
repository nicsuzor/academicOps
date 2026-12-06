---
title: Documentation in aops -- where things go
---

# Documentation in aops -- where things go

Five kinds of document, partitioned by who reads them.

**Authority order:** For what the framework's design is: the user's own words → `specs/` and `specs/decisions/` → design theory in the PKB. Instructions, code, task bodies, and agent notes implement or report the design; they are leads, never the source.

## 1. Instructions -- for agents executing

Live in `plugins/<plugin>/agents/*.md` (personas), `plugins/<plugin>/skills/<name>/SKILL.md` (skills), `plugins/ida/skills/library/workflows/*.md` (universal templates, alongside PKB `type: template` nodes), and `.agents/CORE.md` + `.agents/rules/*.md` (always-on repo rules).

- Shipped instructions under `plugins/` are generic: no personal names, organisations, local paths, or private PKB/session IDs.
- Keep instructions modular and self-contained; do not add back-pointers when removing references. Authoring standards live in `craft` (`plugins/ida/skills/craft/SKILL.md`).

## 2. Specs -- for devs and auditors

Live in `specs/<subsystem>/<name>.md`. State intended behavior, shared contracts, and non-obvious invariants of one feature or subsystem; no private identifiers or decision history. See [`writing-specs.md`](writing-specs.md).

## 3. State -- current SSoT for what the system is right now

Live at `specs/<NAME>.md` (e.g. `ARCHITECTURE.md`, `ENFORCEMENT-MAP.md`, `glossary.md`) or in PKB/machine config when host-specific. One canonical location per slice; no proposals or dated logs. Docs wholly subsumed by a canonical state doc are deleted with no pointer left behind.

## 4. Docs -- for humans using the framework

Top-level `README.md`, `INSTALL.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, and `plugins/<plugin>/README.md`. Explain how to install, configure, and use the plugin (what it is for, real path flowchart, provided surface, env/config vars, dependencies). Design rationale belongs in `specs/`, never in a README.

## 5. ADRs -- for architectural rationale

Live in `specs/decisions/NNNN-<slug>.md`, indexed by [`specs/decisions/INDEX.md`](../decisions/INDEX.md). See [`architectural-decision-records.md`](architectural-decision-records.md).

For task and filename standards, see [`naming-and-decisions.md`](naming-and-decisions.md).
