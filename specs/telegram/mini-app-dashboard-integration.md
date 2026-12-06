---
title: Telegram Mini App Operator Experience and Agent Bridge
status: ready
---

# Telegram Mini App Operator Experience and Agent Bridge

The Telegram Mini App provides an embedded mobile and desktop supervisor surface over `/api/app/*` for live cognitive orientation, asynchronous question resolution, tool permission gating, PR diff inspection, and session steering. Full request/response schemas live in `plugins/ida-telegram/src/web/routes.ts` and `plugins/ida-telegram/README.md`.

## Bridge route surface

- **Authentication:** `POST /api/app/auth` validates signed Telegram `initData` against `allowFrom` and issues an `HttpOnly`, `SameSite=Strict`, `Secure` session cookie (`ida_session`).
- **Snapshot hydration and details:** `GET /api/app/anchor` (cognitive anchor, token metrics, recent turns), `GET /api/app/questions` (pending questions), `GET /api/app/review` (pending permissions and review items), and `GET /api/app/details/:id` (expanded detail payload).
- **Reactive event stream:** `GET /api/app/events` streams `text/event-stream` frames (`anchor`, `question_posted`, `question_resolved`, `permission_requested`, `permission_resolved`, `turn_recorded`) with monotonic `seq` IDs, 15-second keepalives, and reconnection replay via `Last-Event-ID` or `?since=<seq>` (falling back to snapshot hydration when the gap exceeds buffer capacity).
- **Operator actions and steering:** `POST /api/app/questions/answer`, `POST /api/app/questions/close`, `POST /api/app/review/permission`, `POST /api/app/review/pr`, `POST /api/app/message` (inbound steering directive), and `POST /api/app/stop` (high-priority halt interrupt).

## Invariants and security boundaries

- **Positive security perimeter:** Every `/api/app/*` route other than `POST /api/app/auth` requires a verified `ida_session` cookie, bearer/`X-Bridge-Token` bridge secret, or verified Cloudflare Access JWT assertion, attributing every action to an authorized operator.
- **Monotonic ordering and cross-surface idempotency:** Every snapshot and SSE frame carries a strictly increasing integer `seq` for total ordering and gap recovery. Question and permission resolutions are idempotent on `question_id` / `permission_id` and synchronize across Telegram chat cards (locking widget state or clearing inline keyboards).
- **Fail-closed 300-second permission gate:** Pending tool permission requests automatically expire after `300s` (or on restart) into `status: "expired"`, denying tool execution so abandoned sessions never authorize tools.
- **Honest interrupt dispatch:** `POST /api/app/stop` guarantees high-priority delivery of an interrupt prompt into the active session context; it does not claim physical preemption of running external subprocesses.
