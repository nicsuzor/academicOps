---
title: Documentation in aops -- where things go
---

# Documentation in aops -- where things go

Four kinds of document, partitioned by who reads them.

**Authority order:** For what the framework's design is: the user's own words → `specs/` → design theory in the knowledge base. Instructions, code, task bodies, and agent notes implement or report the design; they are leads, never the source.

## Before adding a document

Start with the document that already covers the subject, and change that. Add a file only when you can name who will open it, what they will do with it, and why no existing file can hold it.

- **Reasons for a change** go in the commit message. What a review needs (options, checks, verdicts) goes on the pull request.
- **A decision record** is for a choice between real alternatives that someone is likely to reopen, where the losing options, what was tried, or the owner's ruling would save them repeating the work, and a sentence in the spec cannot carry it. A wording change, a fix, a deletion, or a rule that explains itself gets none.
- **One statement of each fact.** Say it in the document that owns it and link from the others. An index gives each file one plain line.

When you touch a document that no longer earns its place, move the part still needed into the one that owns the subject and delete the rest in the same change. Git keeps the history.

## 1. Instructions -- for agents executing

Live in `plugins/crew/rules/` (universal axioms, owned by the user; see [axioms ownership](../enforcement/axioms-ownership.md)), `plugins/*/CORE.md` (startup cores), `plugins/<plugin>/agents/*.md` (personas), `plugins/<plugin>/skills/<name>/SKILL.md` (skills), `plugins/crew/skills/library/workflows/*.md` (seed files for the universal `type: workflow` records; agents read workflows only from the single configured workflow store, into which a deployment loads these seeds), and `.agents/CORE.md` + `.agents/rules/*.md` (always-on repo rules).

- Shipped instructions under `plugins/` are generic: no personal names, organisations, local paths, or private PKB/session IDs.
- Keep instructions modular and self-contained, leaving removed references clean without back-pointers. The governing instruction standard is [ADR 0015](../decisions/0015-reference-instructions-by-function.md) (instructions tell agents what to do, permissions handle denials, prohibitions and cross-plugin or MCP-server references need a written case, refer to components by function, role assignments never license exclusions on other roles, each output is written for its audience per the `human-readability-first` axiom, and universal axioms stay untouched), paired with the authoring checklist in `plugins/tools/skills/craft/SKILL.md`.

## 2. Specs and Decisions -- for devs and auditors

Live in `specs/<subsystem>/<name>.md` (intended behavior, shared contracts, and non-obvious invariants of one feature or subsystem; no private identifiers or decision history) and, for the few choices that meet the test above, `specs/decisions/<NNNN>-<slug>.md` (Markdown Architectural Decision Records).

A decision record states the decision that stands now: the question, the options, the choice and why, and what it costs. When the decision changes, rewrite the record whole and keep earlier positions only where they would stop someone repeating a failed attempt. When its reasons no longer matter to anyone deciding, fold what is left into the spec and delete it.

## 3. State -- current SSoT for what the system is right now

Live at `specs/<NAME>.md` or in the knowledge base / machine config when host-specific. One canonical location per slice; no proposals or dated logs. Docs wholly subsumed by a canonical state doc are deleted with no pointer left behind.

## 4. Docs -- for humans using the framework

Top-level `README.md`, `INSTALL.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, and `plugins/<plugin>/README.md`. Explain how to install, configure, and use the plugin (what it is for, real path flowchart, provided surface, env/config vars, dependencies). Design rationale belongs in `specs/`, never in a README.
