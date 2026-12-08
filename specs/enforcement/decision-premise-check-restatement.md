# Decision: Handback Instruction Restatement and Supervisor Memory Check

## Problem

`plugins/ida/skills/premise-check/SKILL.md` currently directs writers to lay out an argument so each step can be judged "from the report alone" and directs checkers to take the report as a closed record. While `asks:` in the `argdown` frontmatter records short question strings, handbacks are not required to open with a concise restatement of the exact instructions received and verbatim acceptance criteria, and supervising agents are not instructed to compare that restatement against their own memory of what they delegated or to check that the original ask and acceptance criteria were satisfied.

## Options

1. **Change nothing**: Rely on `asks:` frontmatter and informal supervisor recall. Fails to ensure full instructions and verbatim acceptance criteria appear at the start of every handback, and leaves "from the report alone" in tension with checking against supervisor memory.
2. **Clarify or cut existing text**: Soften or remove "from the report alone" without adding new obligations. Removes the prohibition, but does not require handbacks to restate instructions/acceptance criteria or require supervisors to check them.
3. **Add the restatement and check**: Require every handback to open with a concise restatement of the exact instructions given and verbatim acceptance criteria when available; require supervising agents to compare that restatement against their own memory where possible and verify the original ask or acceptance criteria were satisfied; and reconcile the closed-record rule so this comparison is the one check against the reviewer's own memory.

## Choice and Cost

Choose **Option 3**, implemented purely as an instruction edit in `plugins/ida/skills/premise-check/SKILL.md` (no new rule, hook, gate, or parser), trimming existing prose as we go so the change is net-small.

**Cost**: Adds a short opening restatement (and verbatim acceptance criteria when present) to handbacks and introduces one explicit exception to the closed-record rule for substantive claims. Reversible in one diff.

## Delivery and Audience Reach

- **Target sessions**: `plugins/ida/skills/premise-check/SKILL.md` is built into all client distributions (`claude`, `agy`, `openclaw`, `cowork`) and reaches every interactive, subagent, and worker-supervision session that loads `premise-check`.
- **Sessions outside the immediate audience**: Because `plugins/ida` is shipped publicly, the text also reaches external plugin users and non-delegated/peer sessions where no supervising agent memory exists (addressed by qualifying the memory comparison with "where possible"). The text is generic and contains no private identifiers, hostnames, or internal references.
