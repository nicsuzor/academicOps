# Install academicOps

## Requirements

- A [supported surface](README.md#supported-surfaces): Claude Code (local host, GUI apps, or local crew containers), Claude Code cloud, Projects, Duet, or Antigravity (local CLI, GUI, or local crew containers)
- Node.js and `@argdown/cli` (`npm install -g @argdown/cli@2.0.0`; the version `package.json` pins) for Argdown argument gating
- Docker, only if you want polecat's containerised workers

## From the release channel

```bash
# 1. Register the PKB MCP server at user level (must be named `pkb` so Ida's `mcp__pkb__*` tool allowlist matches):
claude mcp add --transport http --scope user pkb <your PKB MCP endpoint>

# 2. Download the built plugins from the latest GitHub Release and unpack them:
mkdir -p ~/academicOps-release && cd ~/academicOps-release
gh release download --repo nicsuzor/academicOps --pattern '*-claude.tar.gz'
for archive in *-claude.tar.gz; do tar -xzf "$archive"; done

# 3. Copy crew's rules, because Claude Code doesn't load them from the plugin
#    (on your own machine; for the cloud, see below):
rm -rf ~/.claude/rules/aops/crew && mkdir -p ~/.claude/rules/aops/crew && cp ~/academicOps-release/crew-claude/rules/*.md ~/.claude/rules/aops/crew/

# 4. Start Claude Code with the plugins you want:
claude --plugin-dir ~/academicOps-release/ida-claude --plugin-dir ~/academicOps-release/crew-claude --plugin-dir ~/academicOps-release/tools-claude --agent ida:ida
```

In Claude Code cloud and Projects, put this in the environment's setup script instead:

```bash
curl -fsSL https://github.com/nicsuzor/academicOps/releases/latest/download/crew-claude.tar.gz | tar -xz -C /tmp && mkdir -p ~/.claude/rules/aops && rm -rf ~/.claude/rules/aops/crew && cp -r /tmp/crew-claude/rules ~/.claude/rules/aops/crew
```

Each release carries one archive per plugin and client: `<plugin>-claude.tar.gz` for Claude Code and `<plugin>-agy.tar.gz` for Antigravity. Source lives on `dev`; `main` carries only the built distribution that clients auto-update from. Use a release archive (or a local `make build`) to get a built plugin.

The `pkb` MCP server is installed at user level across all surfaces, never shipped inside a plugin:

- **Local Claude Code (CLI and Desktop Code tab)**: `claude mcp add --transport http --scope user pkb <PKB_MCP_URL>`. Must use `--scope user` (`~/.claude.json`), or project scope (`.mcp.json` via `--scope project`); `--scope local` was observed to register nothing. Registering `pkb` in `~/.claude.json` or `.mcp.json` with a resolved URL is also required for Claude Desktop's local Code tab: Desktop mounts `claude.ai` remote connectors under account-specific UUIDs (`mcp__<uuid>__*`) that `ida`'s `mcp__pkb__*` tool allowlist cannot match, whereas a user- or project-scoped `pkb` entry takes precedence over a `claude.ai` connector pointing at the same URL and exposes `mcp__pkb__*`.
- **Claude Code cloud, Projects and Duet**: A `claude.ai` account connector named `pkb` (note: surfaces that expose connectors only under account-specific UUIDs without `~/.claude.json` or `.mcp.json` cannot satisfy `ida`'s `mcp__pkb__*` allowlist).
- **Local crew containers (`claude` and `agy`)**: Configured by the container entrypoint with gateway service-token headers (`CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET`) or internal container-network URLs.
- **Antigravity (agy)**: Configured in user-level MCP settings (`~/.gemini/antigravity-cli/settings.json` or `~/.gemini/antigravity-cli/mcp/pkb.json`).

Plugins install with no `--config`: `ida-telegram` installs the same way as
`crew` and `tools`.

Nothing else has a default. Set the environment variables each plugin needs
before first use -- the per-surface list is in
[Environment variables by surface](#environment-variables-by-surface), and
each plugin's own `plugins/<dir>/README.md` documents its complete surface.

## Environment variables by surface

Hooks and MCP servers are separate processes: they read only the environment
the client is launched from (the shell, launchd, the container, or the cloud
environment's settings), never the agent's own shell. Set each variable there.
On local Claude Code, a plugin's settings can set these variables for that plugin's
hooks instead: `PKB_MCP_URL`, `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET`,
`GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL` in `crew`, and
`HEARSAY_URL` in `ida-hooks`. Set each in one place only. If the two hold
different values, neither is used and `SessionStart` names the variable
(`lib/hooks/dispatch.py` `apply_plugin_options`).
No value is given here; every one is the installer's choice.

**Surfaces.** _Laptop_ is Claude Code on the user's own machine (CLI, IDE extension, or the
desktop app's Code tab, on either a laptop or a Windows workstation). _Telegram_ is an interactive Ida session carrying the
`ida-telegram` channel. _Core (ida)_ is a persistent local crew container running the
framework with the user's directions. _Web_ is Claude Code cloud, including the
cloud threads of a Project; set its variables in the cloud environment. Duet has no column, because how
it passes variables to hooks is not documented. _agy_ is an interactive Antigravity session (CLI, GUI, or crew container). A core container that carries the
Telegram channel takes the Telegram column too. When PKB or tracing variables are unset, `SessionStart` reports what is off and the hooks exit cleanly.

**Cells.** _required_: the hook refuses, fails or loses its purpose on that
surface without it. _optional_: read if set; behaviour degrades or falls back
without it. _not set_: leave it unset on that surface.

**Live tracing is crew's.** The OTel tracing hooks and native header helper ship in the `crew` plugin
(`plugins/crew/hooks/handlers.py`, span pipeline
`lib/hooks/claude_code_tracer.py`, native header helper `lib/hooks/otel_headers_helper.py`, agy spans `plugins/crew/hooks/agy_tracer.py`).
Every interactive surface running `crew` is traced live, because it carries the user's
directions and the responses to them. Because Claude Code ignores OTel opt-in keys in project-level
`.claude` settings and strips `OTEL_*` from hook and Bash subprocesses, native Claude Code
OTel (`otelHeadersHelper` + `CLAUDE_CODE_ENABLE_TELEMETRY`) is injected via managed settings,
launchd (`scripts/macos-launchd/launchd-env.sh`), container env, or CI settings (`scripts/ci_otel_hooks.py`),
while hook and verdict tracing reads only `GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL`.
The tracer behaves the same on every surface: a missing endpoint or a failed export warns, unless
`AOPS_TELEMETRY_FAILURE_MODE=block` is set, in which case `SessionStart`
refuses (`lib/hooks/claude_code_tracer.py`, `get_telemetry_failure_mode`).

**Polecat containers have no column.** A polecat is a headless, totally
disposable worker container with strictly limited permissions: its image bakes
one read-only framework plugin build (excluding channel-only plugins such as
`ida-telegram`) that only crew containers load, the launcher injects a fixed worker-scoped environment allowlist, it
mounts no host or interactive-container directories (such as `scratch`
folders), and it receives its instructions as its prompt. Nothing written inside
the container persists on exit except what is pushed to GitHub, saved through
authorized PKB updates (when the launcher profile grants PKB access), or captured
in the launcher's run record alongside the batch-uploaded session log.

### Tracing (crew)

Hook tracing needs both `GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL`. With either unset it is off, and `SessionStart` names what is missing. `OTEL_*` variables configure only native Claude Code OTel, never the hooks.

| Variable & source | Laptop | Telegram | Core (ida) | Web | agy |
| - | - | - | - | - | - |
| `GENAI_ENGINE_TRACE_ENDPOINT` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `discover_config`) -- hook tracing: full OTLP traces URL, used exactly as given (for example `https://collector.example.com/v1/traces`) | optional | required | required | required | optional |
| `GENAI_ENGINE_TRACE_PROTOCOL` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `discover_config`) -- hook tracing: `http/protobuf` or `grpc` | optional | required | required | required | optional |
| `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_PROTOCOL` ([`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py)) -- native Claude Code OTel only: collector base URL (no `/v1/traces`) and protocol | optional | optional | optional | optional | not set |
| `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` ([`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py) `build_headers`; [`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py)) -- Cloudflare Access pair for OTLP and PKB (both or neither) | required | required | required | optional | required |
| `CLAUDE_CODE_ENABLE_TELEMETRY`, `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA`, `OTEL_TRACES_EXPORTER`, `OTEL_LOGS_EXPORTER`, `OTEL_METRICS_EXPORTER` (Claude Code env; [`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py)) -- native OTel opt-in and exporters | optional | optional | optional | optional | not set |
| `CLAUDE_CODE_PROPAGATE_TRACEPARENT`, `CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH`, `OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT` (Claude Code env; [`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py)) -- trace context, 512 KiB caps, plus content logging below. In a cloud session without native span export the hooks ignore `TRACEPARENT`, which there belongs to the platform | optional | optional | optional | optional | not set |
| `OTEL_RESOURCE_ATTRIBUTES`, `OTEL_RESOURCE_INCLUDE_HOST` (Claude Code env; [`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py)) -- resource attrs, plus metrics, interval, and timeout vars below | optional | optional | optional | optional | not set |
| `AOPS_TELEMETRY_FAILURE_MODE` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `main`; [`handlers.py`](plugins/crew/hooks/handlers.py) `session_start`) -- `block` or `warn` | optional | optional | optional | optional | optional |
| `AOPS_HOOK_EMIT_LLM_SPANS` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py), LLM span dedup) -- `1` forces hook `LLM` spans (required outside CI if `OTEL_TRACES_EXPORTER=none` with beta enabled) | optional | optional | optional | optional | not set |
| `OTEL_SERVICE_NAME` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `_build_and_export_spans`) -- leave unset globally so native Claude Code keeps its own service name | optional | optional | optional | optional | optional |
| `PHOENIX_PROJECT_NAME` ([`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py) `build_headers`) -- `openinference-project-name` header and resource attr; default `academicOps` | optional | optional | optional | optional | optional |
| `ENABLE_BETA_TRACING_DETAILED`, `BETA_TRACING_ENDPOINT` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `_native_claude_span_tracing_active`; [`handlers.py`](plugins/crew/hooks/handlers.py)) -- detailed beta-tracing gate (`ENABLE_BETA_TRACING_DETAILED` truthy paired with non-blank `BETA_TRACING_ENDPOINT` triggers hook `LLM` dedup on non-`agy` surfaces with `CLAUDE_CODE_ENABLE_TELEMETRY=1` when `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA` is unset; primary dedup uses `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`, `OTEL_EXPORTER_OTLP_ENDPOINT` set, and `OTEL_TRACES_EXPORTER` not `none`; `BETA_TRACING_ENDPOINT` shown in `SessionStart`) | optional | optional | optional | optional | not set |
| `OTEL_SPAN_ATTRIBUTE_VALUE_LENGTH_LIMIT` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `_MAX_ATTR_BYTES`) | optional | optional | optional | optional | optional |
| `HTTPS_PROXY`, `ALL_PROXY`, `REQUESTS_CA_BUNDLE`, `CURL_CA_BUNDLE`, `SSL_CERT_FILE`, `OTEL_EXPORTER_OTLP_CERTIFICATE`, `OTEL_EXPORTER_OTLP_TRACES_CERTIFICATE` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `_proxy_http_kwargs`) -- proxy and CA | optional | optional | optional | optional | optional |
| `AOPS_TRACER_STATE_DIR` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `_tracer_state_dir`) -- per-session tracer state | optional | optional | optional | optional | optional |
| `AOPS_AGENT_NAME` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `resolve_agent_name`) -- agent name when the payload has none | optional | optional | optional | optional | optional |
| `AOPS_TASK_ID` ([`claude_code_tracer.py`](lib/hooks/claude_code_tracer.py) `discover_config`) -- task id on spans | not set | not set | optional | not set | not set |
| `ANTIGRAVITY_APP_DATA_DIR` ([`token_extractor.py`](plugins/crew/hooks/token_extractor.py)) -- where agy token counts are read from | not set | not set | optional | not set | optional |

Native Claude Code OTel profile variables (optional on Claude Code surfaces, not set on `agy`; built by [`otel_headers_helper.py`](lib/hooks/otel_headers_helper.py) `build_claude_native_otel_env` -- see [`specs/observability/observability.md`](specs/observability/observability.md#native-claude-code-otel-otelheadershelper-and-hook-tracing) for their exact `1`/`true`/ms defaults):

- **Content logging:** `OTEL_LOG_USER_PROMPTS`, `OTEL_LOG_ASSISTANT_RESPONSES`, `OTEL_LOG_TOOL_DETAILS`, `OTEL_LOG_TOOL_CONTENT`, `OTEL_LOG_RAW_API_BODIES`, `OTEL_LOG_MANAGED_SETTINGS`
- **Metrics inclusion:** `OTEL_METRICS_INCLUDE_SESSION_ID`, `OTEL_METRICS_INCLUDE_VERSION`, `OTEL_METRICS_INCLUDE_ACCOUNT_UUID`, `OTEL_METRICS_INCLUDE_ENTRYPOINT`, `OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES`, `OTEL_METRICS_INCLUDE_REPOSITORY`
- **Export intervals and timeouts:** `OTEL_TRACES_EXPORT_INTERVAL`, `OTEL_LOGS_EXPORT_INTERVAL`, `OTEL_METRIC_EXPORT_INTERVAL`, `CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS`, `CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS`

Point managed settings (`managed-settings.json` or `managed-settings.d/*.json`) at the `crew` plugin's bundled `otel_headers_helper.py` (for example under `~/.claude/plugins/cache/<marketplace>/crew/<version>/hooks/otel_headers_helper.py`):

```json
{ "otelHeadersHelper": "<crew-plugin-dir>/hooks/otel_headers_helper.py" }
```

**Verify tracing setup.** Run the helper from the client's launch environment and check `SessionStart` output:

```bash
"<crew-plugin-dir>/hooks/otel_headers_helper.py"
# Expect non-empty JSON headers, e.g. {"openinference-project-name": "academicOps", ...}
# In a new session, confirm the SessionStart header shows `tracing: <collector-url>` (not `tracing: unconfigured`)
```

### PKB, sessions and credentials (crew)

| Variable | Read at | Laptop | Telegram | Core (ida) | Web | agy |
| - | - | - | - | - | - | - |
| `PKB_MCP_URL` -- PKB MCP endpoint for prompt grounding; unset turns grounding off. | `plugins/crew/hooks/handlers.py` `_format_session_metadata`, `_run_pkb_search` | for grounding | for grounding | for grounding | for grounding | for grounding |
| `PKB_MCP_TOOL_PREFIX` | `plugins/crew/hooks/handlers.py` `_post_mcp_search` | optional | optional | optional | optional | optional |
| `AOPS_SESSIONS` -- sessions directory; `polecat.yaml` read from it | `lib/hooks/claude_code_tracer.py` `_load_polecat_config`; `plugins/crew/hooks/handlers.py` `_BASIC_VARS` | optional | optional | optional | optional | optional |
| `POLECAT_HOME` -- worktree root exported by the macOS launchd environment; no hook reads it | `scripts/macos-launchd/launchd-env.sh` | optional | optional | optional | optional | not set |
| `AOPS_BOT_GH_TOKEN` -- written at `SessionStart` to a mode-`0600` `hosts.yml` inside a mode-`0700` `GH_CONFIG_DIR` (never into `CLAUDE_ENV_FILE`); `CLAUDE_ENV_FILE` exports empty `AOPS_BOT_GH_TOKEN`, `GH_TOKEN`, and `GITHUB_TOKEN` to shadow inherited tokens and configures `git` via `GIT_CONFIG_COUNT` to delegate GitHub HTTPS auth to `gh auth git-credential`; redacted from spans | `plugins/crew/hooks/handlers.py` `_isolate_credentials`; `lib/hooks/claude_code_tracer.py` (redaction) | optional | optional | optional | optional | optional |
| `AOPS_GIT_CONFIG_GLOBAL` -- becomes session-scoped `GIT_CONFIG_GLOBAL` | `plugins/crew/hooks/handlers.py` `_isolate_credentials` | optional | optional | optional | optional | not set |
| `AOPS_SURFACE` -- overrides the detected surface, which picks the session-id variable PKB search requests carry | `plugins/crew/hooks/handlers.py` `_resolve_surface` | optional | optional | optional | optional | optional |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` -- baked-image metadata | `plugins/crew/hooks/handlers.py` `_resolve_plugin_version`, `session_start` | not set | not set | optional | not set | not set |
| `AOPS_SESSION_POINTER_DIR` | `plugins/crew/hooks/handlers.py` `_session_pointer_dir` | optional | optional | optional | optional | optional |
| `AOPS_HOOK_LOG_PATH` -- hook fire log | `lib/hooks/dispatch.py` `_log_fire` | optional | optional | optional | optional | optional |
| `AOPS_SESSION_ID` -- written by `SessionStart` into `CLAUDE_ENV_FILE` | `plugins/crew/hooks/handlers.py` `_export_session_id`; read by `lib/hooks/claude_code_tracer.py` `resolve_session_id` | not set | not set | not set | not set | not set |

### Outbound claim-check hooks (ida-hooks)

| Variable | Read at | Laptop | Telegram | Core (ida) | Web | agy |
| - | - | - | - | - | - | - |
| `HEARSAY_URL` -- base URL of the claim-checking service; read by optional `ida-hooks` (`ida` and `ida-telegram` do not read it; `SessionStart` warns when unset) | `plugins/ida-hooks/hooks/handlers.py` `_hearsay_url` | required when `ida-hooks` enabled | required when `ida-hooks` enabled | required when `ida-hooks` enabled | required when `ida-hooks` enabled | required when `ida-hooks` enabled |

### Telegram channel (ida-telegram)

Read by `plugins/ida-telegram/src/config.ts` `loadConfig` (from the process
environment, then `$STATE_DIR/.env`) unless noted. Every other surface: not set.

| Variable | Read at | Telegram |
| - | - | - |
| `TELEGRAM_BOT_TOKEN` | `loadConfig`; `server.ts` starts the bot only when set | required |
| `MINI_APP_URL`, else `IDA_WEB_URL` -- the Mini App's public URL; `loadConfig` throws without it | `loadConfig` | required |
| `IDA_TELEGRAM_ROLE` -- `primary` on the one instance that polls | `loadConfig`; `plugins/ida-telegram/src/role.ts` `checkRole` | required |
| `ALLOWED_USER_IDS`, else `TELEGRAM_ALLOW_FROM` | `loadConfig` | required |
| `STATE_DIR` | `loadConfig` | optional |
| `CF_ACCESS_TEAM_DOMAIN` (or `CF_ACCESS_TEAM_NAME`), `CF_ACCESS_AUD`, `CF_ACCESS_ALLOWED_EMAILS`, `CF_ACCESS_CERTS_URL`, `CF_ACCESS_KEYS` (or `CF_ACCESS_PUBKEY`) -- Mini App access check | `loadConfig` | optional |
| `IDA_BRIDGE_TOKEN`, else `BRIDGE_TOKEN` | `loadConfig` | optional |
| `VOICE_REPLIES`, `VOICE_TRANSCRIBE_CMD`, `VOICE_SPEAK_CMD` | `loadConfig` | optional |
| `GEMINI_API_KEY`, `GEMINI_TTS_VOICE` -- Gemini voice replies | `plugins/ida-telegram/scripts/speak-gemini.py` | optional |
| `TELEGRAM_API_BASE_URL`, `MAX_CHAT_CHARS`, `PORT`, `IDA_NAME` (or `INSTANCE_NAME`, `INSTANCE_ID`), `TELEGRAM_BOT_COMMANDS`, `TELEGRAM_AUTO_INTERRUPT`, `GITHUB_TOKEN` | `loadConfig` | optional |

### Other plugins

| Variable | Read at | Laptop | Telegram | Core (ida) | Web | agy |
| - | - | - | - | - | - | - |
| `ACA_DATA` -- user data root (signature image for `pdf`) | `plugins/tools/skills/pdf/scripts/generate_pdf.py` | optional | optional | optional | optional | optional |
| `COPE_EVALUATOR_OTEL_TRACE_PATH` -- the rule evaluator's OTel file; the evaluator is not wired | `lib/hooks/dispatch.py` `_get_evaluator_otel_trace` | not set | not set | not set | not set | not set |

The client sets these itself; never set them by hand: `CLAUDE_PLUGIN_ROOT`,
`AGY_PLUGIN_ROOT`, `CLAUDE_ENV_FILE`, `CLAUDE_PROJECT_DIR`,
`CLAUDE_CODE_SESSION_ID`, `ANTIGRAVITY_CONVERSATION_ID`,
`CLAUDE_CODE_IS_COWORK`, `CLAUDE_CODE_ENTRYPOINT`, and the `GITHUB_*` run
variables.

## Prompt hydration credentials

The `crew` plugin's `UserPromptSubmit` hook searches the PKB at `PKB_MCP_URL`
with every prompt. The hook is a separate process: it cannot use the OAuth
token the client holds for its own `pkb` connection, so it needs its own
credential in the environment the client is launched from (the container or
launchd environment, not the agent's shell).

The hook, the tracer and the rest of the runtime read one Cloudflare Access
service-token pair, named after the HTTP headers it becomes:

- `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` -- sent as
  `CF-Access-Client-Id` and `CF-Access-Client-Secret` on PKB/MCP calls and on
  OTLP trace export. The launching context (interactive shell, core
  container, launchd, CI) decides which stored service token fills the pair;
  least privilege is the launcher's job (for example, a worker container gets
  a token without polecat dispatch access). Nothing reads the token from
  `OTEL_EXPORTER_OTLP_HEADERS`, which every OTel SDK in the process tree would
  pick up.

**Check it is working.** A grounded turn carries
`<academicOps PKB search results>` in its hook context, with a
`No match in the PKB for: ...` line for each part of the prompt that found
nothing. A failing one carries
`aops hooks: handler 'hydrate' failed with ...`. The MCP client reports
an HTTP 401 as `MCPError(-32603, 'Server returned an error response')`; seen
on every prompt, that means the hook has no valid credential.

**Find the cause.** From where the client runs, send a stateless MCP `server/discover`
request with the headers the hook would send (add `-H` for each), and read the
status:

```bash
curl -sS -D - -o /dev/null -X POST "$PKB_MCP_URL" \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2026-07-28' -H 'Mcp-Method: server/discover' \
  -d '{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{},"io.modelcontextprotocol/clientInfo":{"name":"probe","version":"0"}}}}'
```

| Status | Meaning | Fix |
| - | - | - |
| `401` with `WWW-Authenticate: Bearer ... error="invalid_token"` | No credential reached the endpoint, or it has expired | Set one of the variables above in the client's launch environment |
| `403` | Credential sent but not authorised | Grant it access at the gateway |
| `200` | Endpoint and credential are good | The fault is in the hook or PKB server; read the logged exception |
| no response | Endpoint unreachable | Check `PKB_MCP_URL` and network reach |

To confirm the PKB itself is up, call `pkb_search` through the client's own
`pkb` connection; it authenticates separately from the hook.

## From source

```bash
git clone git@github.com:nicsuzor/academicOps.git && cd academicOps
uv sync
make build
```

Built plugins are emitted under `dist/<plugin>-claude` and `dist/<plugin>-agy` (load directly with `--plugin-dir`, or install from the GitHub beta releases via `setup-ai-tools.sh`). For surfaces that do not load plugins (such as web or hosted chat clients), paste [`SURFACE-INIT.md`](SURFACE-INIT.md) into surface instructions. Check [what each surface already loads](README.md#hooks-rules-and-instructions) first, so you don't repeat your claude.ai preferences.

## Polecat

The polecat container image and launcher are maintained outside this repository and supplied by the installer, together with any Docker MCP server registered behind the user's MCP portals.
