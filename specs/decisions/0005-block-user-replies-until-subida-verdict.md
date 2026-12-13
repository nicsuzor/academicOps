# Block User Replies Until a Sub-Ida Verdict Is Recorded

## Context and Problem Statement

Across Duet, Claude Code, Telegram, and `agy`, `plugins/crew/hooks/hearsay_gate.py` previously armed only on incoming subagent or peer reports and briefs (`UserPromptSubmit` envelopes, `SubagentHandback`, `SendMessage`, completed `Agent` calls), never on fresh human prompts. On a fresh human prompt, a root or coordinator agent could answer the user directly via channel-reply tools (`post_message`, `reply`, `update_message`, `telegram_reply`, `discord_reply`, `AskUserQuestion`) or `Stop` without delegating to a sub-ida or recording a verdict via `hearsay_verdict.py`. At the same time, when a coordinator dispatches a background polecat or subagent, it must be able to send a brief dispatch confirmation (such as naming the model and task ID) before the background run completes. How do we block substantive user replies until a sub-ida verdict is recorded for the current human turn across all clients while allowing short dispatch confirmations, without adding new hooks or mechanical prose parsing?

## Considered Options

- **Option 1: Status quo (no change)** -- Keep `hearsay_arm` ignoring fresh human prompts and rely on `CORE.md` and `ida.md` instructions for Turn-1 delegation.
- **Option 2: Instructions-only clarification** -- Sharpen `CORE.md`, `ida.md`, and `SessionStart` reminders without changing `hearsay_gate.py`.
- **Option 3: Mechanical prose/intent classifier** -- Parse outgoing user replies with regex or keyword heuristics to classify whether a reply is a dispatch confirmation or a substantive answer.
- **Option 4: Turn-scoped `awaiting_subida_verdict` gate in `hearsay_gate.py` with structural dispatch-confirmation exemption** -- On a fresh human prompt to a root/coordinator session, set `awaiting_subida_verdict` on the existing slot; clear it only when `disarm()` records a verdict for a gate-armed report; and in `hearsay_handler`, refuse user-facing reply tools (`is_channel_reply_tool`) and `Stop` while `awaiting_subida_verdict` is set unless a dispatch occurred in the turn (`turn_dispatched`) and the outgoing reply is within a short confirmation length cap (`<= 280` chars).

## Decision Outcome

Chosen option: **Option 4: Turn-scoped `awaiting_subida_verdict` gate in `hearsay_gate.py` with structural dispatch-confirmation exemption**, because it satisfies `.agents/rules/enforcement-changes.md` and `specs/VISION.md` with zero new hooks and zero regex or keyword prose parsing (`judgment-non-delegable`, `human-readability-first`), while closing the gap where instructions alone failed to prevent unverified direct coordinator replies.

### Scope, Delivery, and Leakage Analysis

- **Governing specs and branch target**: Synchronize `specs/enforcement/evidence-contract.md` and `specs/README.md`. No `ENFORCEMENT-MAP.md` exists on `beta`. The PR targets `beta`.
- **Turn-scoped arming and clearing**:
  - On `UserPromptSubmit` with `_is_fresh_human_prompt(ctx)` for a root/coordinator session (empty canonical `agent_id` and not `_is_subagent_conversation(ctx)`), `hearsay_arm` sets `awaiting_subida_verdict = True` and `turn_dispatched = False` on the root slot.
  - On `PostToolUse` for `_DISPATCH_TOOLS` (`Agent`, `Task`, `invoke_subagent`) or `polecat_run_container` (direct or via `portal_codemode_execute`) with a non-failed response, `hearsay_arm` sets `turn_dispatched = True`.
  - On `_disarm_locked` for a gate-armed report (`entry is not None or was_pending`) when no pending `report_ids` remain, `awaiting_subida_verdict` and `turn_dispatched` clear to `False`. Out-of-band `--judged-file` calls do not clear `awaiting_subida_verdict`.
- **Client audience and delivery**:
  - _Duet, Telegram, Discord, and Claude Code channel tools_: `PreToolUse` on `is_channel_reply_tool(ctx.tool)` (`post_message`, `reply`, `update_message`, `edit_message`, `telegram_*`, `discord_*`, `AskUserQuestion`, and equivalents) refuses when `awaiting_subida_verdict` is True, unless `turn_dispatched` is True and `_extract_outgoing_text(tool_input).strip()` is `<= 280` chars.
  - _Interactive Claude Code `Stop`_: Blocks when `awaiting_subida_verdict` is True (excluding polecat worker containers with `POLECAT_TASK_ID` and subagent conversations), unless `turn_dispatched` is True and `last_assistant_message.strip()` is `<= 280` chars.
  - _`agy`_: `PreToolUse` refusals on channel reply tools enforce hard; `Stop` degrades to `ADVISE` per `lib/hooks/dispatch.py`.
  - _Subagents (including `ida-telegram:telegram-ida`)_: Exempt from `awaiting_subida_verdict` because their slot has a non-empty `agent_id` or `_is_subagent_conversation(ctx)` is True; they remain governed by their own brief-armed hearsay gate.
- **Clean user-facing prose**: User-facing replies do not require `verdict-<8hex>` hashes in message text (preserving MADR 0001); the gate verifies recorded verdict state on the slot.
- **Leakage (`data-boundaries`)**: Public MADR, hook messages, code, commits, and PR text exclude all internal task, note, and session IDs, private hosts, and user/project identifiers.

### Consequences

- Good, because root/coordinator agents on Duet, Claude Code, Telegram, Discord, and `agy` cannot send substantive replies to the user until a sub-ida verdict is recorded via `hearsay_verdict.py`.
- Good, because short dispatch confirmations after a real subagent or polecat dispatch pass immediately without blocking background workflows, and user-facing Markdown stays clean.
- Bad, because `<= 280` chars is a fixed transport-size cap (dispatch confirmations longer than 280 chars are refused), and `agy` `Stop` remains advisory per `lib/hooks/dispatch.py`.
