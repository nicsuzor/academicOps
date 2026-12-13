# Block User Replies Until a Sub-Ida Verdict Is Recorded

## Context and Problem Statement

Across Duet, Claude Code, Telegram, and `agy`, `plugins/crew/hooks/hearsay_gate.py` arms only on incoming subagent or peer reports and briefs, never on fresh human prompts. Instructions alone (`CORE.md`, `ida.md`) repeatedly failed to stop root coordinators from answering the user directly without delegating to a sub-ida or recording a verdict, prompting an explicit user mandate for a hook that blocks user replies until a sub-ida verdict is recorded while letting short dispatch confirmations through. How do we enforce this across all clients without adding new hooks or mechanical prose parsing?

## Considered Options

- **Option 1: Status quo (no change)** - Keep `hearsay_arm` ignoring fresh human prompts and rely on `CORE.md` and `ida.md`.
- **Option 2: Instructions-only clarification** - Sharpen `CORE.md`, `ida.md`, and `SessionStart` reminders with no hook change.
- **Option 3: Mechanical prose/intent classifier** - Parse outgoing replies with regex or keyword heuristics to distinguish dispatch confirmations from substantive answers.
- **Option 4: Turn-scoped `awaiting_subida_verdict` gate in `hearsay_gate.py` with structural confirmation exemption** - Arm `awaiting_subida_verdict` on eligible fresh human prompts, clear it on gate-armed `PASS`/`AMENDED`/`FAIL` verdicts, and block user replies until cleared unless an async dispatch occurred in the turn and the message body is within a short transport-size cap (`<= 280` chars).

## Decision Outcome

Chosen option: **Option 4: Turn-scoped `awaiting_subida_verdict` gate in `hearsay_gate.py` with structural confirmation exemption**, because it satisfies `.agents/rules/enforcement-changes.md` and `specs/VISION.md` (Principles 1, 5, 9: simple wins, agents judge / mechanisms deliver, nothing certifies itself) with zero new hooks and zero prose parsing (`judgment-non-delegable`, `human-readability-first`), while closing a documented instruction failure mode.

### Governance, Spec Reconciliation, and Mechanics

- **Classification & Scope (`.agents/rules/enforcement-changes.md`)**: `Rule` (procedural hook gate plus `CORE.md`/`ida.md` sync; no new axiom). Trigger: `UserPromptSubmit`, `PostToolUse`, `PreToolUse`, `Stop`. Surface: root/coordinator user-reply tools and `Stop` across Claude Code, Duet, Telegram, `agy`, and `openclaw` (inherited via `build/manifest.py`). Reconciles and supersedes MADR `0001` (`0001-proven-hearsay-checks-on-handbacks.md`) and `specs/enforcement/evidence-contract.md` where they previously left non-Telegram first-agent reply discipline to instructions and excluded `Stop` from gating.
- **Eligible Root Arming & Reset Order**: On `UserPromptSubmit` when `_is_fresh_human_prompt(ctx)` is True, unconditionally reset `turn_dispatched = False` and set `awaiting_subida_verdict = True` on the root slot (`agent_id=""`) **only** when: (1) not in a headless/container env (`AOPS_TASK_ID`, `POLECAT_TARGET_TASK`, `AOPS_POLECAT_CONTAINER`, `NONINTERACTIVE`, `CI`, `CLAUDE_CODE_NON_INTERACTIVE`), (2) empty `canon_agent` and `not _is_subagent_conversation(ctx)`, (3) `ctx.agent_type` is empty or `is_ida(ctx)` (excluding named non-`ida` agents such as `headless-bare`, `james`, `pauli`, `marsha`, `bayard`), and (4) prompt text is not an explicit `/pull` or `/dump` invocation. Unconditional reset on fresh human prompts prevents stale `turn_dispatched` from leaking across coalesced `<wake>` turns.
- **Async Dispatch & Verdict Clearing**:
  - `PostToolUse` (when `not _is_failed_tool_response` and `not raw.get("error")`) sets `turn_dispatched = True` only for async/background dispatches: `polecat_run_container` (direct or inside `portal_codemode_execute` JS `code`), `invoke_subagent`, or `Agent`/`Task` with `run_in_background=True`. Foreground `Agent`/`Task` calls wait for completion and arm the gate directly.
  - `_disarm_locked` (for gate-armed reports `entry is not None or was_pending` with no pending `report_ids` remaining) clears `awaiting_subida_verdict = False` and `turn_dispatched = False` on `PASS`, `AMENDED`, or `FAIL` (allowing halt reporting), while keeping `awaiting_subida_verdict = True` on `REVISE` so remanded work still requires re-verification. Out-of-band `--judged-file` calls do not clear `awaiting_subida_verdict`.
- **Channel Reply Gate, Telegram Parity, & `agy` Wrapping**:
  - Unwrap `agy` `call_mcp_tool` (`ToolName`, `Arguments`) in `hearsay_gate.py` so `is_channel_reply_tool` and dispatch detection apply uniformly. Cover `send_rich_message`, `send_message_draft`, `send_widget`, `send_photo`, `post_message`, `reply`, `update_message`, `AskUserQuestion`, and thread-creation tools while excluding passive/read/typing calls (`send_chat_action`, `list_*`, `get_*`, `read_*`).
  - On `PreToolUse` for `is_channel_reply_tool`, check the **session root slot** (`agent_id=""`) `awaiting_subida_verdict` regardless of whether the caller is root or a channel-delivery subagent (`ida-telegram:telegram-ida`), closing the Turn-1 Telegram bypass. Refuse unless `turn_dispatched` is True and the extracted message body (measured on body keys `text`, `message`, `content`, `body`, `caption`, `question`, `header`, `title` only, excluding metadata keys) is `<= 280` chars (configured in `tests/policy.toml` for tests).
  - On `Stop` (single-shot per chain via `is_continuation()`/`stop_hook_active`), block when root `awaiting_subida_verdict` is True (excluding headless/container envs and subagents) unless `turn_dispatched` is True and `ctx.raw.get("last_assistant_message", "").strip()` is `<= 280` chars. On `agy`, `Stop` degrades `Kind.BLOCK` to advisory `ephemeralMessage` per `lib/hooks/dispatch.py`, while `PreToolUse` on `call_mcp_tool` enforces hard.
- **Delivery, Placement, Leakage, & Falsification**:
  - _Placement_: `plugins/crew/hooks/hearsay_gate.py`, dedicated `plugins/crew/hooks/messages/reply_blocked.md` (avoiding `{report_id}`-assuming `hearsay_blocked.md`), `plugins/crew/CORE.md` & `plugins/crew/agents/ida.md` (aligning short dispatch-confirmation rule), `specs/enforcement/evidence-contract.md`, `specs/README.md`, `tests/policy.toml`, `tests/test_hearsay_gate.py`. Baked polecat images lag until rebuilt, which is harmless because headless containers are excluded.
  - _Leakage_: Public files, commits, and PR text exclude all internal IDs, private hosts, and user/project identifiers. User-facing replies stay free of `verdict-<8hex>` hashes.
  - _What Would Show This Decision Wrong_: Coordinators send unverified substantive answers in `<= 280` chars after an async dispatch, or valid short dispatch confirmations exceed `280` chars and get blocked.

### Consequences

- Good, because root coordinators on Duet, Claude Code, Telegram, `agy` (via `PreToolUse`), and `openclaw` cannot send substantive replies until a sub-ida verdict is recorded, while async dispatch confirmations pass and user-facing prose stays clean.
- Bad, because `<= 280` chars is a fixed transport-size cap, and `agy` `Stop` remains advisory per `lib/hooks/dispatch.py`.
