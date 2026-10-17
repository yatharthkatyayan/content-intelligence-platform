# P07 — User-owned YouTube Studio publishing and read-only performance feedback

> **2026-10-17 hard pre-schedule exit condition:** For **every** proposed Studio publication date/time, including one previously recommended but not yet scheduled, run a NEW direct authenticated read-only YouTube Data API **videos.list(status,contentDetails,statistics)** + owned channel inventory (with relevant video eligibility/territorial blocks/visibility), direct YouTube Analytics reports for current processed window, and reconcile existing manual Studio schedules and Content ID/restrictions. `youtube.analytics.sync` / local `youtube.analytics.videos` / country-only `publication.scheduling-recommendations` do **not** suffice; the revised feature-branch planner now also invokes direct live status/analytics checks and uses API publishAt occupancy, and was deployed with 178 passing selected tests, but actual 2026-10-17 live Data API preflight returned HTTP503 at owned-channel access; read-only OAuth reauthorization and subsequent Studio-only schedule/rights reconciliation remain required. See [mandatory evidence/fail-closed contract](../YOUTUBE_LIVE_API_PREFLIGHT.md). Without live round-trip evidence, do not recommend a specific best time; use `LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED`. Claim/licensing status may remain Studio-only; never certify unblocked from API alone. User alone uploads, schedules and publishes.


**SOP:** steps 26–27 and next cycle feedback. **Entry:** exact source P06 approved final export.

## Mandatory reading
- Root/global/this contract, `docs/NEXT_SHORT_CREATION_SOP.md`, `docs/YOUTUBE_PUBLICATION_READINESS.md` current top 2026-10-10 override, `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`, `docs/GENERATED_SHORT_SCORES.md`, `docs/SHORT_IDEA_BACKLOG.md`.
- `docs/PLATFORM_CAPABILITIES.md` read-only YouTube analytics and safe user file access, `docs/PLATFORM_NOTIFICATIONS.md` and `docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md` before notifications; active run and exact final file/QA/release handoff. Operations contract.

## Strict current permission boundary
User alone uploads, sets metadata, schedules and publishes in **YouTube Studio**. No ChatGPT YouTube API uploads, not even private/unlisted review; no automated scheduling, publication, metadata write or retry. Historical OAuth approvals and prior publishing experiments are SUPERSEDED by this current explicit rule. Sending a public/private upload is not implied by "continue". Share the safe completed file, recommended upload title/description/keywords and human Studio steps, but never claim publication happened without user's evidence.

## Exit
User-accessible exact accepted final file and video metadata/handoff delivered; recorded truthful publication status as USER_ACTION_PENDING unless user confirms actual Studio upload. For future feedback, read-only channel metrics with timestamps, evidence-based reach/retention learning, updated idea backlog and accepted experiments. Failure to see Shorts-feed distribution is an analytics finding, not a license to secretly republish. Publishing metrics work does not retroactively justify skipped P03/P05/P06 gates.
