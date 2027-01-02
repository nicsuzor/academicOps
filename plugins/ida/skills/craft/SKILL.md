---
name: craft
description: Author and review agent-facing instructions, SKILL.md bodies, frontmatter routers, agent personas, subagent briefs, tool descriptions, and workflow templates for outcome-focused clarity, single-owner deduplication, and token efficiency.
---

# Instruction Craftsmanship

## Rule

- **Tell agents what to do**: Assume an agent does what it is told. State positively what the reader does or returns by function -- don't tell agents what not to do (rules and permissions handle restrictions; remove disallowed tools from the agent's surface).
  - Include a prohibition in an instruction only with a three-part written case stating what it prevents, why it is certainly needed, and why a rule or permission cannot enforce it.
- **Defer to loaded layers**: State only the component's delta -- omit restrictions, schemas, and mechanics already covered by always-on universal rules (`rules/`), startup `CORE.md`, client harness prompts (async subagent wakeup, CLI/git basics), or MCP server `instructions` and tool JSON schemas.
- **Invoke skills and collaborators by name, once**: Have callers and checkers invoke a skill or collaborator and pass its inputs rather than re-summarizing its checklist inline. Define each rule once in one canonical home, and keep role assignments local (naming who performs a job describes who does it rather than licensing exclusions on other roles).
- **Reference by function**: Refer to cross-plugin and MCP capabilities by function unless justified by a written case on the merits; keep concrete names only in a component's own definition, manifest, binding adapter, or subject text.
- **Specify executor outcomes**: Name the deliverable and acceptance state produced by the executing agent in one bounded session, leaving method to the agent and downstream steps or sign-offs to the composed workflow.

## First Principles

1. **One component, one job, strict need to know**: Tell the reader only what changes its own action, stating its rules directly rather than by contrast with other roles, and cutting downstream workflow narration, peer internals, or defences of work division.

   WRONG: "Have the change checked by a separate agent that did not write it, so nobody approves their own work, and confirm the reviewer was independent."

   RIGHT: "Send the change to a fresh reviewer. Post the verdict and its reasons."

2. **Decouple persona, skill, and workflow**:
   - Personas define persistent identity, authority, and output contract (`If authoring or reviewing an agent definition, read references/agent-definitions.md`).
   - Skills define reusable input/output procedures; runtime workflows compose routing, reviewers, and stage chains (`If authoring or reviewing a workflow template, read references/workflow-templates.md`).
3. **Progressive disclosure**: Put affirmative routing + trigger phrases in plain-YAML `description` (Level 1), median procedures in `SKILL.md` (Level 2), and deep schemas in on-demand files (`If <condition>, read references/<file>.md`).
4. **Headless execution, real verification, and bounded loops**:
   - Run unattended to completion; at an unresolved fork or reserved approval gate, record the reserved decision and stop only the dependent branch while continuing independent work.
   - Verify against live artifacts (outputs, diffs, logs), require verbatim handoffs where downstream checks rely on exact provenance or handles, and add a non-converging stop clause to iterative loops (reloading a rubric via tool on post-rejection revisions, skipping Round-1 reload when already always-on in the system prompt).
5. **Conceptual density and public-law precision**: Strip incident stories, post-mortems, and filler while preserving authorial voice and public-law vocabulary (_ultra vires_, _abdication_, _ministerial_, _jurisdiction_, _delegated authority_, _standing mandate_, _duty to give reasons_, _hearsay_, _seamless web_, _checks and balances_).

## Length Budgets by Instruction Type

Budgets are conciseness review triggers; measure **word count and compiled `dist/` output** whenever build-time `append-section` or templates expand a file.

| Instruction Type | Target | Review Trigger | Scope |
| :- | :- | :- | :- |
| **Compiled Always-On Rule / Style** | <= 300-500w | 750w | Session-wide invariants (post-build `dist/`). |
| **Agent Persona** | <= 500-800w | 1,000-1,500w | Identity, delegation boundary, output contract. |
| **Skill / Subagent Description** | 150-400c | 1,024c | Affirmative router (1 sentence for subagents). |
| **Skill Body (`SKILL.md`)** | 30-80L / 300-800w | 150L / 1,200w | Procedure, input/output contract, check. |
| **Workflow Template** | 30-60L / 250-500w | 100L / 800w | Stage composition and handoff contracts. |
| **Tool Description** | 150-400c | 800c | Purpose, triggers, arguments. |
| **Reference File (Level 3)** | 50-150L / 400-1,000w | 300L / 2,000w | Single-topic deep schema (`references/`). |

## Quality Standards

- **Anchoring, caching, and `<400-char` clauses**: Place critical invariants first, stopping rules at start or end, system-prompt rules with one non-conflicting layout, and static prefix before variable tail.
  - Keep bullets under 400 chars via sub-bullets, cut lines leaving median runs unchanged, use `required` / `additionalProperties: false` schema skeletons, and use generic placeholders (`WRONG` / `RIGHT` pairs where bare imperatives slip).
- **Generality, abstraction, and current truth**: Cover the governing class in current-state rules. Refer to `"the user"` with gender-neutral pronouns, write human user stories, and use relative Markdown links (free of private KB IDs and wikilinks).
  - Word input guards as what to inspect and judge, and direct agents to pick a model suited to the complexity of the work, never naming concrete model identifiers, families, versions, or tier tables (local deployment or CI launch adapters excepted).
- **Empirical adjudication**: `If a length budget or design rule is contested in review, read references/evidence.md and cite its measured findings.`
