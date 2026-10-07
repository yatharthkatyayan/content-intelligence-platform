# R2 Cost Guard

Updated: 2026-10-04

## Non-negotiable rule

The Content Platform must not intentionally cross Cloudflare R2's included
Standard-storage or operation allowances.

R2 is temporary access/cache storage only. The durable authoritative copy of
every file placed in R2 must exist locally first.

The application therefore fails closed below the provider free-tier limits.
Configuration may LOWER these limits but must never raise them above the
compiled safety ceilings.

Rendered Shorts must remain on R2 Standard storage.

## Local-first retention invariant

For every Content Platform file copied to R2:

1. a durable local copy must already exist;
2. R2 must never become the only authoritative copy;
3. the temporary R2 copy must be deleted after the configured retention window;
4. code hard-caps rendered-Short retention at 72 hours and the explicitly
   approved whole-analysis-proxy review exception at 96 hours;
5. cleanup must re-verify the local copy before deleting R2;
6. if local verification fails, retain R2 and notify the user instead of
   risking data loss;
7. after cleanup, later remote access is satisfied by re-uploading from local
   storage only when needed.

This local-first rule applies to future R2-backed artifact types as well as
rendered Shorts and the approved analysis-proxy exception. Each artifact class
must have its own compiled retention ceiling.

## Storage safety envelope

Cloudflare Standard currently includes 10 GB-month of storage each month.

Content Platform limits:

- warning: 8,000,000,000 bytes;
- absolute application hard cap: 9,000,000,000 bytes.

Before every rendered-Short upload the application:

1. enumerates the configured bucket;
2. sums actual object sizes;
3. accounts for replacement of the deterministic target key;
4. adds the incoming MP4 size;
5. blocks the upload before projected usage can exceed 9 GB.

The guard covers the whole configured bucket, not only objects represented in
the local database.

## Operation safety envelope

Cloudflare Standard currently includes:

- 1,000,000 Class A operations per month;
- 10,000,000 Class B operations per month.

Content Platform uses stricter monthly UTC budgets:

| Operation class | Warning | Application hard cap | Provider free tier |
| --- | ---: | ---: | ---: |
| Class A | 800,000 | 900,000 | 1,000,000 |
| Class B | 8,000,000 | 9,000,000 | 10,000,000 |

The application may be configured to use lower thresholds, but code clamps
configuration so it cannot raise either hard cap.

### Durable reservation ledger

Operation reservations are persisted in PostgreSQL table
`r2_operation_usage`, keyed by UTC billing month and R2 operation class.

Before an R2 request initiated by Content Platform:

1. reserve its operation count in a new committed transaction;
2. lock the month's operation row while evaluating the projected count;
3. refuse the operation if the reservation would exceed the hard cap;
4. only after the reservation commits may the R2 request execute.

Reservations are intentionally conservative. A failed network call can consume
a reservation even if Cloudflare ultimately does not bill that attempt. It is
safer to over-count than to accidentally under-count.

### Class A requests

Current rendered-Short storage uses Class A for:

- each `ListObjectsV2` request while calculating bucket usage;
- each `PutObject` rendered-Short upload;
- each `DeleteObject` cleanup of an expired temporary R2 copy.

The AWS SDK R2 client is configured with `maxAttempts(1)`. SDK-level automatic
retries are disabled so one reserved request cannot silently become several
remote attempts. Higher-level artifact retry remains available and each retry
must reserve its own R2 operations first.

### Class B / private review links

`GetObject` is a Class B operation.

Creating an S3-compatible presigned URL is local signing and does not itself
call R2, but the eventual phone/browser GET does. Raw presigned URLs bypass the
Content Platform server, so the application cannot synchronously count every
actual replay of a previously issued URL.

To make normal private review traffic strongly fail-safe, every generated
review URL therefore reserves **100 Class B reads up front** before the URL is
issued. The monthly Class B application hard cap is 9,000,000, leaving another
1,000,000 operations below Cloudflare's current free allowance as provider-level
safety margin.

This protects normal/accidental platform usage very conservatively. A raw
presigned URL can still be replayed externally more than its reserved amount.
A literal hard cap against hostile or extreme replay would require replacing
raw presigned GETs with a metered gateway that can reject each read before it
reaches R2. Do not claim the current raw-link design can technically prevent
arbitrary external replay.

## Alerts and blocking

At storage warning threshold:

    ⚠️ R2 storage warning

    <usage> used • 9 GB safety cap

If storage would exceed the hard cap:

    🛑 R2 upload blocked

    <projected usage> projected • 9 GB safety cap

At an operation warning threshold:

    ⚠️ R2 Class A operations warning

    <reserved> reserved • <hard cap> safety cap

or the equivalent Class B message.

If an operation reservation would exceed its hard cap:

    🛑 R2 Class A operations blocked

    <projected> projected • <hard cap> safety cap

or the equivalent Class B message.

All alerts use the existing generalized Telegram notification outbox and are
deduplicated by UTC month, operation class and warning/block state.

A blocked operation is not retried blindly.

## Why Cloudflare alerts are not the guard

Cloudflare budget/usage alerts are useful secondary observability but are
informational. They do not stop R2 usage.

The Content Platform's own pre-request storage and operation guards are the
authoritative protection against accidental paid usage.

## Scope

The R2 bridge currently supports:
- finished rendered Shorts, with <=72-hour remote retention;
- whole persisted analysis proxies under the explicit review exception, with
  <=96-hour remote retention.

Raw source anime episodes remain local. Any future R2 artifact class must follow
the same local-authoritative / temporary-remote lifecycle unless the user
explicitly changes the policy.

Do not remove, raise or bypass any R2 storage or operation safety ceiling
without explicit user approval.

## Runtime validation

Storage guard validation completed on 2026-10-04 with real media job #22:

- private object uploaded successfully;
- object size: 30,079,158 bytes;
- bucket usage was enumerated before upload;
- projected storage was accepted below the 9 GB hard cap;
- artifact became AVAILABLE;
- 24-hour private review URL was generated.

Operation-guard implementation and deployment completed on 2026-10-04:

- Flyway V33 persists monthly operation reservations;
- Class A requests reserve before ListObjectsV2/PutObject;
- SDK retries are disabled for the R2 client;
- signed review URLs reserve 100 Class B reads before issuance;
- operation hard limits are compiled below Cloudflare's current free limits;
- GitHub focused validation passed 26 tests with 0 failures/errors;
- local deployment gate passed 29 tests with 0 failures/errors;
- deployed platform SHA:
  `6dbc249c7d0d60fd8b18219ac9f69b424bb431ff`;
- post-deploy `media.rendered-access` for media job #22 returned AVAILABLE and
  generated a fresh 24-hour review URL through the guarded Class B reservation
  path, proving the V33 ledger is live.


## Temporary-storage deployment validation

The local-first temporary R2 lifecycle was deployed on 2026-10-04 at platform
SHA `f44d84ffac75b8a4c303d7a36d65a9b51a4024f7`.

The deployment gate passed 39 tests with no failures/errors. This includes:
- 8 rendered-artifact lifecycle tests;
- 4 R2 operation-budget tests;
- 4 R2 storage tests;
- 2 capability-index synchronization tests.

The cleanup implementation reserves Class A capacity before DeleteObject and
will not delete a remote object unless the authoritative local file is
successfully resolved first.


## Analysis proxy exception to the 72-hour Short lifecycle — 2026-10-05

By explicit user decision, whole analysis proxies may now use R2 as temporary ChatGPT review artifacts. Local proxy files remain authoritative and must be verified before manual/automatic remote deletion. Proxy R2 retention defaults to and is hard-capped at 96 hours (4 days), independently from rendered Shorts, which remain capped at 72 hours.

Proxy objects use deterministic per-source-content keys, share the existing bucket-wide 9 GB storage guard and monthly Class A/Class B reservation ledger, and may be manually deleted before TTL expiry. After deletion/expiry they may be re-uploaded from the existing local proxy when needed; do not regenerate preprocessing merely to restore remote review access.


## Temporary phone-transfer use — 2026-10-05

R2 is currently approved as the temporary transfer layer for both:
- rendered Shorts;
- whole analysis proxies under the explicit <=96-hour exception.

The intended phone workflow is private signed-link access from Telegram. The
user may download an artifact on the phone and upload it directly to ChatGPT for
actual media inspection.

This does not change any cost-safety invariant:
- local copy remains authoritative;
- rendered Shorts remain <=72 hours remotely;
- analysis proxies remain <=96 hours remotely;
- 8 GB warning / 9 GB hard storage guard remains mandatory;
- Class A / Class B operation guards remain mandatory;
- rehydrate only from verified local artifacts;
- never retain R2 solely because ChatGPT review is incomplete.

A Telegram download action must use the same guarded presigned-GET path and must
not bypass operation reservations or expose permanent bucket credentials.



## Rendered-Short TTL clarification — 2026-10-05

Rendered Shorts use a temporary 2-3 day R2 lifecycle, with 72 hours remaining the absolute hard ceiling. They may be cleaned up earlier within that window when configured or appropriate.

After remote cleanup, the local copy remains authoritative and may be uploaded again later when phone/ChatGPT access is requested. Expiry is normal and should not generate a phone notification.

## REVIEW_ARTIFACT uses the same R2 guardrails — 2026-10-08

The bounded generated-video whole-file access path does not create a second
storage policy. A `REVIEW_ARTIFACT` is uploaded through the same
`RenderedShortArtifactService` / `R2RenderedShortStorage` path as ordinary
rendered-short review access.

Therefore the existing safeguards remain authoritative:
- private bucket;
- local file is the source of truth;
- SHA-256/size reconciliation;
- operation-budget reservation before R2 calls;
- configured warning threshold and hard storage cap;
- signed-GET capacity guard;
- automatic remote cleanup;
- **72 hours is still the absolute maximum remote retention**.

Do not bypass these guards for visual-quality experiments. Register the local
MP4 through `media.generated-video-access-ensure` instead.
