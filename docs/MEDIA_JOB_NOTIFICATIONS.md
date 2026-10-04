# Media Job Phone Notifications

Updated: 2026-10-05

## Goal

All persisted media-processing job status changes should be visible on the
user's phone without requiring the user to keep ChatGPT or the laptop UI in
front of them.

Current media statuses are:

- QUEUED
- PROCESSING
- PAUSED
- COMPLETED
- FAILED

The notification must identify the media job so the user can return to ChatGPT
from a phone and ask the Creative Director to inspect that exact job and take
the next appropriate action.

## Architecture

Media job state remains authoritative in PostgreSQL.

Notifications use a persistent transactional outbox:

1. MediaProcessingJobService changes/persists the job status.
2. In the same database transaction it records a
   media_job_notification_events row.
3. MediaJobNotificationPoller fans out delivery attempts to the dedicated
   notification-delivery executor.
4. Each MediaJobNotificationDispatcher worker transactionally claims one
   pending event with FOR UPDATE SKIP LOCKED.
5. A provider-specific sender delivers the phone notification.
6. Delivery state and retry metadata are persisted independently of the media
   job.

A notification outage must never roll back or block a media render job.

The outbox stores a snapshot of:
- mediaJobId;
- job type;
- sourceContentId;
- candidateKey;
- previous/new status;
- media retry count;
- output path/duration when available;
- failure text when available.

Delivery has its own PENDING / RETRY / DELIVERED / FAILED state and bounded
exponential retry.

## Current phone provider

Telegram Bot API is the first provider.

Reasons:
- free API;
- reliable native Android/iOS push notifications;
- simple HTTPS sendMessage integration;
- no extra server is required;
- notification contains the media job ID, so the user can ask ChatGPT to inspect
  that job.

The sender abstraction is provider-neutral. Telegram is not part of the media
job domain model, so another provider can be added later without redesigning
the queue/outbox.

Required local environment variables:

    MEDIA_JOB_NOTIFICATIONS_ENABLED=true
    MEDIA_JOB_NOTIFICATIONS_PROVIDER=telegram
    TELEGRAM_BOT_TOKEN=<local secret>
    TELEGRAM_CHAT_ID=<private chat id>

Never commit the bot token or chat ID.

## ChatGPT follow-up access

The control agent exposes:

- media.job — inspect one job by mediaJobId;
- media.jobs — list/filter media jobs by status/sourceContentId.

Typical workflow:

1. User receives "Media job #501: COMPLETED" on phone.
2. User opens ChatGPT and says "check media job 501".
3. ChatGPT queries media.job.
4. If completed, ChatGPT inspects the generated artifact/proxy data that is
   locally accessible and tells the user what to review/upload next.
5. If failed, ChatGPT reads the error/state and decides whether to retry,
   repair a deterministic problem, or ask the user before a new expensive
   operation.

## Scope

The same generalized outbox now covers more than MediaProcessingJob
transitions.

Implemented producers include:
- persisted media-job lifecycle;
- media-worker task lifecycle;
- GridShare/GPU task lifecycle;
- persisted anime episode preprocessing workflow lifecycle;
- rendered-artifact/R2 safety events;
- explicit INFO / APPROVAL_REQUIRED / ACTION_REQUIRED messages.

Anime episode preprocessing emits actual stage STARTED/COMPLETED,
transcript/intelligence WAITING, READY, retry/recovery and permanent failure
events while leaving simple QUEUED and chunk-level progress silent.

Do not create a second notification architecture for other workflows.

## Runtime requirement

Phone notifications require the Content Platform/Spring API to be running and
internet-connected. The Spring API and control plane are not startup-gated on
the media worker. The PowerShell update listener is not required for normal
notification delivery; it is only needed for host Git/build/deploy updates.


## Validation

Validated end to end on 2026-10-04.

A safe notification probe was created for completed media job #28 without
changing its render state. The event was persisted in PostgreSQL and delivered
through the normal dispatcher to Telegram. The user confirmed receipt on the
phone.

Current phone copy is deliberately compact, with one blank line between
meaningful sections:

    ✅ Short generated

    #501 • 82s

Other status messages follow the same compact pattern. Failure notifications
include only a short error line; full diagnostics remain in the platform and
can be queried by job ID.
