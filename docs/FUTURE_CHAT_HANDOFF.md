# Future Chat Handoff

Updated: 2026-10-07

## Purpose

This file defines the mandatory durability rule for every significant Content
Platform chat/session.

A useful discovery must not live only in the conversation. If the information
would save a future chat from rediscovering, re-asking, re-inspecting, repeating
expensive work, or making a stale assumption, persist it in the repository in
the same conversation turn in which it is learned.

The repository is the durable cross-chat source of truth.

## Mandatory rule for every chat

At the start of substantial Content Platform work, read the lightweight
mandatory core:

- `AGENTS.md`
- `docs/AGENT_BOOTSTRAP.md`

Then use the bootstrap's task-routing table. Do **not** load this entire
historical handoff file, `PROJECT_CONTEXT.md`, the full capability index, all
creative docs and all future-scope material merely because a chat is new.

This file remains a durable deep-reference/history source. Read the relevant
section(s) when historical handoff detail is needed, or read more broadly when
the agent judges that the current task genuinely benefits from it.

Task-specific mandatory reads still apply. For example,
`docs/PLATFORM_NOTIFICATIONS.md` is required before a chat-authored Telegram
send, the transcript-verification workflow plus exact source ledger are required
for caption validation, and the active Short run ledger/SOP are required for a
continuation of an active production run.

After every meaningful project user/assistant exchange, perform a durability
check before sending the assistant's final response.

If materially reusable information was discovered, changed, validated, rejected
or reprioritized in that turn, update the appropriate canonical repository
document immediately in that same turn.

Do not postpone documentation until the end of the chat, the end of a task, or
a later cleanup pass. A new chat may begin after any message.

If the turn adds no reusable project information, no repository write is
required, but the durability check still is.

## Mandatory Telegram readability invariant for every chat

Every Content Platform chat/session that may send a Telegram notification must
read `docs/PLATFORM_NOTIFICATIONS.md` before its first send and must follow its
**Mandatory readable Telegram authoring rule for every chat**.

This is part of the startup/operating contract, not optional presentation
guidance.

Before every `notification.send` call, the chat must inspect the exact
user-facing text and rewrite it when necessary. In particular:

- always provide a concrete title and useful body for chat-authored messages;
- identify the affected episode/source/job/Short in human-readable terms;
- use paragraph spacing and short sentences/bullets rather than dense text;
- translate technical failures into plain English instead of forwarding raw
  JSON, logs, stack traces or control responses;
- state exact progress when relevant;
- state the exact user action for `ACTION_REQUIRED` /
  `APPROVAL_REQUIRED`;
- do not send title-only, ID-only, `done`, `continue`, or other cryptic
  machine-style notifications;
- run the six-question pre-send readability self-check defined in
  `docs/PLATFORM_NOTIFICATIONS.md`.

A notification that violates this format must be rewritten before it is sent,
even if the underlying event is urgent. Urgency changes priority, not
readability.

Future agents/chats must preserve this rule when modifying notification code or
workflow documentation.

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

## Hosted CI cost invariant

GitHub Actions is optional remote validation, not platform runtime. All hosted
workflows are manual-only and must not be dispatched or given automatic triggers
without explicit user approval. The local work-session updater remains the
authoritative build/test/deploy/health gate. Read
`docs/GITHUB_ACTIONS_POLICY.md` before changing this policy.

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

Background retry notes:
- S02E07/source 96 has proxy complete and AUDIO_PREPROCESSING queued at retry 1
  after a WhisperX subprocess exited without a result payload;
- S02E08/source 97 remains at ANALYSIS_PROXY retry 1 after source decode/read
  errors plus an FFmpeg `Cannot allocate memory` failure; investigate memory
  pressure/source integrity before declaring the file corrupt.

Current runtime:
- proxy-first deployment is live at
  `906628de334938b1fa1eda9a588f38f791755565`;
- issue #568 batch-queued all 22 valid Season 2 sources;
- every valid Season 2 workflow returned `QUEUED / ANALYSIS_PROXY`;
- E12/source 100 and E14/source 102 retain completed audio + video state and
  must resume at CAPTION_VALIDATION after proxy backfill;
- E17/source 93 retains completed audio and resumes after proxy backfill;
- E13/source 101 is now handled by normal persistent retry rather than a manual
  one-off proxy retry;
- E22 remains blocked pending a clean local redownload.

Do not create duplicate source/workflow records. Reuse the verified IDs and the
idempotent batch preprocessing action.

Future scheduler requirement remains: background episode preprocessing consumes
idle capacity, while an explicit Short render should preempt/yield background
preprocessing at a safe checkpoint and allow it to resume from persisted state
after rendering.

## Caption-validation audio-review performance rule — 2026-10-05

Do not review an entire episode as dozens of uncached `large-v3` window
requests. `transcribe_aligned` intentionally runs in an isolated subprocess,
so each uncached request reloads the ASR model.

The branch now provides `review.audio-transcript-full`:
- run one full analysis-proxy audio verification transcription;
- cache it by proxy fingerprint + language + verification model + cache version;
- reuse it across chats/passes;
- targeted `review.audio-transcript` windows read from that cache when present;
- the mandatory two-pass, every-word ChatGPT review is unchanged.

This optimization is deployed at
`28d6f5dd3be8ff8c6c24032995be1c8d749f1298`.

The old uncached window request #602 failed with HTTP 500 and has no reusable
result. Issue #614 is the active full-proxy `large-v3` transcription for
S02E02; reuse its persisted cache once complete rather than starting uncached
window transcriptions.

## Render-aware deployment and WhisperX model rule — 2026-10-05

Deployment now waits for an actively PROCESSING CREATIVE_RENDER immediately
before stack replacement. Background anime preprocessing is allowed to be
interrupted because application-start recovery requeues PROCESSING workflows at
the same persisted stage without retry increment and completed/cache-backed
artifacts are reused. Deployment fails closed if active-render state cannot be
read. Queued-but-not-started renders do not block deployment.
 Deployment request #617 was created after implementation, but the existing
control plane is still occupied by pre-change full-audio review issue #614 and
has not yet serviced listener-status #616 or deployment #617. Treat deployment
as pending until the listener/control lane processes it and updater health/tests
confirm the new SHA.

WhisperX model selection must be read from each persisted transcript artifact.
The normal local media-worker Compose default is `distil-large-v3`, while paid
GPU preprocessing has been explicitly configured with `large-v3` for the recent
anime runs. Do not assume either based on current defaults. For caption
validation, a full additional `large-v3` ASR pass is useful when preprocessing
used a different/weaker model such as Distil. If the authoritative persisted
transcript is already `large-v3`, do not rerun the same full model merely as a
second opinion; use two complete direct-proxy-audio review passes and focused
ASR rechecks only where ambiguity warrants them.

## Caption validation uses preprocessing transcript plus direct audio — 2026-10-05

The authoritative preprocessing transcript is the immutable baseline for word
indexes and timings. Caption validation must not run a second full-episode
`large-v3` (or other local ASR) pass. ChatGPT reviews every baseline word
against English-dub audio from the persisted analysis proxy, falling back to
original-episode audio only when proxy evidence is insufficient or ambiguous.
Corrections are stored as the existing immutable overlay. A second complete
word-by-word audio-backed pass over the entire episode is mandatory before the
verification may become READY.

## Caption-validation readiness hardening — 2026-10-05

Before resuming any episode caption validation, the branch was hardened so the
process cannot rely on transcript-to-transcript comparison alone:
- new allowlisted `review.audio` returns a direct <=45-second compressed audio
  clip from the persisted `ANALYSIS_PROXY`, with exact timestamps and proxy
  fingerprint;
- verification context now fails closed unless analysis proxy, audio
  preprocessing and video preprocessing are all complete;
- `AnimeEpisodeWorkflowStage` declaration now matches the canonical runtime
  order with VIDEO_PREPROCESSING before CAPTION_VALIDATION;
- direct English-dub proxy audio is mandatory evidence for every word in both
  complete review passes; cached `large-v3` review remains supporting evidence,
  not a substitute for listening;
- do not start/resume caption validation merely because these changes are in the
  repository. First deploy and validate the code/tests/runtime capability, then
  begin validation only as a separate explicit next action.

No caption-verification submission was performed as part of this hardening.

Repository implementation head after the readiness hardening is
`ba15c6e02ec7d605bbcccd333d08e459cd6cd9a1`. Deployment/runtime validation is
still pending because the pre-existing control issue #614 is actively running
the earlier full-proxy large-v3 transcription and the control plane has not yet
answered the listener-status probe #616. Do not start a new caption-validation
pass while that deployment gate is unresolved.

## Current caption-validation work — 2026-10-05

S02E02/source 87 is selected as the first explicit caption-validation episode.

Known validation state:
- workflow: `WAITING_FOR_CAPTION_VALIDATION`;
- WhisperX words: 2,540;
- proxy:
  `anime-analysis-942952424ae41b06-7c80c32d4d.mp4`;
- full timing map has been partitioned into 45 ordered <=~31-second review
  windows covering every word;
- no embedded subtitle track exists on this E02 file, so there is no
  authoritative subtitle text shortcut.

New mandatory v2 rule in the branch:
- primary lexical evidence is the English-dub analysis-proxy audio;
- use `review.audio-transcript` for independent proxy-audio transcription;
- every WhisperX word index must be explicitly reviewed, not only suspicious
  words;
- perform a second complete word-by-word pass;
- submission requires exact proxy artifact ID, audio review model,
  `reviewPassCount >= 2`, and all reviewed word indexes in order;
- unresolved wording remains AMBIGUOUS and blocks READY.

Caption-validation v2 is deployed at
`b48791f5e467548eebdeb51efc2f50ae46c3f5ce`. Local deployment passed 86
Spring tests plus media-worker review/notification/WhisperX tests and health
validation.

S02E02 review progress:
- the complete 2,540-word WhisperX context has been reconstructed in order;
- pass 1 semantic/context review has covered all 2,540 indexes;
- no lexical correction is final until proxy-audio evidence confirms it;
- the first uncached `large-v3` review request (#602, 0-45s) is still in
  progress and has produced no durable result yet;
- likely non-dialogue song regions to confirm/suppress against audio:
  word indexes 347-389 (~185-255s) and 2433-2486 (~1339-1415s);
- high-priority name/term candidates for audio adjudication include:
  101 (Bayer), 344/348 (Megumi candidate), 409 (Shoko term),
  466/758/810/832/921/1991 (Riko spelling), 771/918/1008/1181
  (Satoru spelling), 877 (Suguru), 927 (exorcised), 974/2052
  (Amanai), 1491/2028 (shikigami), 2001 (Gojo), plus other malformed
  or duplicated phrases surfaced by the full semantic pass;
- do not convert these candidates into VERIFIED_CORRECTED merely from context;
  proxy-audio evidence is mandatory;
- once the cached full-audio review capability is deployed, run
  `review.audio-transcript-full` for the exact proxy/model, use that as the
  pass-1 lexical evidence for all words, then perform the second complete
  word-by-word pass before submission.

Do not mark READY until every index 0-2539 has two explicit review passes and
the final verification-v2 submission contains the complete reviewedWordIndexes
attestation with zero unresolved ambiguity.

Current safety follow-up:
- S02E01/source 86 is confirmed PROCESSING / ANALYSIS_PROXY, proving the
  background queue is actively advancing;
- after the 22-episode batch, a race was identified where a new preprocess
  request could rewrite a workflow that was already PROCESSING;
- the branch now returns already-PROCESSING workflows unchanged from
  preprocess/batch requests;
- CI is green for this guard;
- the PROCESSING-workflow queue-idempotency guard is deployed and should be
  treated as live.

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

The historical full-resolution S03E09 GPU upload incident is closed. The old
paid RTX 3060 is stopped and must not be treated as active work.

The proxy-first local workflow is deployed at
`906628de334938b1fa1eda9a588f38f791755565`.

Post-deploy recovery is complete:
- source 93 / S02E17 -> `QUEUED / ANALYSIS_PROXY`, completed audio preserved;
- source 94 / S03E04 -> `QUEUED / ANALYSIS_PROXY`, completed audio preserved;
- source 100 / S02E12 -> `QUEUED / ANALYSIS_PROXY`, completed audio + video
  preserved;
- source 102 / S02E14 -> `QUEUED / ANALYSIS_PROXY`, completed audio + video
  preserved;
- all 22 valid Season 2 episodes were batch-queued at ANALYSIS_PROXY;
- source 95 / S03E09 remains local but is not considered fully preprocessed
  from the abandoned legacy GPU attempt.

Do not manually reset these workflows. The workflow service resumes from
persisted completion timestamps after proxy creation/reuse, so completed
WhisperX/video stages must not be repeated.

Any new paid/cloud GPU launch still requires explicit user approval.

## Preprocessing-order and notification-policy update — 2026-10-05

User-approved canonical preprocessing order:

`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

`CAPTION_VALIDATION` is performed by ChatGPT using the transcript-verification
context/submission APIs and the persisted analysis proxy. Proxy English-dub
audio is the primary lexical evidence.

Mandatory review rule:
- explicitly review every WhisperX word against proxy audio;
- use `review.audio-transcript` windows for independent audio-derived checking;
- then perform a second complete word-by-word pass;
- submit verification-v2 with exact proxy artifact/model, reviewPassCount >= 2,
  and every reviewed word index;
- unresolved words remain AMBIGUOUS;
- subtitles are supporting terminology/context only.

The validation context must not need to reopen the full MKV. Do not move
validation before video preprocessing and do not remove the proxy-first stage.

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

Deployment/startup recovery is complete.

Current baseline:
- proxy-first preprocessing is live;
- notification delivery is isolated from media/media-worker execution;
- Season 2 valid sources are queued for background preprocessing;
- S03E04/source 94 is also safely queued at ANALYSIS_PROXY;
- no paid GPU is active for this recovery;
- do not redo completed expensive audio/video work when proxy backfill finishes.

Next work is operational rather than recovery: let background preprocessing
advance, perform ChatGPT-owned caption validation when episodes reach
`WAITING_FOR_CAPTION_VALIDATION`, and later implement render-priority yielding
from `docs/FUTURE_SCOPE.md`.

## Notification-fix validation and deployment handoff — 2026-10-05

Repository notification fixes are complete and CI-validated.

Validated in GitHub Actions run `37239838557`:
- 44 tests;
- zero failures/errors/skips;
- concurrent outbox poller/delivery workers;
- episode workflow notification publishing;
- Telegram WAITING/RETRY presentation;
- existing media/R2 notification behavior.

Control issue #559 verified the manual work-session listener as `LISTENING`
with a live 2-second heartbeat (PID 5304) immediately before the successful
proxy-first deployment.

Do not create a scheduled updater. Manual work-session control remains by
design.

Do not launch a new paid GPU merely to validate deployment. Any new paid/cloud
GPU preprocessing still requires explicit user approval.


### Render-aware deployment guard quoting fix — 2026-10-05

The first render-aware deployment attempt rolled back safely because nested `sh -lc` quoting stripped SQL string literals and PostgreSQL interpreted `PROCESSING` as a column. `ops/control-agent-updater.ps1` now passes the render-count SQL as a separate positional shell argument to `psql -c`, while reading `POSTGRES_USER` and `POSTGRES_DB` from the running PostgreSQL container. Deployment must still fail closed if render state cannot be read, wait only for actively PROCESSING CREATIVE_RENDER jobs, and allow resumable preprocessing to be interrupted/recovered.

The first follow-up quoting fix still allowed the shell to split the SQL at whitespace (`psql: extra command-line argument "COUNT(*)"`). The final updater implementation removes `sh` from the render-count query entirely: it resolves `POSTGRES_USER` and `POSTGRES_DB` from the deployment `.env` with Compose-compatible defaults and passes the SQL directly from PowerShell to `docker exec ... psql -c`. Both failed attempts rolled back safely and did not advance the deployed SHA.

Deployment verification: the direct-psql render-guard implementation deployed successfully as platform SHA `733a43b0bc1c3524ecef14f905c18176790a126a`. The deployment test suite reported 87 tests with zero failures/errors, platform replacement completed, updater tools were installed, and updater status returned IDLE with no pending request. Caption validation was not started as part of deployment verification.

### Caption validation phased operator baseline — 2026-10-05

Full-episode ChatGPT caption validation is now mandatory phased work. Each phase is a deterministic contiguous word/time range, every word is directly checked against persisted proxy audio, phase progress/evidence is persisted and quality-checked, then the generalized notification/Telegram path tells the user the episode/pass/range completed and that explicit continuation is required. Never automatically enter the next phase. Both complete passes may be multi-phase. READY requires both passes over every word, complete contiguous reconciliation, and zero unresolved ambiguity. Resume from the last durable completed phase after interruption.


## Direct-audio caption-validation handoff — 2026-10-05

User decision: the verification second opinion must come from ChatGPT interpreting the actual bounded English-dub audio, not from rerunning Whisper `large-v3` on the user's machine/GPU. Keep the existing preprocessing WhisperX transcript as the immutable word/timing baseline.

Primary path: persisted analysis proxy -> bounded exact audio extraction -> model-consumable audio input to ChatGPT -> independent spoken-word interpretation -> word-by-word comparison -> immutable correction overlay. Use original episode audio only when a proxy window is insufficient/ambiguous. Do not substitute `review.audio-transcript` or `review.audio-transcript-full` for this direct review.

The S02E02 proxy extraction itself is already proven: bounded `review.audio` returned HTTP 200, `audio/mpeg`, exact source timestamps and the expected proxy fingerprint. The unresolved blocker is transport: GitHub control comments expose the MP3 as base64 text rather than audio input. Implement the model-consumable delivery path additively and preserve/regression-test all existing endpoint contracts before deployment. Resume S02E02 Phase 1 only after ChatGPT can actually consume a test proxy clip as audio.


## Whole analysis proxy R2 review decision — 2026-10-05

User approved temporary upload of the whole persisted analysis proxy to private R2 so ChatGPT can use the proxy directly for audio-backed caption validation. Local proxy remains authoritative. Default/max proxy remote TTL is 96 hours (4 days), with explicit early deletion supported. Expired/deleted copies are rehydrated from local on demand; do not regenerate the proxy or WhisperX work.

This is an explicit exception to the older statement that raw analysis proxies remain local-only and to the rendered-Short 72-hour retention ceiling. Rendered Shorts still remain capped at 72 hours. Proxy remote copies share the existing strict R2 9 GB and operation-budget guards.


### Analysis-proxy R2 transfer hardening — 2026-10-05

The first S02E02 whole-proxy R2 upload exposed that a monolithic S3 PutObject is too fragile/slow for the local uplink even though the proxy is only 140,008,100 bytes. Analysis-proxy uploads therefore use multipart R2 transfer with 8 MiB parts, bounded per-part retries, abort-on-failure, deterministic object keys, and durable FAILED/root-cause state. Rendered-Short upload behavior remains unchanged.


### Resume point: ChatGPT media bridge — 2026-10-05

Do not redesign the media bridge from scratch.

Selected primary path:
`existing media-worker -> local read-only MCP media-bridge -> OpenAI Secure MCP Tunnel -> ChatGPT`.

Already deployed:
- local media bridge at SHA `6d45f0edc0510a25d7e05e66bac5787a93f71d78`;
- bridge provides actual AudioContent for <=45-second ANALYSIS_PROXY audio and
  ImageContent for approved proxy/generated-video frames.

Repository but not yet deployed:
- optional official `ghcr.io/openai/tunnel-client:v0.0.15` sidecar;
- updater auto-start when local tunnel ID/API key exist.

Update-listener status correction:
- the earlier STOPPED result was stale;
- recheck issue #704 returned LISTENING, PID 848, pollSeconds=2;
- do not ask the user to restart it unless a fresh status check later reports STOPPED.

One-time user/account action still required:
- create/associate OpenAI Secure MCP Tunnel;
- place tunnel ID/runtime API key in local `.env` only;
- connect a ChatGPT developer-mode app using Tunnel.

Immediately after connection, test S02E02 artifact
`anime-analysis-942952424ae41b06-7c80c32d4d.mp4` through
`get_analysis_proxy_audio`. Do not resume word verification until actual audio
is received by the model.



### Hardware-aware media/review design checkpoint — 2026-10-05

Do not implement the proposed review-service separation or queue/preemption
changes unless the user explicitly asks.

Current hardware:
- 8 GB host RAM;
- ~4 GB Docker allocation;
- local WhisperX = `distil-large-v3`;
- batch size = 1;
- real `Cannot allocate memory` failures already exist in preprocessing history.

Design conclusion:
- one heavy media/ML operation at a time on current hardware;
- background preprocessing may run continuously when otherwise idle;
- creative render gets highest heavy-lane priority and background preprocessing
  yields at a safe persisted boundary;
- lightweight ChatGPT review/control can be independent and potentially
  concurrent, but only for low-memory operations and only after benchmarking;
- no second ASR/model load in review service;
- heavy review work shares the serialized heavy lane;
- consider a reusable English-dub audio sidecar to make caption review mostly
  disk I/O rather than repeated proxy decode.

Full plan:
`docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.

The currently deployed MCP bridge still calls the existing media worker. Direct
read-only finalized-artifact review is a potential future flow, not current
runtime behavior.



### Light-review functional benchmark result — 2026-10-05

A real current-laptop overlap test was performed without code/config changes.

Background:
- source 106 / workflow 21 actively PROCESSING / VIDEO_PREPROCESSING.

Concurrent review against finalized S02E02 proxy:
- metadata: HTTP 200;
- 40s-70s audio extraction: HTTP 200, real audio/mpeg;
- one frame from 40s-70s: HTTP 200.

Afterward source 106 remained PROCESSING / VIDEO_PREPROCESSING with retryCount=0
and no error.

Treat this as a **provisional pass only for very lightweight review during video
preprocessing**.

Do NOT claim review overlap with local WhisperX is validated. No WhisperX stage
was active and there is no current container-RAM telemetry. Conservative rule
until tested: when distil-large-v3 is resident, allow metadata/transcript reads
but defer FFmpeg review extraction.

See `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.



### Worst-case current-laptop review benchmark — 2026-10-05

Do not repeat the stress test unless a materially different hardware/runtime
configuration is being evaluated.

Results:
- sustained 4-minute audio review burst: PASS;
- 2-minute max-frame visual review: PASS;
- 2-minute shot/face analysis: PASS but heavy/slow;
- uncached distil-large-v3 45-second synthetic review ASR: PASS;
- during the heavy Distil + proxy-generation overlap, source 101 failed with
  explicit FFmpeg `Cannot allocate memory` and retryCount became 4.

Source 101 has its own historical source/proxy issues, so do not claim strict
causality. Still, fail closed: heavy ML + heavy FFmpeg overlap is not allowed on
the current ~4-GB Docker allocation.

Use:
`one heavy lane + optional single-operation LIGHT_REVIEW lane`.

Light candidates:
- metadata/transcript reads;
- bounded proxy-audio extraction;
- representative/max-sample frame extraction.

Heavy/serialized:
- WhisperX/Distil;
- proxy generation;
- video preprocessing;
- creative render;
- broad shot/face analysis;
- long video transcoding.

True simultaneous multiple review jobs were not measurable because normal
GitHub control-agent review actions are serialized. This matches the preferred
current-hardware design anyway: review concurrency should be 1.

The current media bridge does not fundamentally require Docker. A future
host-native tiny MCP/tunnel bridge is a valid memory-preservation option, but no
change is authorized yet.



### Superseding current-laptop scheduling decision — 2026-10-05

Do not implement concurrent light-review + preprocessing.

Accepted direction:
- background preprocessing runs only during idle time;
- any user-driven media review/render/interactive media request gets priority;
- stop admission of new preprocessing units;
- finish the current safe atomic unit;
- persist progress;
- yield without retry/failure;
- execute interactive work;
- resume preprocessing from persisted state when idle again.

Suggested priority:
`CREATIVE_RENDER > ACTIVE_USER_REVIEW > OTHER_INTERACTIVE_MEDIA > BACKGROUND_PREPROCESSING`.

Status/control/notification/database work stays independently available and does not pause preprocessing unless it consumes real media resources.

Source 101's memory failures existed before the stress benchmark. Do not state that the benchmark caused or discovered the underlying OOM issue.

Media bridge clarification:
- container `content-platform-media-bridge`, port 8092, is the MCP adapter;
- it calls media-worker review endpoints and converts JSON/base64 to real MCP media content;
- it is not required for preprocessing/rendering;
- it is required somewhere for the current Secure-MCP ChatGPT media path;
- final placement (Docker vs Windows host vs on-demand) remains an implementation decision.

Notification requirement:
- `REVIEW_ARTIFACT_AUDIO` must be silent on Telegram;
- caption-validation phase-complete notification remains required.

No code has been authorized for this scheduler/notification change yet.


### Current media-review transfer workflow — 2026-10-05

Do not block current review work on MCP setup.

Accepted temporary path:

`local artifact -> guarded private R2 -> Telegram signed-link action -> user
downloads on phone -> user uploads actual MP4 into ChatGPT`.

Rendered Short:
- existing `Watch Short` action is the phone entry point;
- direct ChatGPT MP4 upload is used for complete media inspection.

Analysis proxy:
- explicit <=96-hour temporary R2 exception remains valid;
- desired Telegram action: `Download Proxy`;
- user uploads downloaded proxy to ChatGPT;
- ChatGPT can continue phased review against that uploaded file.

Do not ask the user to install a third-party R2 browser or provide Cloudflare
credentials on the phone.

MCP remains future autonomy work to eliminate this manual handoff, but it is not
required to continue caption/media QA.



### GitHub Actions cost-control handoff — 2026-10-06

Treat GitHub-hosted workflows as exception-only.

Current facts:
- active-branch workflows are `workflow_dispatch` only;
- normal commits/pushes should create zero hosted Actions runs;
- local deployment validation is authoritative;
- hosted CI is not required for preprocessing, rendering, control-agent
  operation, notifications, R2, YouTube work or normal deployment.

Do not manually dispatch a workflow unless:
- there is a specific unresolved question that local validation cannot answer;
- the smallest relevant hosted workflow has been identified;
- the user explicitly approves the run.

Preserve GitHub Actions minutes by default.

