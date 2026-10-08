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
