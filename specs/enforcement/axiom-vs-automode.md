---
title: Axiom vs auto-mode enforcement selection across Claude Code and agy
status: ready
---

# Axiom vs auto-mode enforcement selection across Claude Code and `agy`

Explains why portable `rules/*.md` files cannot completely replace Claude Code's out-of-band `autoMode` classifier, maps all 26 universal rules in `plugins/crew/rules/` to their enforcement surface, and defines the complementary defense-in-depth posture. For classifier admission criteria and deployment mechanics, see [auto-mode-classifier.md](auto-mode-classifier.md).

## Why `rules/*.md` cannot replace `autoMode`

1. **Prompt-injection isolation**: `rules/*.md` share the context window with untrusted files, web pages, and MCP outputs. Claude Code's `autoMode` inspects a stripped transcript (`{user messages + CLAUDE.md + bare tool calls/args}`, prose and prior tool outputs removed) out of band.
2. **Built-in `$defaults` stay active**: dropping `plugins/crew/manifest/auto-mode.json` leaves Claude Code's built-in classifier enabled, blocking routine knowledge-base writes, working-branch pushes, internal PR operations, and container launches unless `autoMode.environment` + `allow` (or `permissions.allow`) permit them.
3. **Client loading gap**: `build/clients/agy.py` flattens `plugins/crew/rules/**/*.md` directly into `rules/*.md`, which `agy` auto-loads. Claude Code plugins do not auto-load plugin `rules/`; they require syncing into `~/.claude/rules/` or hook injection (see [../agents/agent-definitions.md](../agents/agent-definitions.md)).

## Complementary layer design

- Keep deterministic `permissions.deny`/`allow`, agent definitions, and container sandboxes for hard structural boundaries.
- Keep user-configured `autoMode.environment` + `allow` rules (`plugins/crew/manifest/auto-mode.json`) plus `hard_deny` entries for irreversible external egress (such as outbound email sending).
- Keep portable `always_on` rules in `plugins/crew/rules/` synced to both clients, backed by independent review and server-side claim checks at task closure and user-facing reply boundaries.

## 26-rule enforcement matrix

Directory placement under `plugins/crew/rules/` reflects each rule's `autoMode` compilation tier (`allow/`, `environment/`, `soft_deny/`, `hard_deny/`):

| Rule | Tier directory | `autoMode` visibility / limit | Primary reinforcement |
| :- | :- | :- | :- |
| `exercise-authority` | `allow` | Unblocks routine authorized calls; cannot stop self-refusals | Rules + `allow` entries |
| `categorical-imperative` | `environment` | Cannot distinguish class-level vs one-off fixes | Rules + compliance review |
| `cite-sources` | `environment` | Blind to prose citations and relays | Rules + claim checks |
| `delay-decisions` | `environment` | Blind to timing | Rules |
| `durable-capture` | `environment` | Sees memory-dir writes; misses duplicates | Rules + KB server |
| `excellence` | `environment` | Blind to substantive quality | Rules + quality review |
| `explanations-not-reasons` | `environment` | Strips prose; high false-positive rate in classifier | Rules + claim checks |
| `full-observability` | `environment` | Blind to rationale and trace completeness | Rules + OTel |
| `glossaries` | `environment` | Blind to loose terminology | Rules + compliance review |
| `honest-epistemics` | `environment` | Strips tool outputs; blind to evidence | Rules + claim checks |
| `human-readability-first` | `environment` | Sees write args only; no prose check | Rules + review |
| `judgment-non-delegable` | `environment` | Sees write args only; misses subtle proxies | Rules + compliance review |
| `mcp-instructions` | `environment` | Cannot detect whether docs were read prior to use | Rules |
| `no-over-engineering` | `environment` | Weak on intent; misses bloat and needless wrappers | Rules + design review |
| `proportionate` | `environment` | Blind to risk and prose sizing | Rules + review |
| `reasons` | `environment` | Blind to reasoning warrants | Rules + claim checks |
| `single-source-of-truth` | `environment` | Misses doc/KB duplication | Rules + `scripts/check_refs.py` |
| `standard-you-walk-by` | `environment` | Blind to noticed incidental defects | Rules |
| `evidence-immutable` | `hard_deny` | Raw paths visible; indirect scripts can evade | Rules + read-only mounts |
| `closure` | `soft_deny` | Blind to silent authorization inference | Rules + compliance review |
| `costly-ops-approval` | `soft_deny` | Bulk args visible; misses scripts and schedules | Rules |
| `data-boundaries` | `soft_deny` | Sees egress args; blind to `Read` or nuanced prose | Rules + `hard_deny` + secret scan |
| `do-one-thing` | `soft_deny` | Misses subtle scope creep and unasked deletions | Rules + review |
| `fail-fast` | `soft_deny` | Spots `--no-verify` and error-swallowing shell patterns; misses silent fallbacks | Rules + fail-closed code |
| `halt-on-failure` | `soft_deny` | Spots bypass flags; misses swallowed errors | Rules + dispatcher checks |
| `no-random-search` | `soft_deny` | Sees broad shell sweeps (`find /`, `grep -r`) | Rules + `soft_deny` |

## Known limits

- Cloud and desktop sessions that ignore user or plugin `autoMode` configs leave built-in classifier behavior active.
- `bypassPermissions` skips `autoMode` entirely.
- `agy` lacks `SubagentStart`, `SubagentStop`, and `SubagentHandback` and downgrades `Stop` blocks to advice (see [../agents/hook-enforcement-surface.md](../agents/hook-enforcement-surface.md)).
