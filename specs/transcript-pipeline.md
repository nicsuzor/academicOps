# Transcript Pipeline

Session-transcript generation and sync, implemented in `lib/py/transcripts/` and invoked via `python -m transcripts.runner`. Out of scope: Gemini (`a2a-serv`) logs and broader crew observability schemas.

## Pipeline stages

1. **Layer A (`adapters/`):** Ingests raw Claude Code and `agy` JSONL logs into a unified `NormalizedSession` model so upstream format changes stay isolated to one adapter. A session is reconstructed as trunk plus sidechains (never one file per session, or sidechains overwrite the parent's transcript). Unknown entry types are captured raw and logged rather than failing the parse; empty `thinking` blocks remain distinct from absent ones.
2. **Layer B (`domain/`):** Operates on `NormalizedSession` only -- stable `session_id`-derived slugs, semantic user-context classification (`has_user_context`), event-time timestamps (never filesystem `mtime`), content-fingerprinted skip cache (`$AOPS_SESSIONS/.transcripts_skip_cache.json`, 30-day expiry), PKB/PR correlation, subagent call-tree lineage (via `parentAgentId` and `toolUseId`, never `spawnDepth`; missing/orphaned/cyclic links recorded in `session.degraded`), per-step token/cost accounting, and error classification.
3. **Render & Sync:** Writes artifacts to `$AOPS_SESSIONS/transcripts/YYYY-MM/YYYYMMDD-HH-<project>-<slug>` and syncs to the sessions git repository unless `--no-sync` is passed. `AOPS_SESSIONS` has no default -- an unset variable exits non-zero.

## Output contract

Each processed session emits five tiers (tests assert these exist, not that no future per-subagent files or manifest may be added):

| Tier | Contract |
| - | - |
| `.md` | Index: frontmatter, insights, subagent call-tree index, and capped event table. |
| `.controller.md` | Controlling agent's decision flow, call tree, per-turn token/cost badges (omitted when usage is absent), and verbatim `[!ERROR_BLOCK]` callouts. |
| `.full.md` | Trunk plus every subagent conversation (subject to a character budget; truncated subagents named in place). Only tier claiming completeness. |
| `.html` | Standalone styled document with all interpolated text and attributes escaped after redaction. |
| `.json` | Machine-readable sidecar (frontmatter, trunk vs. total token/cost/event counts, insights, trunk-only `user_prompts`). |

## Privacy and redaction invariants

- **Single redaction chokepoint:** `runner.py` scrubs secrets at write time so new renderers inherit redaction automatically.
- **Redact before re-encoding:** Any renderer that transforms bytes matched by redaction patterns (HTML escaping, URL/base64/JSON encoding) must redact before re-encoding.
- **Verbatim Markdown:** Markdown tiers are never HTML-escaped -- escaping corrupts code blocks and makes the committed corpus invisible to post-hoc secret scanners. DOM sanitization belongs to the `.html` renderer.
