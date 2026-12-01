---
status: "accepted"
date: 2026-11-28
decision-makers: ["framework-architect"]
---

# Correlate MCP Calls Through Trace Context, Not Session ID Arguments

## Context and Problem Statement

To group knowledge-base and other MCP (Model Context Protocol) tool calls by session in the traces, agents were told at session start to pass a `session_id` argument on every call, and a hook rewrote tool inputs to add it. The argument polluted domain tool schemas, caused recurring missing-parameter errors, fragmented subagent sessions under different ids, and never carried a trace parent. Code Mode (the portal's route for calling tools from generated code) also strips outer metadata and headers, so the id was lost on the most common call path. How should calls be tied to the session that made them?

## Considered Options

- Keep the `session_id` argument and the input-rewriting hook.
- Carry standard trace context with each request, and let the client's own tracer group calls into sessions.

## Decision Outcome

Chosen option: standard trace context, because it is the protocol's own mechanism, needs nothing from the agent, and survives Code Mode.

Current state:

- No instruction asks an agent to pass a session id, and no hook rewrites tool inputs.
- Calls the plugins make themselves (the knowledge-base search the Ida plugin runs on a user's prompt in a top-level session) send the standard W3C trace-context fields, `traceparent` (the parent span) and `baggage` (session and agent ids), in the MCP request metadata and HTTP headers.
- The client tracers own session and subagent grouping, recording Code Mode calls as tool spans on the client side.

### Consequences

- Good, because tool schemas carry only domain arguments and the missing-parameter errors stop.
- Good, because each call is linked to its parent span, not only its session.
- Bad, because grouping now depends on the client tracer running; a session with no tracer has no grouping.

## History

- 2026-11-28: session-id pointers, headers and arguments retired in favour of MCP request metadata and W3C baggage, verified by the hydration requests carrying trace context and Code Mode calls grouping on client tool spans (academicOps #3772).
