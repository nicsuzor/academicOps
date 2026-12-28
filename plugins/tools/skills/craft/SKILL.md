---
name: craft
description: Authoring standard and quality checklist for agent-facing instruction text and workflow templates. Use when writing, reviewing, or revising SKILL.md bodies, frontmatter descriptions, agent definitions, subagent prompts, tool descriptions, or workflow templates. Exclude for human-facing prose (specs, reports).
---

# Instruction Craftsmanship

## Rule

- **Tell agents what to do**: Start from the assumption that an agent does what it is told. State what the reader does or returns by function, leave restrictions to permissions (removing disallowed tools or capabilities from the agent's surface rather than forbidding them in prose), and keep clarifying limits inside positive directions. Include a prohibition only with a three-part written case stating what it prevents, why it is certainly needed, and why a permission cannot enforce it.
- **Role assignments stay local**: Naming which component performs a job describes who does it and never licenses adding exclusions on other roles.
- **Reference by function**: Rewrite cross-plugin and MCP-server references by function unless justified by a written case on the merits; keep concrete names only in a component's own definition, manifest, or binding adapter, or where the component is the subject of the text.
- **Specify outcomes**: Name the required outcome, leaving the method to the agent.
- **Only what the responder controls**: Drop anything that depends on another party, the environment, or a later step.

Author and review agent-facing instructions, personas, and workflow templates for operational clarity, contract separation, instruction density, and token efficiency.

## First Principles

1. **Write for durable capabilities**: Ground every instruction in durable capabilities and real constraints (skip workarounds for transient model behaviors or filler slots).
2. **Specify process, not keystrokes**: State when to invoke a capability and what outcome proves it worked; omit sub-steps or flags the agent already knows.
3. **One component, one job, need to know**: Keep each component focused on a single purpose, and tell its reader only what the reader needs to do its own job.
   - State only the contract with another component, leaving its role, rules, internals, and differences to its own definition.
   - State the reader's own rules directly, never by contrast with other roles, because a reader that can cast itself as the other role will exempt itself.
   - Keep design worries out. The workflow and the tool grants already settle who does what, so write the action and cut any text that explains, defends, or asks the reader to vouch for how the work is divided. A reader told why we worried repeats the worry in its output and adds gates to answer it. Keep a reason only when it helps the reader decide a case the text does not cover; the reasons for a design go in its decision record.

     WRONG: "Have the change checked by a separate agent that did not write it, so nobody approves their own work, and confirm the reviewer was independent."

     RIGHT: "Send the change to a fresh reviewer. Post the verdict and its reasons."
4. **State plain contracts**: An agent definition says plainly what the agent does. A skill or workflow template states its input and output contracts and leaves who fills each slot to the workflow. Specify verbatim preservation whenever downstream checks depend on exact provenance, citations, or authority records.
5. **Decouple persona from execution (Who vs How)**: Personas define identity, authority, and tone; skills define reusable, agent-agnostic execution recipes.
6. **Progressive disclosure over monolithic injection**: Expose routing metadata upfront, load procedural bodies just-in-time, and offload dense references to on-demand files.
7. **Write for a headless worker**: Assume unattended execution with no human in the loop. Proceed straight through to completion; at an unresolved fork or approval boundary, record the reserved decision and stop only the dependent branch (continuing independent work and minting post-fork tasks only after resolution).
8. **Promise only what the executor delivers**: Output contracts list only artifacts and state the executing agent produces, never another party's subsequent act, sign-off, or user installation/deployment of a shipped release.
9. **Verification must be real**: Demand direct inspection of live artifacts (outputs, logs, diffs) rather than compliance checklists.
10. **Bound iterative loops**: When a procedure can repeat across rounds (revisions, rejections, or multi-turn checks), require loading any governing rubric or skill fresh on each round and include a non-converging stop clause that halts with the exact unresolved defect instead of cycling to timeout.
11. **Conceptual density over bureaucratic padding**: Maximize conceptual leverage per token and strip incident stories, post-mortems, and boilerplate filler, while explicitly preserving distinctive authorial voice and high-leverage public-law vocabulary (constitutionalism, democratic theory, separation of powers, administrative law -- e.g., _ultra vires_, _abdication_, _ministerial_, _jurisdiction_, _delegated authority_, _standing mandate_, _duty to give reasons_, _hearsay_, _seamless web_, _checks and balances_). Jurisprudential concepts activate deep latent model priors around authority limits, institutional separation of powers, and non-delegable discretion that bloodless corporate prose forfeits; terse never means telegraphic.

## Persona, Skill & Disclosure Boundaries

- **Personas**: Persistent identity (1-3 sentences) and output schema applied across every task.
- **Skills**: Modular just-in-time procedures, input/output contracts, and validation criteria executable by any capable agent.
- **Progressive disclosure**: Keep `description` (Level 1) as the router, median paths in `SKILL.md` (Level 2, `<= 80` lines), and deep schemas in `references/` (Level 3) loaded imperatively (`If <condition>, read references/<file>.md before <action>`). Read `references/workflow-templates.md` before authoring or reviewing workflow templates, and `references/agent-definitions.md` for agent definitions.

## Length Budgets by Instruction Type

These budgets are conciseness targets rather than hard byte or line limits; crossing a review trigger prompts a conciseness review rather than automatic rejection.

| Instruction Type | Target Length | Review Trigger | Contents & Placement |
| :- | :- | :- | :- |
| **Agent Persona** | As concise as possible | 1,000-1,500 words | Role identity, output schema. |
| **Skill Description** | 1-3 sentences (150-400 chars) | 1,024 chars | Frontmatter router: trigger conditions, primary domain. |
| **Skill Body (`SKILL.md`)** | 30-80 lines (~400-1,000 tokens) | 150-200 lines (~1,500 tokens) | Step-by-step procedure, input/output contract, verification check. |
| **Workflow Template** | 30-60 lines | 100 lines | High-level stage composition and handoff contracts. |
| **Tool Description** | 150-400 chars | 800 chars | Purpose, when to use, arguments. |
| **Reference File (Level 3)** | 50-150 lines | 300 lines | Modular single-topic technical documentation or schemas. |

## The Description Is the Router

Frontmatter descriptions are the primary routing surface (target 150-400 chars; 1,024 chars review trigger). Consolidate all triggering logic in `description` (avoid non-portable fields such as `when_to_use`) using an affirmative-first structure:

1. _Core Capability_: Active imperative stating primary domain and outcome.
2. _Trigger Conditions_: Explicit phrases, asks, and contexts where the skill applies.

## Body Structure, Density, and Schemas

Keep operational content concise (target 30-80 lines; 150-200 lines review trigger):

- **Structural anchoring & caching**: Place critical invariants first and stopping rules at the start or end (U-shaped attention); place load-bearing invariants in system prompts rather than relying on mid-stream injected reminders; remove any opposing default or dual-mode branch across loaded files; and emit static rules/templates before variable tail content to maximize prompt caching.
- **Deletion test & schemas**: Delete or relocate any line whose removal leaves the median task unaffected, provide structural skeletons (`required` fields, `additionalProperties: false`) rather than exhaustive examples, and state current rules only.
- **General examples only**: Include an example when it shows a pattern faster than a rule can, using generic placeholders for agent, skill, tool, path, model, and harness names so nothing gets copied literally.
  - For high-slip judgment or formatting rules that a bare imperative misses, include a concise `WRONG` / `RIGHT` contrast pair using generic placeholders.
- **Positive imperatives with functional reasoning**: Frame rules around what to do ("Use X because Y"). Strip boilerplate padding without flattening distinctive authorial voice or public-law terminology.
- **Scannable clauses, no walls of text**: Split dense multi-clause obligations into focused sentences or indented sub-bullets rather than packing 400+ character single-line bullets.

## Quality Standards

Every agent instruction, skill, persona definition, and subagent prompt satisfies these nine quality standards:

1. **Categorical generality**: Express rules covering the full class of situations, leaving out hyper-specific quotas, rigid interaction numbers, and one-off incident over-fitting.
2. **Entity and process abstraction**: Refer to the principal as "the user" with gender-neutral pronouns, never by a personal name. Specify actions by process rather than hardcoding specific agents or human vs. agent reviewers, and write spec user stories for human users (never "As an agent..."). Skills and workflow templates refer to collaborators by role or capability.
3. **Keep distributed instructions self-contained**: Use standard relative markdown links in distributed instructions, excluding private knowledge-base IDs (`aops_...`, `task_...`, `mem_...`, `kb_...`) and wikilinks (`[[...]]`).
4. **State current rules only**: Write what is true now, leaving incident stories, post-mortem recaps, changelog citations, and historical `sources:` arrays out of operational instructions.
5. **Adjudication against empirical evidence**: If an instruction design choice or length budget is contested during review, read `references/evidence.md` and cite its empirical findings.
6. **Model, harness, OS, and shell agnosticism**: Stay harness-, model-, OS-, and shell-agnostic unless the file is an explicit adapter. Name models strictly by capability tier -- `flagship` (highest-capability synthesis), `mid-tier` (general tasks and coordination), or `fast` (lightweight or high-volume steps) -- never by concrete model name, family, or version; explicit launch or CI adapters that bind capability tiers to concrete model identifiers are the sole exception.
7. **Single-session job and input-guard framing**: Frame every task body, routine prompt, and subagent brief as a single-session bounded job with its end stated (never ongoing responsibility to maintain state), wording input guards as what to inspect and judge.
8. **Runtime workflow composition**: Leave review routing, destinations, reviewer identity, and template chains to the composed runtime workflow.
9. **Strict need to know**: Test every line that names or describes another agent, role, skill, or component, or says why the work is arranged as it is: would the reader do its own job any differently without it? If not, delete it. A surviving line states what the reader does with that component (hand to it, wait on it, read its output), never that component's own rules or nature.
