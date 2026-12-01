---
title: Documentation in aops -- where things go
---

# Documentation in aops -- where things go

Six kinds of document, partitioned by who reads them.

**How to choose**: ask "who reads this?" -- an agent at runtime (instructions), a dev or auditor changing the system (specs), both agents and devs looking up the current truth (state), a script consuming machine output (audit-artifact), a human using the framework (docs), or an engineer tracing historical design rationale (ADRs).

**Which is authoritative**: for what the framework's design is, the user's own words, then `specs/` (with each subject's decision record and its ADRs), then the design theory in the knowledge base. Instructions, code, task bodies and agent notes implement or report the design; they are leads to those sources, never the source.

## Instructions -- for agents executing

Live in `plugins/<plugin>/agents/<name>.md` (personas, loaded via the `Agent` tool), `plugins/<plugin>/skills/<name>/SKILL.md` (skills, loaded via the `Skill` tool), `plugins/<plugin>/skills/workflow-library/workflows/*.md` (universal process templates, composed in context alongside PKB project and user workflow tiers), and `.agents/CORE.md` + `rules/*.md` (always-on context loaded by the harness).

**Generally contain**: who the agent is or what the skill does, what tools and permissions it has, what to do in common situations.

**Shouldn't contain**: dated log entries (git knows), spec-style "how could this work differently" debate (that's a spec), SSoT claims about system facts (that's state), or pasted-in generator output (that's an audit-artifact).

Universal process templates are instructions too, living in `plugins/<plugin>/skills/workflow-library/workflows/` (alongside project-local and user-personal templates stored as `type: template` nodes in the PKB; see [`specs/workflows/workflow.md`](../workflows/workflow.md)). They describe how a class of work proceeds -- a triage sweep, a review pass, a reporting cycle -- and are discovered via `type: template` metadata and composed in context by comprehension rather than hardcoding neighbour slugs or static indexes. They are not a lesser location than `skills/`: a skill is invoked, a template is composed, and which one a procedure wants is a question about how it is reached, not about whether it may be written down. Search active templates before writing a new procedure -- a duplicate of one that already exists is a defect, whichever tier it lands in.

**Shipped instructions are generic.** Anything under `plugins/` reaches every user, so it carries no person, no organisation, no named collaborator, no address, no timezone, and no local path. Where a procedure needs those, it states what the value is _for_ and leaves the value to the reader's own PKB, which overrides the shipped copy. A generic template a user extends is a feature; a personal workflow shipped to everyone is a defect.

**Public repository commits and instructions carry no PKB identifiers.** Instructions, templates, and procedures governing commits to public repositories must never direct agents to include PKB note, task, or session / conversation IDs, or trailers like `Task:` or `Claude-Session:`. Task tracking belongs strictly on the private task graph and in private task records, never in public commit history. Design plans, implementation roadmaps, and decision alternatives belong on the knowledge base task graph as tasks, never as markdown plan files in project repositories (distinguishing them from formal subsystem specs in `specs/`).

**Modularity means no cross-referencing.** Modular means instructions do not cross-reference everything. When removing a reference, never add a link or pointer to another file in its place; shared rules live once in CORE, and instructions remain self-contained without back-pointers.

## Specs -- for devs and auditors

Live in `specs/<subsystem>/<name>.md` at the academicOps root. A spec states the intended behaviour of one feature of any designed subsystem, this repo's own build, packaging and release tooling included. Step-by-step procedure for a human contributor, with no design to state, lives in `CONTRIBUTING.md`. Specs in public repositories must never carry PKB IDs, private domain names, host names, or personal user names.

How to write one: [`writing-specs.md`](writing-specs.md).

## State -- the SSoT for what the system IS right now

Read by both agents (at runtime, for lookups) and devs (at design time, when changing the system). **One canonical location per slice.**

**Default location**: `specs/<NAME>.md` at the repo root (e.g. GATES, SURFACES, ENFORCEMENT-MAP, CAPABILITIES, CONSTRAINTS). May live outside the repo in PKB or machine config when the slice depends on user or machine conditions. May be `.md` or `.yaml` (e.g. `polecat.yaml`).

**Generally contain**: the current truth about one thing -- concepts, rules, schemas, routing tables.

**Shouldn't contain**: proposals or "should we" (those are specs), dated log entries.

**Pattern for runtime-subsystem state docs.** Each element of a runtime subsystem gets the same five-question shape: **what is it** (one-sentence definition + class of failure caught), **where does it live** (source path, plugin-cache location at runtime, which agent/skill loads it), **how is it configured** (config keys, env vars, cache invalidation cadence), **how do I verify it's firing** (commands, log paths, expected output), **how do I debug it when it isn't** (top failure modes + diagnostics). Adjacent docs that retain non-overlapping content get a header note framing their role; docs whose content is wholly subsumed by the canonical are deleted with no pointer left behind.

## Audit-artifact -- generated by scripts, never hand-edited

Live in-repo at `specs/audit/AGENT-*.md`.

**Generally contain**: a script-produced snapshot, with a `Generated on X from Y` header at the top so a reader knows it's not authored content.

**Shouldn't contain**: anything edited by hand between regenerations.

## Docs -- for humans using the framework

Top-level entry points: README.md, INSTALL.md, CHANGELOG.md. Per plugin: `plugins/<plugin>/README.md`.

**Generally contain**: how to install, how to use, what's changed, where to find more.

**Shouldn't contain**: internal jargon without a glossary, agent persona voice, SSoT claims.

**Plugin README.** One audience: the person using the plugin. Its job is to show exactly how the plugin works, in this order: **what it is for** (one sentence), **how it works** (a mermaid flowchart of the real path from a trigger -- a user prompt, a hook event, an agent invocation -- through its agents, skills, and hooks to an outcome, showing the flow that exists rather than an idealised one), **what it provides** (agents, skills, commands, hooks -- a table, one line each), **how it is configured** (every environment variable and `userConfig` field it reads, what each is for, and that there are no defaults), and **what it depends on**. Source-level citation and file-path naming are not required of it -- the reader it serves is using the plugin, not extending it. The flowchart is derived from the source and verified against it; it simply does not cite it.

**The split with `specs/`.** Design rationale, why a choice was made, and the seams and gaps go to `specs/`, which serves the developer extending the plugin. A README that argues for the plugin's design is a spec in the wrong place; so is a history, a roadmap, or a changelog.

## Architectural Decision Records (ADRs) -- for preserving design choices

Live in `specs/decisions/NNNN-<slug>.md`, indexed by `INDEX.md`. An ADR records a significant architectural decision, the evaluated alternatives, and downstream consequences using the minimal Markdown Architectural Decision Records (MADR) format from [`plugins/tools/skills/madr/SKILL.md`](../../plugins/tools/skills/madr/SKILL.md). Specs state target behavior without provenance, except one `## Decision record` section per subject; ADRs record the point-in-time rationale and rejected alternatives it links to. See [`architectural-decision-records.md`](architectural-decision-records.md).

For task and file naming standards, see [`specs/meta/naming-and-decisions.md`](naming-and-decisions.md).

Checking whether a document fits its category is a judgement an experienced reader can make -- not a mechanical contract. Marsha or any reviewer asks: _is this in the right place, does it contain roughly the right kind of thing, does it leave out the kinds of thing it shouldn't have?_ If those answers are clear, it's compliant.
