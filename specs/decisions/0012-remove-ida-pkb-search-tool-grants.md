# Restrict Ida's Tools to Named-Record Reads, Listed Agents, and Non-Polling Schedules

## Context and Problem Statement

Ida delegates searching to `pauli` and waits silently for her helpers. Her instructions said so, but in live Claude Code runs she did otherwise whenever her tools allowed it:

- With search tools granted, 5 of 6 fast-tier runs searched directly. With search removed, 5 of 5 switched to the listing tools.
- With an unrestricted `Agent` tool, she started the client's built-in `Explore` agent, which has every search tool.
- With `ScheduleWakeup` granted, she set timers while waiting, and one overwrote a finished reply.

## Considered Options

- **Strengthen the wording**: failed across six test builds.
- **Deny particular agents with `disallowedTools`**: misses other built-in agents, and removes delegation on Antigravity.
- **Remove named-record reads too**: breaks reading a record the user has named.
- **Split Ida and her twin into two agent files with different lists**: on Claude Code 2.1.352 the main agent's `Agent(...)` list applied to every descendant and a subagent's own list was ignored, so a split separates nothing.
- **Grant only what the job needs** (chosen).

## Decision Outcome

The `tools:` list in [`ida.md`](../../plugins/ida/agents/ida.md) grants named-record reads, status, the claim check and style guide, ordinary session tools, user-requested schedules, and `Agent(...)` limited to the framework's own agents. `crew:worker` stays on that list because it is session-wide: leaving it out would stop `james` starting workers.

### Consequences

- Good, because direct searches fell to none in the next runs, with no hook.
- Bad, because a new plugin agent has to be added to the list, and inside an Ida session no helper can start `Explore`, `Plan` or `general-purpose`.
- Antigravity ignores the list, so there the instructions alone govern.
