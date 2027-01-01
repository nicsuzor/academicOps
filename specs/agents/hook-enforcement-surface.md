---
title: Hook enforcement surface per client
status: ready
---

# Hook enforcement surface per client

A hook is a **delivery channel, never a verdict**: it injects context, routes events, and enforces structural impossibility or `HEARSAY_URL`-enabled external claim-checker refusals (`plugins/ida`, calling `POST ${HEARSAY_URL}/adjudicate` with optional `CF-Access-Client-Id`/`CF-Access-Client-Secret` headers and zero hook-side prose parsing) while qualitative judgment remains with agents and the external claim checker (see [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md) and [ADR 0027](../decisions/0027-ida-hooks-outbound-claim-check.md)). `plugins/ida` invokes native per-client hook scripts directly (`session_start.py`, `hydrate.py`, `hearsay_gate.py`) via `plugins/ida/manifest/hooks.claude.json`, `plugins/ida/manifest/hooks.agy.json`, and the adapters under `build/clients/` (`claude.py`, `agy.py`, `openclaw.py`), while tracing lives in standalone native plugins (`plugins/tracing_claude` and `plugins/tracing_agy`) with zero build processing.

Note: hook manifests are loaded strictly per client (`hooks.<client>.json`) with no cross-client inheritance, so `plugins/ida` omits `hooks.openclaw.json` and therefore ships zero OpenClaw hooks. Template manifests merged by `build/manifest.py` (such as `plugin.json`) still inherit `clients.openclaw` from `clients.claude` unless overridden.

## Canonical events: Claude Code vs Antigravity (`agy`)

| Event | Trigger | Claude Code | `agy` | Dispositions | Key notes |
| :- | :- | :- | :- | :- | :- |
| `SessionStart` | Session boot | Nested matcher | Flat list | `advise` (`additionalContext` / `ephemeralMessage`, `systemMessage`) | `plugins/ida/hooks/session_start.py` injects trimmed `plugins/ida/CORE.md` and env metadata, reporting unset `PKB_MCP_URL` or `HEARSAY_URL`; `plugins/tracing_claude` and `plugins/tracing_agy` report unset tracing env vars. |
| `UserPromptSubmit` | Pre-turn input | Nested matcher | `PreInvocation` | `advise`, `refuse` | `plugins/ida/hooks/hydrate.py` runs root-only prompt hydration (`1x/turn` on root user prompts, skipping subagents and continuations). On `agy`, `PreInvocation` fires on every LLM step (no turn-only hook) and lacks sender metadata. |
| `PreToolUse` | Before tool call | `matcher` regex | `matcher` | `refuse` (`deny`), `advise`, `updatedInput` (Claude) | `plugins/ida/hooks/hearsay_gate.py` enforces external claim-checker refusals on known outbound send tools when `HEARSAY_URL` is set (never hook-side prose parsing). `agy` wraps MCP calls in `call_mcp_tool`. No aOps hook returns `updatedInput`. |
| `PostToolUse` | After tool call | `matcher` regex | `matcher` | `advise` | Traced by `plugins/tracing_claude` (with output payload) and `plugins/tracing_agy` (without output payload). |
| `PostToolUseFailure` | Tool error | `matcher` | Unmapped (`PostToolUse.error`) | `advise` | Telemetry error capture in `plugins/tracing_claude`. |
| `PostToolBatch` | Parallel batch end | Flat list | None | `advise` | Cross-batch review prompts; Claude Code only. |
| `SubagentStart` | Child init | Flat list | None | `advise` | Subagent lifecycle span in `plugins/tracing_claude`. |
| `Stop` / `SubagentStop` | Turn / child stop | Flat list | `Stop` only | Claude `block` / `advise`; `agy` `block` (`decision: "continue"`) on `NO_TOOL_CALL`, else `{}` | `block` grants one extra turn (`stop_hook_active` / `continuationActive` anti-loop). `plugins/ida/hooks/hearsay_gate.py` runs root-only and skips duplicate `/adjudicate` when the current turn's transcript already records a clean 4-lens (`logic`, `hearsay`, `axioms`, `summary`) `verify_claims` with no subsequent tool call. `SubagentStop` reaches only the stopping child, never the parent. On `agy`, `Stop` also fires in subagents (isolated via `is_agy_subagent`), non-`NO_TOOL_CALL` exits suppress `block`, and non-`block` results emit `{}`. |
| `SessionEnd` | Session exit | Supported | None | Silent | Flushes telemetry in `plugins/tracing_claude`. |

Auxiliary Claude Code events (`PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `StopFailure`) are wired directly in `plugins/tracing_claude/hooks/hooks.json`.

## Dispositions and channel boundaries

1. **`refuse`**: denies execution outright (`permissionDecision: "deny"` / `decision: "deny"`) for structural impossibility or `plugins/ida` external claim-checker refusals when `HEARSAY_URL` is set (never hook-side prose parsing or mutable agent-name rules).
2. **`block`**: legal only on `Stop` and `SubagentStop`; emits `decision: "block"` on Claude Code and `decision: "continue"` on `agy` `Stop` (when `terminationReason == "NO_TOOL_CALL"`), guarded once per chain by `stop_hook_active` / `continuationActive`. Non-`block` results on `agy` `Stop` emit `{}` (dropping `advise` because `agy` rejects `injectSteps` on `Stop`).
3. **`advise`**: agent context (`additionalContext`, capped at 10,000 chars per hook on Claude Code with overflow spilled to a file and 2,000-char preview; `ephemeralMessage` silent in `agy` JSONL) versus terminal user notices (`systemMessage`).

## Verified client boundaries

- **`prompt` hooks (Claude Code)**: do not return `additionalContext` or `updatedInput`; `impossible` / `continueOnBlock` apply only to `prompt` hooks.
- **`agent` hooks (Claude Code)**: execute in `dontAsk` mode (commands requiring approval are denied unless allow-listed), carry a 50-turn cap and `{ ok, reason }` schema, run with a 60s timeout (30s on `UserPromptSubmit`, `Interrupt`, `PreModelSwitch`, `PostModelSwitch`), and return neither `additionalContext` nor `updatedInput`.
- **Hook `if` pre-filters**: `Tool(pattern)` syntax applies only to `Bash`, `PowerShell`, `Monitor`, `Read`, `Edit`, `Write`, `NotebookEdit`, `Grep`, and `Glob`; agent/message/MCP hook matchers accept bare tool names only (distinct from agent frontmatter `tools:`, where scoped `Agent(...)` allowlists are supported and enforced on Claude Code).
- **`http` hooks**: Claude Code requires a literal URL (`$VAR` / `${VAR}` interpolation works only in headers via `allowedEnvVars` and MCP URLs, not hook URLs; `claude plugin validate --strict` rejects templated URLs). `agy` rejects `type: "http"` hooks outright.
- **MCP and subagent limits**: Claude Code enforces a 16 MiB general MCP cap (versus 10,000 chars for hook `additionalContext`). `SubagentHandback` is `auto`-mode-only (3-denial cutoff) and absent from `SubagentStop.last_assistant_message`.
- **Environment scrubbing**: Claude Code scrubs credentials when `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` and strips `OTEL_*` variables from hook and stdio MCP subprocesses. When PKB, tracing, or `HEARSAY_URL` endpoints are unset, `SessionStart` reports what is off and hooks exit cleanly.
- **`CLAUDE_ENV_FILE` argv exposure (Claude Code)**: Claude Code inlines `CLAUDE_ENV_FILE` `export` lines into shell `-c` command-line `argv`, exposing values to `/proc/<pid>/cmdline`, process listings, and local transcripts. `SessionStart` hooks therefore never write literal secret values to `CLAUDE_ENV_FILE`; bot GitHub tokens are written to a mode-`0600` `hosts.yml` inside a mode-`0700` `GH_CONFIG_DIR`, with empty `AOPS_BOT_GH_TOKEN`/`GH_TOKEN`/`GITHUB_TOKEN` exports in `CLAUDE_ENV_FILE` and `GIT_CONFIG_COUNT` entries delegating GitHub HTTPS `git` auth to `gh auth git-credential`.
- **`agy` quirks**: runs hooks with `cwd` at the plugin root, omits `PLANNER_RESPONSE.thinking` hooks, and fires `PreInvocation` before `NewConversationLogHook` flushes `transcript.jsonl`.
- **Delivery is not adoption**: hook logs prove computation only; verify rendered transcript presence when testing injection, and verify live installed build contents against repository source.
