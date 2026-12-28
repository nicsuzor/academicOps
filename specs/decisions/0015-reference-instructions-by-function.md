# Tell Agents What to Do, and Name Components by Function

## Context and Problem Statement

Instructions had picked up three recurring faults:

1. **Hard-coded names.** Naming a tool, skill, agent, or server breaks the instruction when that component is renamed, replaced by an equivalent, or missing on another client.
2. **Just-in-case prohibitions.** Bans on things an agent might do, and one agent's job restated as an exclusion on all the others, bloat prompts and do badly what permissions do well.
3. **Writing for no identified audience.** Text that explains why roles are kept apart, or asks the reader to vouch for it, gives them nothing to act on. They repeat the worry in their output and add gates to answer it. Notes to self and repeated reminders in replies and pull requests are the same fault.

The owner directed the first two on 2026-12-25 and the third on 2026-12-28: "The separation is embedded in the workflows, making agents anxious just adds tokens and tempts them to add extra gates, which i hate." Later that day he rejected a rule about that case alone: "the rule for any output should be that it is written for a known category of audience."

## Considered Options

- **Change nothing.**
- **Allow concrete names wherever a component is "the sole component for a stated reason"**: tried first. Almost every name qualified, so it was withdrawn.
- **Enforce the standard with linters or hooks**: telling a clarifying limit from a prohibition is a judgment no pattern can make.
- **For audience, a rule against design worries, or against notes to self**: each names a symptom, so the next variant needs another rule.
- **One authoring standard, applied by authors and reviewers, with the audience rule stated once in the `human-readability-first` axiom** (chosen).

## Decision Outcome

The standard governs every instruction except the universal axioms, which only the owner revises.

1. **Say what the reader does.** Assume an agent does what it is told, and leave denials to permissions.
   - A standalone prohibition needs a written case: what it prevents, why it is certainly needed (from observed failures, not "an agent could"), and why a permission cannot do it.
   - A limit that sharpens a direction is part of that direction ("set the model explicitly, never inherit it").
   - Giving one component a job says who does it. It is no reason to write exclusions into anyone else's instructions.
2. **Refer to components by function**: "the task tracker", "the workflow organiser". Whatever fills the function may do the job.
   - Use a concrete name in a component's own definition, manifest, or adapter, or where the component is the subject of the text.
   - Naming another plugin or an MCP server needs a written case, such as an exact wire contract or a hard binary dependency.
   - Rewrite a name that no longer exists to its function, or report it as a defect.
3. **Write for the audience**, as the `human-readability-first` axiom says. An instruction's audience is the agent carrying it out. Cut text that explains or defends how the work is divided, and keep the action with the word that makes it work: "Send the change to a fresh reviewer" stays, "who did not write it, so nobody approves their own work" goes. Keep a reason only when it helps the reader decide a case the text does not cover. The reasons for a design go in the commit message.
4. **State the job and its safeguards, not one tool.** Where several authorised tools do the same job under the same authority, identity, and safeguards, any of them will do, and a tool named in an instruction is an example unless the text says why it must be that one. The owner, 2026-12-25: "The prohibition on workarounds should block things like writing a custom python script to do what a tool should do, but our instructions should also never require agents to only use one specific tool if two options (or three: GitHub mcp, git cli, gh cli) are available."

A rewrite keeps the original obligation, authority, and safeguards.

### Consequences

- Good, because instructions survive a renamed or swapped component, and each prohibition carries its case.
- Bad, because the standard rests on reviewers' judgment, and the axioms keep whatever names the owner gave them.
- Wrong if functional names misroute tasks, or a prohibition removed for want of a case turns out to have been holding back a real failure, or if writing for the audience strips a reason, approval or limit its reader needed.
