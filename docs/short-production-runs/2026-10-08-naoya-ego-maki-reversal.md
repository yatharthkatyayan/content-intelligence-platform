# Source94 — YouTube Roast-First Maki Short — 2026-10-08

Status: **RENDER QUEUED — NOT YET QA-PASSED OR UPLOADED**

## User authorization and accepted working standards

- User explicitly approved integrating YouTube-first hook/roast/tone strategy as a mandatory new SOP gate and creating the new experimental Maki Short.
- User permits **multiple substantively different Shorts**, with retention comparisons after public viewer data exists. The old three-verdict source94 media job **#30** and 86.959-second MP4 remain untouched and unpublished.
- User can manually make uploaded videos public. This authorizes **uploading unlisted after passing AI QA**, not public/scheduled finalization by the platform. `YOUTUBE_PUBLICATION_WRITE_ENABLED` remains OFF pending safe future activation; do not upload a failed QA candidate.
- **Hard AI QA threshold:** overall >=8.5/10, first-seconds hook >=8.0, pacing/retention >=8.0, zero critical editorial/audio/technical defects. Gate enforced by existing agent-operated rendered video QA, **not** new database code.
- **Mandatory G9:** premium SDR grade `PREMIUM_SDR_MAX_RICH` from the accepted source94 grading tests. Worker now defaults missing pictureGrade to G9 for `local-media:` anime requests and honors explicit exceptions, with source picture processing **before ASS caption burn**. Non-anime/IMAGE defaults remain unchanged. Local updater deployed commit `8f03ab948974d324080828df810ed4c5bb3a825e` and normal updater gates completed (issue **#1878**). Authoritative future anime JSON should still specify G9 explicitly.

## Source and baseline

- Source: **Jujutsu Kaisen S03E04**, sourceContentId **94**, authoritative source fingerprint `ac921b35bf2b24e897274678458b9a1a3b487857c668b0ebbe43f40043accc54`.
- Episode workflow **#9**, status `READY/PREPROCESSING_COMPLETED`, verified transcript and Episode Intelligence complete; confirmed live issue #1868.
- Existing mature 3-verdict edit: completed job #30 `content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4`, 86.959s, prior viewer score 8.0 overall / pacing 6.8. **Do not overwrite it.**
- Analytics refresh control #1866 succeeded for 3 published existing Shorts, but one YouTube individual video returned transient 500; treat partial data carefully and do not claim new tone has proven superior.

## New Stage 14A — Audience/Tone Strategy decision

Chosen **trial AB (roast hook + compact emotional stakes + earned fight reversal)**, distinct from Reddit-style three-verdict morality trial:
- viewer sees Naoya condescending, with his real Toji insult in the opening;
- **Mai's final request and clan attempted killing** quickly establish Maki's anger, not a long childhood recap;
- escalation shows armed clan confrontation and fight action;
- Naoya overconfident in speed/technique; Maki solves Projection Sorcery;
- preserve her verified `Sorry. Can you repeat that?` original-source payoff, followed by concise roast tag.
- First test uses only **verified source94 assets** rather than inventing unverified cross-episode old-treatment footage. A dedicated past-versus-present cross-episode Short stays in backlog as a separate experiment after actual media checks.
- Editorial performance aim: immediate clarity and receipt, remove 5–20s dull exposition, ~60s visual and speech pacing. Predictions are hypotheses, **not measured YouTube retention**.

## Authoritative package/script/plan checkpoint

1. `docs/short-production-runs/2026-10-08-source94-naoya-roast-editorial-package.json`: appends `naoya-ego-maki-reversal` to the existing package; **keeps `maki-three-verdicts` intact**. Submitted by control #1874 HTTP 200.
2. `docs/short-production-runs/2026-10-08-source94-naoya-roast-editorial-script.json`: 11 beats, verified source anchors and short creator roast. Submitted by control #1875 HTTP 200.
3. `docs/short-production-runs/2026-10-08-source94-naoya-roast-final-plan.json`: 13 ordered scenes, ~60.186 seconds planned, original-aligned authoritative dialogue words for five source-audio scenes. Includes instant Naoya condescension, Toji dismissive receipt, Mai flashback, clan combat, 24-motion reveal, original Maki comeback. Submitted by control #1876 HTTP 200; **preview #1877 HTTP 200** materialized `creativePlan.scenes=13`.
4. The standard persistent `moment.queue` action succeeded, control **#1879**, candidate index **1**, key **`naoya-ego-maki-reversal`**, media job **#35**, status **QUEUED**, output `content-94-moment-hook-candidate-1-naoya-eg-r6f8a5886.mp4`; original media job #30 remains independent.

## Next existing SOP stages — active

- Stage 22: poll `media.job` **#35** and verify exactly one render. Do not requeue unnecessarily.
- Stage 23: inspect real result via `review.metadata`, `review.frames`, audio objective checks and artifact link. Verify the worker actually applied **G9** to source footage; no invented audio listening.
- Stage 24: complete AI viewer score with hook/pacing threshold. Any failure -> revision, not upload.
- If QA PASS, activate writer safely and stage an **unlisted** YouTube review copy. User will make video public. Confirm upload privacy is unlisted/private and correct Anime Moment Lab channel before telling user to publish.
- No public YouTube publication by the agent, and no assertion the Cloud API project passed public-upload audit.

## Other retention portfolio variants (not queued)

- Pure Naoya roast: lean sarcasm with less Mai context, separate narrative/editorial product.
- Maki past vs present: genuinely separate earlier-episode mistreatment footage with verified source proof, emotional payoff.
- Zenin/Toji clan-history callback: lore-heavy angle requiring fresh evidence and stronger first-three-second hook.

## Actual episode frame inspection before rendered QA

- Control **#1883** fetched three real original analysis-proxy frames at **1284.705, 1287.661, 1289.455s**. They show Naoya/Maki kinetic confrontation, running and large moving destruction; **FIT_BLUR preserves important wide composition**.
- Control **#1884** yielded actual frames at **1408.725 and 1411.306s**: fast close-range punch/reaction featuring Naoya and Maki, with a strong real face-reaction shot; use subject-safe portrait treatment.
- Control **#1885** showed **1427.343s** as a visually intense impact shot of Naoya's face, but **1430.339s is a black transition frame**. This is a potential **QA-blocking black hold near the final Maki payoff**. Do **not** assume the current first render passes QA. Inspect the final actual video near that scene; if black hold is present, revise the source window **1425.0–1431.0s** to an earlier complete action span or replace that narration scene with another verified moving action/reaction while preserving narrator timing. Rescore after rerender, no upload unless resolved.
- Do not make static claims based on noisy ASR. Source-audio anchor word verification came from the already validated source94 editorial plan.


## Stage 22–25 — initial render completed, AI visual QA failed, focused revision queued

**Render v1:** control #1887 confirms media job **#35** COMPLETED successfully at 2026-10-08 10:07:54 UTC, output `content-94-moment-hook-candidate-1-naoya-eg-r6f8a5886.mp4`. Review metadata control **#1888** verifies **65.271 seconds**, **1080x1920**, **24000/1001**, 43,009,050 bytes, audio present, SHA256 `d0b3b96c90632f6a6cb87c5a826a0b2b658823cbe7d292659a0cf4d3c01bdf4e`.

**Actual source/frame QA:** controls #1889 (0–18s), #1890 (20–43s), #1891 (43–64s) returned actual JPEG bytes from the rendered MP4 and were visually inspected. Positive evidence: first-second extreme eye/action imagery; Mai request and visible caption contrast; contextually matched clan / Maki visual receipts; Naoya action, facial fear/impact and Maki final portrait. Captions are generally visible and centrally placed, and full frame is vertical SDR. **Critical defect confirmed:** output video frame at **56.265s** is **entirely black**, from source black transition near 1430s, during the final pre-payoff narration. Additionally, output around 15.62s showed a low-information distant seashore wide shot after Mai's wish, threatening the early retention goal. This is **AI QA FAIL**, withhold any YouTube upload. Do not invent a full numeric viewer score or subjective audio-listening verdict before final complete review.

**Focused v2 revision, preserving all source audio anchors and original master:**
- `docs/short-production-runs/2026-10-08-source94-naoya-roast-editorial-script-v2.json`, persisted with control **#1892** HTTP 202;
- `docs/short-production-runs/2026-10-08-source94-naoya-roast-final-plan-v2.json`, persisted with control **#1893** HTTP 202;
- v2 preview **#1894** HTTP 200, 13 scenes;
- **replace early static Mai beach narration** by a shorter four-second `785.394–789.394` Ogi lethal attack clip, original dialogue muted, over narrative “The clan wanted Maki dead. Mai paid the price. Naoya? Still talking.” The Mai SOURCE_AUDIO request still precedes this scene and retains verified original audio;
- **shorten black-transition risk** from source `1425.0–1431.0` six seconds to `1425.0–1429.0` four seconds; narration shortened to “He judged her against Toji. He missed what Maki could do.”;
- other scene windows/payoff same; accepted G9 retained automatically by deployed local-anime renderer.
- Queued revised render through persistent `moment.queue` with `forceReplan=true`, control **#1895** HTTP 200: media job **#36** QUEUED, output `content-94-moment-hook-candidate-1-naoya-eg-r90e980ca.mp4`. The original failed-QA MP4 #35 remains as a separate comparison, and old serious verdict master #30 untouched.

**Next phase:** monitor #36 without duplicate queue; inspect actual frames at early 5–20s and final ~50–60s, objectively check loudness and source dialogue/caption coverage, complete AI QA ledger and only then consider unlisted upload. Never mark #35 publish-ready.

## 2026-10-08 phased handoff — ACTION REQUIRED

- Control #1896 returned revised creative-render media job **#36 PROCESSING** at 2026-10-08 10:13 UTC; **do not submit duplicate jobs**.
- Human-friendly Telegram control issue **#1897** created ACTION_REQUIRED notification event **#585**; issue **#1898** verified **DELIVERED**, one attempt, 2026-10-08 10:14:52 UTC.
- Phase boundary is safe while background job finishes. Next chat/request **"continue Naoya roast QA phase"** should check job #36 directly, then review the *actual revised MP4*, including missing caption spans, measured objective audio, G9 grade, first 20 seconds, final 50–65 seconds and the no-black fix. If material defects remain, revise the authoritative plan and re-render. Keep the original serious #30 and v1 failed #35 untouched.
- Until actual QA PASS, **NO YouTube upload or public publication**, even though user authorized a future unlisted upload after the existing AI QA gate.

## Continuation QA checkpoint — job #36 completed (2026-10-08)

- Rechecked active GitHub branch and run history before resuming; original control #30 and failed v1 #35 remain separate.
- Control issue **#1900** confirmed corrected media job **#36 COMPLETED** at **2026-10-08 10:17:26 UTC**, output `content-94-moment-hook-candidate-1-naoya-eg-r90e980ca.mp4`. Its revision is `90e980cab37a9f675848355a6b4dfc36bfa127c3d3a9652e715c45547220abc9`, no retries reported.
- Control **#1901** `review.metadata` returned HTTP 200 for this **actual revised MP4**: **60.062 seconds**, **1080×1920**, **24000/1001 fps**, 42,701,790 bytes, **audioPresent=true**, SHA256 `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`.
- Control **#1902** `review.loudness` returned **-14.43 LUFS integrated**, **-1.78 dBTP true peak**, **3.4 LU loudness range**. These satisfy normal objective audio mastering targets; subjective audio listening remains unverified.
- New actual-MP4 frame reviews were requested for early/middle/final windows and dense final black-transition investigation, control issues **#1903–#1906**. Their visual results and the complete mandatory AI viewer score remain pending; do not call this QA PASS before inspecting them. No YouTube upload/publication authorized until QA PASS.

## Stage 23–25 final v2 QA verdict — 2026-10-08

- **Stage 23** actual v2 MP4 metadata: job #36, artifact SHA256 `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`, 60.062 sec, 1080×1920, native 24000/1001, audio present. Source: live control #1901.
- **Objective audio**: -14.43 LUFS integrated, -1.78 dBTP true peak, 3.4 LU LRA, control #1902. No direct subjective listening possible in ChatGPT; do not state that voice/mix was verified by ear.
- **Stage 24 AI viewer score PASS** documented completely in `docs/GENERATED_SHORT_SCORES.md`: 8.54 weighted / **8.5 published editorial rounded score**, **8.3 first-second hook**, **8.2 pacing/retention prediction**, no observed critical defects in the frame/audio-metadata checks. Real YouTube retention is not yet available.
- Direct MP4 frame reviews #1903 early, #1904 middle, #1905 last, #1906 sampled black-transition window, #1907 first ~7 seconds, #1908 and #1910/#1911 caption close-up. Confirmed original Maki source-dialogue caption **“CAN YOU REPEAT THAT?”** at video ~54.596 seconds. The previous fully black source transition (v1 at ~56s) is replaced by on-screen Maki at v2 ~56.34–56.58s. Sampled inspection does not equal continuous blackdetect proof.
- First 20s gained energetic Ogi fight shots in place of long seashore still, addressing v1's identified primary retention defect. At ~19–24s there remains a slightly slow but relevant Maki/clan framing; current pacing score 8.2 reflects that noncritical risk. Maintain measured quality and do not force more editing without new evidence.
- **Stage 25** focused creative iteration now complete: v1 job #35 rejected, v2 job #36 passes prepublication AI QA, old three-verdict #30 remains intact.
- **Next**: account/channel/queue-readiness read-only probes, then create strictly unlisted review upload ONLY if runtime publication write switch is safely enabled and no unforeseen existing queue jobs would upload without QA. User alone controls public visibility; do not call publication.approve. User may first watch private R2 preview through `media.rendered-access` (#1909 verified status AVAILABLE). Retain copyright/content-ID cautions.

## Upload safety integration — 2026-10-08

AI QA passed and recorded in `docs/GENERATED_SHORT_SCORES.md`. Read-only checks: control #1912 found zero unlisted queue entries; #1913 verified upload and manage OAuth scopes; #1914 verified Anime Moment Lab `UCTRpUFj2JlOaEmprYFjaylw`. Private R2 review copy status `AVAILABLE`, control #1909. The user's explicit upload permission is **unlisted/private only; they will change to PUBLIC themselves**.

Initial `publication.create-media-job(36)` control #1915 failed HTTP **500** because the existing full publication write flag is OFF; therefore **no upload occurred**. Mandatory blocker Telegram INFO event **#589** was enqueued via #1916 (verify delivery separately).

A scoped fail-closed `ReviewOnlyUploadPolicy` now permits a single user-approved/AI-QA-passed media job #36 through existing upload worker while full global writes and public/scheduled finalization remain OFF. New Java/config/tests committed directly to active GitHub branch; **not deployed/tested until updater confirms**. Temporary `application.properties` fallback select ID 36 must be changed back to zero and redeployed after review-upload completion/failure. Final YouTube Studio title, description, hashtags and tags are saved in `docs/short-production-runs/2026-10-08-source94-naoya-roast-youtube-metadata.json`.

Next safe step: deploy with local updater gate, verify actual worker scoped behavior, create upload record with **new idempotency key** (the old #1915 key is cached failed), poll YouTube processing and inspect actual privacy, revert allowlist. Do not invoke platform's public/scheduled approval path.

## Review-only YouTube upload queued — 2026-10-08

- The local updater (control #1922) **successfully deployed SHA `01d006fcc0d0fbcbcacdd70e877a0eca05bf771f`**, after 100 selected Spring tests PASS and normal media/control checks. This candidate contains the narrow review-only permit enabled solely for QA-approved media job 36, with **global write flag still OFF**.
- Control #1923 (NEW idempotency key; original disabled request #1915 remains failed) successfully created **Publication #20** for **media job #36**, HTTP 200, initial status **PENDING_UPLOAD**. It did not touch prior rejected #35 or serious control #30.
- Control #1924 returned **UPLOADING** at `2026-10-08T10:40:20Z`. No YouTube video ID or actual privacy verification at this checkpoint. This is a **pending** external API action, not proof of completed upload. Do not finalize public/scheduled publication through the platform.
- Blocker Telegram INFO **#589** was verified **DELIVERED** via control #1919, after the earlier fail-closed 500.
- New reviewer-only policy safety checks now added to `YouTubeReadOnlyPublicationGuardTests.java`, plus pure policy tests, and appended to the local updater's explicit test whitelist `ops/control-agent-updater.ps1`. These post-deploy test refinements **must be validated in the next local update** when the permit is reverted.
- Next: poll Publication #20 to YouTube ID or FAILED, verify backend processing/privacy, then **revert temporary `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID` fallback to 0**, redeploy and validate new tests. Only user can make the upload public in YouTube Studio.

## YouTube upload confirmed — 2026-10-08

**Actual YouTube API upload succeeded; NEVER confuse with PUBLIC publication.**
- Control #1926 queried **Publication #20** and returned HTTP 200, status **YOUTUBE_PROCESSING**, upload timestamp **2026-10-08 10:42:26 UTC**.
- **YouTube video ID `B2XHz2aLbdE`**, URL: **https://www.youtube.com/watch?v=B2XHz2aLbdE**.
- Publication initially stored `privacyStatus="unlisted"` from successful `videos.insert`; the account must still re-query actual YouTube privacy after YouTube finishes processing because Google may impose **PRIVATE** restriction for an unverified API project.
- Same exact QA-passed media job **#36** and final MP4 SHA256 `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`. No public/scheduled finalization was invoked; user will manually publish only after reviewing video and any Content ID restrictions.
- Now **deactivate the temporary selected job #36 permit** by reverting `src/main/resources/application.properties` fallback from 36 to 0 and deploying once more, including the additional review-only guard tests. Do not request another video upload or create a duplicate publication.
- A transient control GET #1925 saw `RemoteDisconnected` during active upload; subsequent GET #1926 succeeded with YouTube ID. This is not an upload failure.

## 2026-10-08 — safe upload and closing review-only permit

Control #1934 confirmed publication **#20** has completed YouTube processing as **YOUTUBE_UNLISTED**, video ID **`B2XHz2aLbdE`**, reviewer link **https://www.youtube.com/watch?v=B2XHz2aLbdE**, `privacyStatus=unlisted` with no publication approval/schedule/public timestamps. #1935 confirmed one unlisted entry. #1936 validated healthy deployment `bc6a3f2c8757e8e1193baeb8de7d1efec41181a6` with `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID` defaulted back to **0**, `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`; upload window safely closed.

User clarified that unlisted YouTube upload can be turned on after each existing AI QA PASS, and that **the user** will change it to PUBLIC in YouTube Studio. We will use per-media-job review permits, not broad public/scheduled writes. No duplicate #36 upload should be requested.

**Next completion task:** the initial YouTube metadata is the placeholder review title. Apply original metadata from `docs/short-production-runs/2026-10-08-source94-naoya-roast-youtube-metadata.json` via new `publication.review-metadata` operation *after it is deployed/tested*, and confirm publication stays unlisted. The action edits YouTube snippet only and cannot publish. After that, send the user the reviewer link and title ready for their manual release, with rights/Content ID caveat. No real public viewer-retention data exists yet.

## 2026-10-08 — YouTube unlisted master ready with final metadata

- Publication #20 / exact QA-passed media job #36 / SHA256 `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`.
- **The actual YouTube video is uploaded, processed, and UNLISTED:** `https://www.youtube.com/watch?v=B2XHz2aLbdE`. Live read-back #1944 verified `YOUTUBE_UNLISTED`, privacy `unlisted`, no prior `approvedAt`, `scheduledAt`, or `publishedAt`. No duplicate upload was made.
- The platform deploy #1943 confirmed SHA `628b35741eca34ca71eca6d1620c860ca82a6f56`, and the local updater ran **107 Spring tests, zero failures**, validating the new token-safe, visibility-preserving review metadata operation.
- Control **#1945** invoked `publication.review-metadata`, HTTP **200**; it applied the prepared title, description, category and nine tags to the real unlisted YouTube video through `videos.update(part=snippet)`, then verified nonpublic privacy. Publication state now `READY_FOR_PUBLISHING` with metadata, but **no platform approval, scheduled publication or public visibility change**. `publishAt=null` is mandatory. YouTube title: **Naoya Thought Maki Was No Toji 💀 | Jujutsu Kaisen #shorts**.
- Global writer is OFF (`YOUTUBE_PUBLICATION_WRITE_ENABLED=false`), single-job permit fallback is OFF (`YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID:0`). The user owns the final **YouTube Studio visibility change to PUBLIC**, after looking for Content ID/copyright restrictions. Do not call platform `publication.approve` automatically.
- Stage 24 AI QA preupload score **8.5 overall / 8.3 hook / 8.2 pacing**. **No actual public audience retention data yet.** After the user makes it public, refresh YouTube Analytics and compare US 0–3s, 5–20s retention, stayed-to-watch, AVD/APV, shares, subscribers against the independent serious and future tone variants.
- Review metadata JSON is authoritative: `docs/short-production-runs/2026-10-08-source94-naoya-roast-youtube-metadata.json`. No further rendering or uploader action is needed for this artifact.

## User notification handoff — 2026-10-08

Rich Telegram notification was issued as ACTION_REQUIRED for the **unlisted, final-metadata, AI-QA-passed** YouTube review copy. Control issue **#1946** created outbox event **#590**; control issue **#1947** verified **DELIVERED** in one attempt on 2026-10-08 10:56:27 UTC. Notification contains official YouTube watch URL, score, measured audio/video metadata, Content ID review step, and explicit user-owned manual PUBLIC toggle. No further platform `publication.approve`, duplicate upload, or release automation authorized.

## 2026-10-08 — recommended user-controlled U.S. publishing slot

User asked for **one exact time** to schedule the already-uploaded/unlisted **Naoya roast+Mai payoff** Short to maximize initial U.S. views. **Recommend Saturday 2026-10-10 04:30 IST (Asia/Kolkata), corresponding to Friday 2026-10-09 19:00 EDT (America/New_York) and Friday 2026-10-09 16:00 PDT (America/Los_Angeles).** This deliberately targets a Friday U.S. afternoon/evening overlap. The user alone schedules/makes PUBLIC in YouTube Studio; the agent must not call `publication.approve`, reschedule, or upload a duplicate. Link: https://www.youtube.com/watch?v=B2XHz2aLbdE.

Evidence and limits:
- Buffer's July 24, 2026 analysis of approximately 1.8 million YouTube videos ranked **Friday 16:00, 18:00 and 19:00** as leading overall Shorts posting slots; 19:00 U.S. Eastern offers good late-afternoon Pacific overlap. Source: https://buffer.com/resources/best-time-to-post-on-youtube/.
- Official YouTube Help `When your viewers are on YouTube` reports audience activity across YouTube for the previous 28 days and is the stronger *channel-specific* scheduling reference when populated: https://support.google.com/youtube/answer/9314416?hl=en.
- Official YouTube Help says publish timing can help **early** viewership but is **not known to determine long-term performance**: https://support.google.com/youtube/answer/141805.
- Live control requests #1949 and #1950 returned channel 30-day summary (3 actual public videos + 1 uploaded unlisted review; approximately 3,617 aggregate views, 2,237 engaged views, 36.32% processed average view percentage). Existing analytics endpoints do **not** provide an owner-verified hour-by-hour / U.S. geography heatmap; **do not claim Friday 19:00 ET is proven optimal for Anime Moment Lab**. The video's current unlisted Analytics #1951 has no reach data. Once public, compare first 48h/7d engaged views, stayed to watch, U.S. demographics, AVD/APV, retention; keep publishing date/time in experiment notes.
- YouTube Studio scheduling should use the **selected time zone**; do not accidentally schedule Friday 04:30 in India or Saturday 19:00 in U.S. Eastern. If Studio has its own specific heatmap contradicting the generic trial, use the actual channel data for next variants.

## 2026-10-08 — user asks for TODAY's public-release time (IST)

At **16:36 IST on Thursday 2026-10-08**, user specifically requested an actionable **same-day India-calendar schedule** and established a production **target of at least one Short per day**. The earlier recommendation for Saturday 2026-10-10 04:30 IST is **superseded for this specific video** by the practical same-day schedule: **Thursday 2026-10-08 23:30 IST = Thursday 2026-10-08 14:00 EDT = 11:00 PDT**. This reaches East Coast afternoon and West Coast late morning without delaying beyond today's IST calendar date. It is **not** the optimal cross-US evening slot; Thursday 19:00 EDT / 16:00 PDT is Friday 2026-10-09 04:30 IST. Broader July 2026 Buffer data ranks Thursday 19:00, 20:00, 21:00 *in audience time zone* as leading Shorts hours; these cannot all be reached before IST midnight. Source: https://buffer.com/resources/best-time-to-post-on-youtube/.

The user handles actual YouTube Studio schedule/visibility transition; the model and platform must **not** call publication.approve or schedule a public release. Target cadence is one **independently QA-passed**, editorially distinct Short per day, **not a promise** to publish substandard or near-duplicate Shorts to satisfy a counter. Maintain per-Short >=8.5 overall, >=8 hook, >=8 pacing, zero critical defects, G9 anime grade, and separate release logs. Record actual publication date/time when user confirms, then compare retention with channel data after YouTube has processed sufficient views. Existing unlisted video: https://www.youtube.com/watch?v=B2XHz2aLbdE.

## Today's release-time recommendation and daily output target

User request on Thursday October 8: select today's U.S.-oriented publishing slot, with a goal of **at least one Short each U.S. calendar day**. Recommended strongest U.S.-Thursday evening test: **Thursday Oct 8 at 7:00 PM EDT / 4:00 PM PDT = Friday Oct 9 at 4:30 AM IST**. If the requirement is **today by midnight India time**, choose **Thursday Oct 8 at 11:30 PM IST = Thursday at 2:00 PM EDT / 11:00 AM PDT** instead. No reliable channel-specific hourly U.S. audience heatmap is available yet; later replace these starting slots with actual YouTube Studio audience findings.

The one-per-day goal cannot bypass the existing model QA threshold: 8.5 overall, 8.0 hook, 8.0 pacing, no critical defects. Distinct creative concepts are required, not near-duplicates. The current Naoya video ID `B2XHz2aLbdE` is already fully prepared as unlisted with final metadata; the user owns all public/scheduled visibility changes. Do not reupload or issue platform publication approval.

Sources: https://buffer.com/resources/best-time-to-post-on-youtube/ and https://support.google.com/youtube/answer/9314416?hl=en.

## 2026-10-08 user-authorized scheduling completed

**The user expressly asked ChatGPT to schedule this exact Short, superseding their earlier personal-scheduling intent for this release only.** Current authoritative operator ledger: `docs/short-production-runs/2026-10-08-source94-youtube-direct-schedule.md`.

Publication #20, video **B2XHz2aLbdE**, mediaJob **#36** was successfully scheduled for **Thursday 2026-10-08 23:45 IST / 2026-10-08T18:15:00Z** via the new narrowly scoped direct scheduling action. Actual Google GET #1966 verified private/publishAt; second Google GET #1974 independently confirmed the exact private/publishAt after the scheduling permit was disabled and redeployed. Deployment #1973 SHA `22254388353d5b5e424b989d89424b168026808b`, 111 tests passed. Temporary allowlist reset to 0 and global writer remains OFF. Telegram event #591 DELIVERED. **No manual publish action is needed to trigger the planned release**, though it remains necessary to verify actual PUBLIC status *after* the target time. Prior “user manual release only” instructions remain the default for all other videos and are overridden only for this explicitly scheduled video.

## 2026-10-10 — source94 v1/v2 clarification and user-requested separate final folder

The user asked whether `content-94-moment-hook-candidate-1-naoya-eg-r6f8a5886` was the correct video. **It is NOT the accepted upload master**: first render job35 `r6f8a5886` had duration65.271s and visual QA failure; revised job36 `r90e980ca` duration60.062s, SHA256 `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`, score8.5/hook8.3/pacing8.2 is the QA-approved published/reupload version. The user's new policy separates all rendered revisions (`generated/videos/`) from publish-ready final master exports (`generated/final/`). Once the now-staged local export endpoint is **safely deployed after source119 active local WhisperX finishes**, the intended verified Maki export is `generated/final/content-94-moment-hook-candidate-1-final.mp4` (manifest beside it), keeping job35 and job36 historical raw renders intact. This is **not yet created/copied** in the live local folder; no runtime deploy during active CPU and no ChatGPT YouTube write. User owns manual Studio reupload. Exact evidence and new operation contract: `docs/GENERATED_SHORT_SCORES.md`, `docs/NEXT_SHORT_CREATION_SOP.md` Step26A and `docs/PLATFORM_CAPABILITIES.md`.



### Final export phase Telegram delivery verified

A readable **ACTION_REQUIRED** notification about the completed code-staging phase, the correct QA-accepted Maki job36 versus rejected job35, the new `generated/final/` copy policy and the deployment hold while source119 original-dub WhisperX runs was sent through [#3063](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3063), **notification event949** accepted HTTP202. Independent [notification.event #3064](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3064) returned **DELIVERED** on 2026-10-10T11:55:01.718396Z, 1 attempt, error null. This is a **code-staged documentation checkpoint, not a deployed/live export**. User may immediately manually upload the existing accepted r90e980ca original, or run their own SHA-confirmed local file copy. New automatic control operation still awaits safe local deployment when source119's live CPU job reaches terminal; no YouTube API write was made.
