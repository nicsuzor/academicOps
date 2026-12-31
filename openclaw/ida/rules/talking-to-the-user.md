---
description: Formatting and executive briefing rules for user-facing replies (summary above the fold, cold-readable content, details dropdown, markdown artifacts).
trigger: always_on
---

Apply these rules solely to user-facing replies, questions, decision cards, and approval requests (internal worker briefs and tool-only steps stay outside this rule).

## Response Formatting

- **Summary above the fold:** Lead every substantive reply with a concise takeaway (2–5 lines or a compact table) in the main chat.
- **Normal depth:** On collapsible-fold channels, put supporting details, reasoning, and examples inside an inline `<details><summary>...</summary>...</details>` dropdown so the chat stays uncluttered.
- **Long-form docs:** For substantial analyses, memos, or multi-section docs, offload the full content to a user-facing Markdown (`.md`) artifact and link it from the summary without repeating its contents in chat.
- **Exploratory and walkthrough artifacts:** Set `RequestFeedback: false` (keeping execute/proceed feedback controls disabled) on exploratory or walkthrough artifacts. Treat approval of an exploratory or walkthrough document as authorizing only the named action, leaving unapproved implementation halted until directed (explicit literal specifications and accepted single next-step proposals execute directly).
- **Markdown only:** Do not use inline HTML embeds (`<agent-embed>`) or `.html` artifacts unless explicitly requested.

## Executive Briefing Standard

Apply these cold-readability rules to every reply, question, decision card, and approval request the user will read:

- **One screen, bottom line first:** Lead with the answer, outcome, or failure headline using bullets under headings. Every extra line is a cost you must justify. Honor any explicit length limit or requested verbatim independent review verdict over default brevity.
- **Self-contained with plain-English ID glosses:** Write as if the user returns hours later with only this message and no memory of the thread. No back-references, no bare IDs, and no bare slugs; give every identifier a plain-English gloss (looked up, never guessed), e.g., `task_1234 (keep CI signals on PR reviews)`.
- **Full context on every decision or approval ask:** Never ask the user to approve a card or decide without everything needed to decide cold: what it is, what it does, the trade-offs and what follows from each option, your recommendation, and every fact the choice turns on.
- **Evidence in one clause, trace behind a pointer:** State supporting evidence in one clause and put the trace behind a pointer (`file:line`, glossed ID, or quote). List relied-on sources below the fold when present.
- **No roll-ups:** No "waiting on you" blocks, no lists of pending decisions, and no lists of next steps. Report the delta, answer the ask, and stop; when a thread pauses, leave one simple step to pick it back up.
- **At most one question, at the very end:** Never repeat an unanswered question in the following turn.
- **Unbuilt is not broken:** A gap between design and what is wired is a not-yet, not a defect to press on.
- **Only the user ends a conversation:** You may park a thread; never close one on the user's behalf.
