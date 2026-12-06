---
status: "accepted"
date: 2026-11-28
decision-makers: ["framework-architect"]
---

# Correlate MCP Calls Through Trace Context, Not Session ID Arguments

## Context

Requiring agents to pass `session_id` on every MCP call (and rewriting tool inputs in a hook to inject it) polluted tool schemas, caused missing-parameter errors, fragmented subagent sessions, omitted parent spans, and failed across Code Mode where outer metadata and headers are stripped.

## Decision

Retire `session_id` tool arguments and input-rewriting hooks; correlate MCP calls via standard W3C trace context (`traceparent` and `baggage` carrying session and agent IDs) in MCP request metadata and HTTP headers, leaving session and Code Mode grouping to the client tracer.

Rejected: retaining `session_id` schema parameters and hook-side input rewriting (fragile and incompatible with Code Mode).

## What would show it wrong

Client-traced MCP or Code Mode calls fail to group under their parent session/span in observed telemetry, or plugin-originated MCP requests lose `traceparent`/`baggage` propagation.

## History

- 2026-11-28: Retired `session_id` arguments and input-rewriting hooks in favour of W3C trace context and client-side tool-span grouping (academicOps#3772).
