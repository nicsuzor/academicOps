#!/bin/sh
# Env-var injection for GUI Claude.app / launchd sessions on macOS.
#
# This file is sourced by ~/Library/LaunchAgents/com.aops.envvars.plist at
# login and exports vars into the per-user launchd context so GUI-launched
# processes (Claude.app -> Claude Code / Cowork tabs, scheduled runs) inherit
# them. It must NOT be sourced from interactive shell rc files.
#
# Install: copy to "$POLECAT_HOME/launchd-env.sh" (default ~/.aops/launchd-env.sh).
# The plist looks there by default -- adjust the plist if you keep it elsewhere.
#
# SCOPE: This file forwards the bot PAT (AOPS_BOT_GH_TOKEN and its
# GH_TOKEN/GITHUB_TOKEN aliases), AOPS directory vars, the PKB endpoint URL and
# credentials, and the GENAI_ENGINE_* tracing vars into the GLOBAL per-user
# launchd context -- but only for
# whatever the plist already sourced (~/.env, ~/.env.local) into this
# process's environment before it runs; it never invents a value. It
# deliberately does NOT set any global SSH lockdown (SSH_AUTH_SOCK /
# GIT_SSH_COMMAND) or global git-config hijack (GIT_CONFIG_*): doing so
# globally re-breaks VS Code and every other GUI app that relies on the
# user's personal SSH identity.
# Session-scoped credential isolation for Claude/bot sessions is instead
# applied per-session by the aops plugin's SessionStart hook via
# CLAUDE_ENV_FILE.
#
# TRACING: GENAI_ENGINE_TRACE_ENDPOINT must come from ~/.env, derived there
# from AOPS_SERVICES_HOST (e.g. "http://$AOPS_SERVICES_HOST:4316"). Never
# hardcode a services host here or in the plist -- that would create a second
# literal alongside ~/.env's.

# --- AOPS directories ---
[ -n "$AOPS_SESSIONS" ] && launchctl setenv AOPS_SESSIONS "$AOPS_SESSIONS"
[ -n "$ACA_DATA" ] && launchctl setenv ACA_DATA "$ACA_DATA"
[ -n "$POLECAT_HOME" ] && launchctl setenv POLECAT_HOME "$POLECAT_HOME"

# --- AOPS URLs ---
[ -n "$PKB_MCP_URL" ] && launchctl setenv PKB_MCP_URL "$PKB_MCP_URL"

# --- PKB & OTel endpoint credentials (read by the ida hooks and tracer) ---
# Expected in ~/.env.local: the one Cloudflare Access service-token pair, used
# for both PKB/MCP calls and OTLP trace export.
[ -n "$CF_ACCESS_CLIENT_ID" ] && launchctl setenv CF_ACCESS_CLIENT_ID "$CF_ACCESS_CLIENT_ID"
[ -n "$CF_ACCESS_CLIENT_SECRET" ] && launchctl setenv CF_ACCESS_CLIENT_SECRET "$CF_ACCESS_CLIENT_SECRET"

# --- Git configuration ---
# Sourced from ~/.env as AOPS_GIT_CONFIG_GLOBAL. Forwarded to launchd without
# GIT_CONFIG_* prefix so VS Code is not broken; the startup hook turns it into
# GIT_CONFIG_GLOBAL session-scoped only.
[ -n "$AOPS_GIT_CONFIG_GLOBAL" ] && launchctl setenv AOPS_GIT_CONFIG_GLOBAL "$AOPS_GIT_CONFIG_GLOBAL"

# --- Bot PAT pass-through ---
# AOPS_BOT_GH_TOKEN is expected in ~/.env.local (sourced by the plist before
# this file). Each export is gated on a non-empty token; skip silently if absent.
[ -n "$AOPS_BOT_GH_TOKEN" ] && launchctl setenv AOPS_BOT_GH_TOKEN "$AOPS_BOT_GH_TOKEN"
[ -n "$AOPS_BOT_GH_TOKEN" ] && launchctl setenv GH_TOKEN "$AOPS_BOT_GH_TOKEN"
[ -n "$AOPS_BOT_GH_TOKEN" ] && launchctl setenv GITHUB_TOKEN "$AOPS_BOT_GH_TOKEN"

# --- TRACING via OTEL ---
[ -n "$GENAI_ENGINE_TRACE_ENDPOINT" ] && launchctl setenv GENAI_ENGINE_TRACE_ENDPOINT "$GENAI_ENGINE_TRACE_ENDPOINT"
[ -n "$GENAI_ENGINE_TRACE_PROTOCOL" ] && launchctl setenv GENAI_ENGINE_TRACE_PROTOCOL "$GENAI_ENGINE_TRACE_PROTOCOL"
[ -n "$GENAI_ENGINE_TASK_ID" ] && launchctl setenv GENAI_ENGINE_TASK_ID "$GENAI_ENGINE_TASK_ID"
[ -n "$PHOENIX_PROJECT_NAME" ] && launchctl setenv PHOENIX_PROJECT_NAME "$PHOENIX_PROJECT_NAME"
[ -n "$AOPS_TASK_ID" ] && launchctl setenv AOPS_TASK_ID "$AOPS_TASK_ID"
[ -n "$AOPS_SURFACE" ] && launchctl setenv AOPS_SURFACE "$AOPS_SURFACE"

[ -n "$OTEL_METRICS_EXPORTER" ] && launchctl setenv OTEL_METRICS_EXPORTER "$OTEL_METRICS_EXPORTER"
[ -n "$OTEL_LOGS_EXPORTER" ] && launchctl setenv OTEL_LOGS_EXPORTER "$OTEL_LOGS_EXPORTER"
[ -n "$OTEL_TRACES_EXPORTER" ] && launchctl setenv OTEL_TRACES_EXPORTER "$OTEL_TRACES_EXPORTER"
[ -n "$OTEL_EXPORTER_OTLP_ENDPOINT" ] && launchctl setenv OTEL_EXPORTER_OTLP_ENDPOINT "$OTEL_EXPORTER_OTLP_ENDPOINT"
[ -n "$OTEL_EXPORTER_OTLP_PROTOCOL" ] && launchctl setenv OTEL_EXPORTER_OTLP_PROTOCOL "$OTEL_EXPORTER_OTLP_PROTOCOL"
[ -n "$OTEL_RESOURCE_ATTRIBUTES" ] && launchctl setenv OTEL_RESOURCE_ATTRIBUTES "$OTEL_RESOURCE_ATTRIBUTES"
[ -n "$OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT" ] && launchctl setenv OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT "$OTEL_ATTRIBUTE_VALUE_LENGTH_LIMIT"
[ -n "$OTEL_RESOURCE_INCLUDE_HOST" ] && launchctl setenv OTEL_RESOURCE_INCLUDE_HOST "$OTEL_RESOURCE_INCLUDE_HOST"
[ -n "$OTEL_LOG_USER_PROMPTS" ] && launchctl setenv OTEL_LOG_USER_PROMPTS "$OTEL_LOG_USER_PROMPTS"
[ -n "$OTEL_LOG_RAW_API_BODIES" ] && launchctl setenv OTEL_LOG_RAW_API_BODIES "$OTEL_LOG_RAW_API_BODIES"
[ -n "$OTEL_LOG_TOOL_DETAILS" ] && launchctl setenv OTEL_LOG_TOOL_DETAILS "$OTEL_LOG_TOOL_DETAILS"
[ -n "$OTEL_LOG_TOOL_CONTENT" ] && launchctl setenv OTEL_LOG_TOOL_CONTENT "$OTEL_LOG_TOOL_CONTENT"
[ -n "$OTEL_LOG_ASSISTANT_RESPONSES" ] && launchctl setenv OTEL_LOG_ASSISTANT_RESPONSES "$OTEL_LOG_ASSISTANT_RESPONSES"
[ -n "$OTEL_LOG_MANAGED_SETTINGS" ] && launchctl setenv OTEL_LOG_MANAGED_SETTINGS "$OTEL_LOG_MANAGED_SETTINGS"
[ -n "$OTEL_METRICS_INCLUDE_SESSION_ID" ] && launchctl setenv OTEL_METRICS_INCLUDE_SESSION_ID "$OTEL_METRICS_INCLUDE_SESSION_ID"
[ -n "$OTEL_METRICS_INCLUDE_VERSION" ] && launchctl setenv OTEL_METRICS_INCLUDE_VERSION "$OTEL_METRICS_INCLUDE_VERSION"
[ -n "$OTEL_METRICS_INCLUDE_ACCOUNT_UUID" ] && launchctl setenv OTEL_METRICS_INCLUDE_ACCOUNT_UUID "$OTEL_METRICS_INCLUDE_ACCOUNT_UUID"
[ -n "$OTEL_METRICS_INCLUDE_ENTRYPOINT" ] && launchctl setenv OTEL_METRICS_INCLUDE_ENTRYPOINT "$OTEL_METRICS_INCLUDE_ENTRYPOINT"
[ -n "$OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES" ] && launchctl setenv OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES "$OTEL_METRICS_INCLUDE_RESOURCE_ATTRIBUTES"
[ -n "$OTEL_METRICS_INCLUDE_REPOSITORY" ] && launchctl setenv OTEL_METRICS_INCLUDE_REPOSITORY "$OTEL_METRICS_INCLUDE_REPOSITORY"
[ -n "$OTEL_METRIC_EXPORT_INTERVAL" ] && launchctl setenv OTEL_METRIC_EXPORT_INTERVAL "$OTEL_METRIC_EXPORT_INTERVAL"
[ -n "$OTEL_LOGS_EXPORT_INTERVAL" ] && launchctl setenv OTEL_LOGS_EXPORT_INTERVAL "$OTEL_LOGS_EXPORT_INTERVAL"
[ -n "$OTEL_TRACES_EXPORT_INTERVAL" ] && launchctl setenv OTEL_TRACES_EXPORT_INTERVAL "$OTEL_TRACES_EXPORT_INTERVAL"

# --- CLAUDE CODE & ANTIGRAVITY TELEMETRY ---
[ -n "$CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS" ] && launchctl setenv CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS "$CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"
[ -n "$CLAUDE_CODE_ENABLE_TODO_TOOLS" ] && launchctl setenv CLAUDE_CODE_ENABLE_TODO_TOOLS "$CLAUDE_CODE_ENABLE_TODO_TOOLS"
[ -n "$MCP_TIMEOUT" ] && launchctl setenv MCP_TIMEOUT "$MCP_TIMEOUT"
[ -n "$MCP_TOOL_TIMEOUT" ] && launchctl setenv MCP_TOOL_TIMEOUT "$MCP_TOOL_TIMEOUT"
[ -n "$CLAUDE_CODE_STOP_HOOK_BLOCK_CAP" ] && launchctl setenv CLAUDE_CODE_STOP_HOOK_BLOCK_CAP "$CLAUDE_CODE_STOP_HOOK_BLOCK_CAP"
[ -n "$ANTIGRAVITY_ENABLE_TELEMETRY" ] && launchctl setenv ANTIGRAVITY_ENABLE_TELEMETRY "$ANTIGRAVITY_ENABLE_TELEMETRY"
[ -n "$CLAUDE_CODE_ENABLE_TELEMETRY" ] && launchctl setenv CLAUDE_CODE_ENABLE_TELEMETRY "$CLAUDE_CODE_ENABLE_TELEMETRY"
[ -n "$CLAUDE_CODE_ENHANCED_TELEMETRY_BETA" ] && launchctl setenv CLAUDE_CODE_ENHANCED_TELEMETRY_BETA "$CLAUDE_CODE_ENHANCED_TELEMETRY_BETA"
[ -n "$CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH" ] && launchctl setenv CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH "$CLAUDE_CODE_OTEL_CONTENT_MAX_LENGTH"
[ -n "$CLAUDE_CODE_PROPAGATE_TRACEPARENT" ] && launchctl setenv CLAUDE_CODE_PROPAGATE_TRACEPARENT "$CLAUDE_CODE_PROPAGATE_TRACEPARENT"
[ -n "$CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS" ] && launchctl setenv CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS "$CLAUDE_CODE_OTEL_FLUSH_TIMEOUT_MS"
[ -n "$CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS" ] && launchctl setenv CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS "$CLAUDE_CODE_OTEL_SHUTDOWN_TIMEOUT_MS"
[ -n "$ENABLE_BETA_TRACING_DETAILED" ] && launchctl setenv ENABLE_BETA_TRACING_DETAILED "$ENABLE_BETA_TRACING_DETAILED"
[ -n "$BETA_TRACING_ENDPOINT" ] && launchctl setenv BETA_TRACING_ENDPOINT "$BETA_TRACING_ENDPOINT"

true
