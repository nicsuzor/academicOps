---
status: proposed
date: 2026-12-23
decision-makers: framework maintainers
supersedes:
  - 0001-proven-hearsay-checks-on-handbacks.md
  - 0006-telegram-claim-check-ask-resolution.md
---

# Unify Interactive Reply Checking, Telegram Claim Checks, and Worker Handover Verification

## Context and Problem Statement

Governing issue: [nicsuzor/academicOps#3951](https://github.com/nicsuzor/academicOps/issues/3951). This record supersedes [0001-proven-hearsay-checks-on-handbacks.md](0001-proven-hearsay-checks-on-handbacks.md) and [0006-telegram-claim-check-ask-resolution.md](0006-telegram-claim-check-ask-resolution.md) while leaving both accepted records untouched.

As a class, two verification boundaries are meant to hold -- every interactive agent reply to its human user is checked at the end of every turn, and non-interactive worker output is checked where it is handed over -- yet today the contract, transport adapters, and specs disagree and leave gaps on both sides:

- **Silent skips and missing interactive routing**: `plugins/ida/README.md:41` states that a reply skipping the check can still reach the user. `plugins/crew/skills/library/workflows/wf-interactive-answer.md:12-13` and `plugins/crew/skills/library/workflows/wf-coordinator.md:15` instruct agents to answer directly with citations without mentioning the claim check. Issue `#3951` observed an interactive lookup returning an unchecked answer after minutes on a single recorded fact.
- **Conflicting wire contracts (`ask` + verdicts vs `claims` only)**: `specs/enforcement/evidence-contract.md:26-28` and `plugins/ida-telegram/src/core/channel-core.ts:1306-1387` still send `ask` alongside `claims` and require `PASS`/`REVISE`/`FAIL` verdicts (throwing on any unrecognized response at `channel-core.ts:1386`), whereas `plugins/ida/agents/ida.md:47-49` and `plugins/crew/agents/ida.agy.md:20` call `verify_claims(claims=...)` with no `ask` parameter and expect a verdictless `hearsay-<8hex>` reference handle plus annotated Argdown critique.
- **Conflicting failure handling and silent bypass**: When the checker is unreachable, `plugins/ida/agents/ida.md:31,39,53` permits delivering unchecked replies labelled with standing, while `specs/enforcement/evidence-contract.md:26` and `plugins/crew/agents/ida.agy.md:20` fail closed. In `plugins/ida-telegram/src/core/channel-core.ts:1312`, an unset `HEARSAY_URL` silently skips the check altogether.
- **Scope drift and transport gaps**: `specs/enforcement/evidence-contract.md:26` says only the twin's answer is checked, while `plugins/ida/agents/ida.md:39` checks Ida's executive summary too. On Telegram, `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) bypasses pre-send checking, and the 25s HTTP / 30s `TOOL_TIMEOUT_MS` deadline (`plugins/ida-telegram/src/core/channel-core.ts:1318`, `plugins/ida-telegram/src/mcp/timeout.ts:15`) under-budgets ~23--33s claim checks.
- **Ad-hoc worker handover review**: Non-interactive workers need no per-step claim checks during execution, but today independent artifact review (`wf-review`, `wf-review-in-session`, `wf-review-isolated`) runs only when a composed workflow happens to include it rather than systematically by deliverable class.

How should the framework align interactive reply checking, Telegram outbound checking, and non-interactive worker handover verification under one consistent, fail-closed contract?

### Goal, Principles, and Classification

- **Goal**: Establish one unified, fail-closed verification contract across interactive user-facing replies, Telegram outbound Rich Messages, and non-interactive worker handovers, documented once in `specs/enforcement/evidence-contract.md` with every other record pointing to it.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Nothing certifies itself`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule` and transport-adapter alignment change** (heaviest class: **rule**). It updates interactive reply-checking rules, visible check receipts, fail-closed checker-error behavior, and systematic two-layer worker handover checking (including mandatory independent artifact review by deliverable function), and aligns the `plugins/ida-telegram` transport adapter with the current checker wire contract.
- **Universal axioms unchanged**: Zero edits are made under `plugins/crew/rules/`. Stale wording in `plugins/crew/rules/environment/explanations-not-reasons.md:8` (``a hearsay `Passed` verdict`` and `(verdict ID or record)`) is intentionally left untouched as reserved owner-authored axiom text (`specs/FRAMEWORK-CHANGE.md` Step 7; `plugins/crew/rules/allow/exercise-authority.md:10,15` Exception 4) and is surfaced on `#3951` for owner decision.

## Considered Options

- **Option 1: Change nothing** -- Leaves `plugins/ida-telegram` throwing on verdictless checker responses and silently skipping when `HEARSAY_URL` is unset, leaves `edit_message` unchecked, under-budgets checker timeouts at 25s/30s, keeps skipped interactive checks invisible, preserves contradictory unreachable-checker instructions, and leaves deliverable worker tasks inconsistently reviewed.
- **Option 2: Clarify or cut existing text only** -- Reconciles markdown descriptions without modifying `plugins/ida-telegram` code, adding visible `Checked:` receipts, or making independent artifact review mandatory by deliverable function. Leaves transport crashes, silent skips, invisible skipped interactive checks, and ad-hoc worker handover review unresolved.
- **Option 3: Add client-side `Stop` hooks** -- Block unchecked interactive turns mechanically via client `Stop` hooks. Rejected because `#3951` settles that interactive checking is held by instructions (not hooks) and because Antigravity (`agy`) cannot enforce `Stop` as a block (`specs/agents/hook-enforcement-surface.md:23,31` downgrades `agy` `Stop` `block` to advisory `ephemeralMessage`).
- **Option 4: Unified face-value objections-and-reference contract across instruction-held interactive turns, `ida-telegram` transport alignment, and two-layer worker handover checking (chosen)** -- Aligns every caller and adapter on the `claims`-only objections-and-reference contract, adds a visible `Checked:` receipt to make skipped interactive checks detectable, enforces fail-closed checker-error reporting everywhere (with an anti-loop exemption), deletes `0006`'s `ask`/`proactive`/`inbound_prompts` machinery in `plugins/ida-telegram`, gates both `send_rich_message` and `edit_message` with scoped 60s/90s timeouts, and requires two-layer handover verification for non-interactive workers.

## Decision Outcome

Chosen option: **Option 4**.

### Unified Contract

1. **Wire contract (`claims` only, verdictless claim checks)**:
   - Every claim-check caller passes `claims` only (no `ask` parameter) and receives a short-TTL RAM `hearsay-<8hex>` reference handle plus annotated Argdown `<gaps>` and Stage 2 objections (`logic`, `hearsay`, `axioms`), with **zero** `PASS`/`REVISE`/`FAIL` claim-check verdicts.
   - Verdictless face-value claim checks are distinct from `argdown-toulmin` and independent artifact reviews (`wf-review`, `wf-review-in-session`, `wf-review-isolated`), which retain `PASS`, `REVISE`, and `FAIL` verdicts (`plugins/crew/skills/argdown-toulmin/SKILL.md:51`, `specs/FRAMEWORK-CHANGE.md`).
2. **Instruction-held interactive turns and mandatory visible `Checked:` receipt**:
   - Every interactive turn replying to a human user -- including bounded lookups in `wf-interactive-answer` and `wf-coordinator` (whose routing is tuned to search first and stop promptly without removing the check) -- runs the face-value check before replying.
   - On Claude Code (`plugins/ida/agents/ida.md`), both the twin's handback and Ida's executive summary are checked against this contract so the final text reaching the user is checked.
   - Every checked reply displays ``Checked: \``hearsay-<8hex>\`` so a skipped check cannot go unnoticed:
     - At the foot of non-fold replies (such as terminal/CLI Claude Code and `agy`).
     - Inside a collapsed `<details>` block on fold/voice-TTS channels such as Telegram Rich Messages, where `extractRichMessageText` (`plugins/ida-telegram/src/telegram/rich-message.ts:167,195-218`) strips `<details>` for voice synthesis while `sendRichMessage` (`plugins/ida-telegram/src/core/channel-core.ts:1427`) includes `<details>` for claim checking. This keeps the receipt inspectable without reading IDs aloud (`plugins/ida/skills/rewrite/SKILL.md:39`).
3. **Fail-closed checker-error reporting across all surfaces (anti-loop exemption)**:
   - When the claim checker is unreachable, unconfigured (`HEARSAY_URL` unset on `ida-telegram`), times out, or returns an HTTP/JSON/malformed error, deliver no unchecked answer; report the checker error verbatim. `plugins/ida/agents/ida.md`'s unchecked-with-standing fallback is retired.
   - Verbatim checker-error reports are explicitly exempt from carrying a ``Checked: \``hearsay-<8hex>\`` receipt so an unreachable checker cannot trigger an infinite retry loop.
4. **Full supersession and deletion of `0006` machinery in `plugins/ida-telegram`**:
   - Delete `0006`'s `ask` and `proactive` parameters, `resolveClaimCheckAsk` (`plugins/ida-telegram/src/core/channel-core.ts:1253-1298`), and `inbound_prompts.json` / `inboundPrompt` persistence and indexing (`plugins/ida-telegram/src/store.ts:70,94,108-161`, `plugins/ida-telegram/src/mcp/server.ts:109-119`, `plugins/ida-telegram/src/mcp/tools.ts`, `plugins/ida-telegram/src/core/channel-core.ts`).
   - Gate both `send_rich_message` (`plugins/ida-telegram/src/core/channel-core.ts:1389-1450`) and `edit_message` (`plugins/ida-telegram/src/core/channel-core.ts:290-320`) on the `claims`-only objections-and-reference contract: fail closed when `HEARSAY_URL` is unset or the checker errors, and return checker objections verbatim unsent when `<gaps>` or Stage 2 objections are present.
   - Scope timeouts specifically for `send_rich_message` and `edit_message` to a **60s HTTP timeout** inside a **90s MCP tool timeout**, leaving non-checked Telegram tools on the existing 30s `TOOL_TIMEOUT_MS` (`plugins/ida-telegram/src/mcp/timeout.ts:15`).
5. **Two-layer non-interactive worker handover checking**:
   - Non-interactive workers perform **zero** per-step claim checks during execution.
   - **Layer 1 (completion handover)**: Face-value completion check at `release_task(done)` and subagent handback (`specs/enforcement/task-contract.md:18`, `specs/enforcement/evidence-contract.md:31`).
   - **Layer 2 (deliverable review by function)**: Mandatory independent artifact review (`wf-review`, paired with `wf-review-in-session` or `wf-review-isolated` by stakes) whenever a worker task produces **repository**, **spec/instruction/rule**, or **rendered/external** deliverables.
6. **Single source of truth**:
   - The follow-on alignment change consolidates both halves and every boundary into `specs/enforcement/evidence-contract.md`, with agent personas, workflows, READMEs, and adapter specs pointing to it.

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: End-of-turn interactive reply preparation (instruction-held), `ida-telegram` `send_rich_message` and `edit_message` transport calls, and worker handover boundaries (`release_task(done)`, subagent handback, and deliverable-task composition).
- **Surface**: `specs/enforcement/evidence-contract.md`, `plugins/ida/agents/ida.md`, `plugins/ida/README.md`, `plugins/crew/agents/ida.agy.md`, `plugins/crew/CORE.md`, `plugins/crew/skills/hearsay/SKILL.md`, `plugins/crew/skills/library/workflows/wf-{interactive-answer,coordinator,dispatch,review,review-in-session,review-isolated}.md`, and `plugins/ida-telegram` transport/instruction files. Zero edits to `plugins/crew/rules/`.
- **Scope**: Framework verification process only (who checks, what is checked, visible receipt, fail-closed error handling, and deliverable review triggers); domain steps remain in workflow templates.
- **Lightest-first justification and cited `#3951` failure patterns**: Interactive checking stays instruction-held (no hooks), made auditable with a visible `Checked:` receipt rather than mechanical blocking. Heavier transport alignment in `plugins/ida-telegram` and systematic function-triggered worker review are justified by the `#3951` failure baseline: unchecked interactive escape (`plugins/ida/README.md:41`), omitted check routing in `wf-interactive-answer.md:12-13` / `wf-coordinator.md:15` plus the unchecked lookup observed in `#3951`, silent skip when `HEARSAY_URL` is unset (`channel-core.ts:1312`), verdict-mismatch crash (`channel-core.ts:1386`), unchecked `edit_message` (`channel-core.ts:290-320`), 25s/30s timeout mismatch (`channel-core.ts:1318`, `timeout.ts:15`), contradictory unreachable-checker instructions (`ida.md:31,39,53` vs `evidence-contract.md:26` and `ida.agy.md:20`), and ad-hoc worker artifact review.
- **Zero free-text or agent-name hooks**: Adds zero hooks that match free text or mutable agent names, and does not re-introduce deleted `0001` slot-locking hooks or `claude_stop.py`.
- **Zero fallback routes**: Removes both the silent `HEARSAY_URL`-unset skip and the unchecked-with-standing fallback; when the canonical checker is unreachable, every surface fails loudly.

### Delivery, Leakage, and Placement Review

- **Audience**:
  - Interactive user-facing agents replying to a human user (Claude Code `ida` main + foreground twin, Antigravity `ida`, and interactive crew sessions receiving `plugins/crew/CORE.md`).
  - The primary Telegram channel sender (`plugins/ida-telegram`) executing `send_rich_message` and `edit_message`.
  - Non-interactive worker orchestrators/composers and reviewers enforcing Layer 1 handover checks and Layer 2 deliverable reviews outside bare worker containers.

| Surface | Delivery path | Evidence | Leakage | Mitigation / Scope |
| - | - | - | - | - |
| Claude Code `ida` (main + twin) | `plugins/ida/agents/ida.md` (`clients = ["claude"]`, `build/marketplace.toml:39-45`), built by `build/clients/claude.py:105-165` | `read` (runtime load `inferred`) | None outside `ida` plugin sessions; twin runs inside the same agent definition | Both twin handback and Ida executive summary checked; `Checked:` receipt visible (foot or `<details>`) |
| Antigravity `ida` | `plugins/crew/agents/ida.agy.md`, built by `build/clients/agy.py:224-335`; invokes `verify_claims` via runtime lazy MCP dispatch without hardcoding server-prefixed `mcp__*` tool names in `tools:` (`ida.agy.md:6-11`, `build/tool_map.toml:4`) | `read` (runtime dispatch `inferred`) | None outside `agy` `ida` sessions | `claims`-only call, fail closed on unreachable checker, `Checked:` receipt at foot |
| `plugins/crew/CORE.md` | `SessionStart` hook (`plugins/crew/manifest/hooks.json:8-17,167-176`) -> `session_start` (`plugins/crew/hooks/handlers.py:851-865`) -> `_should_inject_ida_core` (`plugins/crew/hooks/handlers.py:822-849`) | `read` (injection in live sessions `inferred`) | Injects into `is_ida(ctx)` (`:832-833`), unnamed interactive sessions (`:848`), **and** `POLECAT_ROLE=crew` (`:835-836`) | Scope `CORE.md`'s end-of-turn check strictly to **interactive turns replying to a human user** so non-interactive `crew`-role or internal subagent turns do not trigger per-step checks |
| `plugins/ida-telegram` (`send_rich_message`, `edit_message`) | `plugins/ida-telegram/src/core/channel-core.ts:290-320,1389-1450`, `plugins/ida-telegram/src/mcp/server.ts:239,254` (`isPrimary` guard), `clients = ["claude"]` (`build/marketplace.toml:23-29`) | `read` (runtime check `inferred`) | Non-primary workers never receive Telegram tools (`server.ts:239,254`) | Transport-gated on `claims`-only contract; fail closed when `HEARSAY_URL` unset or checker fails; 60s HTTP / 90s tool timeout |
| `plugins/ida-telegram` (other outbound tools) | `send_message_draft` (`plugins/ida-telegram/src/mcp/tools.ts:764`), `ask_user` (`tools.ts:56`), `send_widget` (`tools.ts:855`), media captions (`send_photo`, `send_document`, `send_video`, `send_animation`, `send_media_group`, `send_audio` at `tools.ts:495-637`), `send_poll` (`tools.ts:910`) | `read` (runtime behavior `inferred`) | None outside primary Telegram sender | **Explicitly disclosed as instruction-governed only** (not transport-gated in `channel-core.ts`) |
| Isolated bare worker containers | Baked build with crew/channel plugins disabled and no PKB access (`specs/polecat/polecat-system.md:14-15`, `specs/enforcement/task-contract.md:26`, `plugins/crew/agents/headless-bare.agy.md:12-13`); `_should_inject_ida_core` returns `False` (`handlers.py:838-846`) | `read` (runtime container state `inferred`) | None (zero per-step checks leak into bare worker containers) | Handover checking runs outside the container: Layer 1 at `release_task(done)` / handback, Layer 2 via `wf-review-in-session` / `wf-review-isolated` |
| Baseline failure observation | Issue `#3951` comment reporting an unchecked interactive lookup taking minutes for a single recorded fact | `observed` (relayed on `#3951`) | N/A | Interactive lookup workflows tuned to search first and stop promptly without removing the check |

- **Placement rationale**: Keeping the interactive check inside `ida.md`, `ida.agy.md`, `CORE.md` (scoped to human-user replies), and interactive workflow templates reaches the full interactive audience without adding `plugins/crew/rules/` bloat or client `Stop` hooks (which cannot block on `agy` and are ruled out by `#3951`). Transport-gating `send_rich_message` and `edit_message` inside `plugins/ida-telegram` closes the primary Telegram boundary without expanding into non-Rich-Message tools. Triggering Layer 2 review at deliverable handover keeps worker execution fast and isolated while preventing unreviewed repository, spec/instruction/rule, or rendered/external artifacts from landing.

### Consequences

- Good, because every caller, spec, and transport adapter speaks the same `claims`-only objections-and-reference contract, eliminating verdict-mismatch crashes and `ask`/`proactive`/`inbound_prompts` complexity.
- Good, because visible ``Checked: \``hearsay-<8hex>\`` receipts make skipped interactive checks immediately detectable without hooks or reading IDs aloud on TTS channels.
- Good, because fail-closed checker-error reporting stops unchecked answers from masking outages while the anti-loop exemption avoids infinite retry loops.
- Good, because deleting `0006`'s `ask`/`proactive`/`inbound_prompts` machinery removes persisted prompt indexing and resolution state that the verdictless checker no longer consumes.
- Good, because non-interactive workers incur zero per-step check overhead while deliverable tasks systematically receive independent artifact review.
- Bad, because **interactive turn latency increases by ~23--33s** per checked reply (and longer on `ida` twin + summary turns when both run).
- Bad, because **fail-closed behavior halts interactive and Telegram Rich Message replies whenever the checker is unreachable or `HEARSAY_URL` is unset**, trading availability for truthfulness.
- Bad, because **deliverable worker tasks incur an extra isolated or read-only review stage** before completion.
- Bad, because `send_message_draft`, `ask_user`, `send_widget`, media captions, and `send_poll` remain instruction-governed rather than transport-gated, and instruction-held interactive checks rely on compliance plus visible `Checked:` detection rather than mechanical blocking.
- Bad, because `plugins/crew/rules/environment/explanations-not-reasons.md:8` retains stale verdict wording until the owner updates the reserved axiom.

### What Would Show This Decision Wrong

- An interactive user-facing reply (other than a verbatim checker-error report) reaches the user without a visible ``Checked: \``hearsay-<8hex>\`` receipt and goes undetected.
- A ``Checked: \``hearsay-<8hex>\```receipt is read aloud by Telegram voice synthesis instead of staying inside a collapsed``<details>` block.
- An unreachable checker triggers an infinite retry loop, or any surface silently skips the check or delivers an unchecked answer labelled with standing.
- `plugins/ida-telegram` rejects a valid verdictless `hearsay-<8hex>` response, times out before the scoped 60s HTTP / 90s tool deadlines on `send_rich_message` or `edit_message`, or retains leftover `0006` `ask`, `proactive`, or `inbound_prompts` machinery.
- Non-interactive workers begin running per-step claim checks during execution, or worker tasks producing repository, spec/instruction/rule, or rendered/external deliverables complete without independent artifact review.
- Live runtime observation shows ~23--33s interactive latency or fail-closed outage frequency makes instruction-held end-of-turn checking unusable in practice.
