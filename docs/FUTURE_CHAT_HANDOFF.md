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


## Proxy-first rollout state — 2026-10-05

The proxy-first implementation is committed but was not deployed immediately
because an existing paid-GPU full-episode upload was active. Future chats must
check deployment state before assuming the running control agent supports
`gridshare.worker.upload-analysis-proxy` or that the media worker generates
`v2-audio-copy` proxies.

Deploy only after the active GPU/control-agent operation is safely complete or
stopped.


## Current live-control/deployment state — 2026-10-05

The legacy synchronous GPU upload blockage has ended.

Verified results:
- issue #468 closed as `UNCERTAIN_PREVIOUS_ATTEMPT`; do not replay that old
  full-resolution upload automatically;
- issue #472 confirmed GridShare instance
  `b39e441f-b68a-4aef-b8f3-7bcaf9485847` is STOPPED;
- issue #473 returned HTTP 204 for the stop request;
- issue #474 successfully requested deployment of the active feature branch,
  but request acceptance is not deployment completion;
- issue #475 showed `UPDATE_PENDING`; deployed SHA was still
  `b3ec03382a28dea4fb82dd8d58667da9c33e1562`;
- issue #476 still showed source 93 / workflow 8 as stale PROCESSING /
  AUDIO_PREPROCESSING;
- issue #477 still showed source 94 / workflow 9 as stale PROCESSING /
  AUDIO_PREPROCESSING.

The old paid GPU is therefore not a current billing risk. The remaining blocker
is deploying the current branch through the intentionally manual work-session
listener.

Do not manually requeue sources 93/94 before the new stack starts. The current
repository contains application-start recovery that should convert interrupted
PROCESSING workflows back to QUEUED at their persisted stage. After deployment,
query both workflows and only intervene if recovery did not occur.


## Verified action-item state — 2026-10-05

Full-episode transcript verification is now implemented as a real preprocessing
stage and passed CI in workflow run 37235450604.

The current running environment has not yet been redeployed with the newest
notification/proxy-first/transcript-stage changes because legacy GPU upload
issue #468 is still blocking the single control-agent loop.

Queued behind #468:
- #470: fresh S02E17/source 93 status;
- #471: fresh S03E04/source 94 status;
- #472: fresh GPU status;
- #473: stop the legacy full-episode GPU instance before any benchmark starts.

Once #468 releases the agent, read those results, stop the old GPU path, deploy
the branch, then restart preprocessing using local audio-copy proxy -> GPU
WhisperX -> full-episode verification.


## GPU auto-finalization validated — 2026-10-05

CI validation succeeded in workflow run 37236098202, with the separate
control-agent test run 37236098180 also successful.

Future chats should treat automatic paid-GPU cleanup as implemented in the repo:
remote benchmark success -> local verified artifact fetch -> automatic GPU stop
-> local import -> terminal notification.

Do not assume the currently running containers have this behavior until the
legacy blocking GPU upload (#468) releases the control agent and the updated
branch is deployed.


## Scheduled-lane isolation and current recovery — 2026-10-05

Long Spring scheduled jobs are now separated by responsibility. Anime episode
preprocessing, media rendering queue processing, YouTube analytics, and
notification delivery no longer share one scheduled execution lane.

Current live recovery is still blocked by legacy control issue #468, which is
running the old synchronous full-episode SCP implementation with a 7200-second
subprocess timeout. The queued sequence remains:
- #470: fresh S02E17/source 93 status;
- #471: fresh S03E04/source 94 status;
- #472: GPU status;
- #473: stop the legacy GPU;
- #474: request deployment of the latest branch.

After deployment completes, first let application-start recovery reconcile
interrupted PROCESSING workflows. Query sources 93 and 94 before issuing any
manual `episode.preprocess` reset. Only requeue explicitly if recovery fails
or the persisted state is otherwise invalid.


## Current recovery sequence — 2026-10-05

The old RTX 3060 is already stopped; do not issue another paid-GPU launch as
part of deployment recovery.

The current repository now includes:
- priority control side channel for notification/status/update/emergency GPU
  stop actions;
- actual concurrent Spring notification delivery via poller + delivery executor;
- API/control-plane startup decoupled from media-worker startup;
- persisted episode-level preprocessing notifications;
- automatic application-start recovery of anime workflows left PROCESSING;
- separate anime/media/analytics/notification processing lanes;
- mandatory explicit full-episode transcript verification.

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

Control issue #478 reports the manual work-session listener as `STOPPED`.
That is expected when no work-session listener window is open.

Do not create a scheduled updater. To deploy this branch, ask the user to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

Then verify `control-agent.listener-status == LISTENING`, request
`control-agent.update`, wait for deployed SHA confirmation, and only then
inspect startup recovery for source 93/workflow 8 and source 94/workflow 9.

Do not launch a new paid GPU merely to validate deployment. Any new paid/cloud
GPU preprocessing still requires explicit user approval.

