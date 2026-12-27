---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Restore Self-Contained Replies in Ida's Rewrite Skill

**Implementation status**: **Accepted and built**. Independent [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 6 review of commit `743d7e606` returned `PASS` (PR `#3982` `#issuecomment-8114532586`). The exact wording below is built into `plugins/ida/skills/rewrite/SKILL.md` and `plugins/ida/agents/ida.md:65`, verified across Claude Code, Cowork, Antigravity (`agy`), and OpenClaw builds, and synced across `plugins/ida/README.md`, `specs/enforcement/evidence-contract.md`, `specs/README.md`, and `specs/decisions/0021-ida-citations-below-the-fold.md:9`. It awaits independent step 10 post-build review and live verification. Merging PR `#3982` into `dev` is reserved to the owner.

## Context and Problem Statement

On 2026-12-27 the owner directed that the executive briefing standard be restored in the `ida` plugin after an Ida session -- having loaded `plugins/ida/skills/rewrite/SKILL.md`, written, checked, and relayed a reply -- asked whether to keep `"the clauses in plugins/ida/agents/ida.md (about lines 52-55 and 123)"` without explaining what those clauses were or what they did. Returning cold to only that last message, the owner could not tell what was being asked and had to ask which clauses. The claim check (`verify_claims`) passed the message because nothing in it was untrue.

As a class, replies and decision requests can pass factual claim checks while failing a cold reader who returns hours later with only that last message: assuming prior thread memory, leaving bare identifiers or internal shorthand unexplained, citing file and line locations without stating what they do, or omitting the trade-offs and consequences of each option.

### Git History of the Lost Standard

- `b178a6b84` (2026-08-10) and `e5accc0c6` (2026-08-20, `plugins/ida/agents/ida.md`): carried the executive briefing standard (`"Self-contained. One message answers the whole request: do NOT make the user scroll to read prior turns. No backreferences, raw task IDs, UUIDs, unexplained acronyms, or cryptic shorthand."`).
- `0dd3bacf6` (2026-09-16, the owner's rewrite of `plugins/ida/agents/ida.md`): `"He may read your reply hours later, having forgotten what he asked. No back-references."`
- `3f0925367` (2026-10-10): cut it to `"Usable cold without back-references"`.
- `25e9b1925` (2026-11-20, merged with PR `#3731` at `8decf872d`): removed that line during instruction slimming.
- `c514498e4` (2026-10-30): carried `"State what is being decided, the trade-offs, and consequences clearly and self-contained so the user can decide without manual log lookups"`, which is also absent from current `plugins/ida/`.
- `80a1abc97` (2026-12-21): created `plugins/ida/skills/rewrite/SKILL.md` as the one home for how Ida talks, keeping `"ready to decide cold"` (`:51`) while adding `"Cut reasoning, reassurance, restated context..."` (`:44`).
- `8d7b01123` (2026-12-24) and `825b21a98` (2026-12-25): narrowed `**Name things**` (`:43`) to `"where the source gives one"`, excusing bare IDs whenever an incoming report omitted a label.

### Trial Evidence

Trials ran on Claude Sonnet with the same report and records each time (inputs held in the owner's private deployment repository, unnamed here):

- **Authoring the reply**: the current text never said what the clauses do (**0 of 3** runs); a one-line version of the rule did so in **2 of 3** runs; the proposed wording with its WRONG/RIGHT example did so in **3 of 3** runs.
- **Judging the failed message as face Ida**: under the current text, **0 of 2** runs caught the missing explanation (both sent it back for other reasons and neither asked for the clauses to be explained); under the proposed wording (including the `ida.md:65` edit), **2 of 2** runs named that exact fault.

Caveat: these are small samples on one message and one model.

Where should the self-contained briefing standard live, and what is the least wording that makes Ida's replies and decision requests usable cold without back-references while keeping `plugins/ida/skills/rewrite/SKILL.md` the single home for how Ida talks?

### Goal, Principles, and Classification

- **Goal**: every reply from Ida -- and every decision request in particular -- makes sense to a reader coming back cold hours later with only that message: every referenced thing is named and explained in plain words, every decision states what is being decided alongside trade-offs and consequences, and face Ida catches and rejects non-self-contained summaries.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, and `Know before changing`.
- **Axioms**: serves `human-readability-first`, `single-source-of-truth`, `proportionate`, `categorical-imperative`, and `judgment-non-delegable`, and aligns with `honest-epistemics` (missing context is looked up before sending, never guessed). Zero edits under `plugins/crew/rules/`, so step 7 of [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) does not apply.
- **Classification (`specs/FRAMEWORK-CHANGE.md` step 2)**: **`rule`** (heaviest class that applies, matching [ADR 0021](0021-ida-citations-below-the-fold.md), because it changes what face Ida holds a **Summary** to on receipt). No universal axiom changes.
- **Authority and limits**: The owner's 2026-12-27 direction restores wording the owner previously had and adds no prohibition. A reviewer or author who wants other wording says why, and it goes back to the coordinating agent. The direction originally scoped this change to `feat/v2-conformance` only (no `main`, release, tag, merge of PR `#3962`, or edits to `plugins/ida-telegram/` or any axiom). Because PR `#3962` subsequently merged `feat/v2-conformance` into `dev` (`89602c570`) at 2026-12-27T06:49:26Z and deleted `feat/v2-conformance`, this record is delivered on PR `#3982` targeting `dev`; it passed independent step 6 review (`#issuecomment-8114532586`) and has been built on this branch pending step 10 review and owner merge.

### Relationship to Existing Decisions (ADRs 0008, 0017, and 0021)

- **[ADR 0008](0008-reserved-decisions-reach-the-user-once.md)**: Complementary; zero changes to ADR 0008 or `exercise-authority`. ADR 0008 governs _whether_ and _who_ brings a reserved decision to the user (after settling from axioms and user rulings first, and recording the recommendation and facts in the task body) and leaves user-facing presentation and gating in `plugins/ida/skills/rewrite/SKILL.md` (`0008:32`). This record governs _how_ the user-facing message presents that decision so the user can decide cold without looking up referenced clauses or logs. Notably, the observed failure was itself a reserved decision whose escalation gate fired while its user-facing message failed cold readability. `plugins/ida/skills/rewrite/SKILL.md:52` (`**Bring only their decisions**`) stays untouched.
- **[ADR 0017](0017-two-ida-receipt-checking-chain.md)**: Builds directly on ADR 0017's two-Ida chain, fresh `/rewrite` loading on every round (`plugins/ida/agents/ida.md:59,125,132`), and the 2026-12-26 reply-style clean-up (`c71d0af7d`) establishing `plugins/ida/skills/rewrite/SKILL.md` as the sole canonical home for reply style. All substantive self-containment wording and the worked example live solely in `rewrite/SKILL.md`. The single sentence added to `plugins/ida/agents/ida.md:65` does not duplicate the rule's body or examples; it mirrors the existing `"too long included"` cue already at `:65` to set face Ida's cold-reader stance, justified by the trial runs (0 of 2 under current text vs 2 of 2 under the proposed wording). No change to ADR 0017's checking mechanics, three checker actions, unchecked-delivery path, verbatim relay, or `ida` tool envelope.
- **[ADR 0021](0021-ida-citations-below-the-fold.md)**: Complementary division of labour, zero conflict. ADR 0021 places exact source pointers (file path and line, record plain name and ID, issue/PR/commit/URL) **below the fold** (`plugins/ida/skills/rewrite/SKILL.md:33-36`); this record requires plain-language explanation of what each thing is, what it does, and what each decision option means **above the fold** so the user never has to open a citation just to understand the message or decide. Both reinforce plain-language naming of IDs (ADR 0021's `"a record's plain name and ID"` at `:34` and this proposal's removal of `"where the source gives one"` at `:43`). Note that inserting `**Self-contained**` before `**Shape**` shifted `**Citations below the fold**` down from `:33-36` to `:50-53`; ADR 0021's current-state reference (`0021:9`) was updated to `:50-53` during this build.

### Audit of Opposing or Pulling Text in `plugins/ida/`

Every file in `plugins/ida/` was read and checked for text pulling against self-contained replies:

- **Direct opposites fixed by this proposal**:
  1. `plugins/ida/skills/rewrite/SKILL.md:44` (`**Keep the hedges**`): `"Cut reasoning, reassurance, restated context, process narration"` -- `"restated context, "` explicitly instructs cutting the context a cold reader needs. Fixed by edit 3 below.
  2. `plugins/ida/skills/rewrite/SKILL.md:43` (`**Name things**`): `"where the source gives one"` -- excuses leaving bare IDs unnamed whenever an incoming report omitted a label. Fixed by edit 2 below.
- **Asymmetric emphasis fixed by this proposal**:
  3. `plugins/ida/agents/ida.md:65`: currently names only `"too long included"`, skewing face Ida's rejections toward brevity over missing context. Fixed by the `ida.md:65` edit below.
- **Adjacent tensions inspected and accounted for (not direct opposites; left untouched in this proposal)**:
  4. `plugins/ida/agents/ida.md:132`: parenthetically names `"including too long or missing layout"` for twin revisions (non-exhaustive, so not an opposite, though asymmetric with updated `:65`; kept untouched to stay strictly within the proposed wording, flagged for reviewer awareness).
  5. `plugins/ida/skills/rewrite/SKILL.md:19` (`"Add no fact or source the source lacks"`), `:21` (`"Where the source is unclear, say what is unclear rather than guess"`), and `plugins/ida/agents/ida.md:64` (`"adds no claim, source, guessed label, offer, or broader scope absent from **Argument**"`): harmonize with `"if you don't know, find out before you send"` and `"(looked up, never guessed)"` by requiring the twin to fetch missing facts into **Argument** (via read-only named-record tools for knowledge-base records, or by asking the crew agent with repository access since `ida.md:88` grants no file, shell, or web tools) before writing **Summary** -- never inventing them during a rewrite. Face Ida rejects rather than invents, and standalone `/rewrite` falls back to `:21` when primary sources are unreachable.
  6. `plugins/ida/agents/ida.md:110` (`**Stop on grounded answers**`): asking a crew agent to explain an unexplained file/line or bare reference in its report completes an incomplete answer rather than widening scope or double-checking; noted so twins do not misread `:110` as barring `"find out before you send"`.
  7. `plugins/ida/skills/rewrite/SKILL.md:29` (`"keep it as short as the ask allows"`) and `:32` (`"detail, method, evidence, example links and technical explanation go in the **Argument** or below the fold"`): complementary -- brevity forbids padding, not cold-read context, and essential meaning and trade-offs stay above the fold while supporting detail and evidence fold or stay in **Argument**.
  8. `plugins/ida/skills/nope/SKILL.md` (`:16, :20, :26`), `plugins/ida/agents/ida.agy.yaml`, and `plugins/ida/manifest/plugin.json`: no opposing text (`nope` defers directly to `ida:rewrite`). `plugins/ida/README.md:7,37` is documentation rather than a runtime instruction and was synced during this build.

## Considered Options

- **Option 1: Change nothing.** Keeps the current text, which leaves `"restated context, "` and `"where the source gives one"` in place and produced 0 of 3 self-contained authoring runs and 0 of 2 judging catches in the trial. Rejected: leaves the observed failure class open.
- **Option 2: Clarify or cut existing text only.** Cuts `"restated context, "` at `:44` and tightens `:43` and `:51` without adding `**Self-contained**`, its worked example, or the `ida.md:65` cold-reader stance. Rejected: removes the opposing phrases but gives neither the worked contrast nor the cold-reader judging stance that lifted trials from 2 of 3 to 3 of 3 (authoring) and 0 of 2 to 2 of 2 (judging).
- **Option 3: Add a one-line self-contained rule in `plugins/ida/skills/rewrite/SKILL.md` only.** No WRONG/RIGHT example and no `ida.md:65` edit. Rejected: the one-line version still missed in 1 of 3 authoring runs, and omitting the cold-reader stance in `ida.md:65` leaves face Ida skewed toward `"too long included"`.
- **Option 4 (chosen): Restore the self-contained standard with its WRONG/RIGHT example in `plugins/ida/skills/rewrite/SKILL.md`, remove the opposing phrases and expand `One decision at a time`, and add the cold-reader judging stance to `plugins/ida/agents/ida.md:65`.** Keeps the rule's substance and example in one canonical home while putting the reading stance where face Ida judges.
- **Option 5: Place the standard in a universal axiom (`plugins/crew/rules/`), `plugins/crew/CORE.md`, or a mechanical hook/checker.** Rejected: axioms are reserved to the owner and govern every agent including workers that never speak to the user; `CORE.md` does not reach Ida's twin (`specs/agents/startup-core-routing.md:22`); and deciding whether a reply is self-contained requires semantic judgment, not mechanical parsing (`judgment-non-delegable`, `.agents/rules/enforcement-changes.md`).

## Decision Outcome

Choose **Option 4**. `plugins/ida/skills/rewrite/SKILL.md` is the one home for how Ida talks: her twin writes from it, face Ida judges against it, and `/nope`, Claude Duet, and the Telegram plugin's drafts point to it. Adding the single cold-reader stance sentence to `plugins/ida/agents/ida.md:65` mirrors `"too long included"` without duplicating the rule body or example.

### Built Wording (Exact)

In `plugins/ida/skills/rewrite/SKILL.md`:

1. Register 1, after `"everything else is the agent's to carry."` (`:25`) and before `"**Shape**"` (now `:44`), added at `:27-42`:

```markdown
**Self-contained**

They may read your reply hours later, having forgotten what they asked, and will not know what a bare ID or your own shorthand refers to. One message answers the whole request, with no back-references. Say in plain words what each thing is and what it does; if you don't know, find out before you send.

WRONG:

> **Your call:** keep the clauses in `agents/router.md` (about lines 40-44)? The reviewer recommends keeping them. Your rule on prohibitions reserves this to you.

RIGHT:

> **Should the router keep its two "wait quietly" rules?** When the router hands work to a helper, they stop it from checking on the helper over and over, and from starting a second helper on the same job.
>
> - **Keep them (my recommendation):** nothing changes. Without them, test runs looped until they timed out; with them, all 14 passed.
> - **Drop them:** the tests must be run again, and the loops may come back.
>
> You asked to approve every prohibition yourself, and these are two.
```

2. `"Name things"` (was `:43`, now `:60`): `"Give every ID its plain-language name where the source gives one (never guess or invent a label)"` becomes `"Give every ID its plain-language name (looked up, never guessed)"`.
3. `"Keep the hedges"` (was `:44`, now `:61`): cut `"restated context, "` from `"Cut reasoning, reassurance, restated context, process narration"`.
4. `"One decision at a time"` (was `:51`, now `:68`): `"ready to decide cold with a recommendation and every fact the choice turns on"` becomes `"ready to decide cold: state what is being decided, the trade-offs and what follows from each answer, with a recommendation and every fact the choice turns on"`.

In `plugins/ida/agents/ida.md`, step 3, `"Presentation quality, brevity, and layout"` (`:65`):

- `"Judge **Summary** against the freshly loaded `ida:rewrite` skill on every round, and reject it when it fails materially, too long included."` becomes `"Judge **Summary** against the freshly loaded `ida:rewrite` skill on every round, reading it as the user will: later, with nothing but this message. Reject it when it fails materially, too long or not self-contained included."`

### Build-Time Syncs

Built the exact wording into `plugins/ida/skills/rewrite/SKILL.md` (`:27-42`, `:60`, `:61`, `:68`) and `plugins/ida/agents/ida.md:65`, verified across Claude Code, Cowork, Antigravity (`agy`), and OpenClaw targets, and synced `plugins/ida/README.md:7,37`, `specs/enforcement/evidence-contract.md:6,12,30`, `specs/decisions/0021-ida-citations-below-the-fold.md:9` (`SKILL.md:50-53`), `pyproject.toml` (`[[tool.refcheck.allow]]` for the fictional `agents/router.md` path in the worked example), this record's status and text, and `specs/README.md`. Other decision records under `specs/decisions/` (such as `0012` and `0017`) were intentionally left untouched on this PR because parallel work on decision records runs on its own branch.

### Enforcement Check ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md), Step 4)

- **Trigger**: every reply drafted for or judged for the user under `ida:rewrite` Register 1, and face Ida's receipt check of the twin's **Summary**.
- **Surface**: four edits in `plugins/ida/skills/rewrite/SKILL.md` and one edit in `plugins/ida/agents/ida.md:65`. Zero hooks, zero scripts, zero regex or prose checkers, zero `auto-mode.json` entries, and zero axiom edits.
- **Scope**: how user-facing replies are presented (framework process and accommodations), never domain workflow substance.
- **Kind**: instructions only, the lightest kind. The text removed in `25e9b1925` (PR `#3731`) was an instruction rather than a mechanical mechanism and was dropped incidentally during slimming; this proposal restores it explicitly with owner direction and trial evidence rather than silently re-introducing a removed mechanism. Adds zero free-text or agent-name hooks and zero prohibited fallback routes.
- **[ADR 0015](0015-reference-instructions-by-function.md)**: restores wording the owner previously had and adds no prohibition (`"with no back-references"` and `"(looked up, never guessed)"` are clarifying limits inside positive directions; removing `"restated context, "` is pure subtraction; `One decision at a time` and `ida.md:65` are positive directions). `ida:rewrite` is `plugins/ida`'s own skill (structural ground 1: own definition/binding; no cross-plugin or MCP reference).

### Delivery, Leakage, and Placement (Step 5)

- **Enforcement map**: checked `specs/enforcement/`; this repository maintains no separate deployment enforcement map, and no coordinator, thread, or owner rule file is changed.
- **Audience**: face Ida, Ida's twin, `/nope` workers and checkers, direct `/rewrite` callers, and any session (including Claude Duet and Telegram) writing to the user via `ida:rewrite`.
- **Delivery paths for `plugins/ida/skills/rewrite/SKILL.md` (and `plugins/ida/agents/ida.md`)**:
  - _Build and packaging (`read`)_: declared in `build/marketplace.toml:39-43` and staged once by `build/build.py:117` (`_stage_plugin`), with no `SessionStart` hook, no `CORE.md`, and no `auto-mode.json` (`specs/agents/startup-core-routing.md:23`; `build/clients/claude.py:100`):
    - **Claude Code** (`dist/ida-claude/`, `build/clients/claude.py:17,105`): `skills/rewrite/SKILL.md` passes through untouched; `agents/ida.md` passes through with normalized frontmatter (`read`).
    - **Cowork** (`dist/cowork/ida/` and zip, `build/marketplace.py:122-170`): copied verbatim from `dist/ida-claude/` (`read`).
    - **Antigravity (`agy`)** (`dist/ida-agy/`, packaged to `dist/plugins/ida/` by `build/marketplace.py:224-251`): `build/clients/agy.py:82,236-245` strips `ida:`/`crew:` prefixes from `skills/**/*.md` and `agents/*.md` and ensures `# Agent System Instructions` precedes `agents/ida.md`; `plugins/ida/agents/ida.agy.yaml:3,12` grants `read_file` so Ida can read `skills/rewrite/SKILL.md` (`read`).
    - **OpenClaw** (`dist/ida-openclaw/`, packaged to `dist/openclaw/ida/` by `build/marketplace.py:173-221`): `build/clients/openclaw.py:6,44` passes `skills/**` through untouched and adapts `agents/ida.md` (`read`).
    - _Install propagation lag_: installed client copies refresh only after release/reinstall (`inferred`, consistent with `specs/build-and-install.md` and `specs/polecat/polecat-system.md`).
  - _Runtime paths loading `plugins/ida/skills/rewrite/SKILL.md`_:
    - **Face Ida** (`plugins/ida/agents/ida.md:59,60,65`): `ida.md` loads at session start as the agent definition (`read`); instructs face Ida to load `ida:rewrite` fresh via tool on every handback receipt and revision round, including unchecked deliveries (`read`; runtime loading `inferred` until observed live on the build).
    - **Ida's twin** (`plugins/ida/agents/ida.md:125,128,132`): `ida.md` loads when face Ida spawns `ida:ida` (`read`); instructs the twin to load `ida:rewrite` fresh via tool before drafting **Summary** on every first draft, resumed follow-up, and revision round (`read`; runtime loading `inferred`).
    - **`/nope` skill** (`plugins/ida/skills/nope/SKILL.md:16,20,26`): instructs both the redo worker and the checker to load `ida:rewrite` (`read`; runtime loading `inferred`).
    - **Direct `/rewrite` command** (`plugins/ida/skills/rewrite/SKILL.md:3,13-15`): invoked explicitly by the user or an agent on the last message, pasted text, or outside-reader drafts (`read`; runtime loading `inferred`).
    - **Telegram sessions using `ida-telegram` alongside `ida`** (`plugins/ida-telegram/instructions/instructions.md:6`, `plugins/ida-telegram/skills/telegram/SKILL.md:29,31`): MCP `InitializeResult.instructions` / `telegram://` resources (`specs/agents/startup-core-routing.md:24`) and the `telegram` skill defer summary accommodations, length, content, and ID naming to the reply-rewriting skill in both twin-coordinated and single-agent Telegram sessions when `ida` is installed (`read`; runtime loading `inferred`).
    - **Claude Duet**: `plugins/ida/skills/rewrite/SKILL.md:32` covers Claude Duet's collapsible-fold HTML visual replies whenever a Claude Duet session loads the `ida` plugin / `ida:rewrite` skill (`read`; runtime loading depends on client/deployment configuration, `inferred`).
- **Routes by which an agent writes to the user that DO NOT load `plugins/ida/skills/rewrite/SKILL.md`**:
  1. **Single-agent interactive sessions without the `ida` plugin** (`specs/enforcement/evidence-contract.md:12,33`, `specs/agents/startup-core-routing.md:22`): unnamed interactive Claude Code / `agy` / OpenClaw sessions, or direct `--agent crew:james`, `--agent crew:pauli`, or `--agent crew:bayard` sessions where `plugins/ida` is absent or unused; `plugins/crew/CORE.md` and universal axioms do not load `ida:rewrite` (`read`).
  2. **Hosted web chat and non-plugin surfaces (`SURFACE-INIT.md`)**: surfaces that cannot load plugins rely on pasted `SURFACE-INIT.md`, which does not include or point to `ida:rewrite` or the self-contained briefing standard (`read`). Any deployment pasting project instructions on a hosted surface or Claude Duet without installing the `ida` plugin will not receive updates automatically (`inferred`).
  3. **Standalone `ida-telegram` sessions without `plugins/ida`, and `ida-telegram` specialist agents, skills, and tools**: `ida-telegram` is a separate plugin (`build/marketplace.toml:23-29`) that does not bundle `rewrite/SKILL.md` (`read`); `plugins/ida-telegram/agents/telegram-ida.md:11-15` validates send authorization, checked-chain presence, formatting/routing, and collapsed folds against `telegram://instructions` without loading `ida:rewrite` or checking self-containment (`read`); `plugins/ida-telegram/skills/menu-proposal/SKILL.md:29-41` and `plugins/ida-telegram/skills/refresh-questions/SKILL.md:24-28` do not load `ida:rewrite` (`read`); `plugins/ida-telegram/skills/telegram/SKILL.md:36` states its own `"Self-contained decisions"` line for `ask_user` cards rather than loading `ida:rewrite` for card mechanics (`read`); streaming drafts (`send_message_draft`), `edit_message`, widgets (`send_widget`), reactions, and standalone media/poll sends do not mechanically load `ida:rewrite` (`read`).
  4. **Telegram group channel (`plugins/telegram-group-channel/`)**: `send_group_message` posts directly to allowed groups/topics with no `ida:rewrite` loading (`read`, `plugins/telegram-group-channel/README.md:24,43`).
  5. **Instruction-only bypasses and direct face-Ida halts inside `plugins/ida`**: `plugins/ida` has no hooks (`plugins/ida/README.md:48`), so an Ida or twin session that skips loading `ida:rewrite` writes without it (`read`); face Ida's direct halt on non-converging loops (`plugins/ida/agents/ida.md:67`) and empty-turn fallback (`plugins/ida/agents/ida.md:55`) do not go through a twin **Summary** rewrite (`read`).
  6. **Headless polecat workers, GitHub bots/Copilot, and direct `crew`/`tools` skill runs**: polecat containers disable channel plugins and do not run Ida (`specs/polecat/polecat-system.md:14`, `read`), reporting via pull requests, commits, issues, and task updates; `.github/copilot-instructions.md` and direct `plugins/crew/skills/*` or `plugins/tools/skills/*` runs outside Ida write without `ida:rewrite` (`read`).
- **Leakage**:
  - _Outside-reader drafts (Register 2)_: all four `rewrite/SKILL.md` edits sit under `## Register 1: the user` (`:23-61`), not `## Register 2: outside readers, and writing as the user` (`:63-67`), so internal decision-card framing does not leak into letters or emails (`read`).
  - _Verbatim independent review verdicts_: `plugins/ida/skills/rewrite/SKILL.md:29,36` already exempt required verbatim verdicts from the short-summary limit and citations list; any one-line framing headline sits outside the verbatim body without altering it (`read`).
  - _Standalone `/rewrite` on unreachable sources_: `plugins/ida/skills/rewrite/SKILL.md:21` still requires stating what is unclear rather than guessing when the underlying record cannot be looked up (`read`).
  - _`## Who you are` identity block_: explicitly exempted in `plugins/ida/agents/ida.md:65` (`read`).
  - _Sessions without the `ida` plugin_: none (`read`).
- **Placement**: `plugins/ida/skills/rewrite/SKILL.md` plus the one-sentence cold-reader stance in `plugins/ida/agents/ida.md:65` reaches the whole Ida audience with the least leakage and one canonical home. The alternatives lose:
  - _`rewrite/SKILL.md` alone_: misses the cold-reader judging stance at `ida.md:65`, leaving face Ida biased toward `"too long included"`.
  - _`ida.md` alone_: misses `/nope`, direct `/rewrite` callers, and single-agent Telegram sessions that point to the reply-rewriting skill, and leaves `"restated context, "` and `"where the source gives one"` in place.
  - _Universal axiom or `plugins/crew/CORE.md`_: leaks into non-user-facing worker sessions, touches owner-reserved axioms, and `CORE.md` does not reach Ida's twin.
  - _`plugins/ida-telegram/`_: out of scope and misses every other channel.
  - _Mechanical hook or checker_: violates `judgment-non-delegable` and `.agents/rules/enforcement-changes.md`.

### Consequences

- **Good**: replies and decision requests make sense cold without scrolling prior turns or doing manual lookups; fewer follow-up clarifications asking what referenced clauses or IDs mean.
- **Good**: keeps Ida's reply style in one canonical home (`plugins/ida/skills/rewrite/SKILL.md`) while restoring the wording and example that lifted Claude Sonnet trials from 0 of 3 to 3 of 3 (authoring) and 0 of 2 to 2 of 2 (judging).
- **Bad**: replies and decision requests become slightly longer because each referenced thing is explained in plain words and each decision states trade-offs and consequences.
- **Bad**: when a crew report leaves a referenced file, line, or bare ID unexplained, the twin needs an extra lookup round-trip (via read-only named-record tools or a crew agent with repo access) before writing **Summary**.
- **Bad**: enforcement remains instruction-only (no hooks); the trial evidence is small-sample on one message and one model and needs live cross-client verification after building; and the non-`ida:rewrite` routes listed under Step 5 remain uncovered until addressed separately.
- **What would show it wrong**, in real sessions:
  - Live replies on supported clients still arrive with bare IDs, unexplained file/line references, or back-references when `ida:rewrite` was loaded.
  - Face Ida still accepts non-self-contained summaries despite freshly loaded `ida:rewrite` and the updated `ida.md:65` stance.
  - Summaries bloat into walls of text or drag supporting detail and query logs above the fold.
  - Twins invent or guess explanations instead of looking them up into **Argument** (triggering `verify_claims` failures or ungrounded claims), or misread `ida.md:110` as barring asking crew to explain an unexplained reference.
  - Register 2 outside-reader drafts absorb Register 1 framing, or face Ida wrongly rejects a required verbatim independent review verdict.

## History

- **2026-12-27**: Proposed (unbuilt) ahead of independent step 6 alignment and axiom review. Opened on branch `docs/adr-0024-self-contained-ida-rewrite` as a draft pull request targeting `dev` because PR `#3962` merged `feat/v2-conformance` into `dev` (`89602c570`) at 2026-12-27T06:49:26Z and deleted `feat/v2-conformance`.
- **2026-12-27 (step 6 PASS and build)**: Independent step 6 review of commit `743d7e606` returned `PASS` (posted at PR `#3982` `#issuecomment-8114532586`). Built the exact wording into `plugins/ida/skills/rewrite/SKILL.md` (`:27-42`, `:60`, `:61`, `:68`) and `plugins/ida/agents/ida.md:65`, verified across Claude Code, Cowork, Antigravity (`agy`), and OpenClaw targets, applied the step 6 note on trial attribution above, added a narrow `[[tool.refcheck.allow]]` entry in `pyproject.toml` for the fictional `agents/router.md` example path so `SKILL.md` keeps the exact wording unchanged, and synced `plugins/ida/README.md:7,37`, `specs/enforcement/evidence-contract.md:6,12,30`, `specs/decisions/0021-ida-citations-below-the-fold.md:9`, and `specs/README.md`. Other decision records under `specs/decisions/` were left untouched because parallel work runs on another branch.
