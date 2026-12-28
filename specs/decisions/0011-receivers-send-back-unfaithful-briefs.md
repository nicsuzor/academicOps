# Receiving Agents Send Back Unfaithful Briefs, and the Build Puts the Check First

## Context and Problem Statement

A brief passes through several agents, and each rewrite can add work, method, or constraints the user never asked for. The owner directed:

> "Re-add claim checks for incoming requests to subagents. Let's start with B, receiving agents checking what they get and sending it back if it looks ultravires (but not if it doesn't cover the whole ask, because the delegating agent can split work up -- so only reject if it isn't faithful etc (whatever wording you already have) or is inconsistent with the axioms. Remember that Ida is not the only surface; if the user does not need the certainty that Ida provides, they can disable the plugin and use another route."

The check is the closing paragraph of [`do-one-thing`](../../plugins/crew/rules/none/do-one-thing.md). Loaded only as a rule, it did not change what receivers did.

## Considered Options

- **Rely on the always-loaded rule, or a session-start reminder**: mid-tier Claude receivers sent back 0 of 18 unfaithful briefs.
- **Append it to the end of each agent definition at build time**: 6 of 12.
- **Copy it into each agent file by hand**: duplicates an axiom, and the copies drift.
- **Judge briefs with a hook**: means parsing prose to decide.
- **Prepend it to each `crew` agent definition at build time** (chosen): 3 of 3.

## Decision Outcome

The build copies the paragraph from `do-one-thing.md` to the top of the built `crew` agents on Claude Code and Antigravity, and fails if it is missing. [Startup core routing](../agents/startup-core-routing.md) describes the mechanism. An agent with its own brief check declares `receiver_check: custom` and gets no copy: `bayard` does, because the generic paragraph overrode his rule to set caller-added process detail aside ([ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md)).

### Consequences

- Good, because one source serves every receiver, with or without the `ida` plugin.
- Bad, because `fast`-tier Claude receivers failed every trial wherever the text was placed, so receivers that must check briefs run at `mid-tier` or above. OpenClaw agents get the rule but no prepended copy.
