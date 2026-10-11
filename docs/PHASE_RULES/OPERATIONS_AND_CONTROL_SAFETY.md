# Cross-cutting operations, GitHub, deployment, media access and notifications

**NOT a new production phase.** Apply only when any active phase needs a real control action or external side effect. Complete phase ownership remains P01–P07.

## Mandatory targeted reading
- Root/global/this contract and active phase contract.
- For every control endpoint or automation: entire relevant current section in `docs/PLATFORM_CAPABILITIES.md`; actual current API/action schema, side effects and source identity.
- For notifications: `docs/PLATFORM_NOTIFICATIONS.md`, `docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md`, and `docs/MEDIA_JOB_NOTIFICATIONS.md` when worker events, no unsupported assertions about Telegram delivery.
- For GitHub/hosted checks: `docs/GITHUB_ACTIONS_POLICY.md`; read appropriate repository workflow code, branch and last commits. No automated hosted runs without user approval; local updater is normal deployment validation gate.
- For media and costs: `docs/RENDERED_SHORT_ACCESS.md`, `docs/CHATGPT_MEDIA_BRIDGE.md`, `docs/R2_COST_GUARD.md`, `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md` **when the active operation touches that area**. Read current code when modifications are contemplated.
- For publishing: `docs/YOUTUBE_PUBLICATION_READINESS.md` current no-ChatGPT-YouTube-writes rule; no historical authorization override.
- For durable changelogs: `docs/PROJECT_CONTINUITY.md`, `docs/FUTURE_CHAT_HANDOFF.md` for relevant decisions/handoffs; include exact runtime result in the active phase run.

## Required safety
Use the connected GitHub active latest feature branch, keep previous validated behavior, source fingerprints, durable queues and caches. Check existing state before duplicate work; report limitations rather than run repeated fallback jobs. No paid service, sensitive credentials, source replacement, deployment or upload without permission when required. User's current operating restriction is ChatGPT does not upload or publish to YouTube at all. Updates do not grant new authorizations.

For Telegram messages, actually distinguish HTTP202 ACCEPTED / PENDING from independently verified DELIVERED; keep separate visually bounded HELP / ASK / PERMISSION 🟧 for genuine required help or 🟩 for none. A mere phase retry failure after loop3 must be explained to the user, not buried in operations status. Control failures remain with original active phase; do not add an "operations phase" to reset its loop counter.

The application/platform may require further machine-enforced checks in a separately authorized engineering change; documentation alone does NOT guarantee that another model read files or that server-side guards exist.
