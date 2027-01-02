---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Reference Components by Function and Tell Agents What to Do

## Context and Problem Statement

Standing instructions across `academicOps` -- agent definitions, skills, workflow seeds, manifests, templates, docs, and agent-instructing specs -- accumulated three recurring defects:

1. **Concrete component coupling**: Hardcoding tool, skill, agent, workflow, and server names (`Write`/`Edit`, `pkb_delete`, `pkb_locate`, `gh`, `git`, `/q`, `/reify`, retired workflow filenames, or deployment-specific servers) breaks or misroutes agents whenever a component is renamed, swapped for an equivalent tool ([ADR 0014](0014-equivalent-tools-are-not-workarounds.md)), or absent on another client (`Write`/`Edit` do not exist on `agy`; `pkb_locate` is not granted to Ida under [ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).
2. **Speculative prohibitions and role-to-role exclusions**: Adding defensive `"never / do not / run no"` bans `"just in case"` an agent misbehaves, or restating one component's assigned job as exclusions on every other agent, bloats prompts and fights the harness when permissions enforce boundaries more reliably.
3. **Writing for no identified audience**: Text carries what its reader cannot use and leaves out whom it is for. Instructions explain or defend how the framework divides work (`"the sole workflow-composition agent, keeping composition isolated from execution"`) or ask the reader to vouch for it (`"have a reviewer who did not build the change"`); the reader has nothing to act on, repeats the worry in its own output, as when a posted review opened `"The reviewers were separate Claude agents that did not write or build the change."`, and is tempted to add gates that answer it. The same fault shows in replies and pull request text as notes to the author or another agent, and as reminders the reader already has or cannot yet act on.

On 2026-12-25, the owner directed referencing tools, skills, and features by function to uphold a modular design, and sharpened the conformance standard later that day (paraphrased from the owner's conformance rulings): instructions tell agents what to do while permissions handle restrictions; every kept prohibition and every cross-plugin or MCP-server name requires a strong written case (retiring an earlier catch-all `"sole component for a stated reason"` exception); clarifying limits inside positive directions are not prohibitions; naming who does a job never licenses adding exclusions on other roles; and universal axioms under `plugins/crew/rules/` stay untouched unless the owner directs revision.

On 2026-12-28 the owner directed that the design worries be cut from every instruction: `"The separation is embedded in the workflows, making agents anxious just adds tokens and tempts them to add extra gates, which i hate."` Later that day he rejected a rule about that case alone: `"the rule for any output should be that it is written for a known category of audience."`

How should `academicOps` codify and apply this instruction standard across non-axiom files without losing load-bearing obligations, breaking client adapters or Claude auto-mode classifier cues, or pre-empting [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)?

### Goal, Principles, and Classification

- **Goal**: Establish one governing standard for non-axiom instructions in `academicOps` (codified in `plugins/ida/skills/craft/SKILL.md` and `specs/meta/doc-taxonomy.md` and applied across shipped plugins and specs) so instructions state positive actions, defer to loaded rules/harness/MCP layers, avoid caller re-summarization, budget word and compiled `dist/` weight, and reference collaborators and tools by function unless a narrow structural ground or written case justifies a concrete name or prohibition.
- **Goal for all writing**: Every output, instructions included, is written for a known category of audience.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- governs authoring and review of all non-axiom instructions (including `plugins/crew/manifest/auto-mode.json`), with zero hooks, zero mechanical prose linters, and zero unauthorized edits to universal axioms under `plugins/crew/rules/`. The 2026-12-28 change is **`axiom`** class, because it deletes one axiom bullet and restates another axiom, both on the owner's direction. The failures behind it are the worry written into skills, agent definitions, workflow seeds, the change guide and an axiom; repeated by agents in the reviews posted on two pull requests (#3996, #3997); and, in chat and on a pull request in another repository, repeated caveats and a hold on merging written for someone other than the reader. No cause for that hold line was proven.

## Considered Options

- **Option 1: Change nothing** -- Retains hardcoded tool/skill/server names, stale references, role-to-role exclusions, and unreviewed defensive prohibitions across non-axiom instructions.
- **Option 2: Reference by function with a broad `"sole component for a stated reason"` keep-exception (initial pass, retired)** -- Allowed concrete cross-plugin and server names to survive under routine `"sole component"` rationales and left speculative prohibitions unreviewed against the owner's evening conformance rulings.
- **Option 3: Tell agents what to do, require written cases for prohibitions and cross-plugin/MCP names, allow concrete names only in own definitions/bindings or subject text, and leave universal axioms to owner-directed revision (chosen)** -- Retires the `"sole component"` loophole, distinguishes clarifying limits inside positive directions from standalone prohibitions, bans deriving exclusions on other roles from role assignments, and preserves [ADR 0014](0014-equivalent-tools-are-not-workarounds.md) and universal axioms intact.
- **Option 4: Also rewrite universal axioms under `plugins/crew/rules/` without owner direction** -- Excluded by the owner's axiom reservation (`specs/enforcement/axioms-ownership.md`) and risks Claude auto-mode classifier regressions.
- **Option 5: Enforce naming and prohibition rules with regex linters or blocking hooks** -- Rejected under `judgment-non-delegable`, `no-over-engineering`, and `.agents/rules/enforcement-changes.md`, because distinguishing a clarifying limit from a prohibition or judging a written case is semantic judgment.
- **Option 6: A rule against design worries in instructions** -- Covers one symptom in one kind of output, so notes to self, repeated reminders and the next variant each need a rule of their own.
- **Option 7: A rule against notes to self and reminders in outputs** -- Covers more output kinds but still lists symptoms.
- **Option 8: Every output is written for a known category of audience, stated once in `human-readability-first` (chosen)** -- The reader gets what they need to know, act on or check now and do not already have, and a person who may read the text comes first. The cases above are all instances of it, and it holds on unlike ones: a brief to a subagent, a commit message, a methods note for a researcher, or a data file or tool call, whose audience is a program. It extends the one axiom that already governs agent-written prose. A wider rule, justifying every action by its audience, is `categorical-imperative` territory and gives a writer nothing to do. A shorter wording, `"need to know or act on"` with a list of output kinds in place of the priority for people, was rejected: it weakened that priority, invited cutting the reasons and sources a reader checks, let through a reminder the reader already has or cannot yet act on, and the list only added length.
- **Option 9: Leave outputs to the craft skill, pull request template and contributor guides** -- Each reaches one kind of output or one repository.
- **Option 10: Check audience with a hook or pattern match** -- Rejected under `judgment-non-delegable`.

## Decision Outcome

Chosen options: **Option 3** and, for audience, **Option 8**.

### The Audience Rule Applied to the Reported Outputs

| Output | Reader | Why the text goes |
| - | - | - |
| Design worry in an instruction | The agent carrying it out | It gives nothing to act on. |
| Vouching for reviewers in a posted review | Whoever weighs the verdict | They need the verdict and its reasons; how the work is divided is already settled by the workflow. |
| Note or reminder to self in an output | The person or agent it is sent to | It is for the author. |
| Repeated caveat in a reply | The user | They already have it, and could not act on it until a new release. |
| Hold on merging in a pull request body | Whoever merges | It named no source for the hold and put no question about the design to them. A hold the owner has set is something they need, and stays. |

### Governing Instruction Standard

1. **Tell agents what to do (directions vs. prohibitions)**:
   - Start from the assumption that an agent does what it is told; state what the reader does or returns -- don't tell agents what not to do (rules and permissions handle restrictions).
   - Remove prohibitions from instructions unless backed by a three-part written case stating: **(a)** what it prevents, **(b)** why it is certainly needed (grounded in observed failures rather than `"an agent could do X"` speculation), and **(c)** why a rule or permission cannot enforce it.
   - Scope bounds stated inside positive directions (for example, `"Pick a model suited to the complexity of the work, leaving concrete model identifiers to local launch configuration"` or `"put only direct answers and choices the user can act on now above the fold"`) sharpen what to do without adding negative bans.
   - Assigning a job to one role or component describes who performs it and never licenses writing exclusions (`"do not run X"`) into other agents' instructions.
2. **Reference by function**:
   - Refer to tools, skills, agents, workflows, commands, servers, plugins, and models by function (for example, `"the task tracker"`, `"the trace store"`, `"the workflow organiser"`), so any authorized component filling that function may perform the job.
   - Concrete component names remain without special justification only where the text is:
     1. **Own definition, manifest, or binding adapter**: the component's own definition, same-plugin skill binding, client manifest, or adapter binding functions to concrete tools (including `plugins/crew/manifest/auto-mode.json`, which binds classifier rules to observable tool names).
     2. **Subject of the text**: the component's own specification, decision record, tests, or changelog.
   - **Cross-plugin and MCP-server references**: rewritten by function unless a written case on the merits justifies keeping the concrete name (such as an exact wire, API, or SQL contract, or a hard runtime binary dependency like `pandoc`/`weasyprint` in `plugins/tools/skills/pdf/SKILL.md`).
   - **Removed or nonexistent components**: rewritten to the underlying function where one exists, or reported as a defect.
3. **Write for the audience** (the `human-readability-first` axiom, its one statement):
   - An instruction's audience is the agent carrying it out. The workflow and the tool grants carry the separation of roles, so text that explains, defends or asks the reader to vouch for it is cut; the action stays, with the word that makes it work (`"fresh"` in `"send the change to a fresh reviewer"`).
   - A reason stays when it helps the reader decide a case the text does not cover. The reasons for a design live in its commit message or decision record.
4. **Layered deference, single-owner invocation, and compiled-word budgets** (`plugins/ida/skills/craft/SKILL.md` and `references/evidence.md`):
   - **Defer to loaded layers**: State only the component's delta, omitting restrictions, schemas, and mechanics already supplied by always-on universal rules (`plugins/ida/rules/`), startup `CORE.md`, client harness prompts, or MCP server `instructions` and tool JSON schemas.
   - **Invoke skills and collaborators by name, once**: Callers and checkers invoke a skill or collaborator and pass its inputs rather than copying its checklist inline; when a rubric is already always-on in the system prompt (`rules/` or `output-styles/`), reserve tool reloads for post-rejection revision rounds rather than double-injecting on Round 1.
   - **Word and compiled `dist/` budgets**: Review length budgets ([ADR 0005](0005-biodynamic-minimal-instructions.md)) track both word counts (`<400-char` bullets) and post-build compiled `dist/` always-on weight alongside line counts so single-line wall packing and build-time `append-section` expansion remain visible.
5. **Preservation and boundaries**: Every functional rewrite preserves the original obligation, authority, and [ADR 0014](0014-equivalent-tools-are-not-workarounds.md) anti-workaround safeguards (`phoenix/SKILL.md`, `auto-mode.json`, `AGENTS.md`, `SURFACE-INIT.md`, `.agents/rules/enforcement-changes.md`). Universal axioms under `plugins/ida/rules/` remain reserved to the owner. The owner's 2026-12-28 direction covers every instruction, so it reaches one axiom bullet: `explanations-not-reasons` loses `Review gates release, not relay`, which tells every agent that its own account of its work does not release it. Its working half, adding no caveat when relaying, is already in the bullet above it, and the review step belongs to the composed workflow.

### Delivery, Leakage, and Placement

- **Audience**: All sessions loading `academicOps` plugins across Claude Code, Cowork, `agy`, and OpenClaw, workflow-store consumers, contributors and reviewers in `academicOps` (`plugins/ida/skills/craft/SKILL.md`, `specs/FRAMEWORK-CHANGE.md`, `specs/meta/doc-taxonomy.md`), pasted `SURFACE-INIT.md` sessions, and GitHub Copilot agents.
- **Delivery**: Agent definitions and plugin skills built per client via `build/clients/{claude,agy,openclaw}.py` (`read`; runtime `inferred`); `plugins/ida/rules/` compiled into `dist/ida-claude/auto-mode.json` (`read`; active after `managed-settings.d/` refresh); workflow seeds in `plugins/ida/skills/library/workflows/wf-*.md` synced to the configured workflow store (`read`/`observed`); `plugins/ida-telegram` instructions/tool schemas served over MCP (`read`); `.agents/CORE.md` and `plugins/ida/CORE.md` injected at `SessionStart` (`read`).
- **Leakage**: None new -- all edits apply in place on existing audience surfaces, while universal axioms under `plugins/ida/rules/` keep any owner-authored concrete names until the owner revises them.
- **Placement**: Codifying the authoring standard in `plugins/ida/skills/craft/SKILL.md`, `specs/meta/doc-taxonomy.md`, and `specs/FRAMEWORK-CHANGE.md` while applying it in place across non-axiom files keeps one standard with zero runtime hooks.

- **For audience**: the audience is every agent that writes. The rule reaches them by the flattened `rules/human-readability-first.md` in each client's `crew` build (`read`: `build/tree.py`); user-level copies of the axioms that a deployment installs, which is how Claude Code gets them, since it does not load a plugin's `rules/` folder (`observed`: Claude Code 2.1.358, 2026-12-28); the compiled auto-mode `environment` text, read by the classifier and no author (`read`: `build/clients/claude.py`); and `hearsay://rules/axioms` at the claim checker's next container build, where replies can be objected to under it (`read`). The `explanations-not-reasons` deletion travels the same paths. It misses Claude sessions without those user-level copies, bare worker containers, which run no plugins (`read`: `specs/polecat/polecat-system.md`), the headless bare agent, GitHub Copilot, and sessions holding only the pasted `SURFACE-INIT.md`. Leakage: None.
- **Level test in the change guide** (`rule` class): the guide asked for `"the problem as a class"` and a review that it is `"general to the class, not shaped around one incident"`, and both took the author's class as given: the options and verdicts for the design-worry rule never raised a wider one. Options: change nothing; restate `categorical-imperative`, which was already loaded and says to cover the whole class; add a step; or have the existing record step name the widest class that works and try it on unlike cases, and the existing review step test a wider statement (chosen). Audience: whoever changes or reviews framework text; delivery: `specs/FRAMEWORK-CHANGE.md`, read when a change is made (`read`); leakage: None. Cost: one comparison per change. It is wrong if rules become too broad to act on.

### Consequences

- Good, because instructions across `academicOps` tell agents what to do, avoid cross-client tool-name breakage, stop role-to-role exclusion sprawl, and force every surviving prohibition or cross-plugin/MCP name to carry an auditable written case.
- Bad, because concrete names remain inside owner-reserved universal axioms (`plugins/crew/rules/`) until the owner revises them, judging written cases relies on human and agent review rather than automated checks, and edited workflow seeds require keeping the live workflow store in sync.
- **What would show the audience rule wrong**: a reader not told of a decision that is theirs or a new blocker, reasons or sources dropped from a report, a brief stripped of approvals or limits its receiver needs, or writing for the wrong reader continuing in sessions that load the axiom.
- **What would show this decision wrong**: Functional rewrites causing agents to misroute tasks or drop [ADR 0017](0017-two-ida-receipt-checking-chain.md) checking obligations, `dist/crew-claude/auto-mode.json` losing observable cues or hitting false-positive denials, removing an unjustified prohibition opening an actual failure class that permissions cannot block, workflow seeds drifting from the workflow store, work released as done without a review its composed workflow calls for, or in-session reviews being run by the author, or with the author's conversation attached, once the reasons for separating them are gone from the text.

## History

- **2026-12-25 (initial pass)**: Proposed as an `axiom`-class pass (`988e7ca75`), narrowed to non-axiom `rule` class leaving all 26 universal axioms untouched (`36f91cf04`), and built across 71 files plus 8 workflow-store records under three keep-exceptions including `"sole component for a stated reason"` (`4d2d16587`).
- **2026-12-25 (conformance amendment)**: Rewritten in place and applied across `feat/v2-conformance` to reflect the owner's evening conformance rulings -- retiring the `"sole component for a stated reason"` exception, requiring three-part written cases for prohibitions and merit cases for cross-plugin/MCP names, protecting clarifying limits inside positive directions, and barring exclusions derived from another component's role assignment.
- **2026-12-28**: Added the third defect and standard 3 on the owner's direction; [ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md)'s `"mechanically read-only where the harness supports it, otherwise strictly read-only by brief"` became `"acting read-only"`.
- **2026-12-28**: Superseded `"keep design worries out of instructions"` as too narrow a class: standard 3 is now writing for a known audience, across all outputs.
- **2027-01-02**: Updated `plugins/ida/skills/craft/SKILL.md` (and `references/evidence.md`) to clarify that rules and permissions handle restrictions while instructions tell agents only what to do, defer to loaded layers (`rules/`, `CORE.md`, harness prompts, MCP server instructions/schemas), have callers invoke skills without re-summarizing their checklists (reserving tool reloads of always-on rubrics for post-rejection revision rounds), add word and compiled `dist/` always-on budgets alongside line counts, and cut internal `/craft` duplication by ~50%.
