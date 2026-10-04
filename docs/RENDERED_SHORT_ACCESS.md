# Rendered Short Private Review Access

Updated: 2026-10-04

## Goal

Allow the Creative Director in ChatGPT to retrieve a finished rendered Short
without requiring the user to be at the laptop and manually upload the MP4.

This bridge is only for finished rendered Shorts.

Do not upload raw anime episodes or analysis proxies through this feature.

## Architecture

The local rendered file remains the production source of truth.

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
- useful for older completed jobs rendered before automatic queueing existed.

media.rendered-access
- read-only;
- requires mediaJobId;
- returns PENDING / RETRY / AVAILABLE / FAILED;
- when AVAILABLE, returns a short-lived reviewUrl plus expiry and artifact
  fingerprint.

## Validation status

Repository implementation is deployed.

Deployment validation:
- notification/rendered-artifact gate: 21 tests passed, 0 failures/errors;
- V31 migration deployed successfully;
- media.rendered-access-ensure was executed for completed media job #28;
- result was PENDING with provider r2 while remote access was intentionally
  disabled;
- no remote upload has occurred yet.

Remaining validation:
1. create private Cloudflare R2 bucket;
2. create bucket-scoped Object Read & Write S3 credentials;
3. add four R2 values to local .env;
4. set RENDERED_SHORT_ACCESS_ENABLED=true;
5. redeploy/restart content-api;
6. allow job #28 to upload;
7. request media.rendered-access until AVAILABLE;
8. retrieve the signed MP4 from ChatGPT;
9. inspect the real rendered Short;
10. mark rendered-Short review access DONE.

## Phone workflow

The normal user workflow should become:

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
- Telegram warning at 8 GB;
- absolute hard stop at 9 GB;
- configuration may lower but cannot raise the 9 GB hard stop.

If projected usage would exceed 9 GB, the Short remains safely completed
locally but remote upload is blocked and the user is notified.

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
