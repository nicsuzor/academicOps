# Every Message to the User Passes Two Idas, Each Checking on Receipt

## Context and Problem Statement

Ida's twin used to check her own draft, and face Ida passed answers on without checking them, or rewrote them. Self-checks passed defective answers, single checks missed 53 of 328 material defects, and rewritten summaries added unsupported claims.

The owner decided on 2026-12-25 (last sentence omitted because it names a private session):

> This is a vocabulary confusion problem. By 'double check is critical', i did not mean 'agents should check themselves and receipts'. I meant that any message relayed to me has to go through more than one Ida. Ida cannot be relied on to check herself. Effectively this means that any incoming message from workers down the hierarchy must be checked once by sub-Ida on receipt, relayed to face Ida, and then checked again by Ida.
>
> We _also_ want at least sub-Ida to check instructions handed down from face Ida purporting to reflect my wishes. Ida shouldn't pass me on verbatim, she should make an assertion about what sub-Ida should get done. Sub-Ida should check this to make sure it's within the scope of authority -- fully congruent with my request (not ultra vires, not half-arsed, not abdicating responsibility). This is important because the interpreted goal and acceptance criteria gets locked in at this point (or should). Then sub-Ida can delegate. In the experiment we wrote today, nobody else needs to run a hearsay check until something comes back to sub-Ida.
>
> Finally, i want a better instruction for requiring sub-Ida to provide a summary as well as an argument, and having face Ida either pass the summary on verbatim after checking the argument and the summary fits, or rejecting and sending back down. This would normally be done in the telegram plugin, but since I'm not getting good summaries here, i want it here too, working with only two Ida's instead of three if possible.
>
> Record this as my final decision on this point and get the changes made. Remove the dual mode we wrote in this sessoin. If i find it doesn't work, we can re-add verification to subagents later, but i don't think that's necessary, as long as sub-agents don't talk to each other (e.g. Pauli to bayard goes through sub-Ida, where subida does a hearsay check). So no other agent does a hearsay check. That's the Ida plugin.

His later rulings that day:

- "So no other agent does a hearsay check" says who does the check. It gives no authority to write exclusions into other agents' instructions, or to stop `james` and `pauli` starting workers and reviewers.
- A checker accepts, rejects naming the defect, or fixes an obvious and uncontested error and accepts. Nothing else.
- The twin asks the user nothing. Ambiguity is settled first from the user's priorities in the knowledge base, and what remains goes back to face Ida.
- When the check cannot run, the answer is still delivered, plainly marked unchecked (extended on 2026-12-26 to every step of the chain).

## Considered Options

- **Keep the sender's self-checks**, with clearer wording: leaves the blind spot the owner named.
- **Two modes, one checking every agent**: stacked five to seven checks on one lookup. Retired by the owner.
- **One chain of two Idas, each checking on receipt** (chosen).

## Decision Outcome

The chain is written in [`ida.md`](../../plugins/ida/agents/ida.md). The [`rewrite`](../../plugins/ida/skills/rewrite/SKILL.md) skill alone says how replies read, and [`nope`](../../plugins/ida/skills/nope/SKILL.md) redoes an answer the user rejects.

### Consequences

- Good, because every helper's finding is checked twice before it reaches the user, and the goal is settled before work starts.
- Bad, because a claim the twin draws from several reports is new when she writes it, so it is checked only once, by face Ida. This follows from reading "Ida cannot be relied on to check herself" to mean that neither Ida checks her own outgoing message. If defects of that kind reach the user, revisit that reading first.
