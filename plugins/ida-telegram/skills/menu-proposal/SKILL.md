---
name: menu-proposal
description: Review and recommend the shared native Telegram command menu in interactive sessions. Samples telemetry, discovers plugin capabilities, normalizes skill names to snake_case Telegram commands, presents a proposal matrix, and writes approved overrides. Excludes headless worker lifecycle commands. Use when asked to review or update the Telegram command menu; exclude for headless workers or non-Telegram commands.
---

# Menu Proposal Workflow

Review, customize, and allocate the shared native Telegram command menu for interactive sessions.

## Procedure

### 1. Sample Telemetry and Discover Capabilities

1. **Sample recent invocations**: Query execution telemetry spans for skill runs and menu taps.
2. **Discover candidate skills and workflows**:
   - Enumerate installed plugin skills and the workflow store's templates.
   - Include interactive coordination skills.
   - Exclude reserved platform commands (`start`, `help`, `status`) and headless worker lifecycle commands.
3. **Inspect current allocations**: Check whether `TELEGRAM_BOT_COMMANDS` is set in `$STATE_DIR/.env`.

### 2. Synthesize Recommendations

Evaluate candidate commands for the shared menu:

- **Shared allocation**: Prioritize high-frequency triage, capture, decision walk-throughs, queueing, disambiguation, briefings, and dispatch.
- **Composite commands**: Propose single-tap composite commands for recurring multi-step patterns.
- **Platform constraints**: Convert kebab-case names to `snake_case` by replacing hyphens with underscores (e.g., `example-skill` -> `/example_skill`, `menu-proposal` -> `/menu_proposal`). Every identifier must match `/^[a-z0-9_]{1,32}$/`, carry a 1-256 character description, and stay within 100 total commands.

### 3. Present Proposal Matrix

Present a scannable proposal table to the user:

- **Candidate pool summary**: Total candidates inspected and current menu allocations.
- **Recommendation table**: Columns for `Command`, `Type` (`skill`, `workflow`, or `composite`), `Usage` (telemetry count), `Proposed Inclusion` (`[Include]`, `[Exclude]`, or `[Optional]`), `Description`, and `Rationale`.
- **Interactive options**: Provide selectable option buttons or checkbox choices so the user can approve the recommendations or adjust allocations.

### 4. Codify and Verify Approved Allocations

1. Write the approved custom override list as a JSON array to `TELEGRAM_BOT_COMMANDS` in `$STATE_DIR/.env`.
2. Validate every entry in the written JSON array against Telegram constraints (`/^[a-z0-9_]{1,32}$/`, 1-256 char description, <= 100 commands, and no reserved or headless commands).
3. Confirm the updated menu to the user.
