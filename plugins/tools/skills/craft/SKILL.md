---
name: craft
description: Authoring standard and quality checklist for agent-facing instruction text and workflow templates. Use when writing, reviewing, or revising SKILL.md bodies, frontmatter descriptions, agent definitions, subagent prompts, tool descriptions, or workflow templates. Exclude for human-facing prose (specs, reports).
allowed-tools: Read, Write, Edit
---

# Instruction Craftsmanship

## Rule

- **No referring to other things**: State what the reader does or returns, without pointing at other agents, skills, files, tools, hooks, or earlier incidents.
- **No telling agents how**: Name the outcome or constraint, not the method.
- **Only what the responder controls**: Drop anything that depends on another party, the environment, or a later step.

Author and review agent-facing instructions, personas, and workflow templates for operational clarity, contract separation, instruction density, and token efficiency.

## First Principles

1. **Write for durable capabilities**: Avoid workarounds for transient model behaviors, filler slots, or unheld constraints.
2. **Specify process, not keystrokes**: State when to invoke a capability and what outcome proves it worked; omit sub-steps or flags the agent already knows.
3. **One component, one job, need to know**: Keep each component focused on a single purpose, and tell its reader only what the reader needs to do its own job.
   - Leave out another component's role, rules, internals, and how it differs from the reader. A hand-off names the recipient and the contract, never how the recipient works; dispatch to peer skills rather than summarizing them.
   - State the reader's own rules directly, never by contrast with other roles, because a reader that can cast itself as the other role will exempt itself.
4. **Name who you hand to**: An agent definition says plainly what the agent does and names the agents it takes work from and hands work to, in order. A skill or workflow template states its input and output contracts and leaves who fills each slot to the workflow.
5. **Decouple persona from execution (Who vs How)**: Personas define identity, authority, and tone; skills define reusable execution recipes. Skills owned by one agent name that owner in one line and remain otherwise agent-agnostic.
6. **Progressive disclosure over monolithic injection**: Expose routing metadata upfront, load procedural bodies just-in-time, and offload dense references to on-demand files.
7. **Write for a headless worker**: Assume unattended execution with no human in the loop. Never pause or wait mid-task; end at approval boundaries and wire dependent work as blocked.
8. **Promise only what the executor delivers**: Output contracts list only artifacts and state the executing agent produces, never another party's subsequent act, sign-off, or user installation/deployment of a shipped release.
9. **Verification must be real**: Demand direct inspection of live artifacts (outputs, logs, diffs) rather than compliance checklists.
10. **Conceptual density over bureaucratic padding**: Maximize conceptual leverage per token and strip incident stories, post-mortems, and boilerplate filler, while explicitly preserving distinctive authorial voice and high-leverage public-law vocabulary (constitutionalism, democratic theory, separation of powers, administrative law -- e.g., _ultra vires_, _abdication_, _ministerial_, _jurisdiction_, _delegated authority_, _standing mandate_, _duty to give reasons_, _hearsay_, _seamless web_, _checks and balances_). Jurisprudential concepts activate deep latent model priors around authority limits, institutional separation of powers, and non-delegable discretion that bloodless corporate prose forfeits; terse never means telegraphic.

## Persona, Skill & Disclosure Boundaries

- **Personas**: Persistent identity (1-3 sentences), authority limits, safety invariants, and output schema applied across every task; name skills without inlining their mechanics.
- **Skills**: Modular just-in-time procedures, input/output contracts, and validation criteria executable by any capable agent (naming any owning role once in `description` and opening line).
- **Progressive disclosure**: Keep `description` (Level 1) as the router, median paths in `SKILL.md` (Level 2, `<= 80` lines), and deep schemas in `references/` (Level 3) loaded imperatively (`If <condition>, read references/<file>.md before <action>`). Read `references/workflow-templates.md` before authoring or reviewing workflow templates, and `references/agent-definitions.md` for agent definitions.

## Length Budgets by Instruction Type

| Instruction Type | Target Length | Hard Ceiling | Contents & Placement |
| :- | :- | :- | :- |
| **Agent Persona** | As concise as possible | 1,000-1,500 words | Role identity, behavioral boundaries, safety invariants, output schema. |
| **Skill Description** | 1-3 sentences (150-400 chars) | 1,024 chars | Frontmatter router: trigger conditions, primary domain, explicit exclusions. |
| **Skill Body (`SKILL.md`)** | 30-80 lines (~400-1,000 tokens) | 150-200 lines (~1,500 tokens) | Step-by-step procedure, input/output contract, verification check. |
| **Workflow Template** | 30-60 lines | 100 lines | High-level stage composition and handoff contracts. |
| **Tool Description** | 150-400 chars | 800 chars | Purpose, when to use, when NOT to use, argument constraints. |
| **Reference File (Level 3)** | 50-150 lines | 300 lines | Modular single-topic technical documentation or schemas. |

## The Description Is the Router

Frontmatter descriptions are the primary routing surface (150-400 chars, ceiling 1,024 chars). Consolidate all triggering logic in `description` (avoid non-portable fields such as `when_to_use`) using an affirmative-first structure:

1. _Core Capability_: Active imperative stating primary domain and outcome (>=75% of budget on positive capability and triggers).
2. _Trigger Conditions_: Explicit phrases, asks, and contexts where the skill applies.
3. _Contrastive Exclusions_: Terse negative boundaries naming the peer alternative (`Exclude for X (use Y)`), avoiding speculative negative lists that dilute matching.

## Body Structure, Density, and Schemas

Hold operational content under the 150-200 line ceiling (target 30-80 lines):

- **Structural anchoring & caching**: Place critical invariants first and stopping rules at the start or end (U-shaped attention); emit static rules/templates before variable tail content to maximize prompt caching.
- **Deletion test & schemas**: Delete or relocate any line whose removal leaves the median task unaffected, provide structural skeletons (`required` fields, `additionalProperties: false`) rather than exhaustive examples, and state current rules only.
- **General examples only**: Include an example when it shows a pattern faster than a rule can, written as the most general instance that still shows it. Use placeholders for agent, skill, tool, path, model, and harness names, because a concrete example couples the instruction to one component or harness and gets copied literally.
- **Positive imperatives with functional reasoning**: Frame rules around what to do ("Use X because Y"), pairing any prohibition with its mandatory alternative. Strip boilerplate padding without flattening distinctive authorial voice or public-law terminology.
- **Scannable clauses, no walls of text**: Split dense multi-clause obligations into focused sentences or indented sub-bullets rather than packing 400+ character single-line bullets.

## Quality Standards

Every agent instruction, skill, persona definition, and subagent prompt satisfies these nine quality standards:

1. **Categorical generality (Categorical Imperative)**: Express rules covering the full class of situations; prohibit hyper-specific quotas, rigid interaction numbers, or one-off incident over-fitting.
2. **Entity and process abstraction**: Refer to the principal as "the user" with gender-neutral pronouns, never by a personal name. Specify actions by process rather than hardcoding specific agents or human vs. agent reviewers, and write spec user stories for human users (never "As an agent..."). Skills and workflow templates refer to collaborators by role or capability; agent definitions name the agents they hand to (principle 4).
3. **No PKB leakage (Data Boundaries)**: Never include private PKB IDs (`aops_...`, `task_...`, `mem_...`, `kb_...`) or Obsidian wikilinks (`[[...]]`) in distributed instructions; use standard relative markdown links.
4. **Zero historical provenance (CURRENT STATE ONLY)**: Eliminate incident stories, post-mortem recaps, changelog citations, and historical `sources:` arrays; state only what is true now.
5. **Adjudication against empirical evidence**: If an instruction design choice or length budget is contested during review, read `references/evidence.md` and cite its empirical findings.
6. **Model, harness, OS, and shell agnosticism**: Stay harness-, model-, OS-, and shell-agnostic unless the file is an explicit adapter. Name models strictly by capability tier -- `flagship` (highest-capability synthesis), `mid-tier` (general tasks and coordination), or `fast` (lightweight or high-volume steps) -- never by concrete model name, family, or version; a polecat launch is the sole exception.
7. **Single-session job and input-guard framing**: Frame every task body, routine prompt, and subagent brief as a single-session bounded job with its end stated (never ongoing responsibility to maintain state), wording input guards as what to inspect and judge.
8. **Runtime workflow composition**: Universal plugin files never hardcode review routing, destinations, reviewer identity, or template chains.
9. **Strict need to know**: Test every line that names or describes another agent, role, skill, or component: would the reader do its own job any differently without it? If not, delete it. A surviving line states what the reader does with that component (hand to it, wait on it, read its output), never that component's own rules or nature.
10. **Glossary and tool-mechanic hygiene**: Use `"queued"` strictly for ready-but-not-yet-dispatched work and `"dispatched"` once handed to a worker; avoid `"two-way door"` / `"one-way door"` labels in gates or specs. Keep knowledge-base tool calling syntax out of general skills and agent prompts (deferring mechanics to the custodian or server instructions), and use concise slugs (`<= 30` characters) when creating graph nodes. Keep human-facing specifications concise and unified (ideally around half a page, paired with a Mermaid UX flowchart for major specs, with decision history moved to ADRs/MADRs).
