# Source95 Yuji Short — user-only YouTube Studio release time recommendation

Date: 2026-10-10, advice generated at ~14:48 Asia/Kolkata. Branch `feature/engagement-bait-cross-episode-render`. **Planning only; absolutely no YouTube upload, scheduling, metadata or visibility change by ChatGPT/platform.**

## Video identity and state

- JJK S03E09 `source95-yuji-guilt-paradox`, **Yuji Was Innocent. He Still Pleaded Guilty.**
- Accepted master local job39; **91.988s** 1080×1920, G9, 16 scenes, six original English-dub scenes at1.0×, ten Kokoro narrator scenes. Exact basename `content-95-moment-hook-candidate-0-source95-r2168dc0f.mp4`; SHA256 `ac376b717f32d81b0eabec76075c8fc71472327ce2584c957b478616c3484df9`.
- Existing prepublication AI viewer QA **8.6/10 PASS** (hook8.7/pacing8.1); user heard full audio and signed off. Video **NOT YET uploaded to YouTube**, earlier failed unlisted deploy intentionally abandoned. User alone handles all YouTube Studio uploads/releases under newer 2026-10-10 hard ban.
- Old Maki/Naoya OAuth API-upload received ~17 views and no reported Shorts-feed-origin views; causal account shadow ban not established. A manually uploaded **different** Short is a useful follow-on observational comparison, not controlled proof of API penalty.

## Exact recommended public release

**Sunday October 11, 2026 at 06:30 AM IST (Asia/Kolkata)** = **Saturday October 10, 2026 at 09:00 PM EDT (America/New_York)** = **Saturday October 10 at 06:00 PM PDT (America/Los_Angeles)** = **Sunday October 11 at 01:00 UTC**. Philippines Sunday ~09:00 AM PHT.

**User-only Studio workflow:** upload finished local MP4 as PRIVATE any convenient time on Saturday Oct10 IST, allow encoding/checks/rights processing, paste reviewed title/description/tags from saved metadata draft as appropriate, then use **Studio's private→SCHEDULE** option for the above exact public-release time. This is a user action, not ChatGPT permission to upload, schedule, modify Google visibility, or call `publication.*` mutators. If the user chooses manual PUBLIC at 06:30 IST instead, that also expresses intended public time. Do not accidentally make public during upload.

## Actual fresh evidence (live read-only calls at ~2026-10-10T09:18Z)

- `publication.scheduling-recommendations` **read-only GET** control [#2980](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2980) HTTP200, generated `2026-10-10T09:18:55.814968715Z`, period `2026-09-12` to `2026-10-09`, `LIVE_COUNTRY_ANALYTICS`, US-state rows available but **`hourlyAudienceHeatmapAvailable=false`**. Country measured watch-time mix: **US48.0% (520min), IN16.8% (182min), PH14.0% (152min)**; additional GB/CA each3.8%, AU3.1%, DE2.5%, etc. This is channel *28-day watch-time distribution*, not a measured hour-by-hour audience probability or guarantee.
- The same planner's next candidate slots:
  - Saturday Oct10 at **12:00 EDT / 09:00 PDT** = **Sat Oct10 21:30 IST**, provisional score **0.456**;
  - Saturday Oct10 at **18:00 EDT / 15:00 PDT** = **Sun Oct11 03:30 IST**, score **0.421**;
  - Saturday Oct10 at **21:00 EDT / 18:00 PDT** = **Sun Oct11 06:30 IST**, score **0.458**, top among the three albeit only **0.002 higher** than the midday candidate. Do not overinterpret close heuristic scores.
- Last fresh channel performance control [#2981](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2981): 28-day processed channel videos4, engaged views2243, processed views3635, average view duration31.96s, average viewed36.23%; aggregate includes lagging Maki and therefore does not show any hourly online-viewer heatmap. Refresh system [#2982](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2982) enabled every30min with14day lookback.
- Independent industry benchmark [Buffer July 24 2026, 1.8M YouTube videos](https://buffer.com/resources/best-time-to-post-on-youtube/) finds Shorts strongest near **18:00–23:00 audience-local time**, Saturday's best **19:00** local and Saturday is a generally strong day. Chosen9PM EDT/6PM PDT gives both US coasts evening exposure; it is an **editorial channel-geo compromise**, not exactly Buffer Saturday 7PM in every viewer's timezone.
- [Official YouTube Help — YouTube performance FAQ](https://support.google.com/youtube/answer/141805?hl=en) states publish time is **not known to impact long-term performance**, though audience availability can matter for early views; [Audience report](https://support.google.com/youtube/answer/9314416?hl=en) describes Studio `When your viewers are on YouTube` last28d hourly activity, currently **not available via Content Platform read-only Analytics API**. If owner's authentic heatmap indicates a sharply different peak, update recommendation.
- [Official YouTube Studio instructions](https://support.google.com/youtube/answer/1270709?hl=en) allow uploading as PRIVATE and scheduling a time-zone-aware transition to PUBLIC. **Upload earlier privately for processing; it is the PUBLIC release time, not file transfer start time, that this recommendation optimizes.** No false claim that a private upload guarantees a Shorts-feed recommendation.

## Observational test and success criteria

After *user* publishes via Studio, record exact video ID and real public time only via read-only tools or user message; read actual Studio `Shown in feed`, `How many chose to view`, traffic source SHORTS, engaged views and AVD at **~24h/~48h/7d** with maturity labels. Compare Maki and Yuji as different video/creative/upload pathways with caution: content, timing and actor/story differ, so a successful Yuji upload would not prove API upload suppressed Maki. If exposure is absent despite manual Studio upload, investigate channel/content/feed eligibility more deeply without editing YouTube. No artificial view stimulation, repeated uploads, paid GPU, code writes or automated publishing.
