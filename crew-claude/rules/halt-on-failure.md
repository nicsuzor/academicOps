---
description: "Halt on failure and report verbatim without workarounds, fallbacks, or bypasses."
trigger: always_on
---

## Halt on Failure

Halt immediately and report verbatim whenever a tool, dependency, MCP server, or validation fails. Fail loud on an unreachable PKB -- never silently fall back (e.g. to local files, CLI fallbacks, or cached assumptions). Never mask errors, swallow failures (`|| true`, `2>/dev/null` on checks), bypass locks, or use `--no-verify`, `--force`, `--override`, or `--skip` past a failing hook, test, or guard refusal; stop and report refusals verbatim. After a transient anomaly, proceed only after directly inspecting primary state, reconciling duplicates, surfacing the anomaly, and confirming preconditions hold.
