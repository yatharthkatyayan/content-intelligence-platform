# Anime Moment Lab — P07 live unscheduled uploads, metadata draft, and publishing gate (2026-10-20)

**Status: LIVE INVENTORY VERIFIED; METADATA DRAFTED; NO YOUTUBE WRITE OR SCHEDULE CONFIRMED.**
User's present request: check uploaded but unscheduled YouTube videos, fix title/description/tags, and schedule for views. This per-request authorization is recorded; however the actual production OAuth and control bridge described in `docs/PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md` are read-only and the runtime has no direct authenticated YouTube Studio/API write capability. Do not report metadata applied or video scheduled.

## History-first and current branch
- Branch: `feature/engagement-bait-cross-episode-render`; inspected root `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, `docs/PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md`, `docs/YOUTUBE_LIVE_API_PREFLIGHT.md`, and `docs/YOUTUBE_VIDEO_METADATA_TAG_SELECTION_STANDARD.md`.
- Reused historical #5278 and #5280 direct Google P07 workflow; considered accepted Geto V7 visual QA and exact V8 P05 JSON `docs/short-production-runs/2026-10-20-source87-geto-amv-square-fullbleed-p05-v8-all-bold.json` as content truth. Earlier six-part JJK recap uploads are already public, not private pending scheduling, per new live state.
- Fresh independent actual Google round trip: [#5464](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5464), requested **2026-10-20T16:44:43Z**; `httpStatus=200`; status `LIVE_YOUTUBE_API_PREFLIGHT_PASSED_WITH_STUDIO_CHECKS_PENDING`; owner channel **Anime Moment Lab** `UCTRpUFj2JlOaEmprYFjaylw`; APIs `channels.list`, `playlistItems.list`, `videos.list(snippet,status,contentDetails,statistics)`, `analytics.reports.query(day/video/country/province)`. Period 2026-09-22 to 2026-10-19, last actual processed row 2026-10-17; `apiDirectResponseVerified=true`.
- Live inventory **19**; **17 public**; only **2 private unscheduled**: `oQUKgZAqqhw` (Geto V8 private, no publishAt, no API region list) and `4HNK-tRCjpE` (Yuta vs Kurourushi private, no publishAt, explicitly **REGION_RESTRICTED** including US/India/GB and others). No `apiScheduledSlots`. All 4 source86 S02E01 recaps are now PUBLIC (not pending!). Data API cannot prove claim clearance; `studioRightsCheckPending=true`.
- Fresh P07 planner independently called as [#5465](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5465), direct new Google preflight, HTTP200, generated **2026-10-20T16:46:44Z**. Highest returned score among next three windows `0.472` at **2026-10-21 06:30 IST = 2026-10-21 01:00 UTC = 2026-10-20 21:00 EDT / 18:00 PDT**; other candidate **Oct 21 00:30 IST score .443**, **03:30 IST score .429**. Planner is geography/daypart heuristic, NOT YouTube hourly heatmap or guarantee. Latest processed day 2026-10-17. US 1,806, India 973, Philippines 903 views in country data, among most prominent geographies. Rights and manual Studio schedule reconciliation still pending.
- Explicit release gate: **No automatic schedule of blocked video**. Geto may be scheduled only after checking Studio Copyright/Restrictions/Checks and confirming final video is creator-approved (V8 is a grading-only iteration based on user-liked V7), no existing conflicting Studio-only slot, and write capability/user Studio control. If eligible, recommended next slot: **2026-10-21 06:30 IST**, then verify video state with a new direct `videos.list` response before claiming SCHEDULED.

## Video 1 — Geto V8, private, unscheduled (candidate)
- ID: `oQUKgZAqqhw`
- Studio editor: https://studio.youtube.com/video/oQUKgZAqqhw/edit
- Current live title (bad internal filename): `source87 jjk s02e02 geto amv square fullbleed cinematic v8 all bold`
- **Replacement title**: `He Underestimated Suguru Geto… Then Got Sent Flying 💀 | JJK`
- **Replacement description**:

  ```text
  This curse user thought Suguru Geto would keep his distance while the summoned monsters did the fighting. But Geto reads his opponent—and the final reversal says everything.

  A cinematic, creator-commentary highlight of Geto’s fight in Jujutsu Kaisen Season 2, Episode 2 (Hidden Inventory). Featuring selected original English-dub dialogue, original story-bridge narration, captions, and a full-bleed square edit.

  ⚠️ Spoilers for JJK Season 2, Episode 2.

  Anime Moment Lab — anime moments, JJK highlights, edited fights and character storytelling.

  #JujutsuKaisen #SuguruGeto #JJK
  ```
- **Studio Tags** (22, 329 ordinary joined-string characters, below 500 with quotation-accounting buffer): `suguru geto, geto fight, geto vs curse user, geto season 2, geto edit, geto amv, jjk s2e2, hidden inventory arc, jujutsu kaisen season 2, jujutsu kaisen, jjk, jjk fight, anime fight, anime highlights, jjk highlights, anime moments, anime edits, anime shorts, anime commentary, anime storytelling, anime moment lab, jujitsu kaisen`
- Metadata: language English (original dub), Entertainment; audience suggestion not made for kids, creator must verify. Thumbnail focus Geto close-up and flying-opponent reversal without misleading composite. Playlist anime highlights/moment edits if the owner already has a matching playlist. Do not assert public content, copyright-safe, or upload completed P06 aural QA.

## Video 2 — Yuta / Kurourushi (RESTRICTED, DO NOT SCHEDULE)
- ID: `4HNK-tRCjpE`
- Studio editor: https://studio.youtube.com/video/4HNK-tRCjpE/edit
- Existing live title: `Yuta Hid THIS Power… Until Kurourushi Forced His Hand 💀 | JJK` (already reasonable; do not forcibly replace without inspecting the real final uploaded video).
- **Optional candidate title for after rights review**: `Yuta Revealed His Hidden Power Against Kurourushi 💀 | JJK`
- **Provisional replacement description**, only if the video content checks match:

  ```text
  Yuta Okkotsu tried to keep his abilities hidden in the Sendai Colony. Then Kurourushi forced a dangerous confrontation—and Yuta had to reveal more than he wanted.

  An edited Jujutsu Kaisen fight highlight with creator commentary, original English-dub moments, and captions. Spoilers for the Yuta vs Kurourushi fight in the Culling Game.

  Anime Moment Lab — anime highlights, JJK moments, anime commentary and story-first edits.

  #JujutsuKaisen #YutaOkkotsu #JJK
  ```
- **Studio Tags** (21, 330 ordinary joined-string characters): `yuta okkotsu, kurourushi, yuta vs kurourushi, yuta hidden power, yuta fight, reverse cursed technique, sendai colony, jjk culling game, jujutsu kaisen, jjk, jjk season 3, anime fight, anime highlights, jjk highlights, anime moments, anime edits, anime shorts, anime commentary, anime storytelling, anime moment lab, jujitsu kaisen`
- Release: **BLOCKED pending exact Studio claim/region/rights investigation; do not schedule, dispute, or attempt visual/audio obfuscation**. Region restriction causes censored distribution and cannot be optimized away with title/tags.

## Execution / owner handoff state
- **Title/description/tag/schedule edits not performed in YouTube Studio or API**, since the only verified channel OAuth scope is read-only; prior platform P07 contract also explicitly reserves Studio changes for the user. The GitHub control issues only perform authenticated read-only live retrieval and planner calculations.
- User's request explicitly records desired future mutations; once a valid authorized YouTube write surface is available, apply per-video changes, check claims/visibility, schedule the eligible Geto video, and independently reread Google `status.publishAt` and `snippet` to verify. Skip blocked Yuta until rights resolution.
- Do not claim any best empirical hour or promised view lift from title/tags. No new media rendered, no existing files modified, no schedule or publication on YouTube.
