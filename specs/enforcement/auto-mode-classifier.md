---
id: auto-mode-classifier
title: Auto-Mode Classifier
type: spec
status: ready
depends_on: [enforcement]
tags: [enforcement, automode, classifier, judgment]
---

# Auto-Mode Classifier

Claude Code's auto mode runs a model-based classifier before every tool call over a **stripped transcript** (full user messages plus bare tool names and parameters, with no agent prose or prior tool outputs) against prose rules (`environment`, `allow`, `soft_deny`, `hard_deny`). It returns **allow** or **deny** (no "ask"), returning denials as tool results with a redirect reason. Because denials produce no retrievable compliance record and never gate merges or releases, the classifier is advisory session steering rather than a blocking compliance gate.

## Admission criteria and cost model

A rule belongs in the classifier only when **all** hold:

- **Judgment-requiring & per-action observable:** deterministic checks would be brittle, and the violation is visible in `{user messages + proposed tool call + parameters}` alone before execution.
- **Uncovered & recurring:** no cheaper mechanism already catches it, and recurrence (≥3 cited instances or explicit user direction) justifies the slot.
- **Survives the shared denial budget:** in headless runs, Claude Code **terminates the session after 3 consecutive or 20 total denials** across _all_ rules combined. Every rule must fire rarely and precisely and name a clear one-shot safer path in its denial reason.

## Rule form and deployment

- **Prose form:** state principle (citing its rule in [`plugins/ida/rules/`](../../plugins/ida/rules/)), observable cue, violation + safer path, and explicit carve-outs.
- **Authoritative ruleset:** rule bodies live under [`plugins/ida/rules/`](../../plugins/ida/rules/) in `environment/`, `allow/`, `soft_deny/`, `hard_deny/` (plus `none/` for rules excluded from the classifier; top-level `talking-to-the-user.md` sits outside the four classifier buckets and is excluded from `dist/ida-claude/rules/` by [`build/clients/claude.py`](../../build/clients/claude.py)), combined with infrastructure-only entries in [`plugins/ida/manifest/auto-mode.json`](../../plugins/ida/manifest/auto-mode.json) and compiled to `dist/<plugin>-claude/auto-mode.json` via [`build/clients/claude.py`](../../build/clients/claude.py) with `"$defaults"` first in every section.
- **Settings-scope delivery:** Claude Code reads `autoMode` only from user, managed, or `--settings` scope (never directly from plugins). Host, container, and cloud setups link the installed plugin's `auto-mode.json` into Claude Code's `managed-settings.d/` (via beta releases / `setup-ai-tools.sh`) so plugin updates propagate automatically. Verify active rules with `claude auto-mode config`.
- **Availability and trust boundaries:** tools that must never fail closed during classifier outages belong in deterministic `permissions.allow` individually rather than via whole-server MCP allowlist entries, because allowlisting an entire multiplexed MCP server in `permissions.allow` accepts every tool on that server deterministically by rule and bypasses classifier inspection (including destructive tools such as bulk permanent deletions; [ADR 0023](../decisions/0023-isolated-test-kb-and-bulk-delete-confirmation.md)). Keep multiplexed proxy servers and destructive tools off whole-server `permissions.allow` entries when classifier enforcement is required. Per-user trust-boundary context goes in local `autoMode.environment` drop-ins, never committed to public repos.
