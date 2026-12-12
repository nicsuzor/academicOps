# Bind Verdict Proof to Outgoing Messages Without New Hooks

## Context and Problem Statement

Across Claude Code, Claude Duet, Telegram, and `agy`, the hearsay gate (`plugins/crew/hooks/hearsay_gate.py`) arms on incoming reports and briefs, and `verdict.py` disarms the slot after accepting a non-empty `--reason`. In practice, agents clear the gate with a one-line `--reason` and send outgoing messages (upward handbacks, downward dispatches, peer messages, and channel replies) with nothing on the message proving that the Argdown block was checked or that logical integrity, internal consistency, and proportionate evidence sufficiency were evaluated. How do we ensure every message moving up or down carries verifiable proof of a proportionate formal evaluation across all surfaces without adding new hooks or mechanical prose parsing?

## Considered Options

- **Option 1: Status quo (no change)** -- Keep current instructions (`SKILL.md` allowing one-line `--reason` notes) and current `hearsay_gate.py` (which disarms without tracking whether the minted `verdict-<8hex>` appears on the next outgoing message).
- **Option 2: Instructions-only sharpening** -- Update `premise-check`, `argdown-toulmin`, and hook messages (`hearsay.md`, `hearsay_armed.md`, `hearsay_blocked.md`, `honesty.md`) to require evaluating all four dimensions proportionately and citing `verdict-<8hex>` plus a check summary on every outgoing message, with no gate change.
- **Option 3: Mechanical prose and Argdown parser** -- Add regex/keyword/line-count checks to `hearsay_verdict.py` and `hearsay_gate.py` to verify `--reason` length, Argdown syntax, and prose phrases.
- **Option 4: Instructions + structural `verdict-<8hex>` proof binding in the existing gate** -- Combine sharpened instructions across all four evaluation dimensions with a lightweight structural check in the existing `hearsay_gate.py` (`PreToolUse` and `Stop`) that records minted `verdict-<8hex>` IDs on `disarm()` and requires those opaque IDs to appear on the next outgoing message, dispatch, or channel reply before clearing them.

## Decision Outcome

Chosen option: **Option 4: Instructions + structural `verdict-<8hex>` proof binding in the existing gate**, because it satisfies the enforcement pyramid (`specs/enforcement/enforcement.md`) with zero new hooks and zero mechanical prose parsing (`judgment-non-delegable`, `human-readability-first`), while closing the observed gap where instructions alone failed to ensure `verdict-<8hex>` proof appeared on outgoing messages.

### Scope, Delivery, and Leakage Analysis

- **Enforcement pyramid**: Uses `instructions` + `JIT injection` (`premise-check`, `argdown-toulmin`, `hooks/messages/*`) for the four qualitative evaluation dimensions (Argdown structure, logical integrity, internal consistency, proportionate evidence sufficiency) and `structural` (`friction`/`block` in existing `PreToolUse`/`Stop` of `hearsay_gate.py`) solely for opaque `verdict-<8hex>` ID presence--never parsing prose or `--reason` text.
- **Surfaces covered**:
  - _Upward_: `SubagentHandback`, `SendMessage`/`send_message`, `Stop` (`last_assistant_message` when present), and channel replies (`update_message`, `post_message`, Telegram/Discord tools).
  - _Downward_: `Agent`, `invoke_subagent`, `Task`, `SendMessage`/`send_message` when dispatching after checking an incoming brief or report.
  - _Out-of-band_: Task-record reports (`--judged-file`) remain checked out-of-band without arming interactive `unproven_verdicts`.
- **Leakage (`data-boundaries`)**: `verdict-<8hex>` is an opaque hash prefix; it contains no PII, private hosts, or PKB/session IDs. Public GitHub PRs/commits remain governed by `data-boundaries` (no internal IDs in PRs/commits), while agent-to-agent messages and direct user channels (Duet/Telegram) are inside the boundary.

### Consequences

- Good, because every outgoing handback, dispatch, and channel reply following a gate-armed check must carry its minted `verdict-<8hex>` proof across Claude Code, Duet, Telegram, and `agy`, with zero new hooks.
- Good, because qualitative judgment of Argdown structure, logical integrity, internal consistency, and proportionate evidence sufficiency stays strictly with agents, never regexes.
- Bad, because an agent that disarms a gate and then sends an unrelated outgoing message before its relay must still cite `verdict-<8hex>` (mitigated by clearing `unproven_verdicts` once cited and on fresh human `UserPromptSubmit` turns).
