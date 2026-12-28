# Check Outbound Claims in a Separate `ida-hooks` Plugin

## Context and Problem Statement

The `ida` plugin's claim checks are instructions, and evaluations found replies that went out unchecked. Telegram had a mechanical check, but it was built into the transport, covered one send tool, and was cut off at 25 seconds when a check can take 120. On 2026-12-28 the owner directed that outbound checking move into one simple plugin that can be switched on or off, and that the duplicate Telegram code go.

## Considered Options

- **Instructions only**: cannot catch a check that was skipped.
- **Extend the check inside the Telegram plugin**: covers one channel, and every other channel would need its own copy.
- **Put the hooks in the `ida` plugin**: nobody could have Ida without them.
- **Hold each turn in a lock until its check passes**: an earlier hook engine did this and was removed.
- **A separate hooks-only plugin** (chosen).

## Decision Outcome

[`ida-hooks`](../../plugins/ida-hooks/README.md) sends outbound prose to the claim-checking service before a known user-facing send tool runs, and when a root session stops. It refuses once per turn, then lets the reply through. If the service is down, the reply goes out with a notice.

### Consequences

- Good, because one plugin covers every channel and can be turned off by itself.
- Bad, because a check can add up to two minutes to a reply, and a surface without the plugin has instructions only.
- Send tools are matched by the last part of their name, so an unrelated tool that shares one could be checked too.
