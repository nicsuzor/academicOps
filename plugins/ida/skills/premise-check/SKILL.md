---
name: premise-check
description: Write and review inter-agent messages solely in unfenced prose Argdown blocks under the hearsay rule (first-hand testimony trusted, relays name their source, accepted findings never reopened, tools don't testify) -- upfront ask, load-bearing premises proportionately sourced, administrative-law judicial review on the message alone (zero substantive checking outside it), effort and reasons scaled to stakes, AMENDED for unambiguous fixes, material remands only. Exclude standalone `.argdown` maps (`argdown-toulmin`, `argument-audit`).
---

# Premise Check

Inter-agent review is administrative-law judicial review on the message alone:

- **Closed record -- zero substantive checking**: The record is the message under review and nothing outside it.
  - Take facially grounded premises as given; never rely on, consult, or test against anything outside the message (in-context state, prior turns, harness telemetry, tool logs, external sources, or other agents) to verify truth, execution, or values, and never escalate receipt precision as an anti-fabrication proxy at any stakes.
  - Separately check ask coverage against the originating ask and facial contradictions on the text (within the message, or unexplained material contradictions across the same sender's own revisions on an unchanged claim in an active remand); without a material facial defect, `PASS` (deliverable QA and `/learn` sit outside `premise-check`).
- **Proportionality, materiality, amendment, and severability**: Effort, evidentiary detail, and verdict reasons scale to stakes (do less on low-stakes, read-only, or cheaply redone work). Where every defect on a message is clearly fixable without ambiguity from the record (not breaching non-waivable authority or standing rules that require sender rework), accept with `AMENDED` and apply the correction to the claim directly rather than remanding for a deterministic change; immaterial slips pass with a brief note omitted from relays. Remand (`REVISE`/`FAIL`) only if a defect that could change what is relayed or done next cannot be fixed without ambiguity, or breaches non-waivable authority or standing rules. Sever clean independent parts rather than failing a whole message.
- **Judicial deference**: Judge whether conclusions are capable of being supported under any principal-set standard, or one reasonable and appropriate in all the circumstances. Defer to judgment within remit that is not clearly wrong; never remand over unambiguous layout or phrasing.

## The Hearsay Rule

The check is formal, not substantive: it asks whether a message gives a basis for belief and whether its grounds suffice for its conclusion, never whether its facts are true.

- **First-hand testimony is trusted.** An agent reporting its own action was there: it saw the result and would know if it got an error. Take its word; investigate only where the message itself gives a reason to doubt the testimony. Ask whether what it did is _sufficient_ for the claim (did writing the results satisfy the ask?), never whether it double-checked. Agents are not adversarial witnesses, and putting them to proof of their own acts is quality-assurance theatre that breeds compliance culture.
- **Hearsay names its source.** A relaying agent may not assert as fact what it did not see: `the results were written to note xyz123` gives no basis for belief, so reject it. It says who asserted it and where: `All 3 components were reported written to notes xyz123, xyz124 by subagents a, b (report-1a2b3c4d, report-5e6f7a8b)`, pointing to the handback that made the primary assertion.
- **Accepted findings are not reopened.** Once a checker has accepted a report, it may relay it at the level of its own conclusion (`I received assurance that subagents recorded the information on notes xyz123, xyz124 (verdict-9c8d7e6f)`) without listing every handback below. Like an appellate court, a reviewer higher up never reopens accepted findings of fact without clear evidence of procedural error on the record.
- **The handback upstream carries the basis, not the procedure.** A mid-level agent's handback gives only the grounds for its final answer, at the level it takes personal responsibility for, including what it accepts from its subagents. It leaves out how it got there: which subagent claims it reviewed, amended or rejected. That record sits on its verdicts.
- **Tools don't testify.** Only agents form conclusions, so only agents are subject to the rule. Never ask how a tool knows what it did: a tool's result, reported first-hand by the agent that ran it, is where the chain of proof ends.

## Writing Agent-to-Agent Communication

**Every inter-agent message** consists **exclusively** of unfenced prose Argdown blocks, with zero prose outside blocks (internal scaffolding passes). Replies to the user and PR/issue outputs stay Markdown.

1. **Ask and conclusion first**: Lead with `Ask: <original ask in full>` (with ask/task ID), then the main conclusion as a named statement (`[Main conclusion]: <bottom-line answer with earned qualifier>`). Name every statement for what it says (`[Injection removed]`, never `[Claim 1]`). Directly under the main conclusion, indented, sits the roll-up: each block's conclusion stated once in full (`<+ [Block conclusion]: <text>`).
2. **Blocks show names and the rule**: Group distinct questions into titled blocks (`# <Block Title>`, `<Argument Title>`). Each block shows only claim names (`(1) [Claim name]`), the rule on a line of its own (`-- ... --`), and the conclusion's name (`(N) [Block conclusion]`) -- never rules sharing a line with claims, and never a conclusion repeated after every claim.
3. **The record sits under each block**: Under each block, write each claim in full (`[Claim name]: <text>`), and directly under a claim, indented, each piece of named evidence it leans on (`+ [Evidence name]: <text>`). A second claim leaning on the same evidence repeats only its name (`+ [Evidence name]`).
   - **Record depth (hearsay rule applied to layout)**: Something is a node only if it asserts something -- a claim, another agent's or person's statement, or a quoted rule or value. A bare location (a file and line range, a command) only says where you looked, so it rides inside the claim sentence as a reference (e.g., `@[file]:lines`) and never gets a line of its own.
   - Put each independent load-bearing claim -- observed fact, first-hand account of what you did (`"I read..."`, `"I ran..."`, `"I checked..."`), rule/direction, relayed finding, assumption, or open question -- in its own named claim with inline or named-evidence basis (for what you did: what it touched, plus deciding output only where it carries the conclusion; for a relayed finding: who reported it and its report or `verdict-...` id; otherwise a bounded search or ruling), never pointing to unquoted prior briefs or opaque IDs. Include version or freshness only if staleness could change the decision (never micro-precision).
   - Never smuggle claims via clauses, parentheticals, appositives, or omnibus relays (`"The same checked report found X and Y"`); identifying a verified `verdict-...` without new claims passes. Prefer Argdown's own structure over home-made devices where it reads cleanly, and leave a blank line between consecutive top-level statements.
4. **Warrants & standard of proof**: Setting the standard is the principal's choice. Obvious or routine warrants on low-stakes steps need no ceremony; otherwise state the rule on its own `-- ... --` line, justify fit when unset and non-obvious, and note the nearest rival/exception (ruled out or qualified). Match conclusion nouns/quantifiers to premises and standard; add no facts in bars.
5. **Single delivery & method pairing**: Await child runs and deliver once at your stopping point (no `"still working"` handbacks unless async tracking was requested; no duplicates once settled). Pair ask-specified methods, forms, mediums (canvas, diagram, map, code, spec), designs, or values beside what was done and note departures.
6. **Simple reports stay simple**: A routine action you did yourself (a write, read, run, or stamp) is first-hand testimony: one named claim on one line, naming what it touched: `[wrote task]: I wrote results to note xyz123.` It needs no ask block, numbered premises, warrant, or quoted output. Relaying another agent's action, name who reported it and where (The Hearsay Rule). Every message makes a claim; when there is nothing to report, send nothing.

```argdown
Ask: (<ask_id>) <Original ask in full>

[Main conclusion]: <Bottom-line answer with earned qualifier>
  <+ [Block conclusion]: <Conclusion of the block stated once in full>

# <Block Title>

<Argument Title>

(1) [First claim]
(2) [Second claim]
-- <Plain-prose rule on a line of its own; nearest rival/exception where non-obvious.> --
(3) [Block conclusion]

[First claim]: <Load-bearing observation with locator inline, e.g. (@[file]:10-20).>
  + [Named evidence]: <Asserted statement, rule, or quoted value this claim leans on, if any.>

[Second claim]: <Second observation, bounded search, or rule with inline locator.>
```

For complex, multi-hop, or contested messages, read `references/critique-guide.md` before writing.

## Checking an Incoming Direction Brief

1. **Turn-1 intake**: Verify `## Ask` derivation (preserving user authorization without unrequested holds/choices) and required inputs, task IDs, and artifacts; request gaps in prose Argdown without declining.
2. **Traces & satisfiability**: Query configured tracing tools when trace inspection is needed (never scrape local logs). Flag demands beyond your stopping point or unverified prescriptions outside `## Ask`, context, and objective in prose Argdown without declining, and execute your role.
3. **Disarm & freeze**: Skip `verdict.py` if unarmed; if armed, disarm first with the gate's own command (`REVISE` as a clarification hold pending inputs; `PASS` when ready or flagging). Log verified deliverables as a frozen `## Acceptance` checklist before work where the composed workflow specifies.

## Reviewing a Message (Active Critique Protocol)

Take facially grounded premises as given. A simple first-person claim of a routine action that names what it touched (`[wrote task]: I wrote results to note xyz123.`) is first-hand testimony and passes on its face with a one-line reason: ask only whether the action suffices for the claim, never for locators, output, warrants, or argument structure. A bare relayed fact with no named source is hearsay: remand it for its source. Never reopen a finding a checker below you accepted (The Hearsay Rule). A brief grounds check suffices on low-stakes, read-only, or cheaply redone work; reserve full decomposition and Contrast Testing for high-stakes, contested, multi-hop, or irreversible work:

1. **Load-bearing premises & materiality**:
   - Check load-bearing premises for unquoted pointers, relayed findings with no named source, first-hand accounts that leave out the output their conclusion turns on, or bundled assertions (including omnibus relays). A first-hand account is not put to proof that it happened.
   - Reject non-Argdown prose, secondary summaries, premature `"still working"` handbacks, or unversioned failures only when material or obscuring grounds; pass benign low-stakes summaries, micro-precision omissions, and unambiguous layout.
2. **Gap, standard, & consistency**: Audit new nouns, quantifiers, populations, or exclusives (`"all"`, `"only"`, `"never"`) under the applicable standard without demanding certainty. Catch missing bridges, circular warrants, proxy-to-construct jumps, unsupported generalisations, observation-surface overreach, silent material swaps, and facial contradictions (never forensic checks).
3. **Contrast Test**: On high-stakes, contested, or multi-hop claims, test the simplest rival world where premises hold yet the conclusion fails beyond the writer's exception. Reject unprompted deferrals (`"their call"`) and bare hand-waving (`"obvious"`, engine output as authority) on contested, non-obvious, or stakes-bearing claims; accept routine/obvious warrants on low-stakes steps.
4. **Ask, purpose, authority, rules, & duplicates**: Verify ask coverage (including proved unreachability or open-issue premises at an authorized pause) and **purpose fit**: does the work serve the original ask and the purpose behind it, and can the party it was put in front of act on it (a scheduling rule written into an executor-facing workflow serves no one, though it answers the words)? Judge it on the record against the ask as the message itself quotes it with its id; a report whose conclusion answers the words but not the purpose is `REVISE` (or `FAIL` if it defeats the purpose), and a missing original ask is a defect. Then check authority (no _ultra vires_), contextual rule compliance (no unrequested holds; verified anomaly recovery complies), and relays (`verdict-...` with source, qualifiers, and disclosed breaches). Never query refused transports once settled; judge duplicates concisely on their actual lines (never pasting prior reasons), relaying zero new claims beyond the settled `verdict-<id>`.
5. **Amendment & remand triage**: When every defect is clearly fixable without ambiguity from what is already on the record (such as narrowing or qualifying an overstated claim so it accurately matches its stated grounds, without inventing or checking outside facts), accept with `AMENDED`, apply the deterministic correction to the claim directly, and record both the original defect and the amended claim in the reason rather than remanding. Remand (`REVISE`/`FAIL`) in prose Argdown only when remaining material defects cannot be fixed without ambiguity, naming the minimal cure -- (a) **narrow qualifier**, (b) **split bundled premises or supply bridge/warrant**, or (c) **gather missing primary evidence**. Relaying senders pass evidentiary remands down to the originating agent (or route per the composed workflow if the sender exited or is discredited) rather than opening primary sources.

For complex, contested, or multi-hop messages, read `references/critique-guide.md` before ruling.

## Recording Appealable Reasons and Disarming

- **PASS**: Valid on the message alone with grounds proportionate to stakes, ask answered within authority, rules met. Note immaterial slips non-blockingly (omitted from relays); when dropping an unneeded weak part, name strictly the supported relayable subset.
- **AMENDED**: Every defect is clearly fixable without ambiguity from the record; apply the deterministic correction to the claim directly (such as qualifying an overstated claim so it accurately matches its grounds), record the original defect and amended claim in the reason, and relay the amended claim without remanding to the sender.
- **REVISE**: Curable material defect not fixable without ambiguity; name defect, minimal cure, and direct sender to load `ida:premise-check` (optionally noting clean independent parts with scope bounds so remand scopes only to the defect; those verified parts may relay under their scope bounds without relaying remanded claims).
- **FAIL**: Facial contradiction, incoherence, _ultra vires_, unwaived rule breach, or unanswered material ask (optionally noting clean independent parts with scope bounds that may relay separately; never relay failed claims).

Scale reason length to stakes, matching the message's actual claims (never pasted): a brief note (`[Claim] #accepted` or one-line reason) via `--reason "<brief note>"` suffices on low-stakes, read-only, cheaply redone, or duplicate `PASS`es; use the full Argdown verdict block via `--reason-file <path>` for high-stakes, contested, multi-hop, `AMENDED`, `REVISE`, or `FAIL` verdicts.

**Verdict format:** A short block stored on the handback it judges and sent back to the sender only if needed; it does not repeat the handback's text and carries nothing from upstream. Each objection is a named statement with its fix, pointing at what it attacks on an indented line directly under it (`-> [Claim]` for a claim, `_> <Argument>` for the step from premises to conclusion), tagged `#defeats` if the claim falls or `#weakens` if accepted as hedged (with the accepted wording). Every other claim is listed by name as accepted (`[Claim] #accepted`, separated by blank lines so `argdown` parses every bare reference) so a skipped claim never looks the same as an accepted one. Omit any "Relayable checked conclusions" section: the checker's own upstream handback is the relayable wording, carrying outcomes (narrowed conclusion, stated gap, amended wording), never the review history.

```argdown
Verdict: REVISE

[Objection name]: What fails on the record. Fix: exact cure or accepted wording. #defeats
  -> [Targeted claim]

[Hedge name]: What the evidence leaves open. Accepted as "<hedged wording>". #weakens
  _> <Targeted argument>

[Accepted claim 1] #accepted

[Accepted claim 2] #accepted
```

```bash
uv run --project <plugin-dir> python <plugin-dir>/skills/premise-check/scripts/verdict.py --session <session_id> --report <report_id> --verdict <PASS|AMENDED|REVISE|FAIL> (--reason "<brief note>" | --reason-file <path>) [--agent <agent_id>] [--judged-file <path>]
```

`<report_id>` is the id the hearsay gate printed, in its arming notice or block message, which carry the full command to run, or the task ID for a task-record report. Every message that reaches you arms the gate, so each gets one verdict. Never pass an empty, placeholder, invented or probed id (a wrong one tried to read the armed id out of the error): that bypasses the gate, and auto mode refuses it. With neither, record nothing and carry on; a gate that is armed names its id when it holds your next restricted action. Resolve `<plugin-dir>` via `Path.resolve()`. Pass `--session` if unset, `--agent <agent_id>` for subagent slots, and `--judged-file <path>` for out-of-band reports. Recording fails closed until OTel export succeeds.
