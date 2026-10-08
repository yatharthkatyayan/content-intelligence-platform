# Source94 Naoya review — user-authorized direct YouTube schedule (2026-10-08)

## User authorization and exact target

User: **"Can you add schedule yourself to the video?"** after requesting **today's 11:45 PM IST slot**. This authorizes a scheduled public release **only for the already-uploaded, QA-passed Naoya Maki Short**, and supersedes the prior instruction that only the user could schedule this exact artifact. It does **not** authorize publishing other Shorts or enabling the global write worker.

- Existing video: **https://www.youtube.com/watch?v=B2XHz2aLbdE**
- Publication **#20**, media job **#36**, source **94**, candidate `naoya-ego-maki-reversal`.
- Mandatory AI QA has already PASSED with 8.5 overall, 8.3 hook, 8.2 pacing, zero observed critical defects. G9 is the user-approved grade.
- **Publish at Thursday, 2026-10-08 23:45:00 Asia/Kolkata = 2026-10-08T18:15:00Z = 14:15 EDT = 11:15 PDT.**
- This is a same-day India-calendar compromise aimed at US daytime viewers, not an empirically proven audience peak.
- The video is currently unlisted, with prepared correct metadata and no prior public release. Google scheduling requires `privacyStatus=private` while awaiting `publishAt`; this will make the unlisted watch URL inaccessible to most viewers until the schedule fires.

## Why a new narrow control is needed

The standard `publication.approve` route and broad `YOUTUBE_PUBLICATION_WRITE_ENABLED` writer are intentionally disabled because enabling them could process unrelated records. **Do not flip on global writes**. Instead, current branch implements:
- `src/main/java/com/yatharth/contentplatform/publication/service/YouTubePublicationService.java`: `schedulePrivateReview` sets only current video's `status.privacyStatus=private` and future `status.publishAt`, then checks live Google video status and exact timestamp. `getScheduledReviewState` is read-only.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationReviewSchedulingService.java`: fail-closed one-media-job allowlist; checks exact persisted video ID, READY_FOR_PUBLISHING, no prior approval/publication, and time between 10min and 30days. It writes only that video and then saves scheduled state in the platform.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationService.java`: mark confirmed schedule without queuing global public/finalization work.
- `src/main/java/com/yatharth/contentplatform/publication/dto/PublicationReviewScheduleRequest.java`: exact job/video/Instant request.
- `src/main/java/com/yatharth/contentplatform/publication/controller/PublicationController.java`: POST `/api/v1/publications/{id}/schedule-review`, GET `/api/v1/publications/{id}/youtube-schedule`.
- `control-agent/app.py`: `publication.schedule-review` and `publication.youtube-schedule` readback actions. Unit tests in `ReviewSchedulingSafetyTests.java` and `control-agent/test_app.py`.
- `src/main/resources/application.properties`: **temporary** `content.publication.review-schedule-media-job-id=${YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID:36}` for this authorized **single** media job; revert fallback to **0 immediately after success/failure** and redeploy. General `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` and unlisted upload fallback 0 are unchanged.
- Local updater test whitelist in `ops/control-agent-updater.ps1` must run `ReviewSchedulingSafetyTests`.

## Required execution sequence

1. Deploy and pass local Spring/control/media build tests. Confirm new SHA actively deployed.
2. Read-only preflight: `publication.get 20` for exact media job, id and prepared state; Google OAuth owner/scope diagnostics if needed.
3. Invoke ONE exact control issue, idempotency key per user request:
   `{"version":1,"action":"publication.schedule-review","idempotencyKey":"schedule-naoya-20-20261008-1815z-once","args":{"publicationId":20,"mediaJobId":36,"youtubeVideoId":"B2XHz2aLbdE","publishAt":"2026-10-08T18:15:00Z"}}`
4. **Read back Google** through `publication.youtube-schedule` and verify `privacyStatus=private`, `publishAt=2026-10-08T18:15:00Z`. Also `publication.get` must say SCHEDULED and `proposedPublishAt` exact. Only then tell user the schedule is confirmed.
5. Restore `review-schedule-media-job-id` default 0, redeploy, verify safety tests and live schedule still intact. Never create duplicate uploads.
6. Rich Telegram success or blocker notification with actual target, YouTube ID, verification, and visibility, verify delivery. On Google audit/privacy rejection, stop and report; the user can schedule through YouTube Studio. Do not blindly retry a mutating request when outcome is uncertain. Check actual status first.

**Checkpoint:** Code committed, first deploy/action result pending. Never claim the video is scheduled before the live API readback.

## Completed real YouTube schedule — 2026-10-08

**SCHEDULE VERIFIED.** Local deploy control #1963 confirmed SHA `978f332c2b946978ab5b99e97c0131363cb1c421`, **111 Spring tests PASS / zero failures**, with control/media build and deployment gates. Live Google preflight #1964 returned `B2XHz2aLbdE` UNLISTED, processed, `publishAt=null` and platform status READY_FOR_PUBLISHING. **Single** mutating control #1965 `publication.schedule-review` (idempotency key `schedule-naoya-20-20261008-1815z-once`) returned HTTP **200**, publication **#20** now **SCHEDULED**, `privacyStatus=private`, `proposedPublishAt=2026-10-08T18:15:00Z`, no `publishedAt`. Exact video ID **B2XHz2aLbdE** and media job **#36**; no duplicate upload or changes to other records.

Crucially, independent live YouTube `publication.youtube-schedule` control **#1966** returned HTTP **200** with actual Google `privacyStatus=private`, `publishAt=2026-10-08T18:15:00Z`, `uploadStatus=processed` and platform status SCHEDULED. This confirms Google has accepted the timed release: **Thursday 2026-10-08 23:45 IST / 14:15 EDT / 11:15 PDT**.

**Post-operation safety:** commit `9bb282642676ecaa7452107e29c46df5cbdcb633` reverted `src/main/resources/application.properties` `content.publication.review-schedule-media-job-id` fallback to **0**. Deploy and verify after this commit; `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` remains unchanged, and the unlisted-upload permit stays 0. The scheduled publication is owned by YouTube after successful status/publishAt write; the periodic local processor only reconciles status after publication.

**Important:** The video is **private until the scheduled time**; a user without channel owner permissions may not be able to open its previous unlisted link before then. We cannot assert that YouTube has actually made it PUBLIC *until after* 23:45 IST and a fresh live status read-back. The scheduling consent applies only to this one QA-approved Short. Real U.S. view/retention results will be recorded after public release. Google API unverified-audit policy may affect visibility: if privacy remains private after the target time, notify the user and request they complete publication through Studio.

## Final locked production state and Telegram receipt

Local updater issue **#1973** confirmed deployed SHA **`22254388353d5b5e424b989d89424b168026808b`**, **111 selected Spring tests passed (0 failures/errors)**, healthy Docker stack. This deployment includes the **disabled-by-default** `content.publication.review-schedule-media-job-id=${YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID:0}`; general `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` and unlisted upload permit 0 remain unchanged. Google scheduling persists independently of this permit.

After the safety-lock deployment, control **#1974** independently re-read the **actual live Google video** and still found `privacyStatus=private`, `publishAt=2026-10-08T18:15:00Z`, `uploadStatus=processed`, `platformStatus=SCHEDULED`; no duplicate upload or other queue operation. The previously accepted scheduling action #1965 was a one-time exact-video call. The user does **not** need to schedule or publish manually while Google retains this valid timed release.

Rich Telegram INFO completion control **#1976** created notification event **#591**; control **#1977** verified **DELIVERED**, first attempt, **2026-10-08T11:29:43.306033Z**. It includes the exact IST/EDT/PDT time and the temporary PRIVATE-until-publish behavior. **After release time**, the actual PUBLIC status is not yet known; if needed run `publication.youtube-schedule` or YouTube Studio and notify if API-project restrictions prevent automatic publication. Real audience performance is measured only after PUBLIC viewers exist.
