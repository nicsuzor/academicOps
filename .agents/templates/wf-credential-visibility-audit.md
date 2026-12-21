---
title: Credential visibility audit
type: template
description: "Crew: audit every credential stored or injected for agent sessions, by surface -- where it is held, how it arrives, and who can read it."
tags: [credentials, audit, security]
---

# Credential visibility audit

Produces a review of every credential stored or injected for agent sessions, broken down by surface, showing where each credential is held, how it arrives, and who can read it.

## Surfaces

A surface is any route by which a credential reaches an agent process or sits where one can read it: for example, an environment file loaded at session start (`CLAUDE_ENV_FILE`), secrets and environment injected by a container runtime, or a proxy that adds credentials to outbound requests in cloud sessions. Cover every surface discovered in each deployment.

## Procedure

1. List the deployments (host sessions, worker containers, cloud sessions) and, for each, the surfaces that reach it.
2. For each surface, record every credential by name: store location, injection route, scope, and which processes and agents can read it.
3. Verify each entry by direct observation (variable names present, mounted secret paths, config keys) or by the configuration source at a named commit. Where neither is reachable, mark the entry unverified and state the limit.
4. Flag each credential readable by any process or agent beyond the one that uses it.
5. Write the review to the durable repository or knowledge-base destination named in the task.

## Output contract

- One section per surface containing a table of credential name, store, injection route, readers, and verification evidence.
- Never record credential values; report a readable value by location only.

## When to include

Any request to review, audit, or map which credentials agent sessions hold or can see.
