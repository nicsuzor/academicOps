---
name: peer-review
description: Peer review of research funding applications and academic submissions. Scheme-agnostic; fetches round criteria dynamically. Covers Detailed Assessor, General Assessor / College of Experts, and collegial draft review.
---

# Peer Review

Prepare evidence-based, signable peer reviews matching current round criteria. The agent drafts and verifies; the academic owns scores, net call, and submitted text.

## Core Rules

- **Framing precedes defects**: Establish what the document aims to achieve before criterion-level critique.
- **Evidence-based**: Cite application locations (page, section, line, or quote) for every claim.
- **Documented absence search**: Treat missing elements as critique only after documented synonym search.
- **Fetch round criteria**: Retrieve current scheme guidelines, bands, and weights fresh each round.
- **Human owns judgment**: Leave scores blank in drafts to comply with funding-body GenAI policies.
- **Evaluate feasibility, not unrun outcomes**: Assess whether the proposed design can test its claims, leaving what unrun studies will show open.
- **Route integrity breaches**: Report suspected research-integrity issues through official scheme channels, never in assessment text.
- **Single living draft**: Maintain one living draft per review; avoid duplicate version files.
- **Verbatim accuracy**: Use real, verified quotes or generic placeholders; never invent illustrative quotes.

## Five-Stage Workflow

### Stage 0: Intake & Setup

1. Capture metadata: scheme, round, application ID, candidate, title, role (`references/reviewer-roles.md`), deadline.
2. Check conflicts of interest (CoI) once across participants and references; flag any found.
3. Fetch scheme criteria, score bands, and character limits from the current handbook.
4. Extract text to the target review directory (e.g., `${ACA_DATA}/reviews/{scheme}/{appid}/` when configured) using a layout-preserving PDF text extractor. Inspect tables and budgets directly from the PDF.

### Stage 1: PREP (Probe-Driven Draft)

1. Read against analytical probes (`references/probes.md`).
2. Produce reading notes (`references/reading-notes-format.md`) with two separated layers: line-mapped facts and a private raw judgment block.
3. Draft criterion comments aligned with scheme bands (`references/review-guidance.md`), leaving scores blank.
4. Self-check: verify arithmetic, confirm paraphrase is marked, and exclude integrity allegations.

### Stage 2: VERIFY (Adversarial Verification)

Execute an independent cold check per `references/verification.md`:

- Run exact-string quote searches, recompute arithmetic with tools, and verify absence claims.
- Classify findings: CONFIRMED, UNSUPPORTED, or WRONG; assign severity (BLOCKER, FIX, NIT).
- Triage and apply fixes using narrow edits; verify diffs directly.

### Stage 3: Voice & De-template

1. Match the academic's voice and convert prep notes into signable prose per `references/voice-and-detemplating.md`.
2. Run whole-set de-templating across all reviews in the round to eliminate repeated phrases and AI artifacts.
3. Ensure quote accuracy and evidence anchors remain unaltered.

### Stage 4: Final Check & Submit

1. Execute pre-ready checklist: verbatim-quote exact-string search, spelling check, and budget verification.
2. Verification attaches to the verified artifact snapshot; re-verify if text is edited or regenerated afterward.

## Scribe Mode (Collegial Review)

For pre-submission drafts by colleagues:

1. Store materials in the target review directory (e.g., `${ACA_DATA}/reviews/{author}/` when configured).
2. Map author questions to line numbers in reading notes (`references/reading-notes-format.md`).
3. Budget feedback length to available time (lead with working elements, then one structural priority).
4. Quote the colleague's text directly rather than paraphrasing into labels.

## References

- `references/probes.md` -- Analytical probes for proposal evaluation
- `references/verification.md` -- Adversarial verification techniques and severity ladder
- `references/voice-and-detemplating.md` -- Voice registers and whole-set phrase deduplication
- `references/external-feedback.md` -- Distrust-default integration of external and model critiques
- `references/reviewer-roles.md` -- Detailed Assessor, General Assessor, and collegial reviewer scopes
- `references/review-guidance.md` -- Feedback taxonomy, scoring bands, and anti-bias drafting
- `references/review-template.md` -- Assessment markdown template
- `references/reading-notes-format.md` -- Factual map and raw judgment structure
- `references/platform-instructions.md` -- RMS, ERC, SNSF, and NHMRC submission guidelines
