# Platform Notifications

Updated: 2026-10-07

## 2026-10-10 — How platform events can reach ChatGPT versus Telegram

**User asked:** "how can i trigger messages in this chat based on events?" Clarification is about **proactive ChatGPT conversation messages**, not merely the existing Telegram notifications. Documentation-only answer; no scheduler/automation, provider connector, webhook, deployment or code was created.

**Supported current paths (OpenAI product docs checked 2026-10-10):**
- **This platform's existing immediate event route:** source119 local WhisperX / media/QA state changes → persisted Spring outbox or control-agent notifications → Telegram bot. Existing `notification.send` and `notification.event` prove queue/delivery; they **do not** post a user message to an existing ChatGPT conversation. Prefer this for real-time important milestones, not individual audio windows.
- **ChatGPT Scheduled monitoring task (available directly in ChatGPT):** user can explicitly ask to check a **read-only** source119 job/GitHub control state at most once per hour, and notify in ChatGPT only when status changes to `TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW`, `FAILED_RESUMABLE` or genuine blocker. A recurring **condition-watch** task is suitable; it is periodic polling, **not** an immediate backend-pushed webhook. Task availability depends on account/plan; notifications may be push/email depending on Settings > Notifications. If tasks run in ChatGPT, do not guarantee that the message appears inside the exact same pre-existing thread rather than the task's own conversation/notification UI. Preserve source hash/job ID and suppress repeated identical alerts. Do not schedule until user explicitly asks.
- **Supported connected-app event tasks/subscriptions:** OpenAI docs describe webhook-style event-triggered tasks for supported Gmail, Slack and **GitHub pull-request** activity, with eligibility, user authorization and Work requirement; not arbitrary local worker events or generic GitHub issue/comment triggers. In accounts/interfaces where connected-app subscriptions are available, matching authorized messages (e.g. Slack channel updates) can reach a conversation. This does **not** authorize claiming that the current GitHub-control issue/comment protocol can directly inject messages into this chat. No direct arbitrary ChatGPT consumer webhook endpoint is documented.
- **Custom API application:** a custom client built using OpenAI APIs can take webhook events and produce responses in the application's own conversation UI, but that does not automatically append user-visible messages to a hosted ChatGPT conversation. Avoid building or advertising such a link without confirmed product support.

**Recommended practical approach for the current source119 workflow:** keep real-time Telegram `INFO` for successful full source119 baseline import / caption-ready and `ACTION_REQUIRED` for genuine faults; optionally create **one** user-requested ChatGPT condition-watch checking the immutable-source-fingerprinted original-dub `medium.en` 14s/2s job **hourly** via read-only GitHub/control methods, alerting only on terminal transitions, and do **not** restart, duplicate, deploy worker or claim final caption READY before two full independent word verification passes. This is a design clarification, **not a request to activate Work**, and the user's standing normal-Chat preference remains. Do not conflate `RUNNING` WhisperX coverage with final caption verification. User-only YouTube Studio publication still applies.

**OpenAI sources verified:** https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt and https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt .

## 2026-10-11 — Mandatory ChatGPT-authored milestone closure check (source119 missed Telegram corrected)

**Real observed failure:** During source119 P03 English-dub transcript work, ChatGPT approved numerous source-backed lexical edits and completed seven Groq Free original-audio lexical diagnoses, committed the results to GitHub, and replied in ChatGPT—but **did not call `notification.send`**. GitHub commits and user-visible ChatGPT messages **do not automatically cause a platform Telegram notification**. The media worker intentionally suppresses each individual ASR/review window's normal task notifications, but that does **not** exempt a *batch-level accepted milestone*, a *new human-action blocker*, or a mandatory phase-status/handoff notice from explicit ChatGPT-authored notification. This was a missed authoring step, not proof the Telegram outbox/bot was broken.

**Immediate actual repair:** [control send #3344](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3344) submitted a single consolidated `ACTION_REQUIRED` Groq+correction milestone and updated, narrower actor-dub listenback request (source119 S03E12, P03). `notification.send` accepted HTTP202 event **1100**, which alone was not delivery. [Independent readback #3345](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3345) returned HTTP200 **`deliveryStatus=DELIVERED`**, `deliveryAttemptCount=1`, no error, delivered **2026-10-11T16:29:47.590404Z** (21:59:47 IST). Existing earlier original-dub help notice #3334/#3335 was delivered and is now narrowed by new original-audio Groq evidence, not superseded by false READY.

**BINDING ChatGPT pre-final checklist for EVERY project working turn:**
1. After meaningful artifact/accepted correction milestone, completion of a group of diagnostics that actually changed the correction plan, handoff, or newly discovered existing blocker, determine **whether one consolidated notification is required** under milestone and mandatory blocker policies. Don't infer individual ASR window silence extends to entire ChatGPT work result.
2. If required, read this policy and [mandatory visually isolated help/ask/permission format](TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md), write a human-readable `title` + `message`, distinguish `INFO` milestone from `ACTION_REQUIRED` genuine assistance; do not invent user action to obtain a next routine `continue`.
3. Actually invoke `notification.send` through the existing control-agent issue/action path, never just state intent or rely on a commit to trigger the bot. Use a unique source/fingerprint/milestone idempotency key to avoid repeats. Query `notification.event` after HTTP202 to check **DELIVERED/FAILED**; if not delivered, report exact status without claiming success. Record send/readback IDs and the concrete evidence in the active run.
4. Preserve low-noise policy: no phone message for each WhisperX/Groq chunk, every GitHub commit, identical unresolved blocker, or mere progress tick. A single consolidated milestone/changed ask or real phase exit is the proper granularity. No user-only YouTube upload/publish changes.


## Goal

Use one persisted notification pipeline and the same Telegram bot for all
important Content Platform work, not only creative render jobs.

The user should be able to leave the laptop, receive compact phone updates, and
return to ChatGPT later with the task/job ID or approval request.

## Notification categories

### Media job lifecycle

Persisted MediaProcessingJob transitions continue to notify:

- QUEUED
- PROCESSING
- PAUSED
- retry -> QUEUED
- COMPLETED
- FAILED

Example:

    ✅ Short generated

    #501 • 82s

### Media-worker task lifecycle

Media-worker endpoints remain instrumented for logs/observability, but phone
notifications are intentionally selective.

Meaningful standalone production work such as creative rendering/assembly may
send compact STARTED and terminal COMPLETED/FAILED events. Internal/read-only
episode work is silent on phone when the persisted episode workflow already
owns the useful lifecycle.

COMPLETED/FAILED messages for notifying tasks include elapsed wall-clock time.

Example:

    ✅ Analysis proxy complete

    episode.mkv

    ⏱ 2m 14s

Progress ticks inside one request remain in logs and are not sent to Telegram.
This prevents one operation from generating dozens of phone messages.

Media task notification failures must never fail the media operation itself.

## GPU / GridShare task lifecycle

Mutating GridShare control actions are wrapped by the same notification
pipeline.

Examples include:

- GPU launch;
- GPU bootstrap/setup;
- episode upload to GPU;
- GPU benchmark;
- artifact fetch;
- GPU stop.

STARTED and terminal COMPLETED/FAILED notifications are emitted.

Terminal notifications include elapsed time measured by the control agent.

The notification channel is independent from GridShare itself, so provider
failures do not hide the actual control result.

## ChatGPT attention messages

The control agent exposes:

    notification.send

Supported kinds:

- INFO
- APPROVAL_REQUIRED
- ACTION_REQUIRED

This lets ChatGPT proactively use the same Telegram bot when the user needs to
see or approve something.

### Caption-phase automatic-continuation rule — 2026-10-07

Caption-validation phase completion remains phone-worthy, but a routine bounded
phase is not inherently an approval/action request.

When the user has authorized automatic caption continuation:
- send routine phase-complete notifications as `INFO`;
- include pass, completed word range, cumulative progress and exact next word
  index;
- state that validation is continuing automatically;
- do not tell the user to say `continue` merely to unlock the next chunk;
- use `ACTION_REQUIRED` or `APPROVAL_REQUIRED` only when a genuine blocker,
  missing input, explicit decision/approval, or timeout-safety handoff requires
  user action.

### Mandatory blocker-notification rule — 2026-10-06

Every blocker discovered during Content Platform work must be communicated to
the user through this Telegram notification path, regardless of whether the
blocker is small or large.

- use `ACTION_REQUIRED` when the user must do, provide or approve something;
- use `APPROVAL_REQUIRED` when explicit approval is the specific requirement;
- use `INFO` for a non-actionable blocker the user still needs to know about.

Do not rely on the user actively monitoring the ChatGPT conversation.

Examples include:
- missing anime/source media;
- paid/cloud GPU approval;
- corrupt or unusable source files;
- preprocessing/render failures or stalls;
- unavailable rendered-media access;
- broken/stale control or review endpoints;
- deployment/runtime problems that block the next stage;
- caption-validation phase continuation;
- any renderer, code, model-access, media-access, caption, framing, audio or
  other platform limitation that prevents ChatGPT from reaching or verifying
  the quality level it believes the final Short should have.

A blocker notification must not be suppressed merely because useful independent
work can continue. Continue that independent work after notifying.

Examples:

    🟠 Approval needed

    Review the Geto/Gojo Short idea

    🔔 Action needed

    R2 credentials need updating

The Telegram token/chat ID never need to be given back to ChatGPT.

## Telegram presentation spacing

Meaningful sections inside one Telegram notification are separated by one blank
line so the message does not read as a dense cluster.

Use the spacing between:
- title/status;
- detail, identifier or short error text;
- elapsed time.

Do not send separate empty Telegram messages merely to create visual spacing.
The spacing belongs inside the existing notification payload.

## Persistent outbox

The former media-job-specific outbox has been generalized in-place to the
platform_notification_events table.

There is still one delivery architecture:

    producer -> PostgreSQL outbox -> dispatcher -> Telegram

Task notifications are idempotent by:

    source_system + task_id + task_status

Delivery still has independent:

- PENDING
- RETRY
- DELIVERED
- FAILED

state and bounded retry.

Notification failure must never roll back the work being reported.

## Rendered Short phone access

When R2 rendered-Short access is enabled, a completed Short is uploaded to the
private R2 bucket by the independent rendered-artifact sync lifecycle.

When the upload becomes AVAILABLE, the same Telegram bot sends:

    🎬 Short ready

    #<mediaJobId> • <duration>s

with an inline button:

    ▶️ Watch Short

The button targets a private presigned R2 GET URL.

The default signed URL lifetime is 24 hours so a render that finishes while the
user is asleep can still be watched from the phone later.

If the link has expired, ChatGPT can request a fresh signed URL by media job ID.

Only finished rendered Shorts use this external bridge. Raw anime episodes and
analysis proxies remain local.

## Current validation

Deployed SHA:
    b3f56a23fdc04884fde78e6c7cce23e83b7a5e8d

Deployment gates passed:
- 24 focused Spring notification/artifact tests;
- control-agent tests;
- media-worker review + task-notification tests.

Real runtime checks executed:
- local-media.inspect against JJK S02E01 completed successfully and exercised
  the media-worker task callback path;
- notification.send created approval event #5 through the production outbox.

Additional runtime validation on 2026-10-04:
- review.metadata completed successfully against the known JJK S02E01 analysis
  proxy and exercised the live media-worker notification callback path;
- notification.send created approval event #8 through the production outbox.

User confirmation of the latest TASK/APPROVAL phone messages is the remaining
human-side validation for those two presentation paths.

Rendered-Short R2 server-side validation is complete with media job #22:
private upload, AVAILABLE artifact state, 24-hour signed GET URL and the
artifact-ready `▶️ Watch Short` action were all produced successfully. The
remaining check is the live phone presentation after the latest spacing change
is deployed.


## Latest repository validation

Latest repository validation for the spacing/R2 notification path completed on
2026-10-04 through GitHub Actions.

Focused gate:
- workflow: `.github/workflows/validate-notifications-r2.yml`;
- Java: 25;
- tests run: 22;
- failures: 0;
- errors: 0;
- skipped: 0;
- Maven result: BUILD SUCCESS.

Covered test groups:
- Telegram formatting;
- R2 storage guard helpers;
- rendered-Short artifact service;
- notification outbox;
- notification dispatcher;
- media-job notification/artifact wiring.

The code-level spacing change is validated. Live phone appearance still needs
one post-deployment Telegram message so the user can confirm the visual spacing.


## Silent routine/internal media tasks

The user explicitly prefers low-noise phone notifications.

These media-worker task types remain visible in logs/observability but are
intentionally silent on Telegram:

- `LOCAL_EPISODE_INSPECT`
- `REVIEW_ARTIFACT_LIST`
- `REVIEW_ARTIFACT_METADATA`
- `REVIEW_ARTIFACT_FRAMES`
- `REVIEW_ARTIFACT_AUDIO`
- `REVIEW_ARTIFACT_AUDIO_TRANSCRIPT`
- `REVIEW_ARTIFACT_SHOTS`
- `VISUAL_CONTEXT`
- `SHOT_ANALYSIS`
- `SUBTITLE_TRANSCRIPT`
- `WHISPERX_CACHE_KEY`
- `WHISPERX_WINDOW`
- `WHISPERX_FULL_EPISODE`
- `GEMINI_VIDEO_UPLOAD`

In particular, transcript windows and bounded `REVIEW_ARTIFACT_AUDIO` fetches
must never create phone notifications. They are review primitives, not
user-action milestones.

The durable episode workflow owns preprocessing progress so the user receives
one meaningful episode lifecycle instead of duplicate notifications for every
internal HTTP call.

## Episode-workflow notifications

Updated on 2026-10-05 to use milestone-only episode notifications.

A preprocessing episode may emit at most these normal lifecycle milestones:

- `QUEUED` — preprocessing was explicitly queued/recovered;
- first `STARTED` — the episode actually began processing;
- `WAITING` at `CAPTION_VALIDATION` — analysis proxy, audio and video
  preprocessing are complete and ChatGPT can validate/correct the episode;
- terminal `COMPLETED` / READY;
- terminal `FAILED`.

Do not notify each internal stage transition, retry, transcript window, cache
lookup, subtitle extraction, visual-analysis call, or Episode Intelligence
handoff. Those remain persisted/logged but should not spam the phone.

Bulk queue exception: when many episodes are submitted through
`episode.preprocess-batch`, individual QUEUED events are coalesced into one
batch QUEUED notification. Later per-episode STARTED / CAPTION_VALIDATION /
COMPLETED / FAILED milestones remain individual because they occur over time
and are actionable.

The persisted preprocessing order is:

`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

These events are application-owned and persisted by Spring; they do not depend
on media-worker task callbacks for their lifecycle state.


## Platform-wide notification isolation

Accepted on 2026-10-05.

Notification independence is a platform invariant, not a GPU-only rule.

### Spring outbox delivery

`platform_notification_events` remains the durable central outbox.

A lightweight one-thread `notificationTaskScheduler` only triggers polling.
Each poll fans out into the dedicated multi-thread
`notificationDeliveryExecutor` (default four workers). Each delivery worker
claims one event transactionally with `FOR UPDATE SKIP LOCKED`.

This is intentional: merely giving one `@Scheduled` method a multi-thread
scheduler does not make one periodic invocation deliver several events at the
same time. The explicit poller + delivery-executor split gives real concurrent
Telegram delivery without duplicate claims.

Long anime preprocessing, media-job polling, YouTube analytics sync, or another
scheduled task must not delay notification dispatch.

### Media worker

Media-worker TASK events no longer call the Spring outbox synchronously on the
request/render/preprocessing thread. They are queued onto dedicated
`media-notify` threads which perform bounded callback retries.

The media task continues immediately after notification enqueue. A busy media
worker may continue rendering or preprocessing while its notification callback
is delivered independently.

### Content Control Agent

Control-agent lifecycle notifications are queued to dedicated
`control-notify` threads before being posted to the Spring outbox.

Explicit `notification.send`, `media.notification-test`, status/update
checks and emergency GPU stop actions are processed on the control agent's
priority side-channel loop, so a long normal control action does not hold those
control-plane requests behind it.

### Service startup independence

The Spring API/notification authority no longer declares a Docker Compose
startup dependency on the media worker. The control agent depends on the API,
not on the media worker.

This means a stopped/restarting media worker must not prevent the API outbox or
control-plane notification path from starting. Operations that actually need
the media worker may fail/retry independently; notification/control availability
must remain separate.

### Delivery guarantee boundary

The producer-to-Spring callback uses bounded retries and never fails the
underlying task. Once Spring accepts the event, the database outbox owns
Telegram retries/delivery.

Routine intentionally silent events remain silent only when explicitly listed
by notification policy; silence must never be caused by another worker being
busy.

## GPU notifications are independent of media-worker workload

GPU/GridShare lifecycle notifications are control-plane events.

They are emitted by the Content Control Agent directly to the Spring
`/api/v1/notifications/events` outbox and do not use the media-worker task
queue. A local media worker processing WhisperX, rendering, proxy creation or
another media request must not suppress or delay the built-in GPU lifecycle
notification path.

The control agent retries transient Spring callback failures. The Spring outbox
owns Telegram delivery afterward.

For observable background GPU actions:
- STARTED is emitted at launch;
- no immediate fake COMPLETED is emitted when the `*-start` request returns;
- bootstrap terminal status is emitted when bootstrap actually exits;
- GPU preprocessing terminal COMPLETED is emitted only after remote processing
  completes, artifacts are verified locally, the paid GPU is stopped, and the
  local artifact import succeeds;
- failures attempt GPU shutdown automatically and emit FAILED.

The current control agent also serves `notification.send`, notification tests,
status/update checks and emergency GPU stop through its priority side-channel.
Those control-plane requests are therefore no longer expected to wait behind a
long normal control action. Built-in lifecycle notifications remain the required
source of truth for GPU STARTED/terminal state.

## GPU control-agent notification reliability — 2026-10-05

A missing GridShare/GPU START phone notification was observed while local media
preprocessing was also active.

The local media worker being busy is **not** the intended dependency: GridShare
control notifications are posted directly by the Content Control Agent to the
Spring `/api/v1/notifications/events` outbox.

The control agent already emits TASK STARTED and terminal COMPLETED/FAILED for
mutating `gridshare.*` actions. The weakness was that the direct callback was
best-effort and a transient Spring/container/API failure was logged and then
dropped.

Repository fix:
- retry the control-agent -> Spring notification callback up to four times with
  short exponential backoff;
- notification failure still must not fail or roll back the GPU/media operation;
- keep the generalized Spring notification outbox/Telegram provider as the only
  phone-delivery architecture.

Operational behavior after the priority-side-channel change:
- normal non-priority control actions may still serialize on the main loop;
- notification sends/tests, deployment/status checks, episode status, GPU
  status and emergency GPU stop remain independently serviceable;
- built-in GridShare lifecycle events remain preferred over manually synthesizing
  lifecycle notifications.

Do not redeploy the control agent while an observable paid-GPU background job is
actively tied to its process unless that job has first been safely finalized or
stopped.

## Notification isolation repository validation — 2026-10-05

The expanded notification gate is green in GitHub Actions run
`37239838557`.

Result:
- 44 tests;
- 0 failures;
- 0 errors;
- 0 skipped;
- Maven BUILD SUCCESS.

The suite now includes:
- real notification poller fan-out;
- transactional outbox dispatcher;
- Telegram WAITING/RETRY formatting;
- anime workflow outbox contract;
- anime workflow recovery/state tests;
- existing media-job/R2 notification coverage.

An earlier expanded run correctly exposed one stale anime workflow test fixture
that omitted the now-mandatory `transcriptVerifiedAt` prerequisite. The fixture
was corrected; the production requirement was not weakened.

Repository validation is complete. Runtime deployment/phone validation remains
pending until the intentionally manual work-session update listener is running.



## Review-audio notification policy — 2026-10-05

By explicit user decision, routine review-artifact audio extraction must not
produce phone/Telegram notifications.

`REVIEW_ARTIFACT_AUDIO` should be silent exactly like:
- REVIEW_ARTIFACT_METADATA;
- REVIEW_ARTIFACT_FRAMES;
- REVIEW_ARTIFACT_AUDIO_TRANSCRIPT;
- REVIEW_ARTIFACT_SHOTS.

The current media-worker silent-task set omits `REVIEW_ARTIFACT_AUDIO`, so the
runtime behavior is currently inconsistent with this policy. Fix that only when
implementation is explicitly authorized.

Keep:
- internal task logs;
- elapsed-time observability;
- errors available to the calling control/MCP path.

Do not send routine STARTED/COMPLETED/FAILED phone messages for each audio slice.

This does **not** suppress meaningful caption-validation milestone
notifications. A successfully persisted caption-validation phase should still
send its one concise phase-complete notification and wait for explicit user
continuation.



## Temporary media-download actions — 2026-10-05

Accepted current phone workflow:

### Rendered Short

Keep the existing compact artifact-ready notification and
`▶️ Watch Short` signed-R2 action. The user may download that MP4 and upload it
directly into ChatGPT when complete model-side audio/video inspection is needed.

### Analysis proxy

When an explicitly requested whole analysis proxy becomes AVAILABLE in guarded
private R2, provide a concise artifact-ready notification with:

`⬇️ Download Proxy`

The action targets a short-lived private presigned GET URL.

Do not send notification spam for:
- individual review.audio calls;
- frame samples;
- metadata lookups;
- internal proxy reads.

A proxy-download-ready message is allowed because it is an actionable
user-facing transfer milestone.

The Download Proxy action is an accepted implementation requirement. Do not
claim it is deployed until runtime validation confirms the button/link.

No R2 API credentials should be exposed in Telegram or required on the phone.



## Mandatory detailed user-facing notification format — 2026-10-07

This section supersedes the older terse-copy examples wherever they conflict.

The **event-selection policy remains sparse**: do not send routine internal
noise, chunk/window progress, retries that need no user action, metadata reads,
review primitives, normal background preprocessing chatter, or other events
listed under `Phone-silent events`.

However, **every notification that is intentionally sent to the user must use
the richer Telegram presentation capability and contain enough context to be
useful without opening ChatGPT**.

This requirement applies to all Content Platform user-facing Telegram
notifications, regardless of which subsystem produced them, including:
- ChatGPT `INFO`, `ACTION_REQUIRED`, and `APPROVAL_REQUIRED` messages;
- caption-validation ready and phase-complete notifications;
- episode preprocessing milestones and failures;
- paid GPU start / completion / failure notices;
- creative/render completion and render failures;
- proxy/artifact-ready notices;
- R2 safety warnings and hard blocks;
- publication/publishing milestones and failures;
- analytics or operational alerts when they are intentionally promoted to the
  phone;
- any future user-facing notification path added to the platform.

### Required presentation

Use the existing structured Telegram fields rather than stuffing everything
into one line:

1. **Title**
   - always provide a short, human-readable title when the producer has enough
     context;
   - include one meaningful status emoji when useful;
   - Telegram renders the title in bold;
   - examples:
     - `✅ S03E04 caption phase complete`
     - `🎬 Short ready — Maki's three verdicts`
     - `💳 GPU preprocessing started`
     - `🛑 R2 upload blocked`.

2. **Body**
   - use the available body space to explain what happened and why it matters;
   - preserve short paragraphs / line breaks for readability;
   - include concrete identifiers in human form where known, such as
     season/episode, source ID, Short/candidate name, media-job ID or GPU
     instance;
   - include important result/progress values, not just a generic
     `complete`/`failed` label;
   - include elapsed time, cost/cost-safety state, artifact state or other
     useful operational facts when relevant;
   - for failures, include the concise cause and whether the platform will
     retry automatically or needs user action;
   - never invent missing context merely to make a message look complete.

3. **Next step**
   - when the user needs to do something, end with an explicit
     `Action required:` sentence that says exactly what to do;
   - when no action is required, state the useful next platform step when it
     helps orient the user, for example `The next caption phase is waiting for
     your continuation.`;
   - do not add fake calls to action to informational messages.

4. **Action button**
   - use an existing inline button when there is a real destination/action,
     such as `Watch Short` or `Download Proxy`;
   - a button complements the body; it does not replace the explanatory text.

### Length and detail rule

The 4000-visible-character Telegram budget is a **ceiling, not a target**.
Messages should be as detailed as necessary to answer:
- what happened;
- what item/source/job it happened to;
- the important result or problem;
- what happens next;
- what the user must do, if anything.

A simple successful event may still be brief, but it should not omit useful
context solely to mimic the old 180-character notification style. For complex
failures, caption checkpoints, paid-GPU events, approval requests, publication
issues, or other consequential events, prefer a well-structured multi-paragraph
message over an artificially terse one.

### Example

Preferred:

    ✅ S03E04 caption phase complete

    JJK Season 3 Episode 4 • source 94
    Pass 1 reviewed words 802-964.
    Cumulative coverage: 965 / 1877 (51.41%).
    3 confirmed corrections and 2 unresolved ambiguities were added in this
    phase.

    Next word index: 965.

    Action required: tell ChatGPT to continue the next caption-validation
    phase.

Avoid reverting to:

    ✅ Caption phase complete
    Source #94

The shorter form is acceptable only when no additional useful context exists.

### Producer responsibility

Formatting is handled centrally by the Telegram sender, but **content quality is
owned by the notification producer**. Any code path, control action, agent, or
future subsystem that creates a user-facing notification must populate a useful
title and body according to this policy.

When adding or modifying a notification-producing feature, treat the
notification content as part of the feature's acceptance criteria and update
tests/documentation when its user-facing information changes.

## Minimal phone-notification policy — 2026-10-05

The user wants Telegram to contain only important/actionable milestones. Routine
technical lifecycle details belong in logs/status APIs, not on the phone.

Target phone notifications:

1. **Caption validation ready**
   - sent when an episode has completed proxy + audio + video preprocessing and
     is waiting for ChatGPT caption validation;
   - one notification per episode.

   Preferred copy:

       🟠 Caption validation ready

       Source #<sourceContentId>

2. **Caption-validation phase complete**
   - sent after one persisted/quality-checked review phase;
   - indicates that the next phase waits for explicit user continuation.

   Preferred copy:

       ✅ Caption phase complete

       Source #<sourceContentId> • Pass <pass> • <progress>

       Next phase waits for you.

3. **Short ready**
   - this should be the normal successful render notification;
   - prefer one final actionable notification after the R2 copy is AVAILABLE,
     rather than separate QUEUED / PROCESSING / COMPLETED / ARTIFACT_READY spam;
   - include the existing private action button.

   Preferred copy:

       🎬 Short ready

       #<mediaJobId> • <duration>s

   Button:

       ▶️ Watch Short

4. **Short render failed**
   - terminal failure only;
   - include job ID and one short reason.

   Preferred copy:

       ❌ Short failed

       #<mediaJobId>

       <short reason>

5. **Proxy ready for phone download**
   - only when a whole analysis proxy was explicitly requested for phone/ChatGPT
     transfer;
   - do not notify for normal internal proxy creation.

   Preferred copy:

       🎞️ Proxy ready

       Source #<sourceContentId>

   Button:

       ⬇️ Download Proxy

6. **Episode preprocessing failed / needs attention**
   - only terminal/actionable failure, not retry chatter.

   Preferred copy:

       ❌ Episode preprocessing failed

       Source #<sourceContentId>

       <short reason>

7. **Approval/action required from ChatGPT**
   - only when user input is actually needed.

   Preferred copy:

       🟠 Approval needed

       <one concise request>

   or:

       🔔 Action needed

       <one concise request>

8. **Paid GPU lifecycle**
   - because this has direct cost implications, notify only the important
     lifecycle:
     - GPU actually started/billable;
     - GPU work completed and GPU stopped;
     - GPU failed and stop status.
   - do not notify bootstrap/upload/fetch/import substeps individually unless
     user intervention is required.

   Preferred copy:

       💳 GPU started

       <job/source> • <provider/instance>

   terminal success:

       ✅ GPU work complete

       <job/source>

       ⏱ <elapsed> • GPU stopped

   terminal failure:

       ❌ GPU work failed

       <short reason>

       GPU <stopped|stop required>

9. **R2 safety warning/block**
   - only warning/hard-stop events that protect the no-charge requirement.

   Preferred copy:

       ⚠️ R2 usage warning

       <usage summary>

   or:

       🛑 R2 upload blocked

       <reason / projected usage>

### Phone-silent events

Keep these in logs/status APIs only:
- media job QUEUED;
- media job PROCESSING;
- media job PAUSED/yielded for review;
- normal retry/requeue transitions;
- background preprocessing queued/started/resumed;
- individual preprocessing stages/chunks/windows;
- proxy creation internals;
- review.audio;
- review.frames;
- review.shots;
- metadata/artifact discovery;
- transcript windows/cache checks;
- Episode Intelligence internals;
- notification delivery retries;
- normal R2 upload/cleanup/re-upload internals;
- normal TTL expiry/deletion;
- analytics refresh/sync;
- control-agent/update/status requests.

Normal preprocessing pause/resume for interactive work must be silent.

The existing runtime currently emits more media-job lifecycle events than this
target policy. Treat this section as the accepted phone UX to implement next.

## Telegram text length and presentation — 2026-10-07

Telegram Bot API `sendMessage` accepts 1-4096 characters of text after entity
parsing.

Accepted Content Platform behavior:
- reserve a conservative maximum of **4000 visible characters** for each
  Telegram notification;
- the 4000-character budget covers title, body and any elapsed-time footer;
- long bodies are truncated only when the complete rendered notification would
  exceed that budget, rather than at the previous 180-character body cap;
- failed media-job error text uses the same global notification budget instead
  of the previous 140-character sender cap;
- preserve paragraph breaks in supplied notification text;
- render the first/title section in bold through Telegram HTML `parse_mode`;
- HTML-escape all dynamic title/body text before transport so user/content text
  cannot accidentally inject Telegram markup;
- keep inline action buttons such as `Watch Short` and `Download Proxy`
  unchanged;
- task notifications may use an explicit supplied title; otherwise the existing
  friendly generated title remains the fallback;
- the sender still emits one Telegram `sendMessage` call and does not split a
  notification into multiple Telegram messages.

The database-backed platform notification title remains intentionally compact
(current entity column limit: 160 characters). The body is the place for longer
context. The 4000-character sender ceiling leaves headroom below Telegram's
4096-character upstream limit.

## Telegram bot send-rate limits — 2026-10-07

Telegram documents rate limits rather than a fixed daily/monthly message quota
for normal Bot API sends.

Current free/default limits relevant to this project:
- single private chat: avoid more than about 1 message/second; short bursts may
  pass, but sustained excess can return HTTP 429;
- group chats: no more than 20 messages/minute;
- bulk/broadcast traffic: about 30 messages/second across users by default;
- paid broadcasts can raise bulk throughput to as much as 1000 messages/second,
  but this project does not need or intend to use paid broadcasts.

Content Platform behavior:
- the current Telegram sender has no dedicated rate limiter or message-count
  quota of its own;
- the notification outbox retries failed deliveries, so HTTP 429 responses are
  treated as delivery failures/retries rather than a permanent message-budget
  exhaustion;
- because the platform normally sends sparse actionable notifications to one
  owner chat, the practical safety rule is simply to keep notifications well
  below 1 message/second to that chat and avoid notification spam.

## Telegram 4000-character presentation runtime validation — 2026-10-07

The richer Telegram notification sender is now deployed.

Deployment:
- local updater listener recovered and consumed the already-pending update;
- local validation gate ran 91 tests with 0 failures and 0 errors;
- deployed platform SHA: `38b1ece09e53d98aa275d48b52ef25a7ea04e33f`;
- the deployed SHA is a descendant of the formatter implementation, formatter
  tests and capability/documentation commits, so the live stack contains those
  changes.

Runtime smoke test:
- control issue #1169 called `notification.send`;
- explicit title: `✅ Telegram notification upgrade live`;
- body length: 752 characters, deliberately above the historical 180-character
  cap;
- body includes paragraph breaks plus literal `<b>...</b>`, ampersand and
  quote characters to exercise HTML escaping;
- Spring accepted the notification into the durable outbox as eventId 397 with
  HTTP 202 / `PENDING`.

The current ChatGPT/control action returns outbox acceptance, not Telegram's
final provider-delivery receipt. Do not describe eventId 397 as provider-delivered
unless a later observable delivery-status surface or user confirmation proves
that final hop. The sender/outbox remains responsible for delivery retries.

## Telegram pending-queue recovery and diagnostics — 2026-10-07

A live notification incident exposed two gaps in the previous isolation design.

Observed runtime evidence:
- control issue #1187 entered `notification.send` and never reached a result;
- later priority notifications accumulated without even entering processing;
- a non-priority Spring API probe also entered processing and then stalled;
- older runtime notification tests had only proved Spring outbox acceptance
  (`HTTP 202 / PENDING`), not final Telegram delivery.

Root cause / resilience changes:
- priority control-plane HTTP calls now use
  `CONTENT_CONTROL_PRIORITY_REQUEST_TIMEOUT_SECONDS` (default 10 seconds)
  instead of inheriting the general 1800-second media/control timeout;
- asynchronous control-agent lifecycle notification callbacks use that same
  bounded timeout, so unavailable Spring cannot pin notification threads for
  30 minutes;
- `notification.status` exposes safe outbox diagnostics: notification
  enablement/provider, whether Telegram bot/chat configuration is present,
  PENDING/RETRY/FAILED/DELIVERED counts, the oldest undelivered event and the
  latest delivery problem/error;
- `notification.event` exposes the provider-delivery state for one known
  outbox event ID without exposing bot credentials;
- Telegram delivery defaults to one worker for this single owner chat.
  With the existing 2000 ms polling interval this drains normally at no more
  than about one message every two seconds instead of creating multi-worker
  bursts that can collide with Telegram private-chat rate limits.

Operational rule:
- an `HTTP 202 / PENDING` response means only that Spring persisted the
  notification;
- use `notification.event` or `notification.status` to determine whether
  Telegram ultimately delivered, retried or failed it;
- do not expose the Telegram token or chat ID in diagnostics;
- stale phase/checkpoint notification control issues should be closed rather
  than delivered late after a recovery, when a newer checkpoint supersedes
  them.

Recovery boundary for this incident:
- the existing runtime had already wedged before these changes were deployed;
- restart only the Spring API and control agent when needed to clear the old
  blocked HTTP calls; keep PostgreSQL/outbox state and the media worker intact;
- after the control lane is responsive, deploy this branch through the normal
  updater and verify the backlog with `notification.status`, then send one
  real smoke notification and confirm its event reaches `DELIVERED`.

## Verified Telegram recovery outcome — 2026-10-07

The notification incident above has now been validated end-to-end on the live
local stack.

### What was actually broken

The strongest confirmed failure was in the **control plane**, not a proven
Telegram provider backlog:

- several `[CONTROL]` issues stopped progressing;
- restarting only `content-platform-control-agent` did not restore GitHub
  polling;
- a fresh local-only/non-priority control probe also remained untouched, proving
  the running control-agent process was not consuming control issues at all;
- because control issues could not finish, ChatGPT could no longer observe the
  final outbox/provider state and an accepted `PENDING` notification could look
  as though it were stuck indefinitely.

After recovery, the notification database showed no pending provider backlog.

### Recovery path that worked

When the control agent is too unhealthy to consume its own
`control-agent.update` request, use the already-installed one-shot updater
directly from PowerShell:

```powershell
$root = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$config = Get-Content (Join-Path $root "config.json") -Raw | ConvertFrom-Json

@{
    requestedAtEpoch = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    requestedRef     = [string]$config.branch
    reason           = "Recover Content Platform control plane"
} | ConvertTo-Json | Set-Content `
    -LiteralPath (Join-Path $root "update-request.json") `
    -Encoding UTF8

powershell -ExecutionPolicy Bypass -File "$root\run-control-agent-update-once.ps1"
```

This is an emergency fallback for a dead/non-polling control agent. Normal
updates should still use `control-agent.update` while the work-session listener
is healthy.

The one-shot updater uses the isolated deployment clone, normal unit-test/build
gates, stable/rollback images and health checks. PostgreSQL/outbox state remains
persistent across the deployment. Do not restart PostgreSQL merely to recover
the control agent.

### Live validation result

The one-shot recovery deployed platform SHA:

`0734cb4f7a64c2275dfdd87c7a4a40e131fa8cbc`

Deployment validation reported:

- 94 tests run;
- 0 failures;
- 0 errors;
- Spring API, control agent, media worker and PostgreSQL all running after
  replacement;
- updater state returned `IDLE` with no pending update request.

Immediately after deployment, `notification.status` returned:

- notifications enabled: true;
- provider: `telegram`;
- bot token configured: true;
- chat ID configured: true;
- PENDING: 0;
- RETRY: 0;
- FAILED: 0;
- DELIVERED: 405;
- no oldest-undelivered event;
- no latest delivery problem.

This proves there was no remaining Telegram outbox backlog after recovery.

### Previously uncertain event 397

Event 397, which had originally only been observable as Spring
`HTTP 202 / PENDING`, is now confirmed as:

- title: `✅ Telegram notification upgrade live`;
- status: `DELIVERED`;
- attempts: 1;
- created: 2026-10-06T21:43:08.452768Z;
- delivered: 2026-10-06T21:43:10.168175Z;
- no delivery error.

So the earlier uncertainty around event 397 was an observability/control-lane
problem, not an actual stuck Telegram delivery.

### Fresh end-to-end smoke event 406

A new post-recovery `notification.send` produced outbox event 406. The control
action first returned the expected durable acceptance state
`HTTP 202 / PENDING`. A follow-up `notification.event` then confirmed:

- title: `✅ Telegram notifications healthy`;
- status: `DELIVERED`;
- attempts: 1;
- created: 2026-10-07T06:15:15.562737Z;
- delivered: 2026-10-07T06:15:18.884331Z;
- no retry time;
- no delivery error.

Operationally, this is the required proof pattern for important notifications:
persist first, then independently confirm `DELIVERED` when final delivery
matters.

## Mandatory readable Telegram authoring rule for every chat — 2026-10-07

This rule applies to **every ChatGPT chat/session, future agent and code path**
that sends a user-facing Telegram notification for the Content Platform.

A notification is not acceptable merely because it is technically delivered.
It must be immediately readable by a human on a phone.

### Mandatory pre-send behavior

Before the first Telegram send in a Content Platform chat/session, that chat
must read this notification policy. Before **every** `notification.send` call,
the chat must review the exact title/body it is about to send and rewrite it if
it reads like machine output, logs, raw state or an internal control response.

ChatGPT-originated notifications must supply an explicit `title` and a useful
`message`. Do not rely on fallback/generated titles for normal chat-authored
notifications.

### Required readable structure

Use this default structure unless the event is genuinely simpler:

    <status emoji> <short concrete title>

    <human-readable episode/source/job/Short identity>

    <1-3 short paragraphs or compact bullet lines explaining the important
    result, progress, failure or decision>

    Next: <what happens next>              # only when useful

    Action needed: <exact user action>     # only when user action is required

Rules:
- use a concrete title, not generic text such as `Update`, `Done` or
  `Notification`;
- pair internal IDs with human context whenever known, for example
  `JJK S03E04 • source 94`, not only `sourceContentId=94`;
- use blank lines between title, context, result and action sections;
- use short sentences and compact bullets when multiple facts must be scanned;
- keep the most important outcome near the top;
- state progress in human terms, for example `141 / 1877 words (7.51%)`;
- make failures understandable in plain English first, with at most the useful
  technical reason after it;
- make the exact requested user action explicit when using
  `ACTION_REQUIRED` or `APPROVAL_REQUIRED`;
- if no action is required, say so only when that clarification is useful;
- keep the body concise enough to scan on a phone while preserving necessary
  context; the 4000-character limit is still only a ceiling.

### Prohibited chat-authored formats

Do **not** send:
- raw JSON/control responses;
- stack traces, HTML error pages or full exception dumps;
- dense log excerpts;
- database/entity dumps;
- a wall of text with no paragraph breaks;
- a title followed only by an internal ID;
- cryptic machine-state strings such as
  `PROCESSING sourceContentId=94 nextIndex=141` without explanation;
- GitHub issue numbers as the main user-facing context;
- messages that say only `done`, `complete`, `continue` or similar vague
  status text;
- Markdown/code fences intended for ChatGPT rendering. Telegram notifications
  should be authored as normal readable text; the sender owns Telegram HTML
  escaping/presentation.

If detailed technical diagnostics are useful, keep them in logs/control results
and summarize only the part the user needs in Telegram.

### Mandatory self-check for every chat

Before sending, the chat must be able to answer **yes** to these questions:

1. Can the user tell what happened from the title and first few lines?
2. Is the affected episode/source/job/Short identifiable in human terms?
3. Is the important result, failure or progress easy to scan?
4. If user action is required, is the exact action stated explicitly?
5. Have raw logs/JSON/internal-only details been removed or translated?
6. Does the message use spacing/paragraphs so it is readable on a phone?

If any answer is no, rewrite the notification **before** calling
`notification.send`.

This is a cross-chat operating invariant. Future chats must not weaken it back
to terse, machine-oriented or ID-only Telegram messages.

## 2026-10-17 Telegram localhost OAuth-action-link lesson

During the live YouTube API reauthorization help milestone, event 1332 had a `http://localhost:8080/...` **Telegram inline action button URL** and resulted in HTTP400 sendMessage/retry [control #4450](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4450). Never provide localhost/intranet HTTP URLs as Telegram button `actionUrl`; Telegram can reject such keyboards. Instead include the locally accessible host URL **as plain text** in the Telegram message and omit `actionLabel`/`actionUrl`. Corrected event1333 [send #4451](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4451) independently **DELIVERED** at 2026-10-17T12:04:36.848193Z per [#4452](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4452). This does not authorize bot-driven OAuth or YouTube writes; human browser consent is required.
