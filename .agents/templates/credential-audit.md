---
id: credential-audit
title: Credential visibility audit
type: template
alias: [aops-wf-credential-visibility-audit]
description: 'Crew: audit every credential stored or injected for agent sessions, by surface -- where it is held, how it arrives, who can read it.'
---

## What this step does

Produces a review of every credential stored or injected for agent sessions, broken down by surface, showing for each credential where it is held, how it arrives, and who can read it.

## Surfaces

A surface is any route by which a credential reaches an agent process or sits where one can read it: for example the environment file a harness loads at session start (`CLAUDE_ENV_FILE`), secrets and environment a container runtime injects, and a proxy that adds credentials to outbound requests (Claude Code in the cloud). The audit covers every surface it finds in each deployment, not only these.

## Procedure

1. List the deployments (host sessions, worker containers, cloud sessions) and, for each, the surfaces that reach it.
2. For each surface, record every credential by name: where it is stored, how it is injected, its scope, and which processes and agents can read it.
3. Verify each entry by observation (variable names present, mounted secret paths, config keys) or by the source that configures it at a named commit. Where neither is reachable, record the entry as unverified with the limit.
4. Mark each credential readable by a process or agent beyond the one that uses it.
5. Write the review to the durable GitHub or PKB destination the task names.

## Output contract

- The review: one section per surface, each a table of credential name, store, injection route, readers, and verification evidence.
- Credential values are never recorded; a value found readable is reported by location only.

## When to include

Any ask to review, audit or map which credentials agent sessions hold or can see.
