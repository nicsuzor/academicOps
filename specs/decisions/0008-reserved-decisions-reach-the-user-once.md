# Reserved Decisions Reach the User Once, From the Agent That Speaks With Them

## Context and Problem Statement

On 2026-12-21 the user directed that agents stop putting questions to them and resolve their own blockers, and authorized merging and deploying the fix. `exercise-authority` gained "Never need the user" (`1ef817c`) and `485ef945c` rewrote eight workflow templates around it. At 05:15 the user asked for two independent reviews of the day's work "applying each of the axioms" and to be shown which changes fail. Both reviews failed these two commits:

1. The axiom said "Only Ida decides whether and when a decision reaches the user". Where the agent that speaks with the user is not Ida (a top-level session, or a thread a deployment's rules charge with writing decision cards), a reserved action had no route, or conflicted with the deployment's rules. Under `closure` a conflict halts.
2. A credential, permission or setting that only the user can grant or change (a setting in a client no tool reaches; host access an agent lacks) fits none of the three blocker kinds. It arose on 2026-12-21 for pasted project instructions, a host deploy and a release workflow refused by a guard.
3. The procedure for recording a reserved action was restated in 17 places across 10 files (workflows, templates, the issue-sweep prompt) in drifting wordings, some saying "stop" and others "carry on", contrary to `single-source-of-truth`.
4. `485ef945c` removed the user's sign-off on the research design from `wf-research-output` without a ruling. A research design is a choice reserved to the user (Exception 4).

Separately, the bare-worker-or-crew dispatch rule was written into `james.md` and `wf-dispatch.md` though the dispatch server's own guide carries it; the user's 2026-12-18 ruling puts tool-use rules in the tool's server instructions.

### Goal, Principles, and Classification

- **Goal**: every reserved action has one stated route to the user on every surface; the recording procedure and the launch-tool rule each have one home.
- **Principles (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Current state only`.
- **Classification**: **axiom** (rewords one bullet of `exercise-authority`), plus instruction cuts and one restored rule step.

## Considered Options

- **Change nothing**: the conflict stays, and agents keep halting or asking ad hoc.
- **Clarify or cut workflow text only**: removes the restatements but cannot touch the conflict, which is in the axiom's own text.
- **Delete only the "only Ida" sentence**: removes the conflict but leaves no stated route, so who brings a reserved decision is again undefined, and grants and settings only the user can give still fit no blocker kind.
- **Name the role generally, add user-only grants and settings, settle stop-versus-carry-on in the axiom, cut restatements to pointers, restore the sign-off** (chosen).
- **Revert `1ef817c` and `485ef945c`**: restores the older escalation bullet the user rejected at 02:39.

## Decision Outcome

Chosen: the fourth option.

- `exercise-authority` reserved-action bullet: adds a credential, permission or setting only the user can grant or change (recording what was tried and why no agent can do it); stops only the dependent work; and says the agent that speaks with the user (the top-level session, or the agent or thread the deployment's own rules name) brings each decision, once. No deployment agent is named. Which goals justify bringing a decision stays in that agent's own instructions (ida plugin `rewrite` skill).
- Every workflow, template and the issue-sweep prompt that restated the recording procedure now points to `exercise-authority`, keeping only what is specific (for a merge: what it changes and what to watch).
- `wf-research-output` restores the design sign-off as a reserved action.
- `james.md` and `wf-dispatch.md` defer to the dispatch server's guide for the launch tool. The deployment's own copies are fixed in separate changes to those repositories, tracked on the task.
- `INSTALL.md` stops marking `PKB_MCP_URL` "required"; unset only turns grounding off.

### Delivery and leakage

- **Audience**: every crew agent (the axiom); agents running the edited workflows; James; the issue-sweep action.
- **Delivery** (inferred): `exercise-authority` reaches Claude Code sessions as an installed rule file under `~/.claude/rules/aops/crew/` and as compiled auto-mode text; workflows through `bayard` and the library skill; `james.md` through the crew plugin. The issue-sweep action and the `diagnose` template (run by bare workers) load no rules, so they point to the rule file by path. All take effect only once a release publishes `rc/v2` to `main` and installs refresh; installed copies can lag (one cloud session on 2026-12-21 still held pre-`1ef817c` text).
- **Leakage**: none outside the audience; the axiom names no deployment agent.
- **Placement**: the axiom is the one file every agent loads; pointers elsewhere keep one home.

### Consequences

- Good: no surface lacks a route; one home for the procedure; net fewer lines.
- Bad: the grant-or-setting kind could be stretched into "I couldn't". The bullet requires recording what was tried and why no agent can do it.
- Wrong if: agents still put unprepared questions to the user after the release, or record grants they could have obtained themselves.

### 2026-12-25 Amendment: Settle Questions From Axioms and Rulings First

- **Class and observed cause**: Agents took a question's escalation status from a record label (for example, "reserved for the owner", a decision list entry, or a review PASS) and applied the axioms only inside that label. In the checker-down case, the first draft of [ADR 0010](0010-unified-reply-and-handover-checking.md) (commit `9404a28a0`) applied fail-closed handling, and a review removed it as an owner's choice even though `halt-on-failure` already settled it.
- **Decision**: Before treating any question as reserved for the user, settle it first from the axioms and the user's rulings and name the one that answers it. Bring the user only what none of them answers, naming what reserves it: the user's words, or the `exercise-authority` exception. A list entry, draft, or agent review is a pointer to check, not authority.
- **Unproven in live use**: This wording is applied below without changing any universal axiom under `plugins/crew/rules/` and awaits live session verification before claiming it prevents the failure class.
- **Delivery and leakage (Step 5)**:
  - `plugins/crew/skills/q/SKILL.md`: task-placement skill across Claude Code, `agy`, and OpenClaw (`read`; loaded on `/q` invocation, `inferred`); refers to the delegated-authority rule without naming another plugin.
  - `plugins/ida/skills/rewrite/SKILL.md`: reply-rewriting and decision-evaluation skill across Claude Code, `agy`, and OpenClaw (`read`; loaded every turn by Ida and her twin, `inferred`); refers to the delegated-authority rule by function with no cross-plugin slug.
  - `specs/FRAMEWORK-CHANGE.md` Step 6: repository review process (`read`; applies to PR and record reviews in this repository).
  - **Leakage**: None outside each file's existing audience.
  - **Placement**: Placed directly at the three surfaces where a question becomes the user's (task placement, reply-decision gating, and Step 6 alignment review).
- **Consequences**: Good, because agents check axioms and rulings before escalating instead of deferring to stale labels (and ADR 0010's stale "owner's choice" label on checker-down is removed in the same change). Bad, because enforcement remains instruction-based until live testing confirms agents apply it consistently.
