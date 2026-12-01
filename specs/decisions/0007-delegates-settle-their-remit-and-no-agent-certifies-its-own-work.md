# Delegates Settle Their Remit, and No Agent Certifies Its Own Work

- Status: Accepted
- Date: 2026-11-30
- Decider: Nic (Claude project "AcademicOps framework", 2026-11-30 16:39, 16:40, 16:48, 16:52 and 16:53 Brisbane)
- Amended: 2026-11-30 (Nic). The outgoing review gate is removed, so delta 5 is withdrawn and no hook enforces these rules on messages sent straight to the user. The rules in the axioms and `premise-check` stand.
- Amended: 2026-12-01 (proposed for Nic's review), delta 6. A change that put a decision its owner already held into its callers' hands, and delivered a value by injecting container variables where a plain instruction would do, passed one quality review and was put to Nic for approval; he caught both defects ("that problem should have been picked up by reviewers as duplicating information and violating SSoT"; "If reviewers aren't doing their job properly, I want to know about it"). A review by someone other than the author satisfied "testimony is not certification", so it let the work through; the only lens that holds his design standards was optional, it judged the diff rather than the design, and single source of truth read as copies of facts, not owners of decisions.

## Context and Problem Statement

Project threads brought Nic questions their own remit already settled ("Do you want me to put the cloud environment edit to you again?"), and turned refused tools into steps for him ("Merge #290, then run this in your nicwin shell"). Nic: "if you are asked to do something, it is in your authority, and if it is within your capabilities, you must do it." Threads also relayed workers' own accounts of their work as results: `premise-check` treated a worker's first-hand report as trusted testimony and put deliverable QA outside its scope, so a polecat's "fixed, tests pass" passed the gate and reached Nic unreviewed. Nic: "your threads are doing a shit job of actually checking hearsay handbacks", and the coordinator's job is "good, reviewed work coming out". He ruled that the fix belongs in the framework, for every coordinator and thread, not in one coordinator's local instructions ("this is a violation of the categorical imperative").

Separately, the outgoing review gate told checkers to record against `outgoing-<id>`, an id the agent had to make up, while `premise-check` and the auto-mode rules forbid invented report ids. Auto mode intermittently refused `verdict.py` as undermining oversight, which deadlocked the gate.

## Considered Options

- Add the rules to the Prime coordinator's project instructions only (what the coordinator first did; rejected by Nic).
- Put the rules in the axioms and `premise-check`, which every agent loads, and let the existing outgoing review gate enforce them on every message to Nic.
- Add a new hook that scans outgoing messages for questions.

## Decision Outcome

Chosen option: the axioms plus `premise-check`, enforced by the existing outgoing review gate. A new hook would judge questions mechanically (`judgment-non-delegable`); the gate already puts every message to Nic in front of a checker, so the checker's rule is the lever.

Deltas against what existed:

1. **`exercise-authority`** (axiom): adds that delegation carries the delegator's authority over the outcome and names the review the output must pass; that questions go to the delegator, never past it to the user, who sees only Exceptions 1-4 and widenings of an agent's own permissions; and that a refused tool is a fault to report, never a step or decision for the user.
2. **`explanations-not-reasons`** (axiom): adds "testimony is not certification": an agent's account of what it did is testimony, its verdict on its own work is self-assessment, and the judgment that work is done comes from an independent review.
3. **`premise-check`**: the hearsay rule gains "Testimony is not certification" (a relayed "done" passes only with an independent review of the deliverable named as its source; otherwise `REVISE`, cured by commissioning that review), and review step 4 checks authority both ways (no _ultra vires_ and no abdicated question). The critique guide gains the Self-Certification and Abdicated Question defect classes. The gate's arming, blocked and send-check messages carry both checks.
4. **`ida` agent**: "Command what you delegate": every brief hands over authority and names the review; the briefing agent answers settled questions itself and sends unreviewed "done" back for review.
5. **Outgoing review gate**: the refusal now mints the report id (`outgoing-<first 12 hex of the text digest>`), saves the exact text beside the gate state, and prints the full `verdict.py` command with `--judged-file`, so no checker invents an id.
6. **Review that holds the user's standards** (2026-12-01): `wf-dialectical-review` gives work that changes what an agent knows, decides or runs, and anything put to the user for approval, the rule-compliance lens from a non-author, and every verdict names the lenses that ran and any that were missing. `wf-rbg` loads the user's rulings, states the plainest design from the ask before reading the work or its reasoning, treats anything beyond it as a breach unless the plain design is shown to fail, and reads the components a change hands work to. `single-source-of-truth` adds one owner per decision. `premise-check` relays an approval item only on a rule-compliance verdict, and a claim that work breaks or meets a rule only with the rule's text cited (a coordinator relayed a flagged "fault" without checking the definition it was said to break, then answered Nic about that definition from recall: "YOU DONT GET TO FUCKING GUESS"). The `ida` agent tells the user, in one line with the result, when a review missed what its lens covers or a brief commissioned the wrong lens. Rejected: a new gate or check (no new mechanism); making the coordinator re-review the work (one component, one job).

### Consequences

- Good, because every thread and coordinator gets the rules from the plugins, and every message to Nic is checked against them by the gate already in place.
- Good, because a worker's "done" can no longer reach Nic without an independent review on the record.
- Bad, because each relayed "done" now costs a review; the composed workflow sizes that review to the work's risk.
