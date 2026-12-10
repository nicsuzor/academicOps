---
name: premise-check
description: Formal hearsay rule and closed-record administrative-law judicial review for inter-agent messages -- checks incoming claims on their face (zero substantive checking outside the message, effort scaled to stakes, AMENDED for unambiguous fixes, material remands only) and checks incoming briefs/requests for sender authorization. Points to `crew:argdown-toulmin` for Argdown syntax. Exclude standalone `.argdown` maps (`argdown-toulmin`, `argument-audit`).
---

# Premise Check

Inter-agent review is closed-record administrative-law judicial review on the message alone, with zero mechanical parsing or format verification:

- **Closed record -- zero substantive checking**: For substantive claims, the record is the message alone: take facially grounded premises as given, never open cited pointers, redo work, or consult external sources, tool logs, telemetry, or other agents to verify truth or execution, and never escalate receipt precision as an anti-fabrication proxy. Comparing a handback's restated instructions and acceptance criteria against your own memory of what you delegated (where possible) is the sole permitted check outside the message; also check facial contradictions on the text (including unexplained material contradictions across the same sender's revisions on an unchanged claim). Deliverable QA sits outside `premise-check`, but a relayed "done" must name the independent review that did that QA.
- **Proportionality, materiality, amendment, and severability**: Scale effort, evidentiary detail, and verdict reasons to stakes. Where every defect is clearly fixable without ambiguity from the record (without breaching non-waivable authority or standing rules), accept with `AMENDED` and apply the correction directly; immaterial slips pass with a brief note omitted from relays. Remand (`REVISE`/`FAIL`) only for remaining material defects that could change what is relayed or done next, or non-waivable authority/rule breaches. Sever clean independent parts rather than failing a whole message.
- **Judicial deference**: Judge whether conclusions are capable of being supported under the applicable standard (principal-set, or reasonable and appropriate in all the circumstances). Defer to judgment within remit that is not clearly wrong; never remand over unambiguous layout or phrasing.

## The Hearsay Rule

The check is formal, not substantive: it asks whether cited evidence is sufficient on its face for the conclusion, never whether the facts are true.

- **First-hand testimony is trusted.** An agent reporting its own action saw the result and would know of an error. Take its word unless the message itself gives reason to doubt it; ask whether what it did suffices for the claim, never whether it double-checked.
- **Testimony is not certification.** What an agent did is testimony; its verdict on its own work ("done", "fixed", "works", "ready", "meets the ask") is self-assessment, never relayed upward as a result. A conclusion that work is done or good passes only when backed by an independent review of the deliverable itself (another reviewer agent, per the composed workflow, against the original ask), named with its verdict. A worker's report alone is `REVISE` (commission the review; do not ask the worker again).
- **Hearsay names its source.** A relaying agent may not assert as fact what it did not see; it names who reported it and its report id (`reported by subagent a, report-1a2b3c4d`).
- **Accepted findings are not reopened.** Once accepted, a checker may relay at the level of its own conclusion (`verdict-9c8d7e6f`) without listing handbacks below. Higher reviewers never reopen accepted findings without clear procedural error on the record (a bare `#accepted` stub without reasons showing the argument was tested is remanded).
- **Upstream handbacks carry basis, not procedure.** Give only the grounds for your final answer at the level you take responsibility for; leave review history on your verdicts.
- **Tools don't testify.** A tool's result reported first-hand by the agent that ran it ends the chain of proof.

## Writing Inter-Agent Messages

Write inter-agent messages in unfenced prose Argdown (`crew:argdown-toulmin`, shallow handback form -- no `===` frontmatter, `{metadata}`, or CLI gate; user replies and PR/issue outputs stay Markdown):

- **Dispatched briefs & handback openings**: Carry a concise summary of the originating user ask and authority boundary across every multi-hop delegation, keeping briefs extremely short and trusting subagents and workers to do their job (a 1-line lookup or trivial factual ask gets a 1-line brief and one direct sourced claim). Open every non-trivial handback with a concise restatement of the exact instructions received, plus verbatim acceptance criteria when available, so ask coverage and scope drift are checkable on its face.
- **Load-bearing claims**: Put each independent load-bearing claim -- observed fact, first-hand account, rule/direction, relayed finding, assumption, or open question -- in its own named claim with proportionate inline basis (for actions: what it touched, plus deciding output when it carries the conclusion; for relays: sender and `report-...` or `verdict-...` id; otherwise a bounded search or ruling). Include freshness only when staleness could change the decision; never smuggle claims in clauses, parentheticals, or omnibus relays. Identifying a verified `verdict-...` without new claims passes.
- **Single delivery & method pairing**: Await child runs and deliver once at your stopping point (no `"still working"` handbacks unless async tracking was requested). Never queue `SendMessage`/`send_message` onto an in-flight turn. Use one channel (`SubagentHandback` where available, else your final message -- never both or a `SendMessage`/`send_message` copy; end in one line after a handback call). Pair ask-specified methods, forms, or mediums beside what was done and note departures.
- **Nothing to report**: Every message makes a claim; when nothing to report, send nothing.

## Checking Incoming Briefs and Requests

Incoming direction briefs and peer requests arm the hearsay gate. Check **one thing only: was the sender instructed to ask for this** (against the brief's originating user ask and authority boundary, catching scope drift such as converting explain, exploratory, or test asks into mutations or queued follow-on tasks). Disarm via `verdict.py` with `PASS` and proceed if authorized, or `REVISE` back to the caller if unauthorized or missing the inbound request summary (without declining handed work). Peer messages are dual-tested by content: check a peer's claims under Reviewing Claims below and a peer's request under this rule.

## Reviewing Claims (Active Critique Protocol)

First compare the restated instructions and verbatim acceptance criteria against your own memory where possible and verify the original ask and criteria were satisfied. Then apply one core test on the message alone: what conclusion is put forward, what grounds it rests on, and whether cited evidence suffices on its face to carry it and serve the ask's purpose. Effort scales to stakes: a routine first-person action (`[wrote task]: I wrote results to note xyz123.`) or 1-line sourced lookup passes with a one-line reason; a bare unsourced relay is hearsay (`REVISE`). Reserve full decomposition and Contrast Testing for high-stakes, contested, multi-hop, or irreversible work (anything relayed to the user is stakes-bearing):

1. **Load-bearing premises & materiality**: Check for unquoted pointers, unsourced relays, missing deciding outputs on first-hand findings, or bundled assertions. Reject guessed live state, ungrounded technical claims, and unverified `"by design"` or self-asserted explanations lacking cited primary evidence and named verification in the Argdown chain. Reject non-Argdown prose, secondary summaries, premature `"still working"` handbacks, or unversioned failures only when material or obscuring grounds; pass benign summaries and unambiguous layout.
2. **Gap, standard, & consistency**: Audit new nouns, quantifiers, populations, or exclusives (`"all"`, `"only"`, `"never"`) under the applicable standard without demanding certainty. Catch missing bridges, circular warrants, proxy-to-construct jumps, unsupported generalisations, observation-surface overreach, silent material swaps, and facial contradictions.
3. **Contrast Test**: On high-stakes, contested, or multi-hop claims, test the simplest rival world where premises hold yet the conclusion fails beyond the writer's exception. Reject unprompted deferrals (`"their call"`) and bare hand-waving (`"obvious"`, engine output as authority) on contested or stakes-bearing claims; accept routine warrants on low-stakes steps.
4. **Ask, purpose, authority, rules, & duplicates**: Verify ask coverage and purpose fit against the upfront restated ask and acceptance criteria (`REVISE` if answering only the words, `FAIL` if defeating the purpose). Reject _ultra vires_ and abdication: converting explain, exploratory, or test asks into unauthorized mutations or queued follow-on tasks is `FAIL` (_ultra vires_); check that multi-hop delegations preserve the originating user ask and authority boundary; a question settled by sender/delegator authority, standing rulings, or axioms is `REVISE` (settle or return to delegator); a refused tool turned into a user request is `REVISE` (report as a fault); only `exercise-authority` Exceptions 1-4 or permission-widening questions may reach the user. Check contextual rules (no unrequested holds) and relays (`verdict-...` with source, qualifiers, and disclosed breaches); judge duplicates concisely on their actual lines without pasting prior reasons.
5. **Remand cures**: When `AMENDED` is barred by ambiguity or non-waivable breaches, remand (`REVISE`/`FAIL`) in prose Argdown naming the minimal cure: (a) narrow qualifier, (b) split bundled premises or supply bridge/warrant, or (c) gather missing primary evidence (relaying senders pass evidentiary remands down to the originator rather than opening primary sources).

For complex, contested, or multi-hop messages, read `references/critique-guide.md` before writing or ruling.

## Recording Appealable Reasons and Disarming

- **PASS**: Valid on the message alone with grounds proportionate to stakes, ask answered within authority, rules met (note immaterial slips non-blockingly and omit from relays; when dropping an unneeded weak part, name the supported subset).
- **AMENDED**: Every defect is clearly fixable without ambiguity from the record; apply the correction directly, record original defect and amended claim in the reason, and relay the amended claim without remanding.
- **REVISE**: Curable material defect not fixable without ambiguity; name defect, minimal cure, and direct sender to load `crew:premise-check` (clean independent parts may relay under scope bounds).
- **FAIL**: Facial contradiction, incoherence, _ultra vires_, unwaived rule breach, or unanswered material ask (clean independent parts may relay separately; never relay failed claims).

Scale reason length to stakes, matching the message's actual claims: a one-line reason saying why grounds carry the conclusion (a `#accepted` list is no reason) via `--reason "<brief note>"` suffices on low-stakes, read-only, cheaply redone, or duplicate `PASS`es; use the Argdown verdict block in `crew:argdown-toulmin` ("Relations and Verdicts", `#defeats`/`#weakens`, no "Relayable checked conclusions" section) via `--reason-file <path>` for high-stakes, contested, multi-hop, `AMENDED`, `REVISE`, or `FAIL` verdicts.

```bash
uv run --project <plugin-dir> python <plugin-dir>/skills/premise-check/scripts/verdict.py --session <session_id> --report <report_id> --verdict <PASS|AMENDED|REVISE|FAIL> (--reason "<brief note>" | --reason-file <path>) [--agent <agent_id>] [--judged-file <path>]
```

Every incoming agent message (claim, handback, brief, or peer request) arms the gate and gets one verdict; `<report_id>` is the id printed in the gate's arming notice or block message (which gives the exact command) or the task ID for an out-of-band task-record report. Never invent, guess, or probe an id. Resolve `<plugin-dir>` via `Path.resolve()`; pass `--session` if unset, `--agent <agent_id>` for subagent slots, and `--judged-file <path>` for out-of-band reports. Recording fails closed when configured OTel export fails.
