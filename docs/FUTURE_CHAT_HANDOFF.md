# Future Chat Handoff

Updated: 2026-10-05

## Purpose

This file defines the mandatory durability rule for every significant Content
Platform chat/session.

A useful discovery must not live only in the conversation. If the information
would save a future chat from rediscovering, re-asking, re-inspecting, repeating
expensive work, or making a stale assumption, persist it in the repository in
the same conversation turn in which it is learned.

The repository is the durable cross-chat source of truth.

## Mandatory rule for every chat

At the start of substantial Content Platform work, read the relevant durable
context before asking the user to repeat information or re-running discovery:

- `docs/PROJECT_CONTEXT.md`;
- `docs/PLATFORM_CAPABILITIES.md`;
- `docs/SHORT_IDEA_BACKLOG.md` for creative work;
- `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` for anime production;
- this file.

After every meaningful project user/assistant exchange, perform a durability
check before sending the assistant's final response.

If materially reusable information was discovered, changed, validated, rejected
or reprioritized in that turn, update the appropriate canonical repository
document immediately in that same turn.

Do not postpone documentation until the end of the chat, the end of a task, or
a later cleanup pass. A new chat may begin after any message.

If the turn adds no reusable project information, no repository write is
required, but the durability check still is.

## Manual deployment-listener invariant

The Content Platform host updater is intentionally **manual and work-session
scoped**.

There is no scheduled updater while the machine is idle. Seeing
`ContentPlatformControlAgentUpdater` absent is expected and must not be
diagnosed as a broken deployment mechanism.

When repository changes need local deployment:
1. call `control-agent.listener-status`;
2. if it is `LISTENING`, request `control-agent.update`;
3. if it is `STOPPED`, ask the user to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

Do not recreate a scheduled updater unless the user explicitly changes this
operating policy. The listener is user-managed and may stay open across an
active work session.

## Per-turn durability checkpoint

Before every final project response, ask:

1. What did this turn teach us that a future chat would otherwise have to
   rediscover?
2. Did any durable ID, file/source location, availability, workflow state,
   capability, decision, preference, validation result, failure lesson, idea,
   blocker or next step change?
3. Which canonical document owns that information?
4. Has that document already been updated in this turn?

If new reusable information exists and question 4 is no, update the repository
before replying.

This checkpoint applies continuously throughout a chat.

## Information that must be persisted when discovered

Persist information such as:

- where source media, proxies, generated outputs, GPU artifacts and other
  important files are found or how future chats can reliably locate them;
- exact sourceContentId/workflowId/mediaJobId mappings that remain useful;
- which episodes/anime/source files are currently available;
- which sources are ingested, queued, processing, processed or blocked;
- expensive preprocessing/artifacts already completed and where they are cached;
- known-good control-agent actions/endpoints and operational workflows;
- runtime/deployment facts that change how future work should be performed;
- accepted creative/process rules and user preferences;
- meaningful YouTube performance learnings, creative hypotheses and experiment results;
- validated quality baselines and known defects;
- failed approaches and why they failed when repeating them would waste time;
- external source requirements that should be requested later;
- the next meaningful action when a workflow is intentionally left incomplete.

Do not persist secrets, tokens, passwords, private credentials, temporary
one-off log noise, or guesses that have not been verified.

## Where to store information

Prefer updating an existing canonical document instead of duplicating the same
fact in several places:

- project-wide durable state -> `docs/PROJECT_CONTEXT.md`;
- available capabilities / paths / control actions -> `docs/PLATFORM_CAPABILITIES.md`;
- creative ideas / ranking / source needs -> `docs/SHORT_IDEA_BACKLOG.md`;
- anime creative process -> `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`;
- notification behavior -> `docs/PLATFORM_NOTIFICATIONS.md`;
- GPU benchmark/worker details -> the relevant GPU documentation.

Use this file as the policy/index, not as a dumping ground for every transient
status update.

## JJK Season 2 local inventory — 2026-10-05

All Season 2 files S02E01-S02E23 are present locally, but S02E22 is corrupt and
cannot be ingested until redownloaded.

Verified sourceContentId map:
- E01=86, E02=87, E03=88, E04=89, E05=90, E06=91;
- E07=96, E08=97, E09=92, E10=98, E11=99, E12=100;
- E13=101, E14=102, E15=103, E16=104, E17=93;
- E18=105, E19=106, E20=107, E21=108, E23=109;
- E22 has no valid ingested source because the local Matroska file fails EBML
  parsing at byte 0.

Current active work:
- E12/source 100 analysis proxy is complete
  (`anime-analysis-7266cad2cde3a6ee-7c80c32d4d.mp4`) and workflow 10 is
  PROCESSING / AUDIO_PREPROCESSING on the currently deployed pre-proxy-stage
  stack;
- E13/source 101 full-source inspection succeeded; the first proxy attempt
  failed with HTTP 500 and a second proxy attempt is currently in progress;
- E14/source 102 analysis proxy completed successfully and workflow 11 is
  QUEUED / AUDIO_PREPROCESSING;
- the new persisted proxy-first workflow is implemented in the branch but not
  deployed yet because active useful preprocessing/proxy work is being allowed
  to reach a safe boundary first.

The user approved queueing valid Season 2 episodes for local background
preprocessing. Reuse idempotent ingest/workflow records rather than creating
duplicates.

Future scheduler requirement: background episode preprocessing should consume
idle capacity, but an explicit Short render must preempt/yield background
preprocessing at a safe checkpoint. After the render finishes, preprocessing
resumes from persisted state. Do not restart completed expensive stages and do
not classify a priority yield as failure.


Proxy-first repository validation is green:
- notification/workflow run `37252768290` passed 56 tests with zero
  failures/errors;
- GPU/media-worker run `37252594323` succeeded;
- deploy only after currently active local work reaches a safe boundary.


## Current local anime source discovery

The local anime library is provided to Docker through:

    ANIME_MEDIA_HOST_PATH

The repository default is:

    ./local-media

The configured host directory is mounted read-only inside both the media worker
and the Content Control Agent at:

    /app/local-media

Future chats should normally discover anime files with:

    local-media.search

rather than asking the user where the episode files are located.

The exact host-side value of `ANIME_MEDIA_HOST_PATH` is runtime configuration
and must not be guessed from the repository when it has not been explicitly
verified. The stable interface for ChatGPT is the mounted local-media library
and the control-agent actions.

## Jujutsu Kaisen local library discovery — 2026-10-05

A `local-media.search` for `Jujutsu Kaisen - S03` confirmed all twelve
English-dub JJK Season 3 Part 1 episodes are currently available in the mounted
local media library:

- S03E01 through S03E12;
- Yameii releases;
- 1080p;
- English dub.

Example confirmed file:

    [Yameii] Jujutsu Kaisen - S03E04 [English Dub] [CR WEB-DL 1080p H264 AAC] [81FCD58D].mkv

Do not ask the user to provide JJK S03E01-S03E12 again unless a file later
becomes unavailable or invalid.

Current useful persisted mappings:

- JJK S02E17 -> sourceContentId 93 -> workflowId 8;
  last checked 2026-10-05: PROCESSING / AUDIO_PREPROCESSING.
- JJK S03E04 "Perfect Preparation" -> sourceContentId 94 -> workflowId 9;
  last checked through control issue #477: stale PROCESSING /
  AUDIO_PREPROCESSING from the pre-recovery deployment.
- S03E04 is approximately 1685.077 seconds, 1920x1080, 24000/1001 fps,
  English AAC dub.
- Its embedded English subtitle stream is "English Signs [CR]" and must not be
  treated as authoritative dubbed dialogue; WhisperX remains required for
  dialogue timing/text.

## Additional session-close durability checklist

Before ending substantial work, ask:

1. Did we discover a source/file/location that a future chat would need?
2. Did we create or learn a durable ID/status/artifact mapping?
3. Did we validate or reject an implementation/creative approach?
4. Did the user make a preference/process decision future chats must obey?
5. Did we identify a next action or dependency?
6. Would a new chat waste meaningful time if this session disappeared?

If any answer is yes, update the appropriate repository documentation before
considering the session complete.


## Platform-wide notification-isolation handoff

Future chats must not narrow the notification rule back to GPU-only behavior.

All notification producers must enqueue/post independently of their main work,
and Spring outbox delivery must remain on its dedicated scheduler.

Current isolated paths:
- media worker -> dedicated media notification threads;
- control agent -> dedicated notification threads;
- explicit notification control issues -> independent side-channel loop;
- Spring durable outbox -> dedicated poll scheduler -> multi-thread delivery
  executor -> Telegram.

Phone policy is deliberately low-noise. Episode preprocessing should notify only
QUEUED, first STARTED, CAPTION_VALIDATION waiting, terminal COMPLETED/READY and
terminal FAILED. Transcript windows/cache checks/full-episode callback internals,
review/inspection tasks, stage-by-stage completion, normal retries and Episode
Intelligence handoffs remain silent on phone.

If a notification is delayed, investigate the notification lane/outbox/provider;
do not accept "the media worker was busy" as expected behavior.

## Mandatory GPU cleanup/notification handoff

Future chats must assume the paid-GPU preprocessing contract is:

`benchmark-start -> remote WhisperX -> automatic artifact fetch -> local
verification -> automatic GPU stop -> local import -> terminal phone
notification`.

Do not wait for the user or another chat turn to stop a successfully completed
GPU preprocessing worker.

If local artifact retrieval repeatedly fails, the GPU must still be stopped
after bounded retries and the failure surfaced.

GPU lifecycle phone notifications come from the control agent -> Spring
notification outbox path and must not depend on whether the local media worker
is idle or busy.

## Mandatory proxy-first GPU handoff

Future chats must not rediscover or reverse this preprocessing decision.

For anime GPU preprocessing:
- create/reuse the analysis proxy locally first;
- proxy video is small/low-resolution;
- selected English-dub audio is copied, not lossy-reencoded;
- upload the proxy, not the original 1080p episode, for WhisperX;
- after GPU artifact import, persist the transcript under the original source
  identity/configuration;
- verify/correct the full episode transcript before rendering;
- render from the original source media.

If a prior GPU run used the old full-episode upload path, do not treat that as
the preferred workflow for future episodes.

## Mandatory anime transcript-correction handoff

For every English-dub anime episode intended for production, future chats must
treat full-episode WhisperX verification as reusable preprocessing state.

Do not trust embedded subtitle/CC wording as authoritative. Preserve WhisperX
timing, verify/correct every word across the whole episode, persist a READY
verification, and reuse it for all later Shorts.

When an episode's transcript verification becomes READY, persist that fact and
its sourceContentId in the repository so later chats do not repeat the
whole-episode review unnecessarily.

Current new mapping:
- JJK S03E09 -> sourceContentId 95.


## Current deployment/preprocessing handoff — 2026-10-05

The historical full-resolution S03E09 GPU upload incident is no longer active.

Verified state:
- issue #468 ended as `UNCERTAIN_PREVIOUS_ATTEMPT`; never replay it blindly;
- issue #472 confirmed GPU
  `b39e441f-b68a-4aef-b8f3-7bcaf9485847` is STOPPED;
- issue #473's stop request returned HTTP 204;
- issue #475 showed the newer branch deployment was still pending;
- issue #476 left source 93/workflow 8 in stale pre-recovery
  `PROCESSING / AUDIO_PREPROCESSING`;
- issue #477 left source 94/workflow 9 in stale pre-recovery
  `PROCESSING / AUDIO_PREPROCESSING`;
- issue #479 checked the manual updater heartbeat and returned `STOPPED` with
  no heartbeat.

`STOPPED` is expected outside an active work session. Do not recreate a
scheduled updater and do not diagnose the missing scheduled task as failure.

The current branch is repository-validated for:
- proxy-first GPU preprocessing;
- explicit whole-episode transcript-verification stage;
- automatic paid-GPU finalization/stop;
- application-start recovery of interrupted anime workflows;
- priority control side channel;
- separate processing schedulers;
- concurrent notification delivery and media-worker-independent API/control
  startup;
- persisted episode-level preprocessing notifications.

Next operational sequence:
1. ask the user to start the manual listener;
2. verify a live heartbeat before sending `control-agent.update`;
3. deploy and confirm the deployed SHA;
4. query sources 93 and 94 after startup recovery;
5. only manually requeue if recovery did not produce a valid persisted state;
6. do not launch a new paid GPU merely to validate deployment;
7. any new paid/cloud GPU launch still requires explicit user approval.

S03E09/source 95 remains locally available but is not considered fully
preprocessed from the abandoned legacy GPU attempt. Future preprocessing must
use local audio-copy proxy -> GPU WhisperX -> durable artifact import ->
full-episode transcript verification.

## Preprocessing-order and notification-policy update — 2026-10-05

User-approved canonical preprocessing order:

`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

`CAPTION_VALIDATION` is performed by ChatGPT using the existing full-episode
transcript-verification context/submission APIs plus the persisted analysis
proxy artifact for visual/context review. The validation context must not need
to reopen the full MKV. Do not move validation before video preprocessing and
do not remove the proxy-first stage.

Phone policy:
- notify episode QUEUED;
- notify first actual STARTED;
- notify CAPTION_VALIDATION waiting;
- notify terminal COMPLETED/READY or FAILED;
- do not notify transcript windows, cache checks, subtitle extraction,
  full-episode WhisperX media callbacks, review/inspection calls, per-stage
  completion, routine retry, or Episode Intelligence handoff.

This policy exists specifically to avoid Telegram spam while retaining
meaningful episode status changes.

## Current recovery sequence — 2026-10-05

The old RTX 3060 is already stopped; do not issue another paid-GPU launch as
part of deployment recovery.

The current repository now includes:
- priority control side channel for notification/status/update/emergency GPU
  stop actions;
- actual concurrent Spring notification delivery via poller + delivery executor;
- API/control-plane startup decoupled from media-worker startup;
- milestone-only episode-level preprocessing notifications;
- automatic application-start recovery of anime workflows left PROCESSING;
- separate anime/media/analytics/notification processing lanes;
- mandatory preprocessing order ANALYSIS_PROXY -> AUDIO -> VIDEO ->
  CAPTION_VALIDATION -> EPISODE_INTELLIGENCE.

Next operational order:
1. validate repository CI;
2. check the manual work-session listener;
3. deploy the active branch;
4. verify startup recovery for sources 93 and 94;
5. verify notification delivery while media work is active;
6. resume preprocessing using cached/proxy-first artifacts;
7. obtain explicit user approval before any new paid GPU launch.

## Notification-fix validation and deployment handoff — 2026-10-05

Repository notification fixes are complete and CI-validated.

Validated in GitHub Actions run `37239838557`:
- 44 tests;
- zero failures/errors/skips;
- concurrent outbox poller/delivery workers;
- episode workflow notification publishing;
- Telegram WAITING/RETRY presentation;
- existing media/R2 notification behavior.

Control issue #480 verified the manual work-session listener is currently
`LISTENING` with a live 2-second heartbeat (PID 5304).

Do not create a scheduled updater. While this heartbeat remains live, request
`control-agent.update`, wait for deployed SHA confirmation, and only then
inspect startup recovery for source 93/workflow 8 and source 94/workflow 9.

Do not launch a new paid GPU merely to validate deployment. Any new paid/cloud
GPU preprocessing still requires explicit user approval.

