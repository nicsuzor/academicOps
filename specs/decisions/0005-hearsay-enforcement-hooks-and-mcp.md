---
status: proposed
date: 2026-12-13
decision-makers: the user
---

# Hearsay Enforcement Simplification with Hooks and `hearsay-mcp`

## Context and Problem Statement

Can Claude Code hooks or an external `hearsay-mcp` service simplify `crew`'s hearsay enforcement while preserving cross-client parity (`claude`, `Claude Duet`, `agy`, `openclaw`, and MCP-restricted workers), closed-record formal review, clean user-facing Markdown, and OpenTelemetry correlation? Or should the framework first measure `0001`, patch local Python faults, or test an instruction-only subtraction baseline?

### Shipped Baseline and Open Faults

- **Dedicated hearsay code (`3,965` lines)**: `plugins/crew/hooks/hearsay_gate.py` (`3,175`), `plugins/crew/hooks/hearsay_verdict.py` (`746`), and `plugins/crew/skills/premise-check/scripts/verdict.py` (`44`).
- **Slot/CLI plumbing (`~1,304` lines)**: `$TMPDIR/aops_hearsay/` slot state, file locks, IDs, and CLI code span `514` lines (`hearsay_gate.py:286-799`), `746` lines (`hearsay_verdict.py`), and `44` lines (`verdict.py`).
- **Routing and client unpacking (`~2,661` lines)**: The remaining lines in `hearsay_gate.py` handle envelope unpacking, `agy` transcript scanning (`:812-907`), `agent-<id>.meta.json` sidecar lookup (`:2202-2247, 2736-2754`), parent tracking, and tool gates.
- **Shared hook runtime and manifest (`2,459` lines)**: `plugins/crew/hooks/handlers.py` (`1,268`), `lib/hooks/dispatch.py` (`955`), and `plugins/crew/manifest/hooks.json` (`236`), plus `lib/hooks/claude_code_tracer.py` (`4,359`) and `lib/hooks/otel_headers_helper.py` (`146`) from `specs/decisions/0003-claude-code-native-otel-correlated-tracing.md`.
- **Instruction and hook messages (`324` lines)**: `hearsay.md` (`1`), `hearsay_armed.md` (`2`), `hearsay_blocked.md` (`2`), `honesty.md` (`1`), `premise-check/SKILL.md` (`67`), `premise-check/references/critique-guide.md` (`84`), and `argdown-toulmin/SKILL.md` (`167`).
- **Shipped `0001` contract**: Decision `0001-proven-hearsay-checks-on-handbacks.md` (`0001:5, 25, 31`) keeps the gate across `Claude Code`, `Claude Duet`, `Telegram`, and `agy`, enforces four formal dimensions, and adds structural `verdict-<8hex>` proof (`unproven_verdicts`) without new hooks.
- **Shipped `PR #3877` guards on live `origin/beta` (`8865e28e2`)**: PR `#3877` (`fac6229ec`) shipped stdin-only `--reason-file -` (`hearsay_gate.py:1086`, `hearsay_verdict.py:576-582`, `specs/enforcement/evidence-contract.md:32`) and `label_report` `(from <sender>)` labels (`hearsay_gate.py:1096-1101`).
- **PR `#3877` routing guards (`origin/beta` `8865e28e2`)**: PR `#3877` also shipped cross-agent `SendMessage` arming (`hearsay_gate.py:2897-2943`) and `_find_channel_match` deduplication (`hearsay_gate.py:2495-2615`).
- **Five open `origin/beta` faults**:
  - `Deadlock`: shell-less read-only subagents block when `verdict.py` (`Bash`) is unavailable.
  - `TMPDIR`: hook and shell calls split state directories when `AOPS_HEARSAY_DIR` is unset.
  - `Multi-Pair`: `unproven_verdicts` checks raw `verdict-<8hex>` token presence without pairing each report ID to its verdict in multi-report summaries.
  - `Escape`: unrecoverable slot or export preconditions lack fail-fast escape handling.
  - `Bash`: flagship coordinator sessions execute a `Bash` (`uv run`) turn on every verdict.

### Drivers and Prior Constraints

- **Motivating developments**: Expanded Claude Code hook types (`prompt`, `agent`, `http`, `mcp_tool`, and `if` filters) and an unverified external Rust `hearsay-mcp` prototype motivate re-evaluating the current Python gate.
- **Historical `ADR-0003` (`8f1851673`, PR `#3732`, `-6,200` lines)**: Distinct from `specs/decisions/0003-claude-code-native-otel-correlated-tracing.md`, `ADR-0003` retired programmatic Argdown syntax/reason parsing after trace audits showed `0%` substantive logical-defect catches (`87+` mechanical refusals, `0/21` confirmed true positives) and `21-27%` call-level churn (`36%` of multi-hop revision chains spent fighting bar/numbering syntax).
- **Qualitative review evidence (`ADR-0003`)**: By contrast, conceptual argumentation structure exposed `57%` (`8/14`) of argumentation true positives and independent qualitative review drove `71%` of confirmed true positives overall (`1/25` substantive multi-hop false positives).
- **Interim OTel-only reasons ruling (2026-12-06)**: After comparing a separate append-only store, a dedicated knowledge-base table, and OpenTelemetry spans, the user ruled `"for now"` to keep appealable verdict reasons solely in OTel `hearsay_verdict` spans because most reasons are rarely inspected, keeping task-completion claims and acceptance verdicts on task records.
- **Subtraction and measurement discipline**: `specs/VISION.md` Principles `1, 2, 5, 9` and `.agents/rules/enforcement-changes.md` require weighing subtraction and empirical baseline measurement before adding infrastructure.

### Executive Answer

- **Standalone `prompt`/`agent` hooks fail**: Option 3 cannot inject `additionalContext` for `verdict-<8hex>` proof or emit custom `hearsay_verdict` spans, delivers `SubagentStop` strictly to the stopping child, hits `auto`-mode `SubagentHandback` limits, aborts human turns on `UserPromptSubmit` `ok: false`, and leaves `agy` and `openclaw` uncovered.
- **`hearsay-mcp` routing trade-off**: Adopting `0`-LLM `hearsay-mcp` (Option 4) removes at most `~1,304` `$TMPDIR`/CLI lines unless routing moves to Rust (`4b`), where pure direct Claude `http`/`mcp_tool` hooks cannot read local `agent-<id>.meta.json` sidecars and face a three-way sidecar choice alongside `openclaw` and `agy` shims.
- **Conditional MCP prerequisites**: Across `Existing-MCP`, `Option 4`, and `Option 5`, MCP `Deadlock` relief and cross-surface parity depend conditionally on updating auto-mode allowlists, provisioning settings-scope permissions across cloud/Duet `autoMode`, and relaxing `headless-bare` worker exclusions.
- **Open user decision path**: Every option needs an unconditional Step 0 `openclaw` `Stop` override in `hooks.json`, followed by Step 1 (measure `0001`, Option 1 local fixes, Option 2 subtraction, `Existing-MCP (a)/(b)`, or build-gated Option `4a`/`4b`) and Step 2 (confirm `Option 5b` benchmark gating, the 2026-12-06 OTel-only ruling, and cross-surface correlation policy).

### Primary-Source Hook and MCP Capability Evaluation

#### Claude Code `prompt` and `agent` Hook Schemas

- **Event coverage**: `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, and `SubagentStop` support all five handler types (`command`, `http`, `mcp_tool`, `prompt`, `agent`), whereas `SubagentStart` excludes `prompt`/`agent`.
- **`SessionStart` restriction**: `SessionStart` supports only `command` and `mcp_tool`, skipping `mcp_tool` at initial launch or resume before MCP connects, so launch setup requires `command`.
- **`prompt` hooks**: Run a single-turn call on the background-functionality default model (Haiku / `ANTHROPIC_DEFAULT_HAIKU_MODEL` unless `model` overrides; distinct from `/fast` mode) with a `30s` default timeout over `$ARGUMENTS` JSON, returning `{ ok, reason, impossible? }` (`impossible` honored only on `Stop` and `SubagentStop`) and supporting `continueOnBlock: true` on `PreToolUse`.
- **`agent` hooks**: Run a multi-turn verifier subagent (`50`-turn cap) in `dontAsk` mode where working-directory reads, read-only Bash, and pre-approved `permissions.allow` rules (such as `Bash(npm test *)`) execute while unapproved actions are denied.
- **`agent` timeouts and returns**: `agent` hooks default to `60s` (`30s` per-event default on `UserPromptSubmit`, `Interrupt`, `PreModelSwitch`, and `PostModelSwitch`, overridable via `timeout`; only `UserPromptSubmit` accepts `prompt`/`agent`), return `{ ok, reason }` (ignoring `impossible`), lack `continueOnBlock` (continuing on `ok: false` by default), and have unverified session MCP inheritance.
- **Shared disqualifiers**: Neither `prompt` nor `agent` hooks can inject `hookSpecificOutput.additionalContext`, rewrite inputs via `updatedInput`, or emit custom `hearsay_verdict` OTel spans.

#### Pre-Dispatch `if` Filtering, `SubagentHandback`, and `UserPromptSubmit`

- **`if` argument pattern limits**: `Tool(pattern)` `if` filters work only on `Bash`, `PowerShell`, `Monitor`, `Read`, `Edit`, `Write`, `NotebookEdit`, `Grep`, and `Glob`; `Agent`, `SendMessage`, `SubagentHandback`, and `mcp__*` accept bare tool names only and still require handler-side input inspection.
- **`Bash(...)` pattern fallback**: `Bash(...)` `if` matching is best-effort and runs unfiltered when commands cannot split or multi-word patterns encounter `$()`, backticks, or `$VAR`.
- **Wildcard tracer blocks `command` `if` savings**: Because `plugins/crew/manifest/hooks.json:28-49` keeps `_run_claude_tracer` (`plugins/crew/hooks/handlers.py:1169-1185`) on `"matcher": "*"` `uv run ... dispatch.py` post-`0003`, adding an `if`-filtered `command` hook for hearsay saves zero `uv run` spawns on unrelated tools and double-spawns `uv run` on gated tools; `if` yields savings only once hearsay moves to `http`/`mcp_tool` under Options 4–5.
- **`SubagentHandback` scope**: Available from Claude Code `v2.1.271` only in `auto` mode with a `3`-denial cutoff and absent from `SubagentStop`'s `last_assistant_message`; non-`auto` Claude subagents omit `SubagentHandback` and return text directly in `PostToolUse(Agent)`.
- **`UserPromptSubmit` collision**: Fires on human prompts, background subagent reports (default under fork mode), and cross-session messages; `ok: false` from a `prompt`/`agent` hook aborts incoming human turns, whereas handler-side envelope filtering (`command` or `http`) skips human prompts with zero LLM calls.

#### Direct `http`, `mcp_tool`, and External Direct MCP Tools

- **Local sidecar blindness**: Direct Claude `type: "http"` and `type: "mcp_tool"` hooks emit only serialized event JSON (`session_id`, `prompt_id`, `agent_id`) and run no local script to read `~/.claude/.../subagents/agent-<child_id>.meta.json` (`hearsay_gate.py:2202-2247, 2736-2754`).
- **`type: "http"` capabilities and limits**: Support `additionalContext`, `permissionDecision`, and `updatedInput` over a dedicated webhook route (not MCP `params._meta`); `allowedHttpHookUrls` defaults to unset, and `sandbox.network.allowedDomains` must also allow each host when the Bash sandbox is active.
- **`http` hook tracing gap**: Claude Code docs document no `traceparent` header on `type: "http"` hook POSTs (enhanced telemetry beta documents `traceparent` on model calls and outbound HTTP MCP calls), affecting parent-span correlation under `specs/observability/observability.md:13-24` unless `session.id` suffices.
- **`type: "mcp_tool"` limits**: `onFailure: "block"` requires Claude Code `>= v2.1.328`, `#json-output` caps `additionalContext` at `10,000` chars per string before spilling to disk (`2,000`-char preview), and responses over `16 MiB` fail closed on `PreToolUse` (`v2.1.321` for `stdio`/HTTP) while yielding non-blocking errors on `UserPromptSubmit`, `PostToolUse`, and `Stop`.
- **Direct external MCP tools vs. Code Mode**: Agent-called `record_verdict` or `submit_handback` must be a direct top-level MCP tool on an external server (`plugins/crew/README.md:83`), not `portal_codemode_execute`, which passes `{code: ...}` (`hooks.json:78-93`), stays classifier-inspected (`specs/enforcement/auto-mode-classifier.md:27`), and relies on client `TOOL` spans (`specs/observability/observability.md:31`).

#### `autoMode`, Worker Exclusions, and OTel Correlation

- **Headless `autoMode` rules**: Under `specs/enforcement/auto-mode-classifier.md:20, 26-27`, headless `autoMode` stops after `3` consecutive or `20` total denials, reads `autoMode` strictly from user, managed, or `--settings` scope (never directly from plugins), and requires critical tools in deterministic `permissions.allow`.
- **Upstream `-p` nuance (outside PR #3907)**: Upstream `permission-modes.md` and `settings-reference` keep `-p` runs working past those thresholds unless `permissions.denyInsteadOfPrompting` is `true` (`20` consecutive refusals); `auto-mode-classifier.md:20` is flagged for separate cleanup outside this PR.
- **`traceparent` vs. `_meta` baggage**: `CLAUDE_CODE_PROPAGATE_TRACEPARENT=1` (`observability.md:14, 17, 23`) propagates W3C `traceparent` to Bash and outbound HTTP MCP calls rather than `session.id` or `agent.id`; `observability.md:30-32` forbids `session_id`/`_session` parameters in `tools/list` or `PreToolUse` injection (`:31`), relying instead on allowlisted `baggage` in `params._meta` or HTTP headers.
- **Unverified client `_meta` propagation**: Automatic `SEP-414` `params._meta.traceparent` on `mcp_tool` hooks is undocumented, and client `_meta` `session.id`/`agent.id` propagation on agent-called MCP tools remains unverified across `claude` `stdio`, `agy`, and `openclaw` (`aops.session.source = "none"` when missing per `observability.md:31`).
- **Post-call hook blind spot**: Because `PostToolUse` runs after server execution and span export and `agy` `PostToolUse` omits tool output (`lib/hooks/dispatch.py:481-490`, `:483`), local `PostToolUse` cannot correlate server spans or read server verdict IDs.
- **`stdio` env stripping**: Claude Code strips `OTEL_*` from spawned `stdio` MCP servers as well as hook and Bash subprocesses (`observability.md:17, 32`).
- **Endpoint split and timeouts**: Hooks and `hearsay_verdict.py` resolve `GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL` (`_parse_traceparent` at `hearsay_verdict.py:120-128, 172-220`), whereas MCP servers resolve `GENAI_ENGINE_ENDPOINT` then `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` (`observability.md:32`), requiring `.mcp.json` `env` or `GENAI_ENGINE_ENDPOINT` wiring alongside `<= 2s` export timeouts (`5s` flush / `2s` shutdown on native Claude OTel per `:37`) and fail-closed export (`:38`).

#### Shared Prerequisites for MCP Options

- **MCP Parity Prerequisites (all MCP options: `Existing-MCP`, `Option 4`, `Option 5`)**:
  - Update `plugins/crew/manifest/auto-mode.json:14`, which currently allowlists only `skills/premise-check/scripts/verdict.py` (omitting `record_verdict` and `submit_handback`).
  - Provision deterministic settings-scope `permissions.allow` and `managed-settings.d/` links, which remain unverified or unavailable on cloud-container and Duet `autoMode`.
  - Relax or exempt `plugins/crew/agents/headless-bare.agy.md:18` (invoked by `plugins/crew/agents/worker.claude.md:11, 15`), which permits only `"Use no other MCP server."` beyond `chrome-devtools`.
- **Stateful Server Contracts (`Existing-MCP (b)`, `Option 4`, `Option 5`)**:
  - Resolve server correlation by verifying `_meta` `session.id`+`agent.id` propagation, issuing hook slot/report capability tokens, or amending `specs/observability/observability.md:31`.
  - Support inline `judged_text` or server-side `task_id` lookup for remote `--judged-file` checks (`hearsay_verdict.py:399-400`) instead of client-local file paths.
  - Update `plugins/crew/skills/premise-check/SKILL.md:31` and `plugins/crew/hooks/messages/honesty.md:1` if optional `submit_handback` is added as a third handback channel.

#### Parent-Boundary Delivery and Prototype Status

- **Parent vs. child delivery**: `SubagentStop` injects `additionalContext` strictly into the stopping child (and is absent on `agy`), `agy` `PostToolUse` carries no tool output (`dispatch.py:483`), non-`auto` Claude subagents return directly in `PostToolUse(Agent)`, and `auto`-mode `SubagentHandback` gives `PostToolUse(Agent)` only a pointer stub (`hearsay_gate.py:2619-2697`) unless buffered handback state or `submit_handback` supplies the body.
- **`submit_handback` delivery rule**: Child-called `submit_handback` must store the handback and verdict on the server and inject them with minted `verdict-<8hex>` at the parent's `UserPromptSubmit`/`PreInvocation` boundary or parent MCP read, never blocking `REVISE`/`FAIL` inside the child's tool return (which would bypass parent override authority).
- **External `hearsay-mcp` draft spec**: Reported outside this repository as `49` uncompiled, untested Rust files (`14` modules) claiming prose-formatting tools, a sub-ms Rust Argdown syntax gate (`src/argdown.rs`), `0..N` LLM modules (`logic`, `hearsay`, `axioms`), `SEP-414` dual OTel export, and a SQLite WAL ledger (latency, picodollar token/cache cost, and sampled blind meta-judge scores).
- **Unverified prototype boundary**: Those file/module counts, `src/argdown.rs`, ledger behavior, and compiled schemas remain unverified inside this repository, while `submit_handback` is newly proposed by this MADR.
- **Two prototype design conflicts**: `src/argdown.rs` violates `specs/enforcement/evidence-contract.md`, `specs/VISION.md` Principle `5`, and `ADR-0003` (`8f1851673`); storing appealable verdict reasons in SQLite departs from the 2026-12-06 interim OTel-only ruling unless SQLite holds strictly ephemeral slot state and metrics or the user revisits that ruling.

### Governance and Cross-Client Surface Matrix

Per `.agents/rules/enforcement-changes.md` and `specs/VISION.md` Principles `1, 2, 5, 9`, candidate changes span three axes:

- **Trigger**: inter-agent handbacks, downward dispatches, peer envelopes, outbound channel-relay drafts, and explicit MCP calls (never human prompts).
- **Surface**: `0001:5, 25, 31` and `build/context.py` `CLIENTS` (`claude`, `Claude Duet` / headless `autoMode`, `agy`, `openclaw`, and MCP-restricted or isolated workers).
- **Scope**: closed-record formal validity and brief authorization under `specs/enforcement/evidence-contract.md`, excluding `axioms`, deliverable QA, and prose-style policing.

| Surface | Capabilities | Audience & Delivery | Manifest & Parity Limits |
| - | - | - | - |
| `claude` (1) | `command`, `http`, `mcp_tool`, `prompt`, `agent`, `if`; blocks `PreToolUse`, `Stop`, `SubagentStop`; `SessionStart` skips `mcp_tool` at launch | Coordinator and subagents via `additionalContext` or refusal (`SubagentStop` child-only) | `prompt`, `agent` lack `additionalContext` and OTel API; `http` lacks documented `traceparent`; direct `http`, `mcp_tool` miss local sidecars; `_meta` IDs unverified; `stdio` strips `OTEL_*` |
| `Claude Duet` & `-p` `autoMode` (2) | Classifier inspects stripped tool calls; reads user, managed, or `--settings` scope only; `3` consecutive or `20` total denials stop headless runs (see `-p` caveat) | Interactive Duet (`update_message`, `post_message` stay Markdown) and headless `autoMode` subagents | `auto-mode.json` allows only `verdict.py` (omits `record_verdict`, `submit_handback`); deterministic `permissions.allow`, `managed-settings.d` links missing or unverified on cloud/Duet |
| `agy` (3) | `command` only (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`); no `SubagentStart`, `SubagentStop`; `PostInvocation` unmapped | Agents via `ephemeralMessage` or `PreToolUse` deny; `Stop` advises only; `PostToolUse` omits output | No `prompt`, `agent`, `http`, or `mcp_tool`; `PostToolUse` misses MCP returns; async delivery needs `PreInvocation` or transcript shim |
| `openclaw` (4) | Consumes Claude-format `hooks.json` and `.mcp.json`; inherits `clients.claude` when `clients.openclaw` is omitted | Agent runtime consuming `.claude-plugin`, `hooks.json`, and `.mcp.json` | `hooks.json` `Stop` declares `mcp_tool` (Code Mode) without `clients.openclaw`; needs unconditional `command`-only override |
| MCP-restricted & isolated workers (5) | `headless-bare` permits read, web, and shell tools and forbids MCP beyond `chrome-devtools`; containers lack KB access | Read-only `agy` workers via `--agent`; container outputs checked out of band (`--judged-file`) | `headless-bare` blocks `record_verdict`, `submit_handback` until relaxed; remote `--judged-file` needs inline `judged_text` or `task_id` lookup |

Surface anchors:

- `(1)` `build/clients/claude.py`, `plugins/crew/hooks/hearsay_gate.py:2202-2247, 2736-2754`, `specs/observability/observability.md:13-24, 30-32`.
- `(2)` `0001:5, 25, 31`, `specs/enforcement/auto-mode-classifier.md:20, 26-27`, `plugins/crew/manifest/auto-mode.json:14`, upstream `permission-modes.md`.
- `(3)` `build/clients/agy.py`, `lib/hooks/dispatch.py:481-490, 483`, `plugins/crew/hooks/hearsay_gate.py:812-907`.
- `(4)` `build/clients/openclaw.py:37-38`, `build/manifest.py:54-59`, `plugins/crew/manifest/hooks.json:78-93`.
- `(5)` `plugins/crew/agents/worker.claude.md:11, 15`, `plugins/crew/agents/headless-bare.agy.md:18`, `plugins/crew/hooks/hearsay_verdict.py:399-400`.

#### Isolated Workers and User-Facing Channels

- **Isolated containers**: Workers without knowledge-base access write handbacks to task records for out-of-band review (`--judged-file`), keeping verification off the container filesystem.
- **User-facing channels**: `ida-telegram`, Duet widgets, chat, and Discord remain clean Markdown free of internal `verdict-<8hex>` hashes; `specs/enforcement/evidence-contract.md` enforces Telegram parity via an outbound relay gate that holds until `ida-telegram` disarms its check.

## Considered Options

### Baseline (`0001`): Measure `0001` Post-Ship Compliance

- Keeps the `3,965`-line Python gate and `0001` `unproven_verdicts` check on `beta` unchanged for a defined measurement window before altering architecture.
- Evaluates sufficiency from trace-store evidence: (a) `verdict-<8hex>` citation presence and `unproven_verdicts` clearance without `HEARSAY_OVERRIDE`, (b) share of `hearsay_verdict` spans recording substantive four-dimension reasons vs. trivial passes, (c) empirical frequency of the five open `beta` faults, (d) downstream deliverable-review catches on formally cleared handbacks, and (e) false-arming and gate-churn rates.

### Option 1: Local Python Point Fixes (No `if` Split)

- Retains `3,965` Python lines (`0` new MCP infrastructure) and cures `3/5` faults directly: `TMPDIR` (unified `AOPS_HEARSAY_DIR` resolution), `Multi-Pair` (paired `(report_id, verdict_id)` checks in `unproven_verdicts` scoped strictly to opaque `report-<8hex>` / `verdict-<8hex>` tokens or structured fields per `human-readability-first`), and `Escape` (fail-fast errors on unrecoverable slot/export faults).
- Leaves coordinator `Bash` verdict turns open, and resolves `Deadlock` (`4/5`) only by waiving downward brief holds, peer `SendMessage` holds (`hearsay_gate.py:2897-2943`), and `UserPromptSubmit` peer-envelope holds (`hearsay_gate.py:1626-1683, 2945-2967`) on shell-less read-only subagents (conflicting with `specs/enforcement/evidence-contract.md:18-19`), otherwise remaining `3/5`.
- Retains the single wildcard `"matcher": "*"` `PreToolUse`/`PostToolUse` `dispatch.py` entry (`hooks.json:28-49`) so `_run_claude_tracer` spans stay intact without double-spawning `uv run`.

### Option 2: Instruction-Only Subtraction Baseline

- Retires `hearsay_gate.py`, `hearsay_verdict.py`, and `verdict.py` (`-3,965` dedicated hearsay lines), and clears `verdict.py`/`verdict-<8hex>` instructions from `plugins/crew/skills/premise-check/SKILL.md:29, 36, 61, 64, 67` (preserving substantive evaluation dimensions at `:59-60`), `plugins/crew/hooks/messages/*`, and `plugins/crew/manifest/auto-mode.json:14`.
- Retains `premise-check` duties, downward brief authorization instructions, Telegram relay instructions, deliverable-boundary review, and session-level OTel correlation, while dropping per-turn procedural holds, hash binding, and structured `hearsay_verdict` spans (unless replaced by a non-blocking emitter).

### Option 3: Standalone Claude Code `prompt` / `agent` Boundary Hooks (Rejected)

- Replaces `hearsay_gate.py` with Claude `prompt`/`agent` hooks on `PreToolUse`, sync `PostToolUse(Agent)`, and `SubagentStop` (excluding `UserPromptSubmit`).
- Inviable as a standalone replacement: fails `additionalContext` injection, custom `hearsay_verdict` spans, parent-facing `SubagentStop` delivery, non-`auto` `SubagentHandback` coverage, `agy`, `openclaw`, async/peer envelopes, downward briefs, Telegram outbound gating, and unverified `dontAsk` session MCP inheritance.

### Existing-MCP Alternative: Thin Direct Verdict Tool on an Existing External Server (`0` LLM Modules)

- Exposes `record_verdict` (and optionally `submit_handback`) as a direct top-level MCP tool on an existing external server (`plugins/crew/README.md:83`, excluding Code Mode), subject to the MCP Parity Prerequisites.
- **Option `(a)`: Stateless declaration sink + local `PostToolUse` hook disarming & span emission**:
  - `record_verdict` acts strictly as a Bash-free declaration sink (excluding server-buffered `submit_handback` and server spans); local `PostToolUse` runs inside hook `$TMPDIR` and reads `tool_input` / `toolCall.args` (`lib/hooks/dispatch.py:481-490`, unaffected by `agy` omitting tool output at `:483`) to mint `verdict-<8hex>`, disarm the slot, and emit `hearsay_verdict` locally.
  - Deletes `215` CLI lines (`44` `verdict.py` + `171` at `hearsay_verdict.py:576-746`), retaining `~3,750` Python lines (`2,661` routing + `514` `$TMPDIR` slot state at `hearsay_gate.py:286-799` + `575` at `hearsay_verdict.py:1-575`, with `hearsay_gate.py:1921-1925, 1938` still calling `hearsay_verdict` for `hearsay_check` spans).
  - Cures `3/5*` directly (`Bash`, `TMPDIR`, conditional `Deadlock*`); because `PostToolUse` runs post-call and `_run_handler` converts exceptions to `warn(msg)` (`lib/hooks/dispatch.py:272-279`), `(a)` cannot fail-fast an already-completed MCP call, leaving `Multi-Pair` to Option 1's opaque-ID local pairing and `Escape` to post-call `$TMPDIR` retention + warning unless paired with Option 1 patches.
- **Option `(b)`: Stateful server slots + server-emitted spans (optional server-buffered `submit_handback`)**:
  - Moves `$TMPDIR/aops_hearsay/` slot state onto the existing MCP server, emits `hearsay_verdict` spans directly (`GENAI_ENGINE_ENDPOINT`), returns `verdict-<8hex>` and fail-fast errors in tool outputs, pairs opaque `(report_id, verdict_id)` fields, and optionally buffers child `submit_handback` for parent delivery, retiring up to `~1,304` lines (keeping `hearsay_verdict.py` span helpers only while `hearsay_gate.py:1921-1925, 1938` stays local).
  - Requires satisfying the Stateful Server Contracts (`_meta` or capability tokens or `observability.md:31`, remote `--judged-file` lookup, and third-channel doc updates for `submit_handback`).

### Option 4: Dedicated `hearsay-mcp` Stateful Ledger and Verdict Service (`0` LLM Modules)

- Deploys external `hearsay-mcp` (`0` LLM modules, `src/argdown.rs` disabled/removed) over stateless HTTP or `stdio`, curing `5/5*` faults subject to the MCP Parity Prerequisites and Stateful Server Contracts while trading `$TMPDIR` files for an unverified Rust/SQLite service.
- **Option `4(a)`: Thin `command` routing hooks + `hearsay-mcp` ledger**: Retains thin `command` hooks across `claude`, `agy`, and `openclaw` executing the `~2,661` local routing/sidecar/transcript lines and calling `hearsay-mcp` over HTTP, retiring `~1,304` `$TMPDIR`/CLI lines with zero `if` savings.
- **Option `4(b)`: Direct Claude `http`/`mcp_tool` hooks + server-migrated routing**:
  - Migrates routing into Rust alongside `openclaw`'s Claude-format `command` shim (`build/manifest.py:54-59`, `build/clients/openclaw.py:37-38`) and `agy`'s `transcript.jsonl` shim (`hearsay_gate.py:812-907`).
  - Because pure direct Claude `http` and `mcp_tool` hooks cannot read local `agent-<id>.meta.json` sidecars off disk, `4(b)` must pick one sidecar path:
    - **(i)** Retain a minimal local Claude `command` shim on `SubagentStart` / `SubagentHandback` alongside `if`-filtered `http`/`mcp_tool` hooks elsewhere (keeping wildcard `_run_claude_tracer` on `*` at `hooks.json:28-49`).
    - **(ii)** Co-locate `hearsay-mcp` with host `~/.claude` access (`stdio` or local mount).
    - **(iii)** Drop deterministic sidecar `toolUseId` disambiguation on parallel same-type subagents.
  - Retires up to `~3,965` Python lines while re-implementing `~2,661` routing lines in Rust.

### Option 5: `hearsay-mcp` as Boundary Formal Evaluator and Ledger (`fast`-Tier LLM)

- Extends Option `4(a)` or `4(b)` (inheriting their prerequisites and sidecar constraints) with KV-cached `fast`-tier `logic` and `hearsay` modules (`axioms` and prose-style tools excluded).
- **Option `5a`: Sender-Boundary Pre-Screen + Receiver Verdict**: Pre-screens outgoing handbacks (`PreToolUse(SendMessage)` / `submit_handback`) while the receiving agent keeps full formal checking, downward brief/Telegram checks, and `verdict-<8hex>` recording, adding sender LLM latency/cost without eliminating receiver verdict turns.
- **Option `5b`: Delegated Formal Gate at Parent Receiver Boundaries**:
  - Executes closed-record formal checking at parent-facing receiver boundaries (`PostToolUse(Agent)` sync/buffered, handler-side `UserPromptSubmit`/`PreInvocation` async/peer, and parent-boundary delivery for server-stored child `submit_handback`), never inside child-only `SubagentStop` or child-blocking `submit_handback` returns.
  - Eliminates receiver `PASS` `record_verdict` round-trips strictly for upward handbacks while keeping downward brief holds (`SubagentStart`, `SendMessage`, `UserPromptSubmit`, `PreInvocation`) and `ida-telegram` outbound relay holds active.
  - Propagates the delegating parent's ask and acceptance criteria to `hearsay-mcp`, and reserves strategic synthesis, deliverable QA, and formal override authority (`AMENDED`, `REVISE`, `FAIL`) to the receiving agent via a superseding `record_verdict` path carrying `revises.verdict_id` (`specs/observability/observability.md:24`), since `hearsay_verdict.py:432-438` rejects already-disarmed report IDs.

### Cross-Option Comparison Matrix

| Option | Net Code & Infra | Faults (5) | Cost & Latency | Client Parity | Ops Burden | Reversibility |
| - | - | - | - | - | - | - |
| Baseline (`0001`) | `3,965` Py; `0` infra | `0/5` open (`Deadlock`, `TMPDIR`, `Multi-Pair`, `Escape`, `Bash`) | `0` LLM; `uv run` verdict | Full Py (`openclaw` `Stop` leak) | Moderate (Py) | Defeasible (shipped) |
| Option 1 (Local Py) | `~3,965` Py; `0` infra | `3/5` direct; `4/5` if brief and peer holds waived | `0` LLM; `uv run` (no `if` split) | Full Py (`4/5` weakens brief & peer holds) | Moderate (Py) | Defeasible (git revert) |
| Option 2 (Subtract) | `-3,965` Py; doc & `autoMode` trim | `5/5` removed (retires gate & CLI) | `0` LLM; `0` verdict turns | Full (rules + OTel) | Lowest (drops verdict spans) | Defeasible (git revert) |
| Option 3 (`prompt`, `agent`) | `-3,965` Py; breaks `agy`, `openclaw` | Cures `Bash` & sync `Deadlock`; breaks wakes & pairing | Haiku (`30s` `prompt`; `60s` `agent`) | Fails `agy`, `openclaw`, async, peer | High (split, `dontAsk` MCP) | Inviable (fails specs) |
| Existing-MCP `(a)` | `-215` CLI Py (`~3,750` kept); ext. direct MCP | `3/5*` (`Bash`, `TMPDIR`, `Deadlock*`; Opt 1 for `Multi-Pair`; post-call warn on `Escape`) | `0` LLM; MCP sink + hook | Conditional* (MCP parity prereqs) | Low (sink + hook) | Defeasible (drop tool) |
| Existing-MCP `(b)` | Up to `-1,304` Py; ext. direct MCP | `5/5*` (server slots & spans; opt. handback) | `0` LLM; MCP replaces `uv` | Conditional* (MCP parity prereqs + server contracts) | Moderate (slots + corr.) | Defeasible (drop tools) |
| Option 4a (`0`-LLM `cmd`) | `-1,304` Py, `~2,661` kept, `+` Rust, SQLite | `5/5*` (server slots); no `Bash` | `0` LLM; `cmd` + HTTP MCP | Conditional* (MCP parity prereqs + server contracts) | High (Rust, SQLite, Py) | Higher (new service) |
| Option 4b (`0`-LLM direct) | Up to `-3,965` Py (`+` Rust routes, `agy` & `openclaw` shims, opt. sidecar) | `5/5*` (loses sidecar disambig. without shim or mount) | `0` LLM; `http`, `mcp_tool` (`if`) | Conditional* (sidecar trilemma, shims, prereqs, contracts) | Highest `0`-LLM (Rust routes) | Higher (new service) |
| Option 5a (Pre-screen) | Opt 4a or 4b `+` LLM | Same as Opt 4* (receiver disarms) | Sender `fast` LLM + recv check | Same as Opt 4* | Higher (svc + drift) | Defeasible (Opt 4 flag) |
| Option 5b (Formal gate) | Opt 4a or 4b `+` LLM | `5/5*`; drops upward `PASS` (briefs, Tel, overrides stay) | `fast` LLM + `<=2s` OTel | Conditional* (Opt 4* + parent bounds & ask) | Highest (svc + prompt) | Defeasible (Opt 4 flag) |

\* See **Shared Prerequisites for MCP Options** above (`MCP Parity Prerequisites` and `Stateful Server Contracts`).

## Decision Outcome

With `status: proposed` and `decision-makers: the user`, Option 3 is rejected as a standalone replacement, while the manifest fix, Step 1 baseline choice, and Step 2 policy questions remain open to the user:

- **Step 0: Unconditional Manifest Parity Fix (all options, including Baseline `0001` and Option 1)**: Add an explicit `command`-only `clients.openclaw` override for `Stop` in `plugins/crew/manifest/hooks.json:78-93` so `openclaw` stops inheriting `mcp_tool` via `build/manifest.py:55-56`.
- **Step 1: Immediate Baseline and Infrastructure Choice (decide now)**:
  - **Measure `0001` first**: collect empirical `verdict-<8hex>` compliance, substantive reason share, fault rate, downstream catches, and churn before adding infrastructure (`specs/VISION.md` Principle `2`).
  - **Option 1**: fix `TMPDIR`, opaque-ID `Multi-Pair`, and fail-fast `Escape` locally inside `3,965` Python lines (`4/5` only by waiving brief and peer holds on shell-less workers), leaving coordinator `Bash` verdict turns open.
  - **Option 2**: subtract the per-turn gate (`-3,965` lines plus doc/`autoMode` cleanup) in favor of instructions, deliverable review, and session OTel tracing.
  - **Existing-MCP Thin Tool (`(a)` vs. `(b)`)**: add direct top-level external MCP tool(s) (`record_verdict`, optionally `submit_handback`) without deploying a new Rust/SQLite service, trading `(a)`'s `-215` stateless sink (`~3,750` kept, post-call `warn(msg)` limit) against `(b)`'s server slots/spans and stateful server contracts.
  - **Option 4 (`4a` vs. `4b`)**: deploy `0`-LLM `hearsay-mcp` only after passing an **Option 4 Build and Contract Readiness Gate** (code pushed and verified, `cargo build`/`test` green, compiled tool schemas inspected, `src/argdown.rs` removed/disabled, and cross-client OTel tests passing).
- **Step 2: Conditional Server-LLM Scope, Storage, and Correlation Policy (decide later or set policy now)**:
  - **Option 5 (`5b` over `5a`)**: remain gated behind an **Option 5 LLM Trace-Precision Benchmark Gate** (post-Option 4) requiring `fast`-tier `logic` and `hearsay` checks (with parent ask/acceptance criteria) to match or beat `0001`/Option 1/Option 2 baselines on historical traces before live adjudication, paired with a `revises.verdict_id` override path.
  - **OTel-only reasons policy**: confirm keeping appealable verdict reasons solely in OTel `hearsay_verdict` spans (limiting any SQLite WAL to ephemeral slot state and latency/cost/meta-judge metrics per the 2026-12-06 interim ruling) or explicitly revisit that ruling.
  - **Cross-surface correlation policy**: confirm (a) whether `session.id` correlation suffices for Claude `type: "http"` hooks (no documented `traceparent`), and (b) which stateful-server correlation mechanism governs `Existing-MCP (b)`, Option 4, and Option 5 (`_meta` `session.id`+`agent.id` verification, hook capability tokens, or amending `specs/observability/observability.md:31`).

### Decision Prompt (Open for the User)

1. Confirm Step 0 (`command`-only `clients.openclaw` `Stop` override in `plugins/crew/manifest/hooks.json:78-93`).
2. Select Step 1: measure `0001` first, Option 1, Option 2, `Existing-MCP (a)` or `(b)`, or build-gated Option `4a` / `4b`.
3. Set or defer Step 2: `Option 5b` benchmark gating, the 2026-12-06 interim OTel-only storage policy, and the `_meta` / capability-token / `observability.md:31` correlation choice.

### Mandatory Guardrails (if Existing-MCP Tool, Option 4, or Option 5 is Chosen)

1. **Omit mechanical Argdown gating**: Disable or remove `src/argdown.rs` so no deterministic parser rejects Argdown prose or reasons (`specs/enforcement/evidence-contract.md`, `specs/VISION.md` Principle `5`, `ADR-0003`).
2. **Bound LLM evaluation scope**: Restrict Option 5 `fast`-tier modules strictly to closed-record formal validity and brief authorization, excluding `axioms`, prose style, and deliverable QA (`judgment-non-delegable`).
3. **Preserve OTel-only reasons and endpoint contracts**: Keep appealable verdict reasons solely in OTel `hearsay_verdict` spans unless the 2026-12-06 ruling is reopened, and wire `GENAI_ENGINE_ENDPOINT` / `.mcp.json` `env` with `<= 2s` export timeouts and fail-closed export (`specs/observability/observability.md:32, 37-38`).
4. **Satisfy parity prerequisites and parent boundaries**: Satisfy the **Shared Prerequisites for MCP Options**, keep downward brief and `ida-telegram` holds active, propagate parent ask/acceptance criteria, and support `revises.verdict_id` overrides under Option 5b.

### What Would Show This Decision Wrong

- **Empirical `0001` baseline suffices**: Trace audits show high `verdict-<8hex>` compliance, substantive four-dimension reasons, and negligible deadlock/churn, making new MCP or Rust infrastructure unnecessary.
- **Instruction-only baseline suffices**: Option 2 plus deliverable-boundary review maintains comparable formal defect catch rates without procedural gate churn.
- **MCP/cloud parity fails**: `_meta` propagation on direct MCP calls or cloud/Duet `autoMode` settings cannot be provisioned reliably, leaving MCP-based `Deadlock` relief incomplete across surfaces.
- **`fast`-tier gate degrades precision**: Historical trace benchmarks under Option 5b raise false-remand churn or miss formal defects caught by receiving agents.

### Consequences

- Good, because **Baseline (`0001`)** supplies empirical compliance and churn data before new infrastructure, while **Option 1** patches `TMPDIR`, opaque-ID `Multi-Pair`, and fail-fast `Escape` locally without new services or double-spawning `uv run`.
- Good, because **Option 2** removes `3,965` lines of procedural gate code and hook friction outright if instructions and deliverable review prove sufficient (`specs/VISION.md` Principles `1-2`).
- Good, because **Existing-MCP Thin Tool** eliminates `Bash` verdict turns and `$TMPDIR` splits on an existing external server without awaiting Option 4 or Option 5b gates.
- Good, because **Option 4** and **Option 5b** retire `~1,304` `$TMPDIR`/CLI lines (up to `~3,965` if `4b` migrates routing) and eliminate coordinator `Bash` turns (plus upward `PASS` turns under `5b`) once readiness, correlation, and precision gates pass.
- Bad, because **Baseline (`0001`)** leaves the five open `beta` faults unpatched during observation; **Option 1** retains `~3,965` Python lines, leaves `Bash` turns open, and trades `Deadlock` relief against brief/peer holds; and **Option 2** drops pre-dispatch holds and structured `hearsay_verdict` spans.
- Bad, because **Existing-MCP `(a)`** retains `~3,750` Python lines, omits `submit_handback`, cannot fail-fast post-call (`warn(msg)`), leaves `Multi-Pair` to Option 1, and shares the MCP parity prerequisites with `(b)`, Option 4, and Option 5.
- Bad, because **Existing-MCP `(b)`** and **Option 4** require satisfying the stateful server contracts, with **Option 4** adding an unverified Rust/SQLite service plus either `~2,661` local `command` lines (`4a`) or `4(b)`'s shims and sidecar trilemma.
- Bad, because **Option 5 (`5a`/`5b`)** adds per-turn `fast`-tier LLM latency, cost, and false-remand or prompt-drift risk atop Option 4, while leaving receiver overrides (`revises.verdict_id`), downward brief holds, and `ida-telegram` `record_verdict` duties on the agent.
