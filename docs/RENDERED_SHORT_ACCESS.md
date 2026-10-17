> **2026-10-17 DELIVERY-SCOPE UPDATE:** Rendered-media access is not proven merely by a ChatGPT sandbox path or an R2 upload. For the channel owner's actual review/manual Studio upload, retain the authoritative MP4 in the configured Windows-host `generated/videos/` bind mount and verify the exact filename (and hash/size where available). Private signed R2 links can be optional temporary access, but must be checked/usable; no public posting or auto-YouTube write follows. If finishing occurs in ChatGPT-only storage and its download fails, prefer reproducing deterministic finishing from verified existing Windows originals, not a ZIP-only or unverified download. See P06 delivery gate and `ops/render-sendai-recap-retentionfix.ps1` example.
# Rendered Short Private Review Access

Updated: 2026-10-04

## Goal

Allow the Creative Director in ChatGPT to retrieve a finished rendered Short
without requiring the user to be at the laptop and manually upload the MP4.

This bridge is only for finished rendered Shorts.

Do not upload raw anime episodes or analysis proxies through this feature.

## Architecture

The local rendered file remains the production source of truth.

R2 is not durable storage for the Content Platform. It is a temporary private
access cache used so ChatGPT and the user's phone can reach selected finished
files without requiring a manual upload from the laptop.

When a CREATIVE_RENDER media job reaches COMPLETED:

1. MediaProcessingJobService persists the completed media job.
2. A rendered_short_artifacts record is created in PENDING state.
3. Render completion notification is delivered independently through the
   existing Telegram notification outbox.
4. RenderedShortArtifactSyncDispatcher uploads pending finished Shorts to the
   configured private object store when remote access is enabled.
5. The artifact becomes AVAILABLE with:
   - provider;
   - private object key;
   - size;
   - SHA-256 artifact fingerprint;
   - upload timestamp.
6. ChatGPT requests media.rendered-access for the media job.
7. Spring creates a short-lived signed GET URL.
8. ChatGPT can retrieve the MP4 for review.
9. The signed URL expires automatically.
10. The R2 object is automatically deleted after the temporary retention
    window, currently 72 hours maximum.
11. Cleanup verifies the authoritative local MP4 still exists before deleting
    the R2 object.
12. After remote deletion the artifact becomes `LOCAL_ONLY`.
13. If remote access is needed later, `media.rendered-access-ensure` requeues
    the local MP4 for a fresh temporary R2 upload.

Object storage failure must never change a COMPLETED render back to FAILED.

## Current provider

Cloudflare R2 via its S3-compatible API.

The bucket must remain private.

The API credential should have Object Read & Write access scoped to only the
rendered-Short bucket.

The current signed review URL lifetime defaults to 24 hours. Application code
allows up to 7 days, matching Cloudflare R2 presigned-URL limits. The 24-hour
default is intended to cover renders that finish while the user is away or
asleep while keeping the bucket private.

Current R2 configuration:

    RENDERED_SHORT_ACCESS_ENABLED=false
    RENDERED_SHORT_ACCESS_PROVIDER=r2
    RENDERED_SHORT_SIGNED_URL_MINUTES=1440
    RENDERED_SHORT_CLEANUP_POLL_MS=900000
    R2_RETENTION_HOURS=72
    R2_ACCOUNT_ID=
    R2_BUCKET=
    R2_ACCESS_KEY_ID=
    R2_SECRET_ACCESS_KEY=

Secrets stay only in the local .env file and must never be committed.

## Control-agent actions

media.rendered-access-ensure
- mutating;
- requires mediaJobId;
- queues a rendered-access record for an existing COMPLETED creative render;
- rehydrates a `LOCAL_ONLY` artifact from the authoritative local MP4;
- useful for older completed jobs rendered before automatic queueing existed
  and for Shorts whose temporary R2 copy has already expired.

media.rendered-access
- read-only;
- requires mediaJobId;
- returns PENDING / RETRY / AVAILABLE / LOCAL_ONLY / FAILED;
- when AVAILABLE, returns a short-lived reviewUrl plus expiry and artifact
  fingerprint.

## Validation status

The private R2 bridge is operational and server-side validation is complete.

Validated on 2026-10-04 with completed media job #22:
- the real MP4 uploaded to the private R2 bucket;
- the artifact became AVAILABLE;
- the uploaded object size was 30,079,158 bytes;
- a fresh 24-hour presigned GET URL was generated successfully;
- the artifact-ready Telegram event included a `▶️ Watch Short` action;
- the strict R2 storage guard executed before upload.

The older job #28 could not be used for the final R2 test because its historical
local MP4 was no longer present.

Remaining human-side validation is presentation-only: after the latest Telegram
spacing change is deployed, confirm that the artifact-ready message is visually
clean on the phone and that the `▶️ Watch Short` button opens the private Short.

## Local-first retention lifecycle

The durable copy of every rendered Short remains under the configured local
generated-video root.

Temporary R2 lifecycle:

- upload requires the local MP4 to exist;
- `AVAILABLE` means the temporary private R2 object exists;
- retention defaults to 72 hours and code will not allow a value above 72;
- the cleanup scheduler checks for expired R2 objects periodically;
- before `DeleteObject`, the service re-resolves and verifies the local MP4;
- if the local file is missing, cleanup is BLOCKED and the R2 copy is retained
  to avoid data loss;
- successful deletion records `remote_deleted_at` and changes the artifact to
  `LOCAL_ONLY`;
- old presigned links stop working after the object is removed;
- future access uses `media.rendered-access-ensure` to upload the local file
  again and generate a new temporary access path.

This is the default model for future R2-backed artifacts too: **local first,
temporary R2 second**. No future R2 upload feature may use R2 as the only copy
without an explicit user decision that supersedes this rule.

## Phone workflow

The normal user workflow is:

    ✅ Short generated

    #<mediaJobId> • <duration>s

The user can open ChatGPT from the phone and say:

    check short <mediaJobId>

ChatGPT should:
1. query media.job;
2. query media.rendered-access;
3. if AVAILABLE, retrieve the signed MP4 and inspect it;
4. if PENDING/RETRY, inspect status and decide whether to wait/check later;
5. if FAILED, inspect the artifact-upload error without changing the completed
   render state.

The PowerShell update listener is not required for normal R2 upload or review
URL creation. It is only required when Git/build/deployment changes are needed.


## Platform-wide notification interaction

Rendered-Short access uses the same generalized platform notification outbox.

A completed render first produces the compact media-job completion notification.

After the private R2 upload becomes AVAILABLE, a second compact
ARTIFACT_READY notification is sent:

    🎬 Short ready

    #<mediaJobId> • <duration>s

with an inline:

    ▶️ Watch Short

button backed by the private presigned R2 URL.

This keeps render completion independent from remote artifact upload while
still giving the user direct phone access when the private copy is ready.


## R2 cost safety

Before every upload, the R2 storage implementation measures the actual bucket
object bytes and calculates projected storage after the incoming Short.

Safety thresholds:
- storage warning at 8 GB and absolute hard stop at 9 GB;
- Class A operation warning at 800,000 and hard stop at 900,000 per UTC month;
- Class B capacity warning at 8,000,000 and hard stop at 9,000,000 per UTC
  month;
- configuration may lower but cannot raise any compiled hard stop.

Before every platform-initiated R2 request, operation capacity is durably
reserved in PostgreSQL. The guarded S3 client has SDK retries disabled so one
reservation cannot silently fan out into multiple remote attempts.

Each generated private review URL conservatively reserves 100 Class B
`GetObject` reads before it is issued. This leaves substantial headroom for
normal phone review/replay traffic while keeping the raw R2 bucket private.

If projected storage or operation usage would cross an application cap, the
remote action is blocked before execution and the user is notified through
Telegram. A completed local render remains completed.

See `docs/R2_COST_GUARD.md`.


### Real R2 validation — job #22

Validated on 2026-10-04:
- private R2 credentials loaded successfully from local `.env`;
- completed media job #22 uploaded to the private bucket;
- uploaded size: 30,079,158 bytes;
- artifact fingerprint:
  `ff5a4d251f152cee98ea47ea934d43159c25fc6d545f7dc4d6dc79fe3541c503`;
- access status became `AVAILABLE`;
- a fresh signed GET URL was generated with `X-Amz-Expires=86400`;
- expiry was exactly 24 hours after generation;
- Telegram event #15 was queued with a `▶️ Watch Short` button.

The older job #28 could not be used for the R2 test because its historical local
MP4 is no longer present. Job #22 was selected because its exact completed
output still exists locally.

The storage upload was protected by the strict R2 cost guard documented in
`docs/R2_COST_GUARD.md`.

### Operation-guard runtime validation

Deployed on 2026-10-04 at platform SHA
`6dbc249c7d0d60fd8b18219ac9f69b424bb431ff`.

Validation:
- GitHub focused R2/notification suite: 26 tests, 0 failures/errors;
- local deployment gate: 29 tests, 0 failures/errors;
- Flyway V33 was accepted by the deployed Spring application;
- a live `media.rendered-access` request for job #22 returned AVAILABLE and a
  fresh 24-hour URL, which exercises the durable Class B reservation before
  signing;
- each private review URL now reserves 100 Class B reads in advance;
- Class A remote calls are reserved before execution and SDK retries are
  disabled for the guarded R2 client.

See `docs/R2_COST_GUARD.md` for the exact hard-cap invariants and the raw
presigned-link replay caveat.


## Local-first lifecycle deployment validation

Deployed successfully on 2026-10-04 at:

    f44d84ffac75b8a4c303d7a36d65a9b51a4024f7

Validation:
- focused R2/notification GitHub suite: 30 tests, 0 failures/errors;
- capability-index suite: 2 tests, 0 failures/errors;
- local updater deployment gate: 39 tests, 0 failures/errors;
- Spring/media-worker/control-agent images rebuilt successfully;
- stack health check passed after deployment;
- Flyway V34 and the updated JPA schema validated during Spring startup.

The automatic cleanup path is intentionally not forced against the current
real R2 Short merely for validation; doing so would prematurely remove a valid
temporary review object. Cleanup/re-hydration behavior is covered by focused
tests and will execute naturally when an R2 object reaches the retention
window.


## Analysis proxy temporary R2 access — 2026-10-05

The user explicitly extended the local-first R2 model to whole analysis proxies for ChatGPT episode/caption review. This does not change rendered-Short retention.

Analysis proxies remain authoritative locally. A proxy may be copied to the same private guarded R2 bucket under an `analysis-proxies/source-content-<id>/` key and exposed by short-lived signed GET URLs. Proxy remote retention defaults to 96 hours (4 days) and is independently hard-capped at 96 hours. The remote copy may be deleted earlier through the analysis-proxy remote-access DELETE endpoint. After expiry/manual deletion, a later ensure call re-uploads the existing local proxy; preprocessing/proxy generation is not repeated.

Rendered Shorts retain their existing maximum 72-hour remote retention. Both artifact types share the same R2 storage and operation budget guards.


### Proxy upload transport

Whole analysis proxies use multipart R2 upload rather than the rendered-Short single-Put path. Parts are 8 MiB with bounded retries and failed multipart sessions are aborted. This isolates slow/interrupted home-uplink failures to a small part and does not alter the existing rendered-Short upload contract.


## ChatGPT model-consumable media handoff

The existing R2 layer solves temporary private storage and phone/browser access, but not the final ChatGPT media-ingestion hop. A signed rendered-Short URL must not be treated as proof that ChatGPT can inspect the video/audio.

A reusable read-only ChatGPT media bridge is now IN_PROGRESS. It will preserve the existing rendered-Short R2 lifecycle and expose only approved media by platform ID. See `docs/CHATGPT_MEDIA_BRIDGE.md`.



## Temporary phone-to-ChatGPT media handoff — 2026-10-05

This is the accepted current operating workflow until the MCP media bridge is
fully connected and validated.

The private R2 layer is used as a **temporary phone-access bridge**, not as
model-consumable media transport.

### Rendered Short

Current human-assisted review flow:

1. completed rendered Short remains authoritative locally;
2. platform mirrors it temporarily to guarded private R2;
3. the existing artifact-ready Telegram notification provides the private
   `▶️ Watch Short` action;
4. the user may open/download the MP4 on the phone;
5. when full ChatGPT audio/video inspection is needed, the user uploads that MP4
   directly into the ChatGPT conversation;
6. ChatGPT reviews the uploaded media normally;
7. the temporary R2 lifecycle/cleanup remains unchanged.

Do not claim that a signed R2 URL by itself means ChatGPT has natively watched
or listened to the Short.

### Analysis proxy

Whole persisted analysis proxies may use the approved <=96-hour R2 exception.

Accepted temporary workflow:

1. authoritative analysis proxy remains local;
2. platform uploads/reuses a temporary private R2 copy;
3. platform creates a short-lived signed GET URL;
4. Telegram should expose a concise `⬇️ Download Proxy` action when that proxy
   is ready for user review;
5. the user downloads the proxy on the phone;
6. the user uploads the MP4 directly to ChatGPT when whole-proxy visual/audio
   review is useful;
7. ChatGPT may then work through the uploaded episode/proxy in bounded logical
   review phases without another R2 transfer;
8. the R2 proxy may be deleted early or expires within the existing <=96-hour
   cap.

The Download Proxy Telegram action is an accepted implementation requirement,
not yet claimed as deployed unless separately validated.

### Why this temporary path is preferred now

It avoids blocking caption/media review on MCP setup and gives ChatGPT the same
kind of actual media attachment that already works reliably when a user uploads
an MP4 directly.

It also avoids third-party Cloudflare/R2 mobile apps and does not require the
user to expose R2 credentials on the phone.

MCP remains the desired later automation for removing the manual
download-and-upload step.



## Rendered-Short R2 retention decision — 2026-10-05

Rendered Shorts are temporary R2 phone/review artifacts.

Accepted policy:
- retain remotely for approximately 2-3 days;
- hard maximum remains 72 hours;
- local rendered MP4 remains authoritative;
- normal expiry/cleanup is silent;
- after cleanup the artifact becomes LOCAL_ONLY;
- if phone/ChatGPT access is needed later, re-upload the existing local MP4 and create a fresh signed URL;
- never rerender merely because the R2 copy expired.

## Direct local ChatGPT review path — 2026-10-06

The generated-video review path has now been validated live from ChatGPT through
the control agent.

Validated control issues:
- #1095: `review.artifacts` with `artifactType=GENERATED_VIDEO` returned the
  locally present generated Shorts, including
  `geto-gojo-morality-patch-engagement-bait-v2.mp4`;
- #1096: `review.metadata` returned the real local artifact metadata for that
  Short: 83.11s, 1080x1920, 24000/1001, audio present;
- #1097: `review.frames` returned real JPEG frame bytes sampled from the local
  rendered MP4, and ChatGPT successfully consumed/rendered one of those frames
  in the conversation;
- #1103: `review.shots` succeeded against the same GENERATED_VIDEO artifact
  and returned real shot/framing analysis, including portrait framing, PAN_RIGHT
  motion, face counts, focusX and confidence values for requested time ranges.

This proves ChatGPT can directly inspect locally present rendered-video visuals
without asking the user to upload the MP4 and without using R2.

Preferred visual-review sequence:
1. `review.artifacts(artifactType=GENERATED_VIDEO)`;
2. `review.metadata`;
3. repeated targeted `review.frames` / `review.shots` windows as needed for
   dense visual/editorial QA.

Frame-density rule:
- the former `review.frames` ceiling of 18 samples was too sparse for complete
  review of 70-100+ second Shorts with frequent caption/shot/framing changes;
- repository code now permits up to 60 shot-aware frame samples per request;
- 60 is still a safety ceiling, not a completeness guarantee;
- prefer chronological windows and multiple calls whenever the Short contains
  more than 60 meaningful visual beats or when a suspicious section needs
  frame-dense inspection;
- do not equate one 60-frame request with full-motion playback.

R2 remains a whole-file/phone-access bridge, not the first choice for local
visual inspection.

### Current full audiovisual QA limitation

The current control-agent `review.audio` action explicitly requires
`artifactType=ANALYSIS_PROXY`; it rejects `GENERATED_VIDEO`.

Control issue #1101 verified this against the deployed runtime, failing with:
`review.audio requires artifactType=ANALYSIS_PROXY`.

A separate live test, control issue #1106, called `review.audio` correctly
against a real ANALYSIS_PROXY for 300-312s. The media worker returned HTTP 200,
`audio/mpeg`, and a real base64 audio payload. This proves extraction is
working.

However, in the current ChatGPT-accessible control path the returned audio is
embedded in GitHub/control-result text as base64. The active tool surface does
not present that payload to the model as an AudioContent item, so ChatGPT
cannot truthfully claim to hear/listen to it. Decoding the bytes, inspecting
waveforms, or transcribing them with another ASR would not be equivalent to
direct auditory review.

Therefore ChatGPT currently has direct local generated-video **visual** access,
including real frames and shot/framing analysis, but no model-consumable direct
audio path for either ANALYSIS_PROXY or GENERATED_VIDEO in this chat surface.

A live whole-file access check also showed:
- media job #22 still returns R2 status AVAILABLE with a valid private signed
  review URL;
- this ChatGPT runtime cannot directly fetch that private R2 MP4 through its
  current web/container network surface;
- media job #28 returns rendered-access FAILED because its historical exact
  output file is no longer present, matching the existing local-first history.

This means autonomous final visual QA is available today, while fully autonomous
final audiovisual QA remains limited until one of these is available:
- generated-video audio review through the local review API;
- a directly model-consumable local/full-video review action;
- or, as a fallback, a user-attached rendered MP4.

Per current blocker policy, this limitation was sent through the Telegram
notification path by control issue #1100. Spring accepted notification event
#378 with HTTP 202; status was PENDING at the time of recording. Do not claim
Telegram delivery until the notification outbox/provider reports DELIVERED.

The historical job-#28 missing-artifact condition is a separate small blocker:
the database job is COMPLETED but its exact historical local MP4 no longer
exists. It does not block current production or review of the currently present
GENERATED_VIDEO artifacts. Per the all-blockers policy, control issue #1104
queued a separate INFO notification for that condition.



## AVAILABLE artifact identity reconciliation — 2026-10-07

Stage 26 of the source94 Maki Short exposed a stale-cache edge case: media job
#30 had an `AVAILABLE` R2 object for the pre-mastering render while the
authoritative local MP4 at the same completed job/output path had since been
re-mastered in place.

The local-first contract now explicitly covers this case:

- `media.rendered-access-ensure` does not trust `AVAILABLE` merely because a
  remote object exists;
- for an AVAILABLE artifact, it resolves the authoritative local completed MP4
  and compares the persisted R2 artifact size and SHA-256 identity with that
  local file;
- a size or fingerprint mismatch requeues the artifact as `PENDING`, clears
  the stale persisted size/fingerprint/upload timestamp, and withholds a signed
  review URL until the guarded uploader refreshes the existing private object;
- the normal R2 storage/operation budget guards remain in force and the object
  continues to use the same private key;
- a matching AVAILABLE artifact remains AVAILABLE and is not re-uploaded;
- artifact-ready notification identity includes the artifact fingerprint, so a
  genuinely revised master can emit one fresh `🎬 Short ready` event while a
  later rehydration of unchanged bytes remains deduplicated.

This reconciliation is intentionally performed by the mutating ensure path.
`media.rendered-access` remains a read-only snapshot and may reveal a stale
remote identity, which is useful diagnostic evidence but must not be treated as
finalization when the authoritative local render changed after the original
upload.

The source94 incident that motivated this rule had:
- stale R2 pre-mastering bytes: 35,695,399 bytes /
  content SHA-256
  `ee90a047cc83e6386d42140784686183fc647350d2e500c108c246c60ee3d710`;
- authoritative final MP4 bytes: 35,698,219 bytes /
  content SHA-256
  `28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d`;
- the same final master also has platform `review.metadata` fingerprint
  `3a2b4f79c4cd492b33fbd0fc5255d6bd40bd5da2ba8dad4626a92094d754761e`.
  That review fingerprint is a separate review identity and must not be compared
  as though it were the file-content SHA-256 used by rendered-access storage.

Do not finalize or publish a Short from a stale remote cache identity.

## Explicit generated-video review artifacts — 2026-10-08

Bounded renderer experiments that live directly under
`generated/videos` can now use the same private whole-file review bridge
without pretending to be production creative jobs.

Control action:

`media.generated-video-access-ensure`

Example request semantics:
- `outputFileName`: basename of an existing local MP4 in the approved
  generated-video root;
- `durationSeconds`: optional informational duration.

Spring endpoint:

`POST /api/v1/admin/anime/generated-videos/rendered-access`

The service creates or reuses a completed `REVIEW_ARTIFACT` media job keyed to
that local output. It then queues the ordinary `RenderedShortArtifact` record.
The existing dispatcher performs the private R2 upload and produces the normal
short-lived signed review URL.

This path does **not** make the experiment a publication artifact. Local bytes
remain authoritative, fingerprints are reconciled before returning stale remote
access, and normal R2 cleanup/retention/budget safeguards remain mandatory.

## 2026-10-13 generated-video REVIEW_ARTIFACT phone watch repair and large-file transfer

- `media.generated-video-access-ensure` registers an existing `generated/videos/*.mp4` as a **COMPLETED `REVIEW_ARTIFACT` DB media job** rather than incorrectly linking it to an unrelated creative job. Real source119 Ryu first request #3724 HTTP500: V18 DB `ck_media_processing_jobs_payload` permitted only standard/creative jobs. **Additive Flyway V40** `src/main/resources/db/migration/V40__allow_explicit_review_artifact_media_jobs.sql` preserves the original rules while allowing strictly completed review MP4 records. Local updater #3726 deployed commit d25b457 and focused 165 Spring tests PASS; next same-media request #3733 HTTP200 created review mediaJobId **43** / R2 PENDING.
- The full 103,734,434-byte source119 local movie's first one-shot R2 `PutObject` disconnected with `Broken pipe (SDK Attempt Count:1)`, recorded `RETRY` through #3735; local video was never changed. The existing `R2RenderedShortStorage.uploadMultipartFile` already supports 8MiB guarded uploads for analysis proxies. New source code routes **rendered Shorts of size >=32MiB** through that same guarded multipart mechanism instead of single PUT; smaller rendered Shorts remain on the original path. Multipart rendered Short uses SDK maxAttempts1 so every request is ledger-bounded; Class A reservation conservatively accounts for create+parts+complete+possible abort. Added threshold regression in `src/test/java/com/yatharth/contentplatform/content/video/media/artifact/R2RenderedShortStorageTests.java`.
- This is **only a temporary private phone review** of an INTERNAL unapproved source119 Ryu preview, not YouTube publishing, permanent distribution, paid services, a new renderer job or final-master promotion. R2 retains the existing 9GB/operation hard caps, 72h temporary remote retention, default24h presigned watch link, and local authoritative file. The user is away from the laptop and requested a Telegram watch link; independent successful `AVAILABLE`/Telegram `DELIVERED` status must be recorded before telling them it was sent.
