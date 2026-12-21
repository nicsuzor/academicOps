---
title: Infrastructure self-test
type: template
description: "Crew: end-to-end self-test of session infrastructure -- confirm hooks fire, the knowledge base answers, subagents and workers run, and hook output lands on the intended channel."
tags: [workflow, framework, testing, hooks, certification]
---

# Infrastructure self-test

Tests that session infrastructure actually fires and delivers to the right channel, not just that its files exist. Run after changing hook configuration, gates, plugin allowlists, worker packaging, or client dispatch.

## Step 0: are hooks running?

Read the session transcript JSONL and inspect `attachment.stderr` on every hook attachment. Non-empty stderr is a finding regardless of exit code: hooks fail both as hard crashes and as exit-0 silent degradation. Group findings by hook and first stderr line, and halt on any finding.

## 1. Layers

For each layer, confirm it fires and its output reaches the intended channel: `SessionStart`; knowledge-base search and task metadata; a `PreToolUse` gate visibly blocking what it should; a knowledge-base write unblocking its gate; periodic checks; a sample of skills; a subagent receiving context; a worker completing; stop gates; and handover producing usable next steps. Missing startup context is a gap to report, not hunt for.

## 2. Worker containers (every client)

Stop at the first failure: confirm the image matches its Dockerfile's latest commit (rebuild clean if stale); confirm exactly the intended plugin set is installed; boot with production permission flags and no blocking prompts; round-trip a trivial prompt (any hook error is evidence); confirm a skill and a subagent produce visible output; confirm hook logs populate and the knowledge base answers; confirm the container tears itself down.

## 3. Hook output channels

Derive each hook's intended disposition (client-visible, agent-only, both, split, or inert) from the live hook and channel implementation rather than a memorized table, then trigger it and compare the pane (captured twice to separate toasts from steady state) and the transcript. Watch for a stop hook's warning leaking agent-only text through a fallback path. Do not fix routing inside a self-test.

## Output

One finding per root cause, with the session reference and transcript excerpt, appended to the tracking task.
