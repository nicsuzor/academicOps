---
id: enforcement-evidence-contract
title: Evidence Contract and Claim Checks
type: spec
status: ready
decisions: [ADR-0003, ADR-0004, ADR-0005, ADR-0006]
tags: [enforcement, verification, evidence-contract, premise-check, hooks]
---

# Evidence Contract and Claim Checks

Every inter-agent message -- upward handbacks, downward briefs, and peer messages -- is checked once, as its sender tries to finish it, and the sender revises. Nothing is re-checked on receipt. The check is formal and closed-record, never parses format, and asks three things only: is the logic internally consistent, is each claim supported in proportionate detail, and is every part of the ask addressed (a carve-out with its reason counts). The rule is in [`premise-check`](../../plugins/crew/skills/premise-check/SKILL.md) and the readable Argdown handback form in [`argdown-toulmin`](../../plugins/crew/skills/argdown-toulmin/SKILL.md); this spec places the checks on each surface.

## Cross-surface evidence contract

- **Hearsay rule:** first-hand testimony stands; relays name their source; tools do not testify, so the agent that ran a tool ends the chain; accepted findings are not reopened.
- **Send back, never re-verify:** a receiver that finds a report does not hold up sends it back to its author, saying what is wrong. It never looks the facts up, opens the report's pointers, or asks another agent to.
- **Short briefs:** a dispatching agent carries a short summary of the user's request and authority boundary, and trusts subagents and workers to do their job.
- **Telegram sender:** on Telegram, only `ida-telegram:telegram-ida` calls Telegram tools, sending the user-facing agent's draft unchanged or returning its defects.
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repo or PKB (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).

## Claim checks at the sender

The claim-checking service's base URL comes from the `HEARSAY_URL` environment variable, with no default.

- **Claude Code, `ida` plugin ([`ida.py`](../../plugins/ida/hooks/ida.py)):** one command hook script. `UserPromptSubmit` keeps each prompt under its `prompt_id` unless an agent or a notification wrote it. `Stop` posts Ida's reply, with the prompt kept under the same `prompt_id` as `ask` (no exact match, no `ask`: the service reports the ask as not assessed), to `${HEARSAY_URL}/adjudicate` as `claims` (and `ask`). `SubagentStop` (outside auto mode) and `PreToolUse` on `SubagentHandback` post a sub-agent's report with no `ask`; the report opens by restating what it was asked. The service knows nothing about Claude Code: it answers with its plain result (`PASS`, `FAIL`; HTTP 503 with `UNAVAILABLE`), and the script builds Claude Code's reply. An empty message is never sent. Every failure (revisions included) goes back to the sender with the findings and the Argdown; Claude Code ends the turn after 8 consecutive blocks. The service gives up at 40 s, the script at 45 s and the hook at 55 s; unset `HEARSAY_URL`, unreachable, error status, unreadable reply or too slow: `Stop` and `SubagentStop` block and `SubagentHandback` is denied with the reason (disable the `ida` plugin to bypass).
- **Telegram `send_rich_message` ([`channel-core.ts`](../../plugins/ida-telegram/src/core/channel-core.ts)):** before the message is sent, the server posts `{ask, claims}` to `${HEARSAY_URL}/adjudicate` (using the service's `[routes.adjudicate]` provider default), where `ask` is the latest inbound prompt in full (not the 240-character turn log) and `claims` is the draft text. `PASS` or `AMENDED` sends; `REVISE` or `FAIL` returns the service's reply to the agent unsent; an HTTP error, timeout, or reply with no verdict fails the tool call and nothing is sent.
- **MCP `verify_claims`:** on clients without the `ida` hooks (`agy`, OpenClaw), the user-facing agent calls `verify_claims` with the user's verbatim prompt as `ask` before replying.
- **Startup:** `SessionStart` injects `plugins/crew/CORE.md` on interactive Ida and `crew`-role sessions (omitted for non-Ida agents and polecat workers per [startup core routing](../agents/startup-core-routing.md)).
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's prompt.
- **Container boundary:** isolated polecat workers have no PKB access and hand back via their final output written to the task record; the task's completion report is checked when it is released as `done`, not again by whoever reads it.
