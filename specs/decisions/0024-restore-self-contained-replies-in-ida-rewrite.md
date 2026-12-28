---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# Make Replies to the User Readable Cold, in Every Session That Writes to Them

## Context and Problem Statement

A reply can pass the claim check, which finds nothing untrue in it, and still fail a user who returns hours later with only that message. It assumes they remember the thread, leaves an ID or shorthand unexplained, cites lines without saying what they do, or asks for a decision without its trade-offs. On 2026-12-27 a checked reply asked the user whether to keep some clauses, named only by file and line, and they had to ask which clauses. The owner directed that the earlier self-contained briefing standard be restored. Where should it live, and what is the least wording that makes Ida apply it?

The standard then reached only sessions that called the reply-rewriting skill. On 2026-12-28 a hosted project thread with the `ida` plugin installed started with the skill's one-line description and none of its rules: the plugin ships an agent and two skills, and hosted project sessions run as neither Ida nor any other named agent. The owner directed that those sessions follow the plugin's communication rules, loaded from the plugin. How should the rules reach a session that writes to the user without being Ida?

### Goal, Principles, and Classification

- **Goal**: Every reply from Ida, and every decision request in particular, makes sense on its own, and the separate summary check rejects a summary that does not. Any other main session that has the `ida` plugin writes to the user under the same rules.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Know before changing`; the axioms `human-readability-first`, `single-source-of-truth`, `proportionate`, and `judgment-non-delegable`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2), because it changes what face Ida authors and what the separate summary check holds a **Summary** to, and which sessions the reply rules bind. Instructions only, with no hook, checker, or axiom change.
- **Owner limits**: Restore wording the owner previously had and add no prohibition; anyone wanting other wording says why and takes it back to the coordinating agent. No edit to `plugins/ida-telegram/` or any axiom.

## Considered Options

- **Change nothing**: Leaves the failure open.
- **Clarify or cut existing text only**: Removing the phrases that pulled against context gives neither a worked contrast nor a cold-reader test for the summary checker.
- **Add a one-line rule to the reply-rewriting skill**: Still missed in one of three authoring runs.
- **Restore the standard with a worked example in the skill, cut the opposing phrases, and give the summary checker the cold-reader test (chosen)**.
- **Put it in a universal axiom, `plugins/crew/CORE.md`, or a mechanical checker**: Axioms are reserved to the owner and reach workers that never speak to the user, `CORE.md` does not reach Ida's twin, and self-containment needs judgment.

For reaching sessions that are not Ida:

- **Change nothing**: The rules arrive only when an agent decides to call the skill.
- **Tell sessions to call the skill before each reply**: Depends on the agent remembering, on every reply.
- **Install the rules as files under `~/.claude/rules/`**, as the axioms are ([ADR 0008](0008-reserved-decisions-reach-the-user-once.md)): A separate installer puts them there, so they do not come with the plugin, and they reach every subagent.
- **Run hosted sessions as Ida**: A hosted project thread whose managed settings named Ida as the agent did not start as her (observed 2026-12-28), and Ida's tool list has no shell or file tools, so a thread running as her could not do the work.
- **A `SessionStart` hook in `ida`**: Ends the plugin's hook-free design ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)). Claude Code cuts hook text over 10,000 characters to a preview, and the rules are about 8,000, so a modest addition would silently drop most of them.
- **A Claude Code output style shipped by `ida` and applied while the plugin is enabled (chosen)**: The client's own mechanism for how a session writes. It sits in the system prompt, reaches the main conversation and its forks, and leaves other subagents alone.

## Decision Outcome

Chosen option: **restore the standard in the skill, give the separate summary check the cold-reader test, and load the skill's user register into every main Claude Code session as an output style**.

- `plugins/ida/skills/rewrite/SKILL.md`, Register 1, has a **Self-contained** section with a WRONG/RIGHT decision request: "One message answers the whole request, with no back-references. Say in plain words what each thing is and what it does; if you don't know, find out before you send."
- In the same register, **Name things** requires every ID's plain-language name "(looked up, never guessed)", with no exemption when the source gives none; **Keep the hedges** no longer says to cut restated context; and **One decision at a time** requires what is being decided, the trade-offs, and what follows from each answer, with a recommendation.
- Face Ida authors the **Summary** from her twin's checked **Argument** under `plugins/ida/skills/rewrite/SKILL.md`, and the separate summary check (`plugins/ida/agents/summary-checker.md` on console surfaces; `plugins/ida-telegram/agents/telegram-ida.md` on Telegram) reads the **Summary** "as the user will: later, with nothing but this message" and rejects one that fails materially, "too long or not self-contained included".
- `plugins/ida/output-styles/talking-to-the-user.md` says which text the rules cover, sends whatever the rules put in the **Argument** (the twin's justification) below the fold, and carries no reply rules itself. The Claude build appends the skill's **Register 1: the user** section, and fails if that section is missing. `force-for-plugin` applies the style whenever the plugin is enabled; `keep-coding-instructions` keeps Claude Code's own engineering instructions where its system prompt has them.

The skill stays the one home for reply style: the output style is built from it, and the cold-reader sentence in the summary checker sets the reading stance without repeating the rule. It complements [ADR 0008](0008-reserved-decisions-reach-the-user-once.md) (whether and by whom a reserved decision is brought), [ADR 0017](0017-two-ida-receipt-checking-chain.md) (two-Ida receipt checking, face Ida summary authoring, and separate summary check), and [ADR 0021](0021-ida-citations-below-the-fold.md): exact source pointers go below the fold, and what the reader needs to understand or decide stays above it.

Trials on one Claude Sonnet model, using one failed message (inputs not held in this repository): authoring explained the clauses in 0 of 3 runs under the old text, 2 of 3 with a one-line rule, and 3 of 3 with the chosen wording and example; face Ida caught the missing explanation in 0 of 2 runs before and 2 of 2 after.

### Delivery, Leakage, and Placement

- **Audience**: Every session that writes to the user or checks user-facing summaries: face Ida, `summary-checker`, `telegram-ida`, `/nope` callers, direct `/rewrite` callers, and any other main session with the `ida` plugin, hosted project threads and their coordinator included.
- **Delivery**:
  - Skill: face Ida and `summary-checker` are told to load it fresh each round, `/nope` loads it, and `ida-telegram` instructions and `telegram-ida` apply it when `ida` is installed (read; runtime loading inferred).
  - Output style: on Claude Code 2.1.358, a test plugin's forced style reached headless runs with the default prompt, an appended prompt, a replaced prompt, and `--agent ida:ida` (observed). Hosted project threads and their coordinator run the same client and version (inferred, until a thread on a release carrying the style is seen to have the rules). If they ignore the style, this choice fails for the sessions it was made for, and the `SessionStart` hook is the next option to weigh.
  - Cowork gets the style file, because its package is a copy of the Claude build (read); whether Cowork applies it is unknown.
  - Installed copies change when the client next updates the plugin.
- **Leakage**: Main sessions whose reply no person reads, such as a headless run with the `ida` plugin, pay about 2,000 tokens for it; its first line limits it to text the user will read. Face Ida holds the register twice on Claude Code, in the style and in the skill she reloads. Subagents other than `summary-checker` and `telegram-ida` get none. The wording sits in Register 1, not the outside-reader register; verbatim review verdicts and the identity block stay exempt.
- **Placement**: The skill reaches drafting, judging, and direct rewrites from one place, and the output style reaches sessions that never call it. `ida.md` alone would miss both. Not covered: Antigravity and OpenClaw sessions that are not Ida (their builds drop the output style, which those clients do not read), sessions without the `ida` plugin (including `ida-telegram` alone, the group channel, and surfaces using pasted `SURFACE-INIT.md`), and face Ida's own halt and empty-turn messages.

### Consequences

- Good, because the user can act on a reply without scrolling back or looking anything up, with the style still maintained in one skill.
- Bad, because replies run slightly longer, an unexplained reference in a crew report requires looking up its plain name before handing **Argument** up, nothing mechanical enforces the rule, the trial sample is very small, and the routes above remain uncovered. The output style replaces any style the user had chosen while the plugin is enabled, and Claude Code applies only one plugin's forced style.
- **What would show this decision wrong**: With the skill or the output style loaded, replies still arrive with bare IDs, unexplained references, or back-references, or the summary checker accepts them; summaries bloat or drag evidence above the fold; explanations are guessed instead of looked up; or decision-card framing appears in outside-reader drafts.

## History

- **2026-08 to 2026-09**: `ida.md` carried the standard, finally worded "He may read your reply hours later, having forgotten what he asked. No back-references." (`0dd3bacf6`).
- **2026-10-10 to 2026-11-20**: Cut to "Usable cold without back-references" (`3f0925367`), then removed during instruction slimming (`25e9b1925`, PR `#3731`).
- **2026-12-21 to 2026-12-25**: The reply-rewriting skill became the one home for style (`80a1abc97`) and told writers to cut restated context; ID naming was later limited to "where the source gives one".
- **2026-12-27**: Proposed and built (`a204123ea`, PR `#3982`), targeting `dev` because the branch first directed had already been merged and deleted.
- **2026-12-28**: Extended from sessions that call the skill to every main Claude Code session with the plugin through an output style built from the skill, and aligned summary authoring (face Ida) and cold-reader checking (`summary-checker` / `telegram-ida`) with [ADR 0017](0017-two-ida-receipt-checking-chain.md).
