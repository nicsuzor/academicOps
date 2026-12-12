# Bind Verdict Proof to Inter-Agent Messages Without New Hooks

## Context and Problem Statement

Across Claude Code, Claude Duet, Telegram, and `agy`, the hearsay gate (`plugins/crew/hooks/hearsay_gate.py`) arms on incoming reports and briefs, and `plugins/crew/skills/premise-check/scripts/verdict.py` (wrapping `plugins/crew/hooks/hearsay_verdict.py`) disarms the slot after accepting any non-empty `--reason`. Currently, `plugins/crew/skills/premise-check/SKILL.md` explicitly permits one-line `--reason` notes on low-stakes passes, and `plugins/crew/hooks/messages/` (`hearsay.md`, `hearsay_armed.md`, `hearsay_blocked.md`, `honesty.md`) do not foreground the four required evaluation dimensions (Argdown block structure, logical integrity, internal consistency, and proportionate evidence sufficiency) or require proof on outgoing messages. As a result, agents clear the gate with trivial reasons and send outgoing inter-agent messages with nothing proving the check was performed. How do we ensure every inter-agent message moving up or down carries verifiable proof of a proportionate formal evaluation across all surfaces without adding new hooks or mechanical prose parsing?

## Considered Options

- **Option 1: Status quo (no change)** - Keep `SKILL.md` inviting one-line `--reason` notes and keep `hearsay_gate.py` disarming without tracking whether `verdict-<8hex>` appears on outgoing inter-agent messages.
- **Option 2: Instructions-only sharpening** - Remove the one-line `--reason` shortcut in `SKILL.md`, update `premise-check`, `argdown-toulmin`, and `hooks/messages/*` to require proportionate evaluation of all four dimensions and citation of `verdict-<8hex>` on every inter-agent relay and dispatch, with no gate change.
- **Option 3: Mechanical prose and Argdown parser** - Add regex, keyword, or line-count checks to `hearsay_verdict.py` and `hearsay_gate.py` to parse `--reason` or message prose.
- **Option 4: Instructions + structural `verdict-<8hex>` proof binding on inter-agent tools** - Combine Option 2's sharpened instructions across all four evaluation dimensions with a lightweight structural check in existing `hearsay_gate.py` (`PreToolUse`) that records minted `verdict-<8hex>` IDs on `disarm()` and requires each pending `verdict-<8hex>` to appear on an outgoing inter-agent tool call before clearing that specific ID.

## Decision Outcome

Chosen option: **Option 4: Instructions + structural `verdict-<8hex>` proof binding on inter-agent tools**, because it satisfies `.agents/rules/enforcement-changes.md` and `specs/VISION.md` with zero new hooks and zero mechanical prose parsing (`judgment-non-delegable`, `human-readability-first`), while closing the gap where instructions alone (`honesty.md`, `premise-check`) already named `verdict-...` yet agents omitted it on outgoing messages.

### Scope, Delivery, and Leakage Analysis

- **Governing specs and branch target**: Synchronize `specs/enforcement/evidence-contract.md` (the active hearsay and verdict-recorder spec) in the same PR, and register `specs/decisions/` in `specs/meta/doc-taxonomy.md` and `specs/README.md` so decision records have a documented home. This PR targets `beta` per `.github/workflows/auto-retarget-pr.yml` ("`dev` (or `beta` for beta release fixes)"), matching the active `beta` release line where `hearsay_gate.py` lives.
- **Four evaluation dimensions (instructions + JIT only)**: `premise-check/SKILL.md`, `argdown-toulmin/SKILL.md`, and `hooks/messages/{hearsay,hearsay_armed,hearsay_blocked,honesty}.md` require every verdict reason (scaled proportionately to claim complexity and importance) to evaluate: (1) Argdown block structure, (2) logical integrity, (3) internal consistency, and (4) proportionate evidence sufficiency.
- **Structural `verdict-<8hex>` binding (inter-agent tools only)**:
  - On `disarm()` for a gate-armed report (`entry is not None or was_pending`, excluding out-of-band `--judged-file` task checks), `hearsay_gate.py` appends the minted `verdict-<8hex>` to per-slot `unproven_verdicts`.
  - On `PreToolUse` for inter-agent communication and dispatch tools (`SubagentHandback`/`subagent_handback`, `SendMessage`/`send_message` excluding `_NON_REPORT_TEAMMATE_TYPES` protocol payloads, `_DISPATCH_TOOLS`, `message_coordinator`, `message_thread`), `hearsay_gate.py` refuses the call if any `verdict-<8hex>` in `unproven_verdicts` is absent from the outgoing text, and clears only the specific `verdict-<8hex>` IDs actually cited.
  - **User-facing channels and `Stop` excluded from structural ID injection**: Per `specs/enforcement/evidence-contract.md`, `human-readability-first`, and `data-boundaries`, user-facing channel replies (`ida-telegram`, Duet `update_message`/`post_message`, Discord) remain governed by `evidence-contract.md` (clean Markdown, Telegram draft sent unchanged) rather than forcing opaque hashes into human-visible prose. `Stop` is not structurally gated because `lib/hooks/dispatch.py` degrades `agy` `Stop` blocks to advice (`ephemeralMessage`) and `HookContext` does not carry `last_assistant_message`.
  - **Fresh human prompts & polecats**: Downward dispatches from a fresh human prompt have no armed `verdict-<8hex>` and proceed unblocked. Polecat `--judged-file` task checks remain out-of-band per `evidence-contract.md`, while coordinator relays of those findings carry the minted `verdict-<8hex>`.
- **Leakage (`data-boundaries`)**: `verdict-<8hex>` is an opaque hash prefix with no PII, private hosts, or PKB/session IDs. Public PRs and commits remain scrubbed of all internal IDs.

### Consequences

- Good, because every inter-agent handback, relay, and follow-on dispatch after a gate-armed check must carry its minted `verdict-<8hex>` proof across Claude Code, Duet, and `agy`, with zero new hooks.
- Good, because qualitative judgment of Argdown structure, logical integrity, internal consistency, and proportionate evidence sufficiency stays strictly with agents, never regexes, and user-facing Markdown stays clean.
- Bad, because `unproven_verdicts` relies on the shared gate state directory (interacting with any `TMPDIR` mismatch between hook and `verdict.py`), and `agy` `Stop` remains advisory per `lib/hooks/dispatch.py`.
