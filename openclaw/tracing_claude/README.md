# tracing_claude

OpenTelemetry / OpenInference session tracing for Claude Code.

Ships directly in native Claude Code plugin format with zero build processing (`.claude-plugin/plugin.json`, `hooks/hooks.json`, `hooks/claude_code_tracer.py`, and `hooks/otel_headers_helper.py`).

## Settings (`userConfig`)

- `genai_engine_trace_endpoint` (`GENAI_ENGINE_TRACE_ENDPOINT`): Full OTLP traces URL (required for tracing).
- `genai_engine_trace_protocol` (`GENAI_ENGINE_TRACE_PROTOCOL`): `http/protobuf` or `grpc` (required for tracing).
- `cf_access_client_id` (`CF_ACCESS_CLIENT_ID`, sensitive): Cloudflare Access client ID for the tracing endpoint.
- `cf_access_client_secret` (`CF_ACCESS_CLIENT_SECRET`, sensitive): Cloudflare Access client secret for the tracing endpoint.

## Native Claude Code `otelHeadersHelper`

Point managed settings at `hooks/otel_headers_helper.py` inside the installed `tracing_claude` plugin directory:

```json
{
  "otelHeadersHelper": "<tracing_claude-plugin-dir>/hooks/otel_headers_helper.py"
}
```
