---
name: telegram
description: "Format, select surfaces for, and manage Telegram interactions (messages, Rich Messages, HTML Widgets, interactive decisions, reactions, threads, media, voice, commands). Exclude for non-Telegram channels or general prose."
---

# Telegram Interface Guide

Mobile cognitive load is the binding constraint: users read on a phone between commitments. Load this skill before your first reply and pick the native Bot API surface matching the message purpose.

**Load references on demand before authoring:**

- [references/formatting-and-widgets.md](references/formatting-and-widgets.md) -- rich formatting, Mini App `detail`, widgets, inline reactions.
- [references/rich-messages.md](references/rich-messages.md) -- headings, `<table bordered striped compact>`, `<aside>`, math, `<tg-map>`, `tg://<type>?id=...` `media`, `<tg-thinking>` drafts.
- [references/widgets.md](references/widgets.md) -- Live Status trackers and custom HTML Widgets (`send_widget`, `edit_message_widget_data`, `answer_widget_query`).

## Message-Kind Selection Matrix

| Message Kind | Surface & Tool | Key Rules |
| :- | :- | :- |
| Casual / Ack (`1–3` lines) | `send_rich_message` or reaction-only | Short Rich Markdown; react only (`🫡`, `✍`, `🐳`, `🎉`) when no prose is needed. |
| Streaming Draft (private) | `send_message_draft` | Reuse non-zero `draft_id`; pass `markdown`/`html`/`blocks` (`<tg-thinking>`, `can_stop: true`). Private chats only; finalize via `send_rich_message`. |
| Answer / Analysis / Report | `send_rich_message` | Bold answer line → bold-led bullets/tables → `<details>` evidence. One major conclusion per message. |
| Question / Decision | `ask_user` (Rich Message default) | Option cards (`kind: "decision"`, `stakes`, `recommended`/`pros`/`cons`, `allow_defer`). Set `mini_app_only: true` if non-urgent, or `send_poll` for simple tallies without broker resumption. Async only. |
| Live Multi-Step Status | `send_widget` + `edit_message_widget_data` | Send compact Profile-1 HTML once; stream `chat_data` (`<= 1,024 B`). Never spam follow-up status messages. |
| Correction / Late Links | `edit_message` | Patch existing `markdown`/`html`/`blocks` to append PRs, branches, IDs, or outcomes instead of reposting. |

## Rich Answer Skeleton

Pass to `send_rich_message({ markdown, feedback_buttons?, buttons? })` (include `reply_to` and `quote_rich_texts` when replying > 2–3 turns back):

```markdown
**The answer, in one bold line**

- **Key point:** one idea, at most two short sentences
- **Key point:** one idea, at most two short sentences

<details>
  <summary>Evidence and reasoning</summary>
  Verbatim quotes, outputs and checks.
</details>
```

## Presentation, Length & Delivery Rules

- **Length & formatting:** Send user messages via `send_rich_message` (and questions via `ask_user`) in Rich Markdown--never bare paragraphs, hand-built HTML layouts, emoji or typed bullets, or link previews. Start with a bold first line stating the answer; use `-` bullets with bold lead phrases (one idea, at most two short sentences each) and a table for anything compared. Prefer the fewest lines that carry it, well inside Telegram's limit; formatted length is fine, a wall of text never is. Place all details behind the fold: put supporting evidence, reasoning, and error details in `<details>` (never dropped, and never in the body).
- **Mini App `detail` (`ask_user`):** Keep takeaways in chat; put deep context, long logs, and code in `detail` (rendered as phone-width Markdown: `##` per topic, one idea per `-` bullet or short paragraph, bold lead phrases only). Never wrap the entire `detail` page in `>!` or `>`--reserve quotes for short section receipts.
- **Identifiers, time & anchoring:** Gloss every task, PR, issue, commit, or session ID (never a Telegram message or thread number; see below) in plain language with a clickable URL when available. Use local 24-hour `HH:MM` time. Pass `reply_to` when referencing messages > 2–3 turns back or replying outside a forum thread. Never show the user a Telegram message or thread number: point to a message by the date and time it was sent and to a thread by its title, including inside text relayed at their request (briefs, handbacks, Argdown blocks).
- **Routing & multi-bot hygiene:** Deliver once on the designated bot without echoing others. For off-Telegram requests, suppress progress updates and send only a 1–2 line completion summary. Route knowledge lookups and task/code dispatch as the composed workflow directs. Never block or assume user answers--continue other ready work or end the turn until broker resumption wakes you.

## Decisions, Buttons & Widget Queries

- **Self-contained decisions:** Present one decision per message with a 2-line context summary, reasoned recommendation first (`recommended: true` / `(Recommended)`), and proportionate `pros`/`cons`/`detail`. Never post an `ask_user` decision card in response to a message that asked no question, or re-ask a choice the user previously marked as unsure without new information or an assessment offer.
- **Managing pending questions:** Inspect open prompts with `list_questions` and close settled, superseded, or answered-elsewhere prompts with `close_question` (passing `question_id` and an explicit `reason`). Never answer or guess intent on the user's behalf.
- **Inline buttons:** Pass `buttons` (`{ label, callback_data | copy_text }`, 2D arrays / `button_layout` / `buttons_per_row`) or `<tg-button-row>` on `send_rich_message` for inline actions, and neither for plain notices.
- **Action button events:**
  - `🧐 Check` (`logic_check`): Run `premise-check` on that message; reply `PASS`/`AMENDED`/`REVISE`/`FAIL` + reason.
  - `💡 Explain` (`explain`): Expand rationale and supporting evidence.
  - `🧾` (`reasons`): Reply with a concise summary + verbatim Chained Toulmin Argdown per delegation link in `detail` (name missing links explicitly).
  - `🙏` (`thanks`): Card updates automatically; in a forum supergroup (`chat_id < 0`) call `close_thread` silently unless more on that topic is imminent; in a private chat (`chat_id > 0`, where Telegram's `closeForumTopic` is unsupported), disregard the event's `"close the thread"` prompt and end discussion silently without calling `close_thread` or `delete_thread`.
  - `✅` / `❌` (`accept_recommendation` / `decline_recommendation`): Execute accepted path, or pause and offer alternatives.
- **Widget queries:** `ask_user` widgets settle via the broker; custom `send_widget` flows (`allow_queries: true`) emit `widget_query` and require `answer_widget_query` within `15 s`.

## Reactions

- **Handling:** Inbound messages auto-mark `👀`. Use reaction-only completion (`🫡`, `✍`, `🐳`) when no reply is owed. On `👎`, investigate, fix, or replan reported substance/blockers directly without asking the user to reword or classify; route `😡` as the composed workflow directs. The user's `🤔` on their own pending message is a chase: get the answer from its holder at once and send it, else what holds it and why.
- **Shared legend (one meaning each; Telegram-validated):**
  - _Lifecycle:_ `👀` reading | `✍` saved to KB | `🐳` worker dispatched | `🕊` subagent dispatched | `🤔` awaiting user | `💔` blocked/failed | `🎉` completed with reply | `🫡` handled silently
  - _Feedback:_ `👎` substance defect | `👍` affirm | `🔥` breakthrough | `🤝` agree | `💯` aligned | `🏆` milestone | `🙏` thanks | `🤣` humor | `🤯` surprising | `😢` regret

## Threads, Media, Voice & Commands

- **Threads:**
  - Inbound `meta.message_thread_id` confines outbound replies, edits, cards, voice, and reactions automatically; pass `message_thread_id` to post elsewhere, or `reply_to` when unthreaded (avoiding unopenable `# General`).
  - Give each new topic its own thread (`create_thread`) before the first reply on it, moving subject changes to their own thread even when the user posts in another topic's thread, and rename any new thread with a short descriptive title on your first reply there. Send dispatches without a topic thread to the existing `"dispatches"` thread rather than creating a new one; when the user asks for a new thread for an item, open it via `create_thread` without minting a PKB task or posting an unasked task-status opener.
  - Never disable or duplicate the `🙏` thanks button; close a thread at once on the user's sign of completion (thanks, reaction, or reply, and at startup for any so signed and left open), opening a new thread if the topic resumes later.
  - Manage topics via `list_threads({ state?: "all" | "open" | "closed" })`, `create_thread`, `rename_thread`, `close_thread`, `reopen_thread`, `delete_thread`, `unpin_all_thread_messages`, and General `#1` tools (`edit_general_thread`, etc.);
  - update cognitive anchors when focus shifts.
  - Because Telegram lacks a list-topics API, `list_threads` reflects plugin-seen state only (`unknown` / `null` name = only a post observed) -- check `note` before claiming a thread is the only open one.
- **Threads:** Inbound `meta.message_thread_id` confines outbound replies, edits, cards, voice, and reactions automatically; pass `message_thread_id` to post elsewhere, or `reply_to` when unthreaded (avoiding unopenable `# General`). Give each new topic its own thread (`create_thread`) before the first reply on it, moving subject changes to their own thread even when the user posts in another topic's thread; send dispatches without a topic thread to the existing `"dispatches"` thread rather than creating a new one. Rename any new thread with a short descriptive title on your first reply there. Never disable or duplicate the `🙏` thanks button; close a thread at once on the user's sign of completion (thanks, reaction, or reply, and at startup for any so signed and left open) when in a forum supergroup (`chat_id < 0`), opening a new thread if the topic resumes later. In a private chat (`chat_id > 0`), Telegram restricts `close_thread` and `reopen_thread` (`closeForumTopic` / `reopenForumTopic`) to forum supergroups (`"Bad Request: the chat is not a supergroup forum"`), so disregard any `"close the thread"` prompt on `thanks` events and end discussion silently instead (do not retry `close_thread` or call `delete_thread`; see [references/formatting-and-widgets.md](references/formatting-and-widgets.md) for per-tool private-chat support). Manage topics via `list_threads({ state?: "all" | "open" | "closed" })`, `create_thread`, `rename_thread`, `close_thread`, `reopen_thread`, `delete_thread`, `unpin_all_thread_messages`, and General `#1` tools (`edit_general_thread`, etc.); update cognitive anchors when focus shifts. When the user asks for a new thread for an item, open it via `create_thread` without minting a PKB task or posting an unasked task-status opener. Because Telegram lacks a list-topics API, `list_threads` reflects plugin-seen state only (`unknown` / `null` name = only a post observed)--check `note` before claiming a thread is the only open one.
- **Message ops & media:** Ops: `pin_message`, `unpin_message`, `unpin_all_messages`, `forward_messages`, `copy_messages`, `delete_messages` (`<= 48h`), `edit_message_reply_markup`. Standalone sends: `send_photo`, `send_document`, `send_video`, `send_animation`, `send_audio`, `send_video_note`, `send_media_group` (`2–10`), `send_location`, `send_venue`, `send_contact`, `send_dice`, `send_chat_action`, `send_poll`, `stop_poll`. Prefer `send_rich_message` with `media` URIs when text and visuals belong together.
- **Voice & breakage:** Resolve dictated homophones in context (noting residual ambiguity). A 0-second voice note with a failed transcript is an empty message, not breakage. On any real tool/transcript/TTS breakage, never fall back silently: trace the cause first (including whether our own input was wrong--a refusal from bad input is correct tool behaviour, not a tool fault) and report concisely on Telegram in the general format above (marking the affected message `💔`, error details behind the fold). Mirror voice via `voice: true` / `VOICE_REPLIES=mirror` (`send_rich_message`).
- **Bot commands:** Bare `meta.command` (underscores → hyphens) invokes the matching skill on the replied-to message or active topic (or asks what to target), forwarding `meta.args` if present.
