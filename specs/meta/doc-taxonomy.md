---
title: Documentation in aops -- where things go
---

# Documentation in aops -- where things go

Four kinds of document, partitioned by who reads them.

**Authority order:** For what the framework's design is: the user's own words → `specs/` → design theory in the knowledge base. Instructions, code, task bodies, and agent notes implement or report the design; they are leads, never the source.

## 1. Instructions -- for agents executing

Live in `plugins/ida/rules/` (universal axioms, owned by the user; see [axioms ownership](../enforcement/axioms-ownership.md)), `plugins/*/CORE.md` (startup cores), `plugins/<plugin>/agents/*.md` (personas), `plugins/<plugin>/skills/<name>/SKILL.md` (skills, 24 under `plugins/ida/skills/`), `plugins/ida/skills/library/workflows/*.md` (seed files for the universal `type: workflow` records; agents read workflows only from the single configured workflow store, into which a deployment loads these seeds), and `.agents/CORE.md` + `.agents/rules/*.md` (always-on repo rules).

- Shipped instructions under `plugins/` are generic: no personal names, organisations, local paths, or private PKB/session IDs.
- Keep instructions modular and self-contained, leaving removed references clean without back-pointers. The governing instruction standard is [ADR 0015](../decisions/0015-reference-instructions-by-function.md) (instructions tell agents what to do, rules and permissions handle restrictions, prohibitions and cross-plugin or MCP-server references need a written case, refer to components by function, role assignments never license exclusions on other roles, each output is written for its audience per the `human-readability-first` axiom, and universal axioms stay untouched), paired with the authoring checklist in `plugins/ida/skills/craft/SKILL.md`.

## 2. Specs and Decisions -- for devs and auditors

Live in `specs/<subsystem>/<name>.md` (intended behavior, shared contracts, and non-obvious invariants of one feature or subsystem; no private identifiers or decision history) and `specs/decisions/<NNNN>-<slug>.md` (concise Markdown Architectural Decision Records when a framework change records evaluated options, each kept as the standing decision per [ADR 0025](../decisions/0025-decision-records-state-the-standing-decision.md)).

## 3. State -- current SSoT for what the system is right now

Live at `specs/<NAME>.md` or in the knowledge base / machine config when host-specific. One canonical location per slice; no proposals or dated logs. Docs wholly subsumed by a canonical state doc are deleted with no pointer left behind.

## 4. Docs -- for humans using the framework

Top-level `README.md`, `INSTALL.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, and `plugins/<plugin>/README.md`. Explain how to install, configure, and use the plugin (what it is for, real path flowchart, provided surface, env/config vars, dependencies). Design rationale belongs in `specs/`, never in a README.
