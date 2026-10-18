> **2026-10-19 ACTIVE ORIGINAL STICKMAN THRILLER FILM01:** User selected our researched top niche psychological high-concept WHAT-IF MINI-THRILLERS with emotional/unsettling twist. ChatGPT director now owns all visual/story/audio/shot decisions subject to user's no-on-screen-text and strong first complete ~2min deliverable. Director chose title "What If Your Reflection Wanted Your Life?", premise reflected self foretells cup/danger then lures/traps hero and steals identity, with 18 meaningful timed native-portrait SVG shots, atmospheric mirror cyan and controlled dark palette. Actual preproduction source under stickman-renderer/films/mirror-took-my-life/film-plan-v1.json; film-plan-validator.mjs and test/original-film01-plan.test.mjs are added, execution not yet verified. [Active run evidence and exact next stage](short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md). No general 2-minute renderer/Windows movie produced, no YouTube/GPU operation. This overrides all prior niche-pending context; original anime workflows remain separate.

> **2026-10-18 STICKMAN NICHE FINDING — PENDING USER SELECTION:** Current separately directed original SVG stickman film lane has a sourced [21-category virality x production-feasibility study](STICKMAN_VIRAL_NICHE_RESEARCH_2026-10-18.md). Leading recommendation **psychological 'what-if' mini-thrillers with emotional twists** using minimal but polished recurring SVG actors, short high-stakes causes and consequences, dark/light camera staging, meaningful performance and clean mastered audio, no on-screen lettering. Two-minute target after user approves niche; aspect selection follows story (9:16 is a Short at <=3 min, 16:9 normal video). YouTube official 2026 indie animation/microdrama data plus Day One historical outlier research motivate test but do NOT guarantee reach. User has not chosen niche, no production work was performed. Follow [creative director contract](STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md) and [full ranking evidence](STICKMAN_VIRAL_NICHE_RESEARCH_2026-10-18.md) next.

> **2026-10-18 ORIGINAL STICKMAN CURRENT FOCUSED HANDOFF (separate from anime priorities):** User approves clean real SVG vector art and delegates cinematic/story/art/audio decisions to ChatGPT director for the NEXT original narrative film. Niche still needs user selection; film target around TWO MINUTES, aspect to be decided according to niche; NO on-screen text, first FULL user-facing render must be strong quality after internally testing character acting, editing, audio and scenes. Existing 4s resvg+FFmpeg MP4 is verified but silent and not a generic 2m producer; standalone Kokoro, FFmpeg audio mastering, Remotion Still, typed scene schema and local GitHub control/review exist but two-minute directed scene orchestration and nuanced acting are not built. Full [director/creative/capability contract](STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md), [Day One uploaded-film evidence](short-production-runs/2026-10-18-day-one-films-discipline-upload-audit-and-stickman-strategy.md), [IFVerse access limits](short-production-runs/2026-10-18-stickman-ifverse-reference-audit-and-next-short.md). This is documentation, no film/worker changes or publication.

# Content Platform Project Context

Updated: 2026-10-07

This is the long-form project history/context reference.

**Startup policy changed on 2026-10-07:** new chats should read
`AGENTS.md` + `docs/AGENT_BOOTSTRAP.md` and then load focused documents for
the actual task. This file is no longer a universal startup requirement.

Historical sections below may contain older statements such as "future chats
must read X". Treat those as superseded **startup-loading instructions** when
they conflict with `docs/AGENT_BOOTSTRAP.md`. The underlying operational
decisions/history remain useful and should be consulted when their context is
needed.

### ChatGPT MCP audio bridge deployment — 2026-10-06

The restricted direct-audio bridge is deployed locally at
`95e3e67b723ad328a2ca2f21c95f7bf5539633d4`. The local deployment gate passed
Spring (87 tests), media-worker review/notification tests, and media-bridge unit
tests before replacing the stack. The bridge defaults to ANALYSIS_PROXY-only
MCP access and direct proxy-audio ranges have no application-enforced 45-second
ceiling. Arbitrary filesystem paths remain unsupported.

The Secure MCP Tunnel is **not configured yet**. Runtime remains loopback-only
at `127.0.0.1:8092` until account-side MCP/tunnel setup is completed. Do not
claim ChatGPT audio verification is operational until ChatGPT itself receives
and consumes a real AudioContent result from this deployed bridge.


### Groq Free primary-audio-preprocessing experiment — 2026-10-06

Phase 1 is implemented and deployed at
`1411844b5fa3177e97fcc961eec91debaea12986`.

The media worker now supports a provider-neutral dubbed-anime transcription
layer behind the existing transcript endpoints. The safe repository/runtime
default remains `local_whisperx` until a Groq Free key is configured and one
real window + one full episode are validated.

Groq mode:
- provider: `groq`;
- model: `whisper-large-v3`;
- persisted engine: `GROQ_WHISPER`;
- uses Groq `verbose_json` word timestamps;
- per-word confidence is persisted as null because Groq's word timestamp
  objects do not expose the same score field as WhisperX;
- 429/free-quota errors fail/defer and never fall through to a paid provider;
- the adapter rejects files above 25 MB.

Compatibility is deliberate: Java still writes the same
`AnimeDubTranscript` and `AnimeDubTranscriptWord` records through the same
cache/persistence services. The normal workflow still uses the existing
60-second windows with 6-second overlap, so each upload is well below the Groq
Free direct-upload limit. No DB migration or downstream editorial/render change
was required.

The expensive ASR inference moves off the laptop. Local work is reduced to
lightweight FFmpeg extraction of the selected English-dub window plus normal
HTTP/persistence work. `AUDIO_PREPROCESSING` remains the workflow stage name;
it no longer necessarily means local WhisperX inference.

If live validation succeeds, Groq Free becomes the preferred primary
transcription provider for new/unprocessed episodes. Keep local WhisperX as a
fallback until multiple real episodes prove coverage/timing/quality. Do not
delete existing local WhisperX caches or recompute already-valid transcripts.

For transcripts produced by Groq, the authoritative timing/index baseline is
the **persisted aligned preprocessing transcript**, not a provider-specific
"WhisperX" identity. ChatGPT verification remains an immutable overlay on that
baseline and still requires two complete passes before READY.

### No-paid-transcription policy and free cloud options — 2026-10-06

The user explicitly does not want to spend money on caption-verification
transcription. Do not wire OpenAI paid transcription or other paid STT without
new explicit approval.

Preferred remote/no-local-ASR-compute option is Groq Free Plan with
`whisper-large-v3`. Current official free limits allow 28,800 audio seconds/day
(480 minutes/day), 7,200 seconds/hour, 2,000 requests/day, and 25 MB uploads.
Keep the account on Free; hitting quota should defer/fail, never trigger an
automatic paid upgrade.

Cloudflare Workers AI is the second choice because the project already uses
Cloudflare/R2. Workers Free currently provides 10,000 shared Neurons/day at no
charge and does not bill overage unless the account is moved to Workers Paid.
Cloudflare hosts Whisper and Whisper Large v3 Turbo ASR models.

Groq is now also being evaluated as the primary preprocessing ASR, not merely a
second opinion. For each persisted episode transcript, the selected
preprocessing provider's aligned word indexes/timestamps are authoritative;
ChatGPT still owns contextual reconciliation and two-pass caption verification.

### Optional cloud transcription path — 2026-10-06

If independent transcription is needed without consuming laptop CPU/GPU for ASR,
OpenAI's hosted Audio Transcriptions API can process bounded audio/video files.
This is not enabled today. It requires an API key, is billed separately from the
ChatGPT subscription, and must not be introduced without explicit user approval.

Use it only as an independent lexical/ASR opinion. Keep persisted WhisperX
indexes/timestamps authoritative unless the user explicitly changes that
architecture. The current API limit is 25 MB per transcription request, so
full-episode use would require compressed/chunked audio; lightweight local
FFmpeg preparation is acceptable if needed because the expensive inference
would remain cloud-side.

### Direct uploaded MP4 audio test — 2026-10-06

The user uploaded a real MP4 with embedded audio and requested an audio-only
test without reading burned-in captions. The runtime could mount/read the file
and ffprobe confirmed AAC stereo 48 kHz audio across a ~101.299-second clip, but
the embedded audio was not exposed to the model for direct listening. No video
frames were inspected and no ASR was run.

Treat this as additional evidence that the current ChatGPT surface does not give
the model direct audio access from either the MCP AudioContent path or a normal
MP4 attachment. Do not spend more engineering time on audio transport for the
current caption milestone unless product capability changes.

### MCP audio transport interpretation — 2026-10-06

The Content Platform MCP bridge returns both a text descriptor and real
`AudioContent(audio/mpeg)`. In the live ChatGPT connector test only the text
descriptor reached the model. There was no returned speech transcript, so do not
describe this as the connector transcribing the MCP audio; treat it as the
connector/runtime not exposing that MCP audio content type to the model.

Native ChatGPT audio/voice uploads are a separate ingestion path. Depending on
the ChatGPT surface, OpenAI may transcribe native audio before the assistant
responds. Such a transcript can answer what was spoken, but transcript-only
delivery is not equivalent to independent raw-audio listening for WhisperX
caption verification.

### Caption verification fallback decision — 2026-10-06

The user does not want phone/Telegram notifications for
`REVIEW_ARTIFACT_AUDIO`; those bounded review fetches are internal review
primitives and must remain silent.

The MCP bridge/tunnel/app is working, and the bridge returns proper
`AudioContent(audio/mpeg)`, but the active ChatGPT connector exposes only the
text descriptor rather than model-consumable audio. Do not spend more time on
audio transport for the current caption milestone.

Proceed with the approved caption-accuracy fallback:
immutable WhisperX indexes/timestamps + full transcript/story context +
online-available English CC/subtitles + canonical character/term knowledge +
proxy frames/visual context + other trustworthy evidence. CC/subtitles are
supporting evidence only because dub wording can differ. Keep two complete
word-by-word passes; mark unresolved wording AMBIGUOUS rather than guessing.

The current ANALYSIS_PROXY-root scope is explicitly acceptable to the user for
now; no single-artifact MCP allowlist is required.

### ChatGPT MCP app callable — 2026-10-06

The `content platform MCP` app is now visible and callable from ChatGPT. The
three intended media tools are present, and a real S02E02 ANALYSIS_PROXY metadata
request succeeded end-to-end through the Secure MCP Tunnel.

Runtime scope remains ANALYSIS_PROXY-only by default; a GENERATED_VIDEO probe
was rejected. However, the current bridge is still analysis-proxy-root scoped,
not single-artifact scoped. Add an explicit approved-artifact-ID allowlist
before describing the connection as restricted to one exact proxy file.

The ChatGPT app currently follows the account's default app permission:
`Allow low-risk actions`. Platform API-key endpoint permissions cannot be
inspected from ChatGPT and should remain dedicated/restricted to tunnel use.

### Secure MCP Tunnel live status — 2026-10-06

The local Secure MCP Tunnel is now **READY**. Deployment
`673a5ccd5b90d17c49d981a5d94c461defc90236` started the configured
`media-bridge-tunnel` sidecar, and `mcp.tunnel.status` returned HTTP 200
`live` from `/healthz` and HTTP 200 `ready` from `/readyz`.

The ChatGPT MCP app is not installed/attached yet in the current conversation:
the three Content Platform MCP tools are absent and ChatGPT app permissions
report `Content Platform Media Review` as not installed. Next user-side step is
Create MCP App -> Tunnel -> select the live tunnel, then test from a new chat.

Security note: READY proves the runtime API key has enough tunnel permission but
does not reveal whether the key also has unrelated API endpoint permissions.
For steady state use a dedicated Restricted key and organization-level Tunnels
Read + Use only; Tunnels Manage is unnecessary after creation. The bridge itself
remains read-only and defaults to ANALYSIS_PROXY artifact type only.

### ChatGPT Desktop local media plugin — 2026-10-06

The repository now packages a local Desktop plugin at
`plugins/content-platform-media-review` and exposes it through
`.agents/plugins/marketplace.json` as `content-platform-media-review`. Its
portable `mcp.json` points only to `http://127.0.0.1:8092/mcp`, so the media
bridge remains loopback-only while ChatGPT Desktop can consume actual MCP
AudioContent/ImageContent when local MCP plugins are available on the user's
account/surface. The bridge itself still defaults to ANALYSIS_PROXY-only access.

The user's Windows machine currently does not have the `codex` CLI available
on PATH. Do **not** require CLI installation for this bridge. The user's verified current Desktop UI is **Plugins -> Add -> Create MCP App**
with **Server URL** and **Tunnel** tabs. A live attempt to create the app with
`http://127.0.0.1:8092/mcp` under Server URL failed with "Couldn't create MCP
app. Try again." This matches current OpenAI documentation: ChatGPT cannot
directly connect to a developer-machine/private MCP URL through Server URL.
Use **Secure MCP Tunnel** for this project. Keep the bridge loopback-only, create
and associate a tunnel in OpenAI Platform, run the existing
`media-bridge-tunnel` sidecar with the local tunnel ID/runtime key, then select
that tunnel in the Desktop **Tunnel** tab.
Alternatively, a trusted Desktop/Codex repo session can discover the existing
`$REPO_ROOT/.agents/plugins/marketplace.json` directly. The
`codex plugin marketplace add ...` command is an optional convenience only.

Do not claim audio verification is operational until a Desktop chat actually
calls `get_analysis_proxy_audio` and receives consumable audio.

Secure MCP Tunnel remains optional for supported web/remote custom-MCP access;
it is not required for the Desktop-local plugin route.

## Repository operating mode

GitHub is the Content Platform code source of truth.

Current working branch:

    feature/engagement-bait-cross-episode-render

Normal development changes are made directly in the connected repository.
ZIP-file handoffs are retired unless the user explicitly asks for one.

## GitHub Actions / CI cost policy

GitHub Actions is not part of Content Platform runtime execution. All repository
validation workflows are manual-only as of 2026-10-06 because normal development
already passes through the local updater's build/test/deploy/health gate and the
account is intentionally conserving hosted-runner minutes.

The local `content-platform-control-agent:local`, Spring API, media worker and
media bridge are built/tested locally by the updater. They do not depend on an
Actions artifact or successful Actions check. Anime preprocessing, GridShare,
rendering, notification, R2, YouTube analytics and publication functionality
continue normally when GitHub Actions is completely idle.

Do not restore automatic hosted CI without explicit user approval. See
`docs/GITHUB_ACTIONS_POLICY.md`.

The canonical operational action/endpoint/tool index is
`docs/PLATFORM_CAPABILITIES.md`. Future chats must read it before asking the
user for manual operational work and must update it whenever capabilities
change.

## What the platform is

The Content Platform is an automated content-intelligence and media-production
system. The current active product focus is high-quality anime Shorts.

The current anime pipeline already includes episode/source ingest,
preprocessing, WhisperX/aligned transcript artifacts, analysis proxies,
external/GPT editorial intelligence, candidate/story planning, exact final
editorial plans, deterministic CreativePlan materialization, caption
verification, shared media-worker rendering, durable queue/state handling and
publication infrastructure.

Do not restart or reimplement those foundations without evidence that a
specific part is missing or broken.

## Current top priority

Create anime Shorts optimized for:

- strong viewer interest;
- high engagement/comments;
- high average view duration;
- rewatchability;
- production-quality video/audio;
- strong creator identity rather than recap/repost behavior.

Creative quality takes priority over render speed/cost.

## Creative direction

The Creative Director is intentionally unconstrained by one episode, candidate,
season, anime or fixed template.

Ideas may be single-episode, cross-episode, cross-season, cross-anime or new
formats. Creative breadth is a first-class requirement.

However, provocative theories/hot takes must retain a defensible truth/scene
basis. Speculation should be framed as theory/interpretation rather than fake
canon.

The working style favors:

- strong hooks / fandom arguments;
- Gen-Z conversational commentary and playful roasts;
- real source receipts;
- character reactions and emotional progression;
- contradiction/reversal/payoff;
- an ending viewers can genuinely argue about.

Choose the interesting story first. Lock script/storyline before exact scene
engineering.

## Creative Director vs media worker

GPT/ChatGPT is the editorial/creative authority.

The Creative Director specifies:

- story/argument;
- source episode/anime;
- exact source ranges;
- scene order;
- original source audio vs narration;
- reaction inserts;
- framing / subject focus / crop intent;
- caption intent/style;
- narration wording/voice/pacing;
- audio-design intent;
- production-level precision needed for the final edit.

The media worker is an execution engine. It should render the specified edit
deterministically and enforce technical invariants, not invent substitute
creative choices.

## Current visual direction

Subject-aware portrait is preferred when it preserves the important
character/action.

FIT_BLUR is a fallback for compositions that genuinely need full 16:9 context,
not the default visual treatment.

Split source ranges at natural shot boundaries when framing needs to change.

## Current benchmark

The current Geto/Gojo "morality patch" engagement-bait Short is the latest
creative benchmark.

The latest inspected v2 was approximately 83 seconds at 1080x1920 and is a
useful baseline, but it still used too much FIT_BLUR and depended too heavily on
one late episode.

Future revisions should search earlier/later/cross-episode material when that
creates stronger setup, reactions, contrast, payoff or visual variety.

## Production workflow

All anime Shorts follow:

1. inspect current code/capabilities/data;
2. find the strongest engagement idea;
3. lock script/storyline;
4. design exact scenes;
5. perform a production-quality pre-render check;
6. render and iterate only on concrete defects.

See `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`.

## Audio/video baseline

Current preferred production baseline includes:

- Kokoro narration;
- current production voice choice where specified by the plan;
- distinct creator vs source-dialogue captions;
- libx264 CRF 18 as the default final-video baseline;
- BT.709 / yuv420p;
- AAC 192 kb/s;
- EBU R128 final master around -14 LUFS / -1.5 dBTP.

GPU/NVENC rendering is experimental and must pass a quality-gated benchmark
before replacing the CPU baseline.

## Local deployment workflow

There is no scheduled PowerShell updater while idle. This is intentional
work-session control, not a missing service or deployment defect.

When ChatGPT needs to deploy repository changes, the user manually starts:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

ChatGPT should check `control-agent.listener-status` first.

Live heartbeat validation on 2026-10-04 used control issue #210 and returned
`LISTENING` with a 2-second heartbeat poll, proving the GitHub -> local update
listener path is operational.

If the listener is stopped, ask the user to start it.

The listener is user-managed and may remain running across work sessions.
ChatGPT must not stop it automatically. Only request
`control-agent.listener-stop` if the user explicitly asks for it.

## Current media-review access

Analysis proxies are inspected through local Content Platform review/control
tooling.

Private finished-Short access through Cloudflare R2 is operational, but R2 is
temporary access storage only. Local generated media is authoritative:
- completed creative renders remain durably available on the local machine;
- finished Shorts may be copied temporarily to the private R2 bucket;
- control actions are `media.rendered-access-ensure` and
  `media.rendered-access`;
- artifact-ready Telegram messages include a `▶️ Watch Short` button backed by
  a 24-hour private presigned GET URL;
- real upload validation completed with media job #22;
- storage warns at 8 GB and hard-stops projected bucket usage above 9 GB;
- monthly Class A operations warn at 800,000 and hard-stop at 900,000;
- monthly Class B capacity warns at 8,000,000 and hard-stops at 9,000,000;
- every private review URL reserves 100 Class B reads before issuance;
- R2 operation reservations are persisted by Flyway V33 before guarded
  operations execute;
- Flyway V34 tracks temporary remote deletion state;
- R2 retention defaults to and is hard-capped at 72 hours;
- cleanup verifies the local MP4 before DeleteObject;
- successful cleanup changes the remote artifact to `LOCAL_ONLY`;
- `media.rendered-access-ensure` can re-upload a `LOCAL_ONLY` file when
  temporary remote access is needed again.

Only finished rendered Shorts are eligible for this bridge. Raw anime episodes
and analysis proxies must remain local unless the user explicitly changes that
policy.

The remaining user-side check is presentation-only: after the latest Telegram
spacing change is deployed, confirm that the phone message is visually clean
and that the `▶️ Watch Short` button opens the private Short.

See `docs/RENDERED_SHORT_ACCESS.md` and `docs/R2_COST_GUARD.md`.

## Continuity requirement

Every meaningful project decision, code change, validation result, learned
failure, operational change, creative baseline change, blocker or next step
must be written into the repository context before the work is considered
complete.

A fresh chat should be able to continue from the repository without asking the
user to re-explain the project.

See `docs/PROJECT_CONTINUITY.md`.

## Validated analysis-proxy review access

Safe local analysis-proxy review access is implemented and validated.

Use the proxy as the default editorial copy for:
- whole-episode exploration;
- story/idea discovery;
- finding reactions, receipts, reveals and payoff material;
- narrowing exact source ranges;
- shot-level framing analysis.

Available control actions:
- `review.artifacts`
- `review.metadata`
- `review.frames`
- `review.shots`

Approved review artifact types currently include `ANALYSIS_PROXY` and
`GENERATED_VIDEO`. Arbitrary filesystem paths are not accepted.

Every returned frame/shot carries:
- artifact type;
- artifact ID;
- artifact fingerprint;
- exact source timestamp/range.

Real validation on 2026-10-04:
- JJK S02E01 is sourceContentId 86;
- source fingerprint prefix: `beff7bc3ad083e6b`;
- mapped proxy:
  `anime-analysis-beff7bc3ad083e6b-7bb8b25860.mp4`;
- metadata: 1435.085s, 854x480, 24000/1001 fps, audio present;
- real frames from 1095-1130s were retrieved and visually inspected;
- real shot analysis over 1095-1130s returned four shot windows with face,
  framing, motion and focus metadata.

The 1095-1130s proxy frames visibly showed the Gojo/Geto classroom briefing,
Yaga, the laptop insert/gag and Yaga's reaction, proving that the Creative
Director can inspect actual episode visuals through the review path.

The original 1080p episode remains authoritative for targeted final
high-resolution crop/detail/motion checks and final rendering. Existing
`local-media.visual-context` and `local-media.shot-analysis` remain the
targeted source-episode inspection path.

Finished rendered Shorts may still be uploaded manually as a fallback, but the
preferred path is the private R2 rendered-Short bridge once its local
credentials are enabled and real-MP4 validation is complete.

A Windows PowerShell 5 UTF-8 BOM issue was found during validation: listener
heartbeat JSON must be read with `utf-8-sig`. This is fixed and validated;
`control-agent.listener-status` now correctly reports `LISTENING`.

## Current next step

Use the new proxy-review capability as part of the required anime creative
workflow rather than relying on transcripts alone.

For the next serious Short cycle:
1. inspect available proxies;
2. explore visually promising ranges;
3. generate/select the strongest story idea;
4. lock the script/storyline;
5. perform targeted original-1080p validation on shortlisted ranges;
6. build the precise CreativePlan and render.

Task-completion notifications are now an implemented platform capability. A
unified persistent renderer queue, automatic review bundles and the
quality-gated GPU render experiment remain tracked in `docs/FUTURE_SCOPE.md`.


## Missing proxy/preprocessing behavior

If a proxy or prerequisite preprocessing artifact needed for editorial work is
not present, ChatGPT may propose using the existing episode workflow to
generate/reuse it, but must ask the user before enqueueing that work.

After approval, prefer platform-generated cached preprocessing/proxies over
asking the user to upload a full-resolution episode into chat.


## Media job phone notifications

Media-job phone notification support is implemented, deployed and validated
on a real phone.

Architecture:
- MediaProcessingJob status remains authoritative in PostgreSQL;
- status transitions write a persistent notification outbox event in the same
  transaction;
- notification delivery has independent retry/state and cannot roll back the
  media job;
- Telegram Bot API is the first delivery provider;
- real bot token/chat ID stay only in local .env;
- control actions media.job and media.jobs allow ChatGPT to inspect the job ID
  shown in a notification and decide the next step.

Notifications cover QUEUED, PROCESSING, PAUSED, COMPLETED and FAILED
transitions when enabled.

See `docs/MEDIA_JOB_NOTIFICATIONS.md`.

Real-device validation completed on 2026-10-04 using media job #28 and
notification event #1. The user confirmed Telegram delivery.

Phone messages should remain compact, with one blank line between meaningful
sections. COMPLETED should look like:

    ✅ Short generated

    #<jobId> • <duration>s

The job ID is the handoff key for ChatGPT to inspect details when the user
returns from a phone notification.


## Current rendered-Short access milestone

Phone notifications and the private rendered-Short R2 bridge are implemented.

Media-job completion messages remain compact, but meaningful sections are
separated by one blank line:

    ✅ Short generated

    #<jobId> • <duration>s

Server-side R2 validation is DONE:
- media job #22 uploaded successfully;
- artifact status became AVAILABLE;
- the object remained private;
- a 24-hour presigned GET URL was generated;
- the artifact-ready notification included `▶️ Watch Short`;
- the strict 8 GB warning / 9 GB hard-stop guard executed before upload.

The only remaining validation is the updated phone presentation after the
Telegram spacing change is deployed.

## Platform-wide phone notification rule

The same Telegram bot is the user-facing notification channel for the whole
Content Platform.

Current behavior:
- persisted media-job transitions notify;
- every current media-worker API task sends STARTED and COMPLETED/FAILED;
- terminal media-worker notifications include elapsed time;
- mutating GridShare/GPU actions send STARTED and COMPLETED/FAILED with elapsed
  time;
- ChatGPT can send INFO, APPROVAL_REQUIRED and ACTION_REQUIRED messages through
  the control-agent action `notification.send`;
- persisted anime episode preprocessing stages now notify actual STARTED /
  COMPLETED, transcript/intelligence WAITING, READY, retry/recovery and
  permanent failure states without notifying simple QUEUED state;
- progress ticks internal to one task stay in logs rather than spamming the
  phone.

The notification architecture is one generalized PostgreSQL outbox
(`platform_notification_events`) with independent delivery retry.

Telegram presentation now uses one blank line between meaningful sections
(title/status, detail/error, and elapsed time when present). Do not send empty
messages merely to create spacing.

Real deployment/runtime validation completed on 2026-10-04:
- deployed SHA `b3f56a23fdc04884fde78e6c7cce23e83b7a5e8d`;
- 24 focused Spring tests passed;
- media-worker notification/review tests passed;
- JJK S02E01 local-media.inspect exercised the real media-worker notification
  callback path;
- approval notification event #5 was accepted through `notification.send`.

User confirmation of the two new phone-message styles is pending.

See `docs/PLATFORM_NOTIFICATIONS.md`.


## Latest notification/R2 repository validation

Focused GitHub Actions validation for the Telegram spacing/R2 operation-guard
path passed on 2026-10-04.

- workflow: `.github/workflows/validate-notifications-r2.yml`;
- Java 25;
- 26 tests;
- 0 failures;
- 0 errors;
- 0 skipped;
- Maven BUILD SUCCESS.

Local deployment also passed its 29-test gate and deployed platform SHA
`6dbc249c7d0d60fd8b18219ac9f69b424bb431ff` successfully.

Post-deploy runtime validation:
- `media.rendered-access` for media job #22 returned AVAILABLE;
- a fresh 24-hour private URL was generated through the new Class B
  reservation path, proving Flyway V33 and the operation ledger are active;
- Telegram spacing validation event #16 was queued with a title and detail
  separated by one blank line.

The only remaining human-side check is visual confirmation of that Telegram
message on the phone.

## Strict R2 cost guard

R2 remote access must stay inside conservative limits below Cloudflare
Standard's included storage and operation allowances.

Hard project rule:
- storage warning at 8 GB and hard stop at 9 GB;
- Class A warning at 800,000 and hard stop at 900,000 operations per UTC month;
- Class B warning at 8,000,000 and hard stop at 9,000,000 reserved operations
  per UTC month;
- configuration may lower but cannot raise any compiled hard cap;
- operation reservations are persisted before remote execution;
- SDK retries are disabled for the guarded R2 client;
- each raw private review URL reserves 100 Class B reads before issuance;
- rendered Short uploads explicitly use R2 Standard storage;
- warning/block events go through the same Telegram outbox;
- do not bypass any R2 guard without explicit user approval.

The storage guard measures actual objects in the whole configured bucket before
each upload and accounts correctly for replacement of an existing deterministic
object key.

Raw presigned GET URLs are intentionally over-reserved because their actual
phone/browser replays bypass the application. A literal hard cap against
arbitrary external replay would require a metered gateway; do not misrepresent
the raw-link design as being able to block hostile replay request-by-request.

See `docs/R2_COST_GUARD.md`.


## Real private R2 upload validation

R2 credentials are configured locally and the private rendered-Short bridge is
operational.

Validated with media job #22:
- real MP4 uploaded successfully to private R2;
- artifact status AVAILABLE;
- 30,079,158-byte object;
- 24-hour signed GET URL generated successfully;
- Telegram event #15 queued with `▶️ Watch Short`.

The R2 cost guard is also deployed:
- storage warns at 8 GB and hard-stops at 9 GB;
- Class A warns at 800,000 and hard-stops at 900,000/month;
- Class B reserved capacity warns at 8,000,000 and hard-stops at
  9,000,000/month;
- each review URL reserves 100 Class B reads;
- compiled ceilings cannot be raised through configuration;
- R2 Standard only;
- Telegram warning/block notification.

See `docs/RENDERED_SHORT_ACCESS.md` and `docs/R2_COST_GUARD.md`.


## Local-first R2 lifecycle and capability-index milestone

Validated and deployed on 2026-10-04.

Runtime deployment SHA:

    f44d84ffac75b8a4c303d7a36d65a9b51a4024f7

Validated behavior:
- local generated media is authoritative; R2 is temporary access/cache only;
- R2 retention defaults to and cannot exceed 72 hours;
- cleanup verifies the local MP4 before deleting the remote object;
- if local verification fails, the remote copy is retained and the user is
  notified rather than risking data loss;
- successful remote cleanup changes the artifact to `LOCAL_ONLY`;
- `media.rendered-access-ensure` rehydrates `LOCAL_ONLY` artifacts from local
  storage when remote access is needed again;
- Flyway V34 tracks `remote_deleted_at` and supports cleanup lookup;
- DeleteObject is protected by the existing Class A operation budget;
- focused R2/notification CI passed 30 tests with 0 failures/errors;
- the local deployment gate passed 39 tests with 0 failures/errors;
- the canonical operational index is now `docs/PLATFORM_CAPABILITIES.md`;
- a dedicated repository test verifies every allowlisted control-agent action
  and every media-worker HTTP route is represented in that index.

Future chats must read and maintain `docs/PLATFORM_CAPABILITIES.md`.


## YouTube performance feedback and read-only OAuth

Current YouTube policy changed on 2026-10-04.

Until generated Shorts consistently meet the production-quality gate:
- OAuth requests only `youtube.readonly` and `yt-analytics.readonly`;
- `youtube.upload` and `youtube.force-ssl` are intentionally removed;
- `YOUTUBE_PUBLICATION_WRITE_ENABLED` defaults to false;
- publication queue creation/approval/retry and upload/finalization fail closed;
- existing publication/read code remains preserved for later reactivation.

A persistent YouTube Analytics feedback layer is being added so creative
strategy can use real performance instead of only intuition. It stores:
- discovered owned-channel videos;
- daily engaged views/views/watch time/average duration/average percentage;
- likes/comments/shares/subscriber gains/losses;
- periodic total snapshots;
- audience-retention curves;
- traffic-source breakdowns.

ChatGPT-facing controls:
- `youtube.analytics.sync`
- `youtube.analytics.channel`
- `youtube.analytics.videos`
- `youtube.analytics.video`
- `youtube.analytics.retention`
- `youtube.analytics.traffic-sources`
- `youtube.analytics.reach`

The next user-side prerequisite is a one-time Google re-authorization after
the YouTube Analytics API is enabled. Scheduled sync remains disabled until the
first real backfill is validated.

YouTube Reporting API reach/impression/CTR ingestion is now implemented in
code around `channel_reach_basic_a1`, but still awaits real Google API
enablement/read-only OAuth validation and the first generated report. Eventual
restoration of publication writes remains deferred in
`docs/FUTURE_SCOPE.md`.


## YouTube performance feedback milestone

The read-only YouTube performance feedback stack is implemented and deployed.

Validated deployment on 2026-10-04:
- analytics/reporting persistence is present through Flyway V35;
- ChatGPT-facing actions include `youtube.analytics.sync`,
  `youtube.analytics.channel`, `youtube.analytics.videos`,
  `youtube.analytics.video`, `youtube.analytics.retention`,
  `youtube.analytics.traffic-sources`, and `youtube.analytics.reach`;
- OAuth code requests only `youtube.readonly` and
  `yt-analytics.readonly`;
- `youtube.upload` and `youtube.force-ssl` are intentionally absent;
- publication writes are disabled behind
  `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`;
- the local deployment gate passed 48 tests with 0 failures/errors;
- runtime deployment SHA is
  `84317452d8b2e3d2ded8413d85d19229c86cf1ef`;
- the old broader Google OAuth grant was successfully revoked after deployment.

Remaining user-side setup:
1. enable YouTube Analytics API and YouTube Reporting API in the existing
   Google Cloud project if needed;
2. complete the fresh read-only OAuth authorization;
3. then run `youtube.analytics.sync` with `backfill=true` and inspect the
   real historical channel/video data before choosing the next Short strategy.

Do not restore YouTube write/upload scopes until the user explicitly accepts
the production-quality gate.


### Brand Account OAuth selection note

Validated on 2026-10-04:
- after the primary owner authorized the Google account, the YouTube Data API
  still resolved only the personal channel `yatharth katyayan`;
- the platform now exposes `youtube.channels` to enumerate the OAuth-bound
  YouTube channels instead of trusting the first `channels.list(mine=true)`
  item;
- the incorrect personal-channel grant was revoked immediately and no analytics
  backfill was run against it.

For Brand Account channels, set the intended YouTube Brand Account channel as
the Google account's **default YouTube channel for third-party apps** before
authorizing the Content Platform. Then re-authorize and verify
`youtube.channels` returns Anime Moment Lab before running the historical
analytics backfill.


### First real Anime Moment Lab analytics baseline

Historical backfill completed on 2026-10-04 against the verified Brand Account
channel `UCTRpUFj2JlOaEmprYFjaylw`.

Backfill result:
- 3 published videos discovered;
- 6 daily metric rows upserted;
- 3 lifetime Analytics snapshots;
- 3 near-real-time public-stat snapshots;
- 200 retention points;
- 15 traffic-source rows;
- zero per-video failures.

The YouTube Reporting reach job was created successfully but is still
`WAITING_FOR_REPORT`; impressions/CTR will populate after YouTube generates
the first report.

Initial strategy signal:
- Hallway is the strongest measured Short so far: ~66.4% engaged-views/views,
  ~33.0s average view duration, ~37.6% average percentage viewed, and 4
  subscribers gained;
- Second Threat is weaker: ~55.2% engaged-views/views, ~28.2s average view
  duration, ~35.0% average percentage viewed, and 1 subscriber gained;
- both mature retention curves show the biggest problem in the first
  approximately 15-20 seconds;
- Second Threat specifically drops sharply after the opening hook;
- prioritize a faster first receipt/payoff and stronger post-hook bridge rather
  than blindly shortening coherent stories;
- Toji currently has 1,269 near-real-time views and 45 likes, but deep Analytics
  had not populated at the first backfill, so defer retention conclusions for
  that Short.

Real performance review is now mandatory before selecting the next serious
Short idea.


### Automatic YouTube performance refresh

Deployed and runtime-validated on 2026-10-04 at:

    adb4f0eb8b31dd73a1a2a1afcff968dde1c534bd

`youtube.analytics.status` confirms:
- enabled: true;
- sync cadence: 30 minutes;
- rolling refresh lookback: 14 days.

The Content Platform will now keep read-only YouTube performance data refreshed
without manual backfill calls. The reach/CTR Reporting job remains pending its
first Google-generated report and will be picked up by subsequent syncs.


## Creative source expansion and external research policy

Accepted on 2026-10-04.

Future anime-Short creative work is not constrained to already preprocessed
episodes.

Rules:
- inspect downloaded local episodes even when they are not preprocessed;
- ChatGPT may propose GPU preprocessing for promising local episodes, but must
  obtain user approval before launching paid/cloud GPU work;
- expensive preprocessing outputs must be cached/copied back to durable local
  storage before GPU release;
- ChatGPT may ask the user for specific additional JJK episodes, other JJK
  seasons/arcs, or episodes from other anime when they would materially improve
  a concrete Short idea;
- public online research is allowed and expected when useful for growth,
  including Reddit discussions, fan theories, fandom arguments, memes,
  misconceptions and current anime-community trends;
- community discussion is used as an engagement/idea signal, not automatically
  as canon;
- factual claims still require grounding and speculation/theories should be
  labeled honestly;
- future creative cycles should deliberately consider experimental formats and
  new editorial hypotheses instead of only repeating existing templates.

The required workflow in `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` contains the
full policy.


## Current performance-driven Short discovery state

Discovery started on 2026-10-04 after the first real YouTube analytics
backfill.

Durable idea memory:
- canonical idea record: `docs/SHORT_IDEA_BACKLOG.md`;
- future chats must read it before serious ideation and update it for every
  materially considered selected/deferred/rejected/source-blocked/experimental
  idea;
- repository validation enforces that AGENTS, continuity and the creative
  workflow reference the backlog.

Local source inventory:
- JJK Season 2 episode files S02E01-S02E23 are present locally and were
  re-confirmed through `local-media.search` on 2026-10-05;
- S02E22 is currently unusable: FFmpeg fails at byte 0 with EBML header parsing
  failure / invalid Matroska data, so it requires a clean redownload before
  preprocessing;
- current analysis proxies map to S02E01-S02E04;
- the other 22 Season 2 episodes are available for persistent local background
  preprocessing;
- one Bleach TYBW source episode is also present.

Current highest-value discovered ideas are recorded in the backlog. The leading
source-expansion candidates are:
1. S02E05 for Geto/Toji consequence and Geto-downfall analysis;
2. S02E09 for Gojo sealing as a psychological exploit;
3. S02E17 for the current Megumi/Mahoraga fandom debate;
4. S02E18 for the Nanami survival counterfactual.

Do not launch paid/cloud GPU preprocessing for those episodes without explicit
user approval.

Highest-value missing download identified so far:
- JJK S03E09, enabling the cross-season "Yuji was found not guilty and still
  convicted himself" Higuruma/Shibuya concept;
- if convenient, the full JJK Season 3 would materially improve timely idea
  discovery while Season 4 anticipation remains active.

Current editorial hypothesis:
- prioritize a fast first receipt/payoff inside roughly the first 3-5 seconds;
- use defensible character/fandom arguments that naturally force side-taking;
- preserve coherent story after the hook;
- do not overfit the small three-Short data sample;
- the current channel needs stronger comment prompts/argument structure, not
  merely faster cutting.


### Notification preference for discovery

Accepted on 2026-10-04:
- do not send Telegram/platform task notifications for routine artifact
  discovery;
- do not send Telegram/platform task notifications for local episode
  inspection;
- keep those tasks in normal logs/observability;
- meaningful preprocessing/GPU/render work and failures continue to notify.


### GridShare substitution guard refinement

During the 2026-10-04 Season 2 preprocessing launch, GridShare returned a
different RTX 3060 node for a requested RTX 3060 fallback. The platform safely
stopped it, but the guard was stricter than the user's actual requirements.

The launch guard now:
- still rejects a real GPU performance downgrade;
- validates returned VRAM/RAM/reliability against the user's requested floors;
- accepts an equivalent or stronger returned CUDA node within the rate ceiling;
- does not treat post-allocation `cuda_available=false` as proof that rented
  hardware lacks CUDA; bootstrap still performs the real CUDA smoke test;
- always stops rejected instances.


### GridShare Windows SSH-key compatibility

During the first 2026-10-04 RTX 5070 Ti preprocessing attempt, worker bootstrap
failed because the Windows-mounted private SSH key appeared as mode `0777`
inside the Linux control-agent container and OpenSSH refused it.

The failed GPU was immediately stopped before preprocessing.

The control agent now prepares a private `0600` runtime copy under its
persistent state directory for SSH/SCP use. This removes the need for manual
host chmod work and should be used for all future GridShare worker operations.


A second bootstrap attempt then reached SSH correctly but was denied because the
instance had not been provisioned with a matching public key. The launch path
now derives the public key directly from the prepared private key using
`ssh-keygen -y` and always supplies it to GridShare. This keeps launch and
bootstrap on the same key pair even when the Windows-mounted `.pub` file is
absent.


### Dedicated GridShare automation SSH identity

The initial Windows-mounted personal-key approach was retired after validation
showed the user's personal key is passphrase-protected. That is appropriate for
personal SSH use but unsuitable for unattended GPU automation.

The control agent now creates its own persistent ED25519 automation keypair
under the private control-agent state volume. The public half is attached to
every GridShare instance at launch and the matching private half is used for
SSH/SCP. The private key is mode 0600, never committed to Git, and requires no
user passphrase.

This supersedes the earlier runtime-copy/public-key-derivation workaround.


### GridShare relay host-key reuse

A later RTX 5070 Ti bootstrap reached the correct automation SSH identity but
failed because GridShare reused a relay host/port whose host key differed from
an older ephemeral instance stored in the shared known-hosts file.

The control agent now isolates OpenSSH known-hosts state per GridShare instance:
first connection uses `accept-new`, while later connections to that same
instance must match the recorded key. Global host-key checking remains enabled.


### Platform-wide notification isolation

Accepted on 2026-10-05.

The requirement is broader than GPU events: **all user-facing platform
notifications must remain deliverable while unrelated workers/processes are
busy**.

Implementation:
- media-worker TASK callbacks use dedicated notification threads;
- control-agent generated notifications use dedicated notification threads;
- explicit notification/status/update/GPU-stop control issues use a separate
  control-agent priority side-channel loop;
- Spring uses a lightweight notification poll scheduler and a dedicated
  multi-thread delivery executor; workers claim with SKIP LOCKED;
- Spring API/control-plane startup no longer depends on media-worker startup.

The local media worker, anime workflow processor, GridShare operations, YouTube
analytics scheduler, or another long-running process must not serialize or block
notification delivery.

### Mandatory GPU audio auto-stop and notification isolation

Accepted on 2026-10-05.

For paid GPU audio preprocessing, no user/chat action should be required to
release the worker after success.

The observable benchmark lifecycle must automatically:
remote completion -> durable local artifact fetch/verification -> GPU stop ->
local import -> terminal notification.

The GPU is stopped immediately after durable artifact fetch, before local import,
so a busy/unavailable media worker cannot extend paid GPU lifetime.

After bounded artifact-fetch failures, stop the GPU anyway and surface the
failure rather than risking idle charges.

GPU phone notifications are independent of media-worker workload. The control
agent posts them directly to the Spring notification outbox. START notifications
must occur at real launch, and terminal notifications must reflect the actual
background lifecycle rather than the `*-start` request returning.

### Mandatory paid-GPU observability and idle-prevention

Accepted on 2026-10-04 after the JJK S02E09 GridShare benchmark attempts.

Paid GPU work must not use an opaque long-running control action as the normal
path. Use the observable asynchronous lifecycle:

- launch a compliant GPU;
- start bootstrap with `gridshare.worker.bootstrap-start`;
- poll `gridshare.worker.bootstrap-status` and verify the process/log is
  advancing and the CUDA smoke test completes;
- upload the episode with SHA-256 verification;
- start preprocessing with `gridshare.worker.benchmark-start`;
- poll `gridshare.worker.benchmark-status` and verify WhisperX/proxy progress,
  GPU utilization/VRAM/processes, elapsed time, log activity and artifact growth;
- fetch and verify durable artifacts before releasing the worker.

A GridShare instance being merely `running` is never considered successful.
If bootstrap/benchmark fails, or status reports `stallSuspected=true`, stop
the paid instance promptly before debugging or retrying.

The control agent persists observable job state under its private state root and
status remains queryable while the long SSH command is running, so the GitHub
control loop does not become blocked by GPU setup/preprocessing.

For preprocessing, NVENC is optional. CUDA/PyTorch/CTranslate2/WhisperX are the
required GPU checks; analysis-proxy generation uses `libx264`. Missing NVENC
must be reported but must not block transcript/proxy preprocessing.


### Background preprocessing must yield to render work

Accepted on 2026-10-05 and tracked for implementation in
`docs/FUTURE_SCOPE.md`.

Downloaded episodes should be kept queued for background preprocessing during
otherwise idle local capacity. Explicit Short render requests must have higher
priority. Background preprocessing must yield at a safe checkpoint, the render
must run, and preprocessing must then resume from persisted stage/artifact state
without restarting expensive work.

Do not model render interruption as preprocessing failure or destructive
cancellation. Preserve the current DB-backed queues and serialized media-worker
foundation and add priority-aware claiming/resume semantics on top.

### Non-blocking episode preprocessing and notification rule

Accepted on 2026-10-05.

Episode preprocessing must not block creative discovery or idea generation.

For locally downloaded episodes:
- if the local platform can queue the episode, queue it and let the persisted
  workflow continue asynchronously;
- do not keep the creative session waiting for local preprocessing to finish;
- completion/failure is expected to reach the user through the configured phone
  notification path;
- continue researching, ranking and documenting ideas while the episode works in
  the background.

For paid GridShare/GPU preprocessing:
- use the observable asynchronous bootstrap/benchmark lifecycle only;
- actively inspect logs/status after launch;
- do not stop watching merely because the GPU instance is RUNNING;
- remain on the run until bootstrap has passed the CUDA/WhisperX smoke checks
  and the requested episode preprocessing has actually started;
- confirm advancing logs, the expected worker/process, meaningful GPU activity
  where applicable, and a real stage such as WhisperX before treating the run as
  healthy;
- if meaningful preprocessing does not start, or bootstrap/benchmark stalls or
  fails, stop the paid GPU promptly;
- once episode preprocessing is demonstrably underway, the persisted queue and
  phone notifications may own completion monitoring.

GPU availability or preprocessing latency is never a reason to stop idea
discovery. Continue the creative/research lane independently and treat source
readiness only as a production dependency.


### Episode preprocessing notifications

Updated on 2026-10-05 for low-noise milestone delivery.

The user wants meaningful episode-level status notifications without internal
task spam.

Normal episode preprocessing phone milestones are:
- QUEUED;
- first actual STARTED;
- CAPTION_VALIDATION waiting after analysis proxy + audio + video preprocessing finish;
- terminal COMPLETED / READY;
- terminal FAILED.

Do not notify transcript windows, cache checks, subtitle extraction,
full-episode WhisperX callback internals, visual/shot review, individual stage
completion, Episode Intelligence waiting/completion, or normal retries.

Per-chunk/progress detail stays in logs and persisted workflow state.


### Mandatory creative-breadth attempt rule

Accepted on 2026-10-05.

Every meaningful anime Short idea-selection cycle must explicitly try:
- same-episode ideas;
- cross-episode/cross-season ideas;
- cross-anime comparisons/parallels when a defensible connection exists;
- at least one genuinely new creative/editorial format or hypothesis.

These are discovery attempts, not production quotas. Weak ideas must not be
forced merely to satisfy the categories. If a category produces nothing worth
keeping, record that outcome and continue.

Promising breadth-pass ideas must be persisted in
`docs/SHORT_IDEA_BACKLOG.md`, including source-blocked concepts. If a strong
idea requires an unavailable episode/anime, future chats should request the
specific missing source rather than narrowing the creative search to whatever
is already processed.


### Mandatory repository handoff rule

Accepted on 2026-10-05.

Every substantial Content Platform chat must follow
`docs/FUTURE_CHAT_HANDOFF.md`. Important reusable information discovered in a
chat must be written to the appropriate canonical repository documentation in
the same session so future chats do not depend on conversation memory.

This includes source/library discovery, useful file locations, durable IDs,
workflow/cache/preprocessing state, validated capabilities, accepted
preferences, important failures/lessons, missing-source requirements and the
next meaningful action.

Do not persist secrets or unverified guesses.


### Per-conversation-turn durability requirement

Updated on 2026-10-05.

Repository continuity is continuous, not an end-of-chat cleanup step. After
every meaningful Content Platform exchange, the assistant must check whether
the turn produced reusable project information. If it did, the relevant
canonical documentation must be updated in the same turn before the final
response.

Do not defer useful discoveries, state changes, decisions, ideas, source
locations, IDs, validation results, failures, preferences, blockers or next
steps to a later handoff. A new chat should be able to start after any project
message and recover the durable state from the repository.

See `AGENTS.md`, `docs/PROJECT_CONTINUITY.md` and
`docs/FUTURE_CHAT_HANDOFF.md`.


### Mandatory performance-driven idea discovery

Accepted on 2026-10-05.

Every serious anime Short idea-discovery/ranking cycle must use the latest
available YouTube performance evidence as an input to idea generation, not only
as a final check after ideas already exist.

Future chats must inspect the freshest channel/video metrics and relevant
retention/traffic/reach data, refresh analytics when materially stale, compare
strong and weak published Shorts, and explicitly turn the evidence into the
next creative hypotheses and experiments.

The goal is continuous improvement: preserve what real viewer data says is
working, deliberately attack weak metrics, and avoid blindly repeating a format
or optimizing only for views. Important performance-driven learnings and changed
hypotheses must be persisted in the repository in the same turn.


### Proxy-first GPU preprocessing architecture

Accepted on 2026-10-05.

Paid GPU audio preprocessing must no longer upload the full-resolution anime
episode. Create/reuse the analysis proxy locally first, with compressed video
and an audio bitstream copy of the selected English dub. Upload that proxy to
the GPU and run WhisperX on it.

The original source remains authoritative for source fingerprinting, visual
review, precise timestamps and final rendering. GPU transcript import rebinds
the audio-identical proxy transcript to the original episode's authoritative
source/transcription fingerprints.

This reduces upload time/cost and reserves paid GPU compute for WhisperX rather
than unnecessary 1080p transfer.

Current S03E09 exception: the already-running 2026-10-05 GPU test began before
this decision and is still transferring the original ~1.45 GB episode through
the old synchronous `gridshare.worker.upload-episode` action. Do not interrupt
or redeploy the control agent solely to apply the new path; subsequent runs
must use the proxy-first flow.

### Whole-episode transcript verification requirement

Accepted on 2026-10-05.

For English-dub anime, WhisperX timing is authoritative. Embedded subtitles/CC
are not trusted as authoritative wording and must only be used as supporting
evidence.

Before any normal anime editorial/render production, ChatGPT must self-assess
and verify the complete episode WhisperX transcript, explicitly covering every
word and correcting misunderstood names/terms/dialogue while preserving
WhisperX timing. The resulting full-episode verification must be READY with no
ambiguous spans and is then reusable for every future Short from that episode.

Clip-only transcript correction is not sufficient.

The application editorial-context path now requires
`AnimeDubTranscriptVerificationService.getReady(sourceContentId)`.
Control-agent verification context/get/submit actions are documented in
`docs/PLATFORM_CAPABILITIES.md`.

### Current preprocessing/deployment state — 2026-10-05

Proxy-first preprocessing is live.

Current deployed runtime:
- deployed SHA: `906628de334938b1fa1eda9a588f38f791755565`;
- local updater validation passed 78 Spring tests with zero failures/errors;
- control-agent, media-worker notification/review tests, candidate builds,
  deployment and post-deploy health all completed successfully;
- the manual work-session listener remains the intended deployment mechanism;
  no scheduled updater should be created.

Canonical preprocessing order:
`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

Season 2 background preprocessing failures observed during caption work:
- S02E07/source 96: ANALYSIS_PROXY completed; AUDIO_PREPROCESSING retry 1 is
  queued after WhisperX child exited without a result payload;
- S02E08/source 97: ANALYSIS_PROXY retry 1 is queued after FFmpeg hit source
  read/decode errors and then `Cannot allocate memory`; do not yet classify the
  episode as corrupt because the failure also contains an explicit memory
  exhaustion signal.

Season 2 background queue:
- control issue #568 queued all 22 valid JJK Season 2 sources through
  `episode.preprocess-batch`;
- every returned workflow was persisted as `QUEUED / ANALYSIS_PROXY`;
- E12/source 100 and E14/source 102 retain their completed audio + video
  timestamps, so after proxy metadata is backfilled they must jump directly to
  CAPTION_VALIDATION rather than repeat expensive audio/video work;
- E17/source 93 retains completed audio and is queued at ANALYSIS_PROXY;
- E22 remains excluded because its local MKV has an invalid EBML header and must
  be redownloaded before ingest/preprocessing;
- E13/source 101's earlier one-off proxy HTTP 500 is no longer treated as a
  special manual blocker; its persisted workflow is queued normally at
  ANALYSIS_PROXY and will use the workflow retry lifecycle.

S03E04/source 94 was also reconciled by the migration and is now
`QUEUED / ANALYSIS_PROXY` with its completed audio timestamp preserved.

The persisted analysis-proxy stage stores proxy artifact ID, original-source
fingerprint, proxy-config fingerprint and duration. Caption-validation context
uses this persisted proxy metadata plus cached WhisperX coverage and no longer
reopens the full source MKV merely to construct validation context.

Operational sequencing rule:
- once an episode reaches `WAITING_FOR_CAPTION_VALIDATION`, start its
  ChatGPT-owned caption validation as the next operator task;
- other episodes may continue preprocessing in parallel/background;
- that episode must not advance to Episode Intelligence or creative production
  until the complete two-pass verification is READY.

Caption validation is now explicitly **audio-backed, word-by-word, and
two-pass**. Every WhisperX word must be reviewed against English-dub proxy audio
and reviewed again before READY. The verification-v2 submission contract
requires the exact proxy artifact ID, audio-review model, reviewPassCount >= 2,
and the complete ordered list of reviewed WhisperX word indexes. Internal
`review.audio-transcript` windows remain silent on phone.

Legacy fully completed preprocessing is grandfathered for creative production:
introducing proxy metadata does not invalidate already completed expensive
work. New or explicitly re-preprocessed workflows use the proxy-first contract.

Repository/runtime validation:
- notification/workflow GitHub Actions gate passed;
- GPU/media-worker gate passed;
- platform capability validation passed;
- local deployment gate passed 78 Spring tests;
- proxy-first deployment completed successfully at SHA
  `906628de334938b1fa1eda9a588f38f791755565`;
- stale legacy caption-stage naming and old stage-order references have been
  removed from the canonical docs.

Caption-validation audio-review optimization in the current branch:
- repeated <=45-second `large-v3` review calls were found to launch a fresh
  isolated WhisperX subprocess each time;
- `review.audio-transcript-full` now transcribes one complete analysis-proxy
  audio track and persists the result under generated media storage;
- cache identity is proxy fingerprint + language + verification model + cache
  version, so source/model changes invalidate it automatically;
- targeted `review.audio-transcript` windows reuse the full cache when present;
- this changes performance only, not the quality requirement: every WhisperX
  word still receives two explicit review passes and unresolved wording stays
  AMBIGUOUS;
- implementation/tests are in the branch and deployment must wait until the
  currently running S02E02 uncached window reaches a safe boundary.

S02E02/source 87 active validation progress:
- first semantic/context pass completed across all 2,540 WhisperX word indexes;
- no candidate correction is accepted without analysis-proxy audio evidence;
- candidate song/non-dialogue regions are 347-389 and 2433-2486, pending audio
  confirmation before SUPPRESSED_NON_SPEECH;
- candidate name/term defects are durably recorded in
  `docs/FUTURE_CHAT_HANDOFF.md`;
- the old uncached large-v3 request #602 is still in flight and has not produced
  a review result;
- final READY still requires the cached/full proxy-audio evidence plus a second
  complete review pass over indexes 0-2539.

Caption-validation v2 work in the current branch:
- S02E02/source 87 is the first explicit word-by-word validation target;
- its context contains 2,540 WhisperX words and analysis proxy
  `anime-analysis-942952424ae41b06-7c80c32d4d.mp4`;
- the timing map is partitioned into 45 ordered proxy-audio review windows;
- `review.audio-transcript` now independently derives text from exact
  analysis-proxy audio windows, defaulting to `large-v3`;
- verification-v2 requires exact proxy artifact ID, review model,
  `reviewPassCount >= 2`, and every WhisperX word index in order;
- every word, including unchanged words, must be reviewed against proxy audio
  and then rechecked in a second complete pass;
- caption-validation v2 is deployed at
  `b48791f5e467548eebdeb51efc2f50ae46c3f5ce`;
- local deployment passed 86 Spring tests plus the media-worker
  review/notification/WhisperX tests and post-deploy health;
- S02E02 pass 1 has started with proxy-audio review window 1/45
  (word indexes 0-22, 13.326s-44.040s) using `large-v3`.

Post-deploy safety follow-up:
- a later batch-queue race was identified: a new preprocess/batch request could
  restage a workflow that had already been claimed as PROCESSING;
- the repository now makes preprocess requests idempotent for PROCESSING
  workflows: return the live state without requeue/restage;
- regression coverage is green in GitHub Actions;
- the PROCESSING-workflow idempotency guard is deployed in the current local
  stack and is now the runtime baseline.

### Render-aware, preprocessing-resumable deployment — 2026-10-05

Platform deployment must fail closed around active creative rendering. The
Windows updater waits immediately before container replacement while any
`media_processing_jobs` row is `PROCESSING` with
`job_type = CREATIVE_RENDER`. Queued render jobs do not block a deployment;
only an actually executing render is protected from interruption.

Background episode preprocessing does not block deployment. If container
replacement interrupts a PROCESSING anime workflow, the existing
`AnimeEpisodeWorkflowRecovery` requeues it on `ApplicationReadyEvent` at the
same persisted stage without incrementing retry count. Completed stage
timestamps and cache-backed artifacts remain authoritative, so restart resumes
from the durable stage/cache rather than restarting the whole episode.

The updater deliberately checks render-idle status only after candidate images
and tests are ready, minimizing the time between the final render check and
replacement. If PostgreSQL/render state cannot be read, deployment fails closed.

### Caption validation uses preprocessing transcript plus direct audio — 2026-10-05

The authoritative preprocessing transcript is the immutable baseline for word
indexes and timings. Caption validation must not run a second full-episode
`large-v3` (or other local ASR) pass. ChatGPT reviews every baseline word
against English-dub audio from the persisted analysis proxy, falling back to
original-episode audio only when proxy evidence is insufficient or ambiguous.
Corrections are stored as the existing immutable overlay. A second complete
word-by-word audio-backed pass over the entire episode is mandatory before the
verification may become READY.

### Caption-validation direct-audio safety gate — 2026-10-05

Caption validation now has a mandatory direct-audio evidence path. The
allowlisted `review.audio` capability exposes exact audio ranges from the
persisted analysis proxy and returns the proxy fingerprint plus exact source
timestamps. As of 2026-10-06 there is no application-enforced 45-second ceiling
on direct audio delivery; the requested range must remain within the approved
proxy duration. Full/focused independent ASR review remains useful evidence
but is not sufficient by itself for word-by-word approval.

The verification-context API also fails closed until analysis proxy, audio
preprocessing and video preprocessing are all complete. The enum declaration
has been aligned with the canonical proxy -> audio -> video -> caption order.
These readiness changes must be deployed/tested before caption validation is
resumed; implementation of the gate is not itself permission to start a review.

### Caption validation is an explicit preprocessing stage — 2026-10-05

The mandatory Stage 1 order is:

`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

The workflow waits at `WAITING_FOR_CAPTION_VALIDATION` only after the analysis
proxy, audio preprocessing and video preprocessing are complete. ChatGPT uses
the persisted analysis proxy for visual/context review and the cached
full-episode WhisperX verification artifact for authoritative word timing/text
identity. The full source episode is not required just to build validation
context. Subtitle/CC wording remains supporting evidence only.

### Scheduled processing and notification lanes — 2026-10-05

The repository uses separate execution lanes:
- `animeWorkflowTaskScheduler` — serialized episode workflow processing;
- `mediaProcessingTaskScheduler` — serialized media-job processing;
- `analyticsTaskScheduler` — YouTube analytics refresh;
- `notificationTaskScheduler` — lightweight notification polling;
- `notificationDeliveryExecutor` — concurrent outbox/Telegram delivery
  workers using SKIP LOCKED claims.

These scheduling and notification-lane changes are live in the current local
deployment and should be treated as the runtime baseline.

### Notification isolation repository validation — 2026-10-05

The corrected notification architecture is repository-validated:
- API/control-plane Docker startup is decoupled from media-worker startup;
- Spring notification polling fans out into dedicated concurrent delivery
  workers using SKIP-LOCKED claims;
- episode preprocessing is phone-visible only at meaningful milestones;
- QUEUED is intentionally visible, while transcript/chunk/internal-stage noise
  remains suppressed;
- GitHub Actions run `37239838557` passed the prior isolation gate with zero
  failures/errors/skips.

The low-noise notification architecture and caption-validation workflow are
deployed. Control issue #559 confirmed the manual listener was LISTENING with a
live 2-second heartbeat before the successful deployment.



### ChatGPT-owned audio interpretation decision — 2026-10-05

Caption-validation lexical verification is now explicitly independent ChatGPT audio understanding, not a second local Whisper run. The persisted preprocessing WhisperX output remains authoritative for word indexes and timing. For each bounded phase/window the platform extracts actual English-dub audio from the exact persisted analysis proxy and must deliver the clip to ChatGPT as model-consumable audio. ChatGPT determines what is spoken, compares it word-by-word with the baseline, and writes only the correction overlay. Original-episode audio is a bounded fallback for proxy ambiguity.

Do not launch local/GPU `large-v3` or use `review.audio-transcript(-full)` as the caption-verification second opinion. Existing review endpoints remain supported. The MCP adapter now returns actual AudioContent and the direct-audio endpoint no longer has a 45-second application cap; the remaining blocker is deploying the latest changes and completing account-side Secure MCP Tunnel/custom-app connectivity, then validating a real ChatGPT audio round trip.


### Whole-proxy R2 review lifecycle — 2026-10-05

Whole persisted analysis proxies are now approved as temporary private R2 review artifacts for ChatGPT audio/caption validation. The local proxy remains authoritative. Proxy remote TTL defaults to/maxes at 96 hours, supports explicit early deletion, and can be rehydrated later from local without regenerating proxy/WhisperX work. This lifecycle is independent of rendered Shorts, whose remote retention remains capped at 72 hours. Proxy storage shares the existing R2 9 GB and operation-budget safety guards.

## Live preprocessing snapshot — 2026-10-05 evening

Latest live control-agent `episode.status` recheck around 23:14 IST on 2026-10-05:

- S02E01 / source 86 remains `READY / PREPROCESSING_COMPLETED`.
- S02E02-E12 (87, 88, 89, 90, 91, 96, 97, 92, 98, 99, 100), S02E14-E18 (102, 103, 104, 93, 105), and S02E19-E21 plus E23 (106, 107, 108, 109) are now all `WAITING_FOR_CAPTION_VALIDATION / CAPTION_VALIDATION`. For these episodes, analysis proxy, audio preprocessing and video preprocessing are complete; the next required work is the mandatory ChatGPT-owned two-pass direct-proxy-audio word-by-word caption verification.
- S02E13 / source 101 is the only valid Season 2 episode still inside preprocessing. Latest completed status check shows `PROCESSING / ANALYSIS_PROXY`, retry count 4, with the worker actively retrying proxy generation after the earlier duration-mismatch failures.
- S02E22 remains blocked with no valid ingested source because the local file fails Matroska/EBML parsing.
- GridShare live inventory still shows no running paid GPU instances; visible instances are stopped/error, so there is no current idle GPU billing leak.
- Outside Season 2, S03E04 / source 94 remains `WAITING_FOR_CAPTION_VALIDATION`.
- S03E09 / source 95 remains ingested without an episode workflow; `episode.status` returns 404, so it is not preprocessed.

Net change from the earlier evening snapshot: S02E18, S02E19, S02E20 and S02E21 all completed their remaining proxy/audio/video work and advanced to CAPTION_VALIDATION. S02E13 is now the only valid Season 2 episode still consuming the preprocessing lane.

The canonical persisted order remains:
`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING -> CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.



### Current-laptop scheduler decision superseded — 2026-10-05

The user chose a simpler current-hardware model after benchmarking:

**preprocessing is idle/background work only.**

Any user-driven media review, caption-audio retrieval, visual review, shot analysis or creative render should cause preprocessing to yield at the next safe persisted boundary and resume later from the same stage/chunk.

Do not attempt to maximize overlap between review and preprocessing on the current 8-GB / ~4-GB-Docker laptop. Treat review as potentially heavy even when a particular request is cheap.

Control/status/database/notification operations remain independent and do not need to pause media preprocessing.

The source-101 `Cannot allocate memory` failure was not newly introduced by the benchmark; similar memory/read/proxy failures existed earlier. Do not claim benchmark causality.

The current `content-platform-media-bridge` container on `127.0.0.1:8092` is only the MCP translation adapter:
MCP request -> media-worker review HTTP endpoint -> MCP AudioContent/ImageContent.
It is not another renderer/preprocessor. Core media processing does not require it, but the currently planned Secure MCP ChatGPT media-access path does. The bridge now defaults to `MEDIA_BRIDGE_ALLOWED_ARTIFACT_TYPES=ANALYSIS_PROXY`; because artifact IDs are resolved by the worker only beneath `/app/analysis-proxy`, tunnel access cannot read arbitrary local paths or generated-video roots unless scope is explicitly broadened.

Review artifact audio extraction must become phone-silent during implementation; caption-validation phase completion notifications remain required.


### Temporary media-review handoff decision — 2026-10-05

The accepted current media-review path is now human-assisted rather than blocked
on MCP:

`local artifact -> private guarded R2 -> Telegram action -> phone download -> direct ChatGPT MP4 upload`.

For rendered Shorts, reuse the existing R2 artifact and `Watch Short` phone
action. For complete ChatGPT review, the user uploads the downloaded MP4 into
the conversation.

For analysis proxies, use the existing explicit <=96-hour whole-proxy R2
exception and add a concise `Download Proxy` Telegram action. The user can
download the proxy on the phone and upload it into ChatGPT. Once uploaded,
ChatGPT may work through the same media in multiple logical review phases.

Do not require a Cloudflare mobile app or expose R2 credentials on the phone.

The autonomous MCP bridge remains future work and is no longer a blocker for
current caption/media review.



### Minimal phone notification policy — 2026-10-05

The user does not want technical lifecycle spam. Telegram should carry only actionable milestones: caption validation ready, caption phase complete, final Short ready with Watch Short button, terminal render/preprocessing failures, explicit proxy-download readiness, real approval/action requests, paid-GPU start/terminal state, and R2 safety warnings/blocks.

Queue/start/pause/retry/resume/chunk/review-artifact/internal R2/analytics events should stay in logs/status APIs.

Rendered Shorts are temporary R2 artifacts for roughly 2-3 days (hard max 72h) and can be re-uploaded later from the authoritative local MP4 after becoming LOCAL_ONLY.


### GitHub Actions standing decision — 2026-10-06

GitHub Actions is now intentionally **exception-only** for the Content Platform.

All active-branch workflows are manual-only and normal pushes produce zero
hosted-runner usage. The local deployment updater remains the authoritative
build/test/health/rollback gate.

Reason:
- hosted CI was duplicating validation already done locally;
- frequent commits previously consumed scarce monthly Actions minutes;
- hosted runs do not drive the runtime platform or produce the authoritative
  local deployed images.

Future work should avoid GitHub Actions unless a specific problem genuinely
requires a clean GitHub-hosted environment. Manual dispatch requires explicit
user approval and should target only the smallest relevant workflow.

### Groq quality-first whole-episode policy and idle MCP runtime cleanup — 2026-10-06

The user explicitly prioritizes caption/transcript quality over minimizing wall-clock
time. Groq Free whole-episode preprocessing therefore uses lossless 16 kHz mono
FLAC only:

- try one whole-episode FLAC request when it fits the safe Free direct-upload
  budget;
- if the full FLAC is too large, split the episode into 2 lossless FLAC ranges
  with exactly 6 seconds of overlap;
- if either 2-part FLAC is still too large, retry as 3 lossless FLAC ranges with
  6 seconds of overlap;
- never fall back to lossy AAC merely to force one request;
- chunk requests may run concurrently with a hard maximum of 3; a Groq 429
  still fails/defer safely rather than switching to paid usage;
- merge uses the midpoint of each 6-second overlap as deterministic ownership,
  shifts word timestamps back to absolute episode time, then reindexes once;
- Java still receives one provider-neutral full-episode transcript response and
  persists it through the existing AnimeDubTranscript/AnimeDubTranscriptWord
  full-episode storage contract.

The normal local WhisperX fallback remains unchanged and may continue using the
existing smaller hardware-safe windows.

Docker runtime policy also changed. The MCP media bridge and secure tunnel are
future-use review capabilities, not normal preprocessing dependencies. Their
Compose/source definitions remain in the repository, but normal platform startup
must not keep either container running. Runtime is explicitly opt-in through
CONTENT_PLATFORM_MCP_TUNNEL_ENABLED=true plus the existing tunnel ID/key.
When disabled or incomplete, the updater stops/removes both media-bridge and
media-bridge-tunnel containers and logs the resulting Content Platform container
inventory. Credentials may remain in the local .env for future re-enable; never
persist those secrets in Git.

Free hosted video-processing offload was evaluated but is not being implemented
in this work. Keep lightweight FFmpeg video preparation local for now. Cloudinary
Free is a possible managed transformation/transcoding experiment, while Kaggle
Notebooks provide free remote compute but are not a reliable always-on production
service. Cloudflare Stream encoding itself is free but storage/delivery is billed,
so it is not a zero-cost runtime replacement. Revisit only if local video work
becomes a real bottleneck.


### 2026-10-06 update

Groq quality policy: caption quality outranks minimum request count. Whole-episode lossless FLAC is preferred only when it safely fits the Free upload limit; otherwise use 2, then at most 3, lossless FLAC chunks with 6-second overlap. The 2-3 Groq requests may run concurrently with a cap of 3; current Groq Free limits are 20 RPM, 7,200 audio-seconds/hour and 28,800 audio-seconds/day for `whisper-large-v3`. No lossy AAC fallback is used.



### Groq migration / Docker cleanup phase boundary — 2026-10-06

The Groq quality-first transcript path and Docker cleanup work are now split into
phases to avoid long-chat/tool timeout risk.

Phase 1 is complete:
- Groq full-episode audio uses lossless 16 kHz mono FLAC.
- If one FLAC exceeds the safe upload ceiling, use 2 lossless chunks with
  6-second overlap; if needed, use 3.
- Up to 3 chunk requests may run concurrently, while rate/quota guards remain
  authoritative.
- The Groq cache/config identity was bumped to
  `groq-v2-lossless-chunked` so earlier Groq-v1 rows cannot be mistaken for
  results from the new strategy.
- Runtime-only MCP cleanup is complete: `media-bridge` and
  `media-bridge-tunnel` are not running when the tunnel is disabled or
  incomplete, but their code/images/Compose definitions are retained for future
  direct-media review.
- Normal runtime inventory after cleanup is Postgres, Spring API, media worker
  and control agent.
- Updater health now treats MCP bridge/tunnel as optional unless explicitly
  configured.
- Unnecessary `# syntax=docker/dockerfile:1.7` directives were removed from
  the Spring/media-worker Dockerfiles so an avoidable Dockerfile-frontend
  registry lookup cannot block an otherwise cacheable local deployment.

Deployment validation:
- deployed SHA after the Groq-v2/cache-identity rollout:
  `b399bb316f7b66460a0116ef6d3ff1fd82eb14b3`;
- Spring focused suite: 87/87 passing;
- media-worker Groq/full-episode tests and existing media-worker validation ran
  through the updater gate;
- runtime inventory after deployment still contains only the four required
  containers listed above.

Fresh benchmark status:
- source 87 fresh Groq-v2 benchmark is tracked by control issue #892;
- it is intentionally using the new config fingerprint so the older Groq-v1
  transcript cannot satisfy the request;
- at this phase boundary the issue is still PROCESSING and has no terminal
  result yet;
- do not report a first-run Groq duration until #892 returns a terminal result.
  The earlier 1.881-second source-87 result was a cache hit and is not a valid
  first-run benchmark.

Phase 2 should begin only when the user asks to continue. It should read #892
first, then either record the successful fresh benchmark or diagnose the exact
failure without repeating completed Phase-1 implementation/cleanup work.



### Phase 1 terminal verification — 2026-10-06

Phase 1 was re-verified after the connection interruption:
- local updater reports IDLE with deployed SHA `b399bb316f7b66460a0116ef6d3ff1fd82eb14b3`;
- focused Spring validation passed 87/87;
- media-worker Groq/full-episode tests passed through the updater gate;
- runtime inventory contains only `content-platform-postgres`,
  `content-platform-api`, `content-platform-media-worker`, and
  `content-platform-control-agent`;
- `content-platform-media-bridge` and
  `content-platform-media-bridge-tunnel` remain retained in source/Compose but
  are removed from runtime while MCP tunnel use is disabled/incomplete;
- Groq quality-first transcription is deployed with lossless single-FLAC
  preference and 2-then-3 chunk fallback using 6-second overlap, with up to
  3 concurrent Groq chunk requests;
- Groq cache identity is `groq-v2-lossless-chunked`, preventing reuse of
  earlier Groq-v1 results as validation of the new strategy;
- remote/free video processing was evaluated only; no video-cloud service has
  been implemented.

Phase 2 is intentionally paused at this boundary. It owns only the fresh Groq
benchmark and transcript-quality validation. Do not repeat Phase-1 cleanup or
implementation work when Phase 2 resumes.


### Groq Phase 2A single-request benchmark verdict — 2026-10-06

Phase 2A is complete.

Fresh source 87 / JJK S02E02 Groq-v2 benchmark:
- episode duration: 1435.039 seconds (~23m55s);
- fresh preprocessing elapsed time: 306.339 seconds (~5m06s);
- speed: ~4.69x faster than real time;
- engine/model: GROQ_WHISPER / whisper-large-v3;
- full coverage persisted from 0.0 to 1435.039 seconds;
- single full-episode request;
- 2,603 persisted words;
- result issue: #892;
- config fingerprint:
  dc43eaf6232e17cc39b11333d1aaa2a96ef0f428badcffdacccff3c56595dec2.

Comparison against the preserved local WhisperX/distil-large-v3 baseline
(issue #626, 2,540 words):
- normalized token-sequence similarity: 84.33%;
- 2,240 exact tokens matched within +/-1.5 seconds;
- 88.19% of old local words and 86.05% of Groq words had such an anchored match;
- median midpoint timing delta on matched words: 0.046s;
- p95 midpoint timing delta: 0.329s;
- median start delta: 0.068s;
- p95 start delta: 0.463s.

Groq materially improves many lexical errors and canonical names:
- local "Megami" -> Groq "Megumi";
- local missed Riko as a canonical token while Groq detects Riko repeatedly;
- local "bears on this job" -> Groq "Bayer's on this job";
- local "going to be able at that time" -> Groq
  "going to be able to do it that time";
- several school-scene phrases and long-lashes wording are materially cleaner.

However, **single-request full-episode Groq fails the quality-first acceptance
gate**. Around ~240-300s it omits legitimate dialogue confirmed by available
episode script/CC, including the doctor / reverse cursed energy / Shoko exchange,
and instead emits unrelated/noisy text around the music transition. This is a
real omission, not merely disagreement with the local ASR.

Decision:
- do NOT make one-request whole-episode Groq the final production default;
- preserve the successful benchmark and persisted row;
- Phase 2B should force 3 lossless FLAC chunks with 6-second overlap even when a
  whole-episode FLAC fits;
- transcribe the 3 chunks concurrently (cap 3), merge by deterministic overlap
  ownership, persist through the same transcript contract, and compare the
  resulting transcript against both the local baseline and Groq single-request
  output;
- only promote Groq to normal AUDIO_PREPROCESSING after the 3-chunk quality test
  proves the missing-dialogue problem is materially improved.

Phase 2B should not repeat Docker/MCP cleanup or the single-request benchmark.


### Groq Phase 2 benchmark and quality verdict — 2026-10-06

Phase 2 is complete for sourceContentId 87 / JJK S02E02.

Fresh Groq-v2 benchmark:
- engine/model: `GROQ_WHISPER / whisper-large-v3`;
- config fingerprint:
  `dc43eaf6232e17cc39b11333d1aaa2a96ef0f428badcffdacccff3c56595dec2`;
- source fingerprint matches the historical local transcript:
  `942952424ae41b064a24a0c0f6a3a6ce27f97b67b010beb60c8c3c1b39035ae5`;
- episode duration: 1435.039 s;
- one full-episode request was used because the lossless FLAC fit the Free upload
  ceiling;
- elapsed end-to-end preprocess time: 306.339 s;
- persisted word count: 2603;
- persisted coverage: 0.0..1435.039 s;
- normal `AnimeDubTranscript` persistence and verification-context retrieval
  succeeded.

Historical local baseline was recovered from persisted control issue #585
without rerunning local WhisperX:
- engine/model: `WHISPER_X / distil-large-v3`;
- words: 2540;
- full 0..1435.039 s coverage.

Comparison:
- normalized sequence LCS: 2272 words;
- sequence LCS F1: 0.8835;
- normalized edit similarity: 0.8433;
- 2242/2540 historical words (0.8827) had the same normalized Groq word within
  0.75 s;
- for those time-local matches, median midpoint timing difference was 0.046 s
  and p90 was 0.193 s;
- global sequence-aligned timing shows a non-trivial outlier tail:
  median 0.047 s, p90 0.210 s, p95 0.445 s, p99 10.988 s, max 57.307 s;
- 70 of 2272 sequence-matched words (~3.1%) differed by >=1 s;
- 11 sequence-matched words differed by >=15 s.

Observed timing/segmentation defects include the opening dialogue being duplicated
or displaced to 0 s / ~30 s despite the historical aligned timing placing it
around ~14-29 s, plus additional multi-second outliers near several silence/title/
scene-boundary regions.

Lexical quality is often materially better than the historical local
`distil-large-v3` transcript. Examples verified against public English episode
script/subtitle references include:
- `Megumi` instead of historical `Megami`;
- `Riko Amanai` instead of historical `RICO Amanai`;
- `Satoru` instead of historical `Sautaru/Sataru`;
- `Gojo` instead of historical `Goja`;
- `Jujutsu High` instead of historical `Jiu-Jitsu High`;
- `shikigami` where the historical transcript sometimes produced
  `shikami`.

Groq is not uniformly more accurate:
- it produced `you` where the public script supports `eel`;
- both Groq and the historical transcript produced `Amina's` where the public
  script supports `Amanai's`;
- it emitted unsupported/hallucinatory text such as `for watching` in a region
  where the public episode script has no matching line.

Decision:
- ACCEPT Groq Free `whisper-large-v3` as the preferred free lexical ASR source
  for further development;
- DO NOT yet replace the timing/alignment authority with the current one-request
  Groq timestamps;
- DO NOT delete local WhisperX fallback/caches yet;
- the next quality experiment should force 2-3 lossless Groq chunks even when a
  single FLAC fits, then repeat the same timing-outlier comparison;
- if chunking removes the large timestamp outliers, Groq can become the complete
  primary preprocessing path;
- if timestamp outliers remain, use Groq for lexical wording plus a lightweight
  forced-alignment/timing layer rather than full local Whisper ASR.

Phase 2 should not be repeated in future chats; the fresh benchmark and quality
metrics above are the accepted evidence baseline.


### Groq Phase 2B timeout diagnostic — 2026-10-06

The clean source-87 Groq-v3 3-chunk benchmark in control issue #914 failed after
approximately 192 seconds with a Spring 500. This timing matches the media
worker's original 180-second per-Groq-request timeout plus request/processing
overhead. The control agent allows 30 minutes and Spring allows 2 hours, so the
3-chunk quality strategy was being cut off by the media-worker HTTP client
before Groq could finish one of the approximately 8-minute audio chunks.

This is not a transcript-quality verdict. The Groq request timeout ceiling was
raised to 600 seconds and the media worker now enforces that as a minimum even
when an older local .env still contains 180. The timeout is only a ceiling; it
does not delay fast responses. Re-run the same v3 3-chunk source-87 benchmark
after deployment before deciding whether Groq can replace local timing.



### Groq Phase 2B targeted diagnostic — 2026-10-06

After the 600-second Groq request-timeout fix, the clean source-87 v3 full
3-chunk attempt (#919) survived beyond the old 180-second cutoff but still
failed after about 325 seconds with Spring's generic 500 wrapper. Because several
full-episode attempts were clustered inside one Groq Free rolling hour, quota
pressure is plausible but not yet proven.

A read-only `local-media.dub-transcript-window` control action was added for
cheap provider diagnostics. It calls the existing provider-backed media-worker
window endpoint, accepts at most 180 seconds, and does not persist/replace the
episode baseline. Phase 2B should use the known 240-300s single-request failure
region first rather than repeatedly spending a full episode's hourly audio
quota while the exact full-run failure is unresolved.



### Groq Phase 2 accepted benchmark — 2026-10-06

Phase 2 completed successfully on sourceContentId 87 / JJK S02E02.

Fresh Groq v2 benchmark:
- engine/model: `GROQ_WHISPER / whisper-large-v3`;
- config fingerprint:
  `dc43eaf6232e17cc39b11333d1aaa2a96ef0f428badcffdacccff3c56595dec2`;
- source duration: 1435.039 seconds (~23m55s);
- strategy: one full-episode lossless FLAC request;
- totalChunks: 1;
- persisted full coverage: 0.0 -> 1435.039 seconds;
- word count: 2,603;
- elapsed end-to-end preprocessing time: 306.339 seconds (~5m06s);
- effective throughput: about 4.68x real time;
- result persisted through the same production AnimeDubTranscript storage contract.

Persisted comparison against the prior local baseline:
- old baseline: `WHISPER_X / distil-large-v3`, 2,540 words;
- normalized LCS: 2,272 words;
- LCS agreement: 89.45% relative to old, 87.28% relative to Groq;
- same-word nearby timing matches: 2,213 / 2,540 old words (87.13%);
- matched-word start delta median: ~0.067s;
- start delta p90: ~0.173s;
- start delta p95: ~0.340s;
- end delta median: ~0.038s;
- end delta p90: ~0.216s;
- end delta p95: ~0.423s.

Observed lexical quality improvement is material. Groq correctly recovered or
substantially improved multiple recurring JJK names/terms that local
distil-large-v3 misheard, including Megumi, Riko, Satoru, Suguru, Bayer, Gojo,
Jujutsu and Shikigami. It also removed several obvious malformed forms present
in the old baseline such as Megami, Sautaru/Sataru, Sugaru, Shikami, Goja and
Jiu-Jitsu/Jujit variants.

Groq is not perfect. Remaining issues include some wrong names/phrases,
song/opening/ending lyric hallucinations, and occasional dialogue-order or
punctuation artifacts. Therefore the mandatory two-pass caption correction
workflow remains required.

Decision:
- Groq Free `whisper-large-v3` is accepted as the preferred operational
  dubbed-anime audio preprocessing provider when the Free API key is configured;
- do not run local WhisperX for normal new-episode audio preprocessing unless
  Groq is unavailable, quota-limited, or specifically requested for comparison;
- keep local WhisperX code/caches as fallback and compatibility infrastructure;
- do not delete existing local transcripts;
- Groq remains Free-Plan-only and must fail/defer rather than incur paid usage;
- quality-first single-FLAC -> 2-chunk -> 3-chunk lossless strategy remains the
  production policy.



### Groq Phase 2 final corrected verdict — 2026-10-06

This section supersedes earlier same-day text that marked Groq as the primary
timing-authoritative provider.

Validated source 87 evidence:
- fresh Groq v2 one-request benchmark (#892): 1435.039s episode processed in
  306.339s (~4.69x realtime), 2,603 persisted words;
- lexical quality is often materially better than local distil-large-v3 for JJK
  names/terms;
- sequence-aligned timing outliers are unacceptable for publication captions:
  p99 ~10.988s and observed maximum >57s;
- preserved local WhisperX context places "Should we get her to a doctor?" at
  ~285.042-286.483s and the reverse-cursed-energy/Shoko exchange through
  ~291s;
- Groq's targeted 240-300s diagnostic (#927) failed to recover that real
  dialogue, returning sparse/noisy text instead;
- forced 3-chunk full-episode attempts (#914 and #919) both failed and did not
  produce a validated replacement baseline.

Final Phase 2 decision:
- revoke the premature Groq-primary timing acceptance;
- keep Groq Free as lexical ASR / remote-compute evidence;
- keep `WHISPER_X` as timing-authoritative for caption verification;
- preserve all Groq rows and existing WhisperX caches; do not delete/recompute;
- caption verification must not choose a newer Groq full-episode row merely
  because it is newer;
- Groq-only timing must fail closed for production verification;
- next engineering phase is Groq lexical ASR + lightweight forced alignment,
  benchmarked against the preserved WhisperX timing baseline;
- no paid STT service is authorized.

A Spring safety patch now makes verification request a timing-authoritative
`WHISPER_X` full-coverage transcript explicitly, preventing the source-87 Groq
benchmark row from replacing the older safer timing baseline.


### Phase 2 timeout-safe boundary — 2026-10-06

Phase 2 analysis is complete. Final evidence-based verdict:
- Groq Free `whisper-large-v3` is useful as remote lexical ASR and completed a
  fresh source-87 single-request benchmark in 306.339 seconds for 1435.039
  seconds of source audio;
- it is **not accepted as timing-authoritative** because the persisted
  single-request result had large timestamp outliers and omitted confirmed
  dialogue around ~285-294 seconds;
- targeted Groq diagnostic issue #927 for 240-300 seconds also failed to recover
  the known doctor / reverse-cursed-energy / Shoko dialogue;
- forced three-chunk full-episode attempts #914 and #919 did not produce a
  successful validated replacement transcript.

Committed safety behavior:
- caption-verification context explicitly selects a full-coverage
  `WHISPER_X` transcript for timing authority;
- newer persisted Groq rows remain available for lexical comparison/benchmarking
  but cannot silently replace WhisperX timing;
- Groq-only timing fails closed for production verification;
- next architecture candidate is Groq lexical ASR plus a lightweight forced
  alignment layer, benchmarked against preserved WhisperX timing.

Runtime deployment state at this boundary:
- branch head containing the safety code/docs is
  `840b108fb61c8f939ad6bf76efd467a3a473805c`;
- current running deployment is still
  `ac46e143290974cbc47b2292631334fcbcc2fccd`;
- local updater has passed the focused Spring suite (87/87) for the new
  candidate and reached `building media-worker candidate 840b108fb61c`;
- no terminal deploy success/failure has appeared yet;
- do not claim the runtime safety selector is active until the updater reports a
  new deployed SHA and source 87 verification context returns
  `WHISPER_X / distil-large-v3`.

Next phase must begin by checking the updater terminal state only. If the deploy
completed, fetch source 87 verification context and verify the engine/model
selection. Do not repeat the Groq benchmark/comparison work.


### Phase 2 deployment continuation — listener stopped — 2026-10-06

Fresh runtime verification after the Phase 2 timeout-safe boundary found that
the timing-authority safety patch is **still not deployed**.

Confirmed through control issues #940-#943:
- active repository branch `feature/engagement-bait-cross-episode-render`
  contained the Phase 2 safety history;
- runtime remains on deployed SHA
  `ac46e143290974cbc47b2292631334fcbcc2fccd`;
- the previous updater attempt stopped after
  `building media-worker candidate 840b108fb61c`;
- `control-agent.listener-status` reports `STOPPED`; the heartbeat payload
  still contains the last LISTENING heartbeat/PID but the authoritative status is
  STOPPED;
- the control agent itself remains available and accepted a clean redeploy
  request;
- redeploy request #942 targets
  `feature/engagement-bait-cross-episode-render`;
- fresh `control-agent.update-status` issue #943 reports
  `UPDATE_PENDING` with the old deployed SHA and the new pending request.

Required manual unblock:
```powershell
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"
```

After the listener is restarted, continue deployment verification by checking
`control-agent.update-status` until the new branch SHA is reported deployed.
Only after successful deployment, fetch sourceContentId 87 verification context
exactly once and require `WHISPER_X / distil-large-v3` as the selected
timing-authoritative baseline. Do not rerun Groq benchmarks/comparisons.


### Phase 2 redeploy in-flight boundary — 2026-10-06

The user restarted the manual Windows update listener and the previously queued
Phase 2 safety deployment was picked up successfully.

Observed evidence:
- listener terminal reported RUNNING and detected the explicit platform update;
- deployment clone advanced from `840b108...` to documentation head
  `07be4c57b8d4a1802e4ae9ae28f3a4d94810fa82`;
- control-agent candidate built and its 76 unit tests passed;
- focused Spring validation passed again: 87 tests, 0 failures/errors;
- Spring API candidate `07be4c57b8d4` built successfully;
- updater then entered `building media-worker candidate 07be4c57b8d4`;
- repeated `control-agent.update-status` checks still show the old deployed SHA
  `ac46e143290974cbc47b2292631334fcbcc2fccd` and no terminal deploy/rollback
  line yet;
- do not fetch source 87 verification context until the deployment reaches a
  successful terminal deployment line.

Important observability finding:
- `start-control-agent-update-listener.ps1` invokes the updater bootstrap
  synchronously inside its listener loop;
- while a deployment/build is running, the listener cannot refresh its heartbeat;
- therefore `control-agent.listener-status` may report `STOPPED` from a stale
  heartbeat even though the user-visible listener terminal is actively running
  the updater;
- during an in-flight deploy, use updater terminal output / updater log progress
  as authority and do not restart or duplicate the deployment solely because the
  heartbeat ages out.

Next step:
- continue with one terminal-state deployment check only;
- if deployment succeeds, fetch sourceContentId 87 verification context exactly
  once and require `WHISPER_X / distil-large-v3`;
- do not repeat Groq benchmarks/comparisons.


### Phase 2 deployment and timing-authority validation complete — 2026-10-06

Phase 2 is now runtime-validated and complete.

Deployment result:
- the manual updater completed the previously in-flight media-worker build;
- media-worker notification/review tests and media-bridge tests completed;
- the local platform stack was recreated successfully;
- updater terminal state recorded deployed SHA
  `07be4c57b8d4a1802e4ae9ae28f3a4d94810fa82`;
- this deployed SHA contains the Groq/WhisperX timing-authority safety behavior;
- later branch commits only documented deployment/observability findings and do
  not change that validated timing selector.

Post-deploy source-87 validation:
- exactly one fresh
  `episode.transcript-verification-context` request was issued after deploy;
- request succeeded with HTTP 200 for sourceContentId 87;
- returned engine: `WHISPER_X`;
- returned modelName: `distil-large-v3`;
- returned wordCount: 2540;
- returned coverage: 0.0 through 1435.039 seconds for the 1435.04-second episode;
- newer persisted Groq lexical benchmark rows therefore do not replace the
  production timing-authoritative verification baseline.

Final Phase 2 rule:
- `WHISPER_X / distil-large-v3` remains timing-authoritative for production
  caption verification;
- Groq Free `whisper-large-v3` remains available only as lexical comparison /
  remote ASR evidence until a separate forced-alignment approach is validated;
- Groq-only timing must continue to fail closed;
- do not repeat the Phase 2 Groq benchmark/comparison work.


### Phase 3A active — Groq PCM-WAV parity — 2026-10-06

Phase 2 is complete. The active next experiment is a controlled full-episode
Groq format-parity test on source 87.

Implemented on the active branch:
- Groq full-episode audio extraction now uses the same 16 kHz mono
  `pcm_s16le` WAV format used by local WhisperX;
- long episodes still use three quality-first chunks with 6-second overlap;
- Groq cache identity now includes `full_episode_audio_format=wav_pcm_s16le`,
  so the WAV experiment cannot reuse the old FLAC transcript;
- unit tests were updated to assert the WAV/PCM extraction contract.

Safety invariants remain unchanged:
- `WHISPER_X / distil-large-v3` remains production timing authority;
- a new Groq row cannot take over caption verification timing;
- Groq remains lexical/diagnostic only;
- caption validation is performed by ChatGPT word-by-word in two complete
  passes, preserving immutable baseline word indexes/timestamps.

After deployment, run one fresh source-87 Groq WAV full-episode comparison. If
lexical completeness is still insufficient, do not keep varying lossless
containers; move to the planned lexical-plus-forced-alignment experiment while
retaining ChatGPT verification as the final correctness gate.


### Phase 3A WAV parity runtime boundary — 2026-10-06

The Groq full-episode PCM-WAV parity experiment is deployed and in runtime
diagnosis.

Confirmed:
- deployed platform SHA `6a247222baca038950c88a330c1cfe85a09f4310`
  contains the full-episode Groq WAV extraction:
  16 kHz, mono, `pcm_s16le`;
- the deployment passed 87/87 focused Spring tests plus media-worker and
  media-bridge validation;
- source 87 remains Jujutsu Kaisen S02E02 at
  `[Yameii] Jujutsu Kaisen - S02E02 [English Dub] [CR WEB-DL 1080p] [3A63997E].mkv`;
- one persisted full-episode source-87 preprocess attempt using the new WAV mode
  failed through Spring with a generic HTTP 500; it was not blindly retried;
- a direct 100-120s media-worker smoke check on the same source and same WAV
  format succeeded with `engine=GROQ_WHISPER`,
  `model=whisper-large-v3`, proving Groq accepts the WAV format and the
  configured provider/key are active;
- therefore the full-episode failure is specific to the full/chunked path, not
  to basic WAV compatibility;
- a diagnostic control action `local-media.dub-transcript-full` was added and
  deployed at SHA `956c812258cb0e777724b0aae96dceb8f33bb290` so the existing
  media-worker full-transcript endpoint can expose the real provider/media error
  without Spring replacing it with a generic 500;
- the one direct source-87 full-episode Groq WAV diagnostic completed
  successfully as control issue #978; do not repeat it.

Caption-verification invariant reconfirmed by the user:
- ChatGPT must explicitly validate every baseline word index word-by-word;
- validation is not limited to low-confidence/suspicious words;
- perform two complete beginning-to-end passes before READY;
- WhisperX word indexes/timestamps remain immutable timing authority;
- Groq and other evidence may inform lexical corrections but do not replace
  ChatGPT review or timing authority.


### Phase 3A complete — PCM-WAV parity rejected — 2026-10-06

The controlled source-87 full-episode Groq PCM-WAV parity experiment is
complete and does **not** justify changing production transcript authority.

Runtime/deployment:
- active/deployed branch SHA for the diagnostic capability:
  `956c812258cb0e777724b0aae96dceb8f33bb290`;
- local updater completed the normal validation/build/deploy gate successfully;
- the diagnostic used `local-media.dub-transcript-full`, so it did not persist
  or replace the authoritative Spring transcript;
- a duplicate diagnostic issue was closed before execution to avoid consuming a
  second unnecessary Groq Free request.

Controlled input:
- sourceContentId 87 / JJK S02E02;
- full episode;
- three quality-first chunks with 6-second overlap;
- 16 kHz mono `pcm_s16le` WAV, matching the local WhisperX extraction format;
- Groq Free `whisper-large-v3`.

Result:
- `engine=GROQ_WHISPER`;
- `model=whisper-large-v3`;
- 2,604 Groq words vs 2,540 preserved WhisperX words;
- normalized LCS Dice token-sequence similarity against the WhisperX baseline:
  ~88.34% (2,272 matched tokens; 89.45% of WhisperX tokens / 87.25% of Groq
  tokens);
- sequence-matched midpoint timing error: median ~47 ms, p95 ~440 ms,
  p99 ~10.878 s, max observed ~57.307 s;
- 70 matched words exceeded 1 s midpoint difference, 38 exceeded 5 s and
  25 exceeded 10 s. Repeated/common tokens can make sequence-only matching
  imperfect, so these timing figures are diagnostic rather than a new ground
  truth;
- compared with the prior lossless-FLAC Groq v2 transcript, the WAV run is
  ~99.79% token-sequence identical (2,598 LCS tokens across 2,603 vs 2,604
  tokens), and both omit the same doctor/Shoko exchange.

Decisive lexical-completeness failure:
- WhisperX contains the confirmed dialogue at approximately 285-295 seconds:
  "Should we get her to a doctor? ... reverse-cursed energy ... Shoko ...";
- the full Groq WAV run still omits that exchange;
- Groq jumps from unrelated/noisy wording before the gap to the following
  "Fiu..." dialogue around 296 seconds;
- therefore the previous omission was not caused by sending full-episode audio
  as FLAC rather than WAV.

Decision:
- stop experimenting with lossless container format as the proposed fix;
- `WHISPER_X / distil-large-v3` remains the immutable production
  timing/coverage baseline;
- Groq remains supporting lexical evidence only;
- do not allow Groq or any automatic ASR comparison to mark captions correct;
- final caption validation is owned by ChatGPT and must review **every baseline
  word index**, word by word, in two complete beginning-to-end passes;
- unresolved words remain AMBIGUOUS rather than guessed.

Source 87 remains `WAITING_FOR_CAPTION_VALIDATION`. The next production-quality
work should use the immutable WhisperX word/timing sequence plus all available
supporting lexical/context evidence and begin ChatGPT-owned phased word-by-word
caption validation.


### Source 87 caption validation Pass 1 — chunk 1 checkpoint — 2026-10-06

ChatGPT-owned full-episode caption verification has started from the immutable
`WHISPER_X / distil-large-v3` baseline.

Pass-1 chunk 1 is durably reviewed through word index 140 inclusive:
- reviewed indexes: 0-140;
- reviewed word count: 141;
- authoritative total word count: 2540;
- next word index: 141;
- durable ledger:
  `docs/transcript-verification/source-87-pass1-ledger.json`.

The ledger is intentionally not a production verification artifact. It records
ChatGPT's explicit per-word Pass-1 judgement while allowing unresolved spans to
remain ambiguous until stronger evidence or Pass 2.

Strong correction found in this chunk:
- WhisperX word index 83, `bears`, is a lexical name error;
- Pass-1 correction: `Bayer's`;
- evidence includes Groq's independent reading, nearby WhisperX recognition of
  `Bayer`, and independent episode subtitle/script references identifying the
  character as Bayer.

Pass-1 ambiguous spans retained rather than guessed:
- indexes 0-16: opening apology sequence has conflicting duplication/omission
  evidence;
- indexes 17-22: baseline appears to omit the start of the "pull out of the
  job" line, but the article differs between supporting sources;
- indexes 23-28: supporting subtitle/script evidence includes a trailing "too"
  that WhisperX/Groq do not consistently confirm;
- indexes 46-47: two short interjections are not consistently corroborated.

Indexes 29-45, 48-82 and 84-140 were individually reviewed and recorded as
Pass-1 unchanged.

Evidence-path finding:
- the source-87 local MKV contains video + English Dub audio only; there is no
  subtitle track;
- `review.audio-transcript-full` failed once with HTTP 500 and was not blindly
  retried;
- the first bounded `review.audio-transcript` proxy window also failed with
  HTTP 500;
- a second already-started bounded window was allowed to reach its terminal
  state, while the third queued window was cancelled to avoid repeated failing
  work;
- this is an audio-verification-path defect to investigate separately, not
  evidence that any candidate wording is correct.

Do not submit READY until Pass 1 and Pass 2 both explicitly cover all 2540
immutable WhisperX word indexes. Continue Pass 1 from word index 141.


### Source 87 Pass 1 status confirmation — 2026-10-06

Pass 1 is **not complete**.

Current durable progress:
- reviewed through immutable WhisperX word index 140 inclusive;
- reviewed words: 141 / 2540 (~5.55%);
- next Pass-1 word index: 141;
- Pass-1 ledger status: IN_PROGRESS;
- durable ledger: `docs/transcript-verification/source-87-pass1-ledger.json`.

The first review chunk is complete, but the first full beginning-to-end pass is
not. Do not describe Pass 1 as finished until every immutable word index
0-2539 has been explicitly reviewed by ChatGPT.


### Source 87 caption validation Pass 1 — chunk 2 checkpoint — 2026-10-06

Pass 1 has advanced through immutable WhisperX word index 280 inclusive.

Durable progress:
- reviewed indexes: 0-280;
- reviewed words: 281 / 2540 (~11.06%);
- next Pass-1 word index: 281;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`;
- ledger commit for this chunk: `b0e03a68a2cd57c3edac6dde75c7c512b2ad6bee`.

Chunk-2 review covered indexes 141-280 word by word. Stable wording was retained,
while exact wording was deliberately left ambiguous where the supporting streams
disagreed or WhisperX visibly omitted words.

New Pass-1 ambiguous spans:
- 151-159: WhisperX inserts ultra-low/zero-confidence overlapping `I` / `was`;
  Groq supports `Just trying to get some more money.`;
- 161-162: exact `gonna be` versus `going to be` contraction/tokenization;
- 176: WhisperX `I'll` versus Groq `Well,` and subtitle/script `Oh,`;
- 237: `I` versus `I'll` before `have to wear...`;
- 249-252: WhisperX omits the opening of the utterance; Groq supports
  `Go do your own damn job`, while subtitle/script references include leading
  `You`.

All other indexes in 141-280 were explicitly reviewed and retained unchanged for
Pass 1.

The already-running proxy-audio verification window in control issue #987 also
failed HTTP 500. Do not repeatedly retry the currently broken proxy transcript
helper. These ambiguous spans stay unresolved for Pass 2/direct-audio recovery
rather than being guessed.

Pass 1 remains IN_PROGRESS. Do not submit READY until every index 0-2539 has
been reviewed in Pass 1 and then again in Pass 2.


### Source 87 caption validation Pass 1 — chunk 3 checkpoint — 2026-10-06

Pass 1 has advanced through immutable WhisperX word index 420 inclusive.

Durable progress:
- reviewed indexes: 0-420;
- reviewed words: 421 / 2540 (~16.57%);
- next Pass-1 word index: 421;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`;
- ledger commit for this chunk: `7b35cc0cff62284ba0a0a983a8680d0365a90afd`.

Chunk-3 review covered indexes 281-420 word by word.

Confirmed corrections:
- 302-306: malformed WhisperX `Number one, finish his next.` -> verified
  `Number one, finishes next.`;
- 344: `Megami` -> `Megumi`;
- 409: `Shoko-Khan.` -> `Shoko.`.

New ambiguity retained rather than guessed:
- 314-321: malformed race-order line; Groq omits racer names while supporting
  subtitle/script references include Nakaoka/Tanaka;
- 346-348: Groq supports `Who's Megumi?` while subtitle/script references use
  `Who's that?`; exact English-dub wording remains unresolved.

Indexes 349-389 are classified for Pass 1 as non-speech suppression because the
interval is the opening/title-card music block and both ASR outputs are divergent
lyric/music text that should not become dialogue captions.

The known 285-295s doctor / reverse-cursed-energy / Shoko dialogue remains
present in WhisperX timing. Groq's omission does not affect the immutable
coverage baseline.

Notification rule reconfirmed by the user:
- after every bounded caption-validation phase/chunk, send an
  `ACTION_REQUIRED` notification with completed progress and the exact next
  word index;
- do not rely on the user monitoring the chat to know when the next phase can
  start.

Pass 1 remains IN_PROGRESS. Continue from word index 421.


### Source 87 caption validation Pass 1 — chunk 4 checkpoint — 2026-10-06

Pass 1 has advanced through immutable WhisperX word index 589 inclusive.

Durable progress:
- reviewed indexes: 0-589;
- reviewed words: 590 / 2540 (~23.23%);
- next Pass-1 word index: 590;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`;
- ledger commit for this chunk: `8d3df3e4227fb23eae9cef2dd681fcb1a59be58e`.

Chunk-4 review covered indexes 421-589 word by word through a natural dialogue
boundary.

Confirmed lexical corrections in this chunk:
- 425-428: normalize Shoko's phonetic explanation to canonical
  `fwoo` / `hyoi` spelling;
- 444-445: `You're scum!` -> `You scum!`;
- 446: `When` -> `If` in the English-dub threat line;
- 466: `Rico` -> `Riko`;
- 491-497: `crazy things` -> `crazy bangs`;
- 522: `writing` -> `riding`;
- 533: possessive nickname `Bang's` -> `Bangs'`;
- 557: `Brad` -> `brat`.

Index 498 remains Pass-1 AMBIGUOUS because WhisperX contains a short `Ah!`
vocalization that Groq/supporting transcript sources omit. Do not guess whether
it belongs in production captions until Pass 2/direct-audio evidence.

All other indexes in 421-589 were explicitly reviewed and retained unchanged.

Completion-notification rule tightened by the user:
- after every bounded caption-validation phase/chunk, send the completion
  `ACTION_REQUIRED` event through the platform's Telegram notification path;
- the user should not need to monitor the chat to know a chunk is complete;
- include the exact next word index in the Telegram message.

Pass 1 remains IN_PROGRESS. Continue from word index 590.


### Telegram completion delivery lane status — 2026-10-06

The user requires every bounded caption-validation phase to finish with a
Telegram bot notification rather than relying on chat monitoring.

For source 87 Pass 1 chunk 4:
- durable caption checkpoint completed through word index 589;
- next word index is 590;
- Telegram `ACTION_REQUIRED` request was created as control issue #992 with
  idempotency key
  `source87-caption-pass1-chunk4-telegram-complete-20261006-v1`;
- at the latest check, issue #992 had not yet been picked up by the local
  control-agent and had no processing/result comment;
- prior chunk notification issues #990 and #991 were also still open with no
  processing comments.

Therefore do **not** claim Telegram delivery for these events yet. Treat the
notification as queued at GitHub-control level until the local control-agent
acknowledges it and the Spring notification outbox returns an event status.

The caption-review work itself is durable and must not be repeated:
Pass 1 coverage is 0-589; continue from word index 590.


### Source 87 caption validation Pass 1 — chunk 5 checkpoint — 2026-10-06

Pass 1 has advanced through immutable WhisperX word index 760 inclusive.

Durable progress:
- reviewed indexes: 0-760;
- reviewed words: 761 / 2540 (~29.96%);
- next Pass-1 word index: 761;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`;
- ledger commit for this chunk: `8978e6f84ffaee2677b51a4fd6c9cd6aca3647ee`.

Chunk-5 review covered indexes 590-760 word by word through the end of Yaga's
`Riko Amanai's demands` line.

Confirmed lexical correction:
- index 758: `RICO` -> `Riko`.

New Pass-1 ambiguous spans retained rather than guessed:
- 591: exact `because` versus contracted `'cause`;
- 598-600: duplicate `Listen up. up.`; supporting episode transcripts favor one
  `Listen up!`, but direct audio is still unavailable;
- 698: short `Uh...` / `Oh!` realization vocalization;
- 715: interruption syllables rendered inconsistently as
  `Hat-a-da!` / `Ah-tah-tah!` / `Ah-dah-dah!`;
- 724-725: overlapping duplicate `I'm I'm`; Groq has a single `I'm`.

All remaining indexes in 590-760 were explicitly reviewed and retained unchanged
for Pass 1.

Per the user's notification rule, every completed caption-review chunk must send
one Telegram-path `ACTION_REQUIRED` event after the durable checkpoint and docs
are saved. Continue Pass 1 from word index 761.


### Caption-validation coordination — S02E03 claimed — 2026-10-06

S02E03 / sourceContentId 88 is waiting at `CAPTION_VALIDATION` with analysis proxy `anime-analysis-fa0c5d4d5581ff2b-7c80c32d4d.mp4`. It is now claimed for phased ChatGPT Pass 1 caption validation in `docs/transcript-verification/source-88-pass1-ledger.json`; other chats must not duplicate this episode while that ledger is active. S02E02 / source 87 remains separately in progress in its own ledger. Verification-context control issue #1073 was queued to obtain the immutable timing-authoritative word context before the first contiguous review range begins.


### Source 87 caption validation Pass 1 — chunk 6 checkpoint — 2026-10-06

Pass 1 advanced through immutable WhisperX word index 972 inclusive before the
current phase.

Durable progress at that checkpoint:
- reviewed indexes: 0-972;
- reviewed words: 973 / 2540 (~38.31%);
- next word index was 973;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`.

Confirmed corrections in the 761-972 block include canonical names/terms:
`Satoru`, `Riko`, `Suguru`, `Mei`, and `exorcised`. Exact uncertain
short vocalizations remain ambiguous for Pass 2.

### Source 87 caption validation Pass 1 — chunk 7 checkpoint — 2026-10-06

Pass 1 has now advanced through immutable WhisperX word index 1140 inclusive.

Durable progress:
- reviewed indexes: 0-1140;
- reviewed words: 1141 / 2540 (~44.92%);
- next Pass-1 word index: 1141;
- ledger: `docs/transcript-verification/source-87-pass1-ledger.json`;
- chunk-7 ledger commit:
  `6fe3291d087c14327c5bd62cf2b76a6aeb3f61f3`.

Chunk 7 covered indexes 973-1140 word by word.

Confirmed lexical corrections:
- 974: `Amonai?` -> `Amanai?`;
- 1008: `Sataru,` -> `Satoru,`;
- 1026: `He` -> `I` in Riko's first-person line;
- 1046: `He` -> `I` in Kuroi's first-person line;
- 1098-1101: malformed `Jujit Jiu-Jitsu too high?` -> `Jujutsu High?`.

Pass-1 ambiguous spans retained:
- 1033-1043: low-confidence/repeated wording in Riko's friends/stalkers line;
- 1087-1088: overlapping duplicate `What What` where supporting evidence
  contains one `What?`.

All other indexes in 973-1140 were explicitly reviewed and retained unchanged.
Continue source 87 Pass 1 from word index 1141. Do not submit READY until Pass 1
and Pass 2 both cover all 2540 immutable baseline indexes.

### JJK Season 2/3 preprocessing inventory reconciliation — 2026-10-06

Local inventory is now complete by filename count:
- Season 2: 23 downloaded episode files, E01-E23;
- Season 3: 12 downloaded episode files, E01-E12.

Season 2 source mapping:
- E01=86, E02=87, E03=88, E04=89, E05=90, E06=91,
  E07=96, E08=97, E09=92, E10=98, E11=99, E12=100,
  E13=101, E14=102, E15=103, E16=104, E17=93, E18=105,
  E19=106, E20=107, E21=108, E23=109;
- E22 currently has no valid source ID because the local MKV is corrupt.

Season 3 source mapping:
- E01=110, E02=111, E03=112, E04=94, E05=113, E06=114,
  E07=115, E08=116, E09=95, E10=117, E11=118, E12=119.

Queue requests:
- Season 3 all-12 idempotent preprocessing batch is control issue #1059,
  idempotency key `jjk-s03-all12-preprocess-reconcile-20261006-v1`;
- Season 2 valid-22 idempotent preprocessing batch is control issue #1061,
  idempotency key `jjk-s02-e01-e22-preprocess-reconcile-20261006-v1`;
  despite the issue title, its ID set is all valid Season-2 episodes except
  corrupt E22, and includes E23/source 109;
- both batch requests were still waiting in the mutating control lane at the
  latest check and must not be duplicated.

S02E22 blocker is confirmed, not speculative:
- file:
  `[Yameii] Jujutsu Kaisen - S02E22 [English Dub] [CR WEB-DL 1080p] [65CFF3CC].mkv`;
- repeated ingest returns HTTP 500;
- direct media inspection reports byte-zero Matroska/EBML corruption:
  `invalid as first byte of an EBML number`,
  `EBML header parsing failed`,
  and `Invalid data found when processing input`;
- do not retry ingest/preprocess against this same file;
- E22 must be replaced/redownloaded before it can enter preprocessing.

Current observed partial-preprocessing state includes multiple Season-2 episodes
already at `WAITING_FOR_CAPTION_VALIDATION / CAPTION_VALIDATION`, with analysis
proxy, audio and video complete but transcript verification and episode
intelligence incomplete. S03E09/source 95 had no workflow at the pre-batch status
check and therefore definitely needs the Season-3 batch to create/queue it.

Caption-validation coordination:
- source 87 remains owned by
  `docs/transcript-verification/source-87-pass1-ledger.json`;
- source 88/S02E03 has now been claimed independently in
  `docs/transcript-verification/source-88-pass1-ledger.json`;
- do not duplicate source-88 caption work from this chat.


### JJK Season 2/3 preprocessing batches accepted — 2026-10-06

Both idempotent season reconciliation batches were accepted by the running
platform with HTTP 202.

Season 2 valid-local-file result (control issue #1061):
- S02E01 / source 86 is already `READY / PREPROCESSING_COMPLETED`;
- 20 episodes are queued/resumed at `CAPTION_VALIDATION` with analysis proxy,
  audio and video preprocessing already complete:
  E02-E12, E14-E21 and E23;
- S02E13 / source 101 is queued at `ANALYSIS_PROXY` and still needs the
  expensive preprocessing stages;
- S02E22 remains excluded because its local MKV has a corrupt EBML/Matroska
  header and cannot be ingested;
- therefore all 22 valid Season-2 local episodes are now reconciled into the
  workflow, and only E22 requires source-file replacement before it can join.

Season 3 result (control issue #1059):
- all 12 downloaded episodes now have persisted workflows;
- S03E04 / source 94 resumes at `CAPTION_VALIDATION` with proxy/audio/video
  already complete;
- S03E01, E02, E03, E05, E06, E07, E08, E09, E10, E11 and E12 were queued at
  `ANALYSIS_PROXY`;
- S03E09 / source 95 previously had no workflow, and the batch created workflow
  32 for it.

Season-3 correctness guard:
- the active branch contains a required fix that prefers dialogue closed
  captions where appropriate and replaces sparse signs-only SourceSegments with
  full WhisperX dialogue;
- the earlier deploy attempt failed only because updater.log was temporarily
  locked;
- the updater listener is healthy;
- a fresh deployment request was accepted as control issue #1080 before S03E01
  completed AUDIO_PREPROCESSING;
- at the latest check S03E01/source 110 had completed ANALYSIS_PROXY and was
  still queued at AUDIO_PREPROCESSING with audioCompletedAt=null;
- updater logs then advanced into a fresh build of candidate
  `cda335b27a1b`; do not submit another deployment request while that build is
  active.

Do not claim Season 3 preprocessing is fully complete merely because it is
queued. The new workflows must advance through analysis proxy, audio, video,
mandatory ChatGPT caption validation and episode intelligence.


### Season 3 dialogue-segment safety deployment complete — 2026-10-06

The Season-3 preprocessing queue is now protected by the required dialogue
segment fix.

Deployment:
- fresh update request: control issue #1080;
- local updater validation completed successfully;
- deployed runtime SHA:
  `cda335b27a1b072b0ba101a90bcbf94a288bdc83`;
- stack replacement completed successfully at 2026-10-06 15:58:59 local
  updater time;
- no pending updater request remains.

The deployed code includes:
- dialogue/closed-caption preference improvements in local episode handling;
- replacement of sparse signs-only existing SourceSegments with full WhisperX
  dialogue when the existing text is materially too sparse;
- focused materializer tests covering sparse-sign replacement.

Safety timing:
- before deployment S03E01/source 110 had completed ANALYSIS_PROXY only and was
  queued at AUDIO_PREPROCESSING with `audioCompletedAt=null`;
- after deployment it remained `QUEUED / AUDIO_PREPROCESSING`,
  `retryCount=0`, no error, and `audioCompletedAt=null`;
- therefore S03E01 did not complete audio/segment materialization on the old
  runtime and will enter that stage under the fixed runtime.

Season preprocessing phase terminal summary:
- Season 2 local inventory: 23 files;
- S02E01 is already fully READY;
- S02E02-E12, E14-E21 and E23 are queued/resumed at CAPTION_VALIDATION;
- S02E13 is queued at ANALYSIS_PROXY;
- S02E22 cannot be queued because the downloaded MKV is corrupt at its EBML
  header and must be replaced/redownloaded;
- Season 3 local inventory: 12 files;
- all 12 now have workflows queued/reconciled;
- S03E04 resumes at CAPTION_VALIDATION;
- the other 11 Season-3 episodes are queued from ANALYSIS_PROXY, with S03E01
  already having completed ANALYSIS_PROXY and waiting at AUDIO_PREPROCESSING.

Source-87 caption-validation phase terminal summary:
- Pass 1 reviewed indexes 0-1140;
- reviewed words: 1141 / 2540 (~44.92%);
- next word index: 1141;
- durable ledger:
  `docs/transcript-verification/source-87-pass1-ledger.json`.

Per the user's explicit workflow rule, send one Telegram-path
`ACTION_REQUIRED` notification after this durable checkpoint and then stop
until the user explicitly requests continuation.


### Phase-complete Telegram event status — 2026-10-06

For the completed source-87 caption/preprocessing reconciliation phase:
- control issue #1090 executed `notification.send`;
- Spring accepted the ACTION_REQUIRED event with HTTP 202;
- notification event ID: 356;
- current returned status: `PENDING`.

Do not claim Telegram delivery until the outbox/provider confirms delivery. The
phase itself is durably complete; the notification has been successfully queued
into the platform notification path.


### Recurring next-Short SOP established — 2026-10-06

The user is transitioning the Content Platform into regular, repeatable anime
Short production.

Canonical procedure:
- `docs/NEXT_SHORT_CREATION_SOP.md`.

When the user says "create the next Short", ChatGPT should execute that ordered
cycle rather than asking the user to choose the topic/episode when sufficient
platform evidence exists.

The SOP now explicitly covers:
- latest-repository/code synchronization;
- runtime/capability checks;
- real YouTube performance refresh and hypothesis generation;
- existing idea-backlog reconciliation;
- local source/readiness inspection;
- current fandom/trend research;
- mandatory same-episode / cross-episode / cross-anime / experimental breadth
  attempts;
- winner selection by viewer value rather than easiest implementation;
- preprocessing and paid-GPU/source approval gates;
- the canonical proxy -> audio -> video -> caption validation -> episode
  intelligence readiness order;
- mandatory two-pass full-episode caption validation;
- actual source/visual evidence inspection before final scripting;
- claim/factual-boundary verification;
- script/story lock before exact scene engineering;
- exact source ranges, framing, captions, narration/audio intent and persisted
  CreativePlan;
- full pre-render QA;
- one persistent render job;
- rendered-artifact retrieval and complete output QA;
- limited evidence-driven rerenders;
- final artifact/Telegram handoff;
- same-turn repository durability updates and the next real-performance feedback
  loop.

Routine production should be autonomous except for genuine approval/dependency
gates such as paid/cloud GPU launches, enabling paid services, obtaining missing
source media for a materially better idea, changing cost/security ceilings, and
YouTube publication/write approval while publication remains disabled.

### Recurring SOP refinements accepted — 2026-10-06

The user refined the canonical recurring Short-production procedure. Current
binding rules are now recorded in `docs/NEXT_SHORT_CREATION_SOP.md`,
`docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`,
`docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`,
`docs/CURRENT_ANIME_SHORTS_STATE.md`, and `AGENTS.md`.

Key changes:
- local source preprocessing is operator-owned and source readiness must not
  artificially weaken idea selection;
- missing-source requests and paid-GPU approval requests must use Telegram
  ACTION_REQUIRED rather than relying on active chat monitoring;
- fandom/trend discovery is explicitly multi-platform, not Reddit-only;
- every mandatory breadth-pass idea is persisted for future chats;
- caption validation remains phased/two-pass with Telegram continuation after
  every durable phase, and inactive prior-chat ownership may be taken over from
  the last persisted index;
- Episode Intelligence is reference context only; exact visual accuracy and
  subject position require direct source-media inspection;
- portrait crop/pan/tracking/reframing is preferred over FIT_BLUR whenever it
  can preserve the full useful scene;
- direct rendered-media access should be used when available; if an attachment
  is required for QA, request it through Telegram ACTION_REQUIRED;
- repository durability is strictly enforced after **every** numbered SOP
  stage. Per-run ledgers live under `docs/short-production-runs/`.

The per-run ledger convention is documented at
`docs/short-production-runs/README.md`.

### Rendered-Short direct-access validation — 2026-10-06

The user requires every blocker, regardless of size, to be communicated through
the platform Telegram notification path. Any code/renderer/model/media/caption/
framing/audio limitation that prevents ChatGPT from reaching the quality level
it wants is also a blocker and must be surfaced rather than silently accepted.

Live rendered-media validation:
- control issue #1095: local GENERATED_VIDEO artifact listing succeeded;
- locally present reviewable generated Shorts include Geto/Gojo engagement-bait
  v1/v2, Toji/Gojo v10/v11 and the source-86 story-compression render;
- #1096: local generated-video metadata succeeded;
- #1097: real JPEG frame bytes were returned from the local rendered MP4 and
  ChatGPT successfully consumed one frame;
- #1103: generated-video shot/framing analysis succeeded;
- direct local generated-video visual QA is therefore operational without R2.

Remaining quality/autonomy blocker:
- #1101 confirmed the deployed `review.audio` control rejects
  GENERATED_VIDEO and requires ANALYSIS_PROXY;
- #1099 confirmed the private R2 bridge for historical media job #22 is still
  server-side AVAILABLE;
- the current ChatGPT runtime cannot directly fetch the private R2 MP4 through
  its available network surface;
- therefore complete autonomous final audio/mix/full-playback QA is not yet
  available even though visual QA is.

This blocker was reported through Telegram-path control issue #1100.
Spring accepted notification event #378 with HTTP 202 and status PENDING at the
time of recording. Do not claim Telegram delivery until provider/outbox status
shows DELIVERED.

Small historical blocker:
- #1098 showed media job #28's exact historical MP4 is no longer present, so
  its rendered-access state is FAILED;
- this does not block current production or review of currently local generated
  Shorts;
- per the all-blockers rule, a separate INFO notification was queued through
  control issue #1104.

Canonical details:
- `docs/RENDERED_SHORT_ACCESS.md`;
- `docs/FUTURE_SCOPE.md` tracks the generated-video audio/full-media review
  gap.

### Rendered review density and audio-perception test — 2026-10-07

The user explicitly authorized increasing the rendered-frame review limit when needed. The old 18-sample ceiling is considered too sparse for final Short QA. Repository code/tests now allow a bounded maximum of 60 `review.frames` samples per request. Use multiple chronological windows when needed; 60 samples do not equal full-motion playback.

Live proxy-audio test #1106 proved `review.audio` can extract real audio from an ANALYSIS_PROXY. It returned a 12-second `audio/mpeg` payload, but the current ChatGPT control path exposed it only as base64 text. No active project tool in this ChatGPT session delivered the clip as model-consumable audio, so direct auditory review is **not** available and must not be claimed.

`mcp.tunnel.status` test #1112 found both tunnel health/readiness URLs unreachable while the old control-agent calculation incorrectly reported READY. The false-READY bug is fixed in repository commits `df5f1a520e72` and `8af15e4aef63`; revalidate after deployment.

Canonical details are in `docs/RENDERED_SHORT_ACCESS.md`, `docs/CHATGPT_MEDIA_BRIDGE.md`, `docs/PLATFORM_CAPABILITIES.md`, and `docs/CURRENT_ANIME_SHORTS_STATE.md`.

### Dense-frame/audio-access Phase 2 completed — 2026-10-07

Runtime deployment is now
`766a41d85adcc8a0e48dfa9a2551bb4b554541bf`.

Important validated state:
- GENERATED_VIDEO frame review accepts up to 60 samples per request;
- use repeated chronological windows for dense final QA;
- ANALYSIS_PROXY audio extraction works but this ChatGPT control path exposes
  the audio only as base64 text, not direct model audio;
- historical Secure MCP Tunnel testing already proved tunnel reachability and
  successful media-bridge tool invocation;
- the same historical test also proved that the active ChatGPT connector did
  not expose the returned MCP AudioContent block to the model;
- therefore tunnel reachability and audio perception are separate issues;
- do not reactivate/redesign the tunnel solely to solve direct listening;
- the `mcp.tunnel.status` false-READY bug is fixed/deployed; an absent tunnel
  sidecar now correctly reports UNAVAILABLE (#1133).

The user explicitly requested no tunnel changes in this phase. Preserve that
decision until there is new product/runtime evidence that MCP audio content is
actually model-consumable.

### Tunnel production-path rollback — 2026-10-07

The user decided Secure MCP Tunnel has no current production value because its
required purpose was direct audio listening, and historical validation already
proved that the ChatGPT connector did not expose MCP AudioContent to the model.

Current authoritative rule:
- tunnel is not part of the active production path;
- do not spend time starting/configuring/debugging it for normal Short work;
- keep historical bridge/tunnel code dormant for possible future reuse only;
- the tunnel-status observability code/test added during the immediately prior
  phase were reverted before redeployment;
- keep the 60-frame rendered-review enhancement.

Revisit the tunnel only if ChatGPT/OpenAI later provides a model-consumable MCP
audio path and that capability is empirically validated.

### Tunnel rollback deployed and validated — 2026-10-07

Authoritative runtime state after the user's rollback decision:
- deployed SHA:
  `a32596abbc1089075db2cac5fb2b8ae84bdfc86d`;
- the tunnel-status observability code/test added in the preceding phase are
  reverted;
- Secure MCP Tunnel remains outside the active production path;
- updater removed inactive bridge/tunnel runtime containers during deployment;
- 60-frame rendered-video visual review remains deployed and was revalidated
  live through control issue #1144 with HTTP 200.

Do not reintroduce tunnel work merely for audio listening. Historical testing
already proved that tunnel transport can work while the ChatGPT connector still
fails to deliver MCP AudioContent to the model.

### Active next-Short run caption phase — 2026-10-07

Active production lineage:
- run ledger:
  `docs/short-production-runs/2026-10-07-next-short-001.md`;
- selected concept:
  **Maki's massacre needs three verdicts, not one**;
- selected source:
  JJK S03E04 / sourceContentId 94.

The recurring SOP has completed Stages 1-10. Stage 11 is active and paused at
the mandatory caption-validation phase boundary.

Source94 Pass 1 progress:
- full immutable WhisperX word count: 1877;
- reviewed indexes 0-140 inclusive;
- 141 words / 7.51%;
- next index: **141**;
- one retained opening ambiguity;
- one confirmed correction:
  `shadow Vokotsu` -> `shadow of Okkotsu`;
- durable ledger:
  `docs/transcript-verification/source-94-pass1-ledger.json`.

Telegram ACTION_REQUIRED continuation:
- eventId=389;
- accepted HTTP 202;
- returned PENDING.

Do not continue source94 caption validation until the user explicitly asks to
continue. When they do, resume Pass 1 from immutable word index 141 rather than
restarting or rediscovering the run.

### Active next-Short source94 Pass 1 phase 3 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourced from JJK S03E04 / sourceContentId 94.

Stage 11 caption-validation progress after the user's latest continuation:
- immutable WhisperX word count: 1877;
- Pass 1 explicitly reviewed through index **477**;
- reviewed words: **478 / 1877 (25.47%)**;
- next index: **478**;
- phase-3 corrections: index 334 `my...` -> `Mai.`; index 388 `Megami` -> `Megumi`;
- index 320 standalone `It` remains PASS1_AMBIGUOUS because supporting evidence conflicts and direct model listening is unavailable;
- cumulative Pass-1 ambiguity count: 2;
- cumulative confirmed correction count: 7.

Fresh persisted context came from control issue #1145. Actual proxy frames were consumed through #1146/#1147. Direct model-consumable audio remains unavailable and was not claimed.

Durable source ledger: `docs/transcript-verification/source-94-pass1-ledger.json`.
The next work after the required Telegram phase notification and explicit user continuation is source94 Pass 1 from immutable word index **478**.

Source94 phase-3 continuation notification:
- control issue #1148;
- eventId 391;
- HTTP 202 / returned PENDING;
- exact next immutable word index: **478**.

The phase is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.

### Active next-Short source94 Pass 1 phase 4 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **638**;
- reviewed words: **639 / 1877 (34.04%)**;
- next index: **639**;
- cumulative confirmed correction decisions: 13;
- cumulative unresolved Pass-1 ambiguities: 4.

Phase-4 review used the persisted verification context, English-dub transcript/context evidence and actual analysis-proxy frames from control issue #1149. Direct model-consumable audio remains unavailable and was not claimed.

Important new phase-4 decisions:
- correct `Soturu`/`Saturu` -> `Satoru`;
- correct `power balance between clan` -> `...between clans`;
- remove spurious low-confidence `I've` from `You haven't read the notices...`;
- correct `Afterwards, to trust...` -> `Afterwards, the trust...`;
- repair malformed indexes 602-626 to the complete Naobito/Ogi question;
- keep indexes 490-491 and 589 ambiguous rather than guessing exact wording.

A narrow optional local lexical recheck (#1150) was started but was not required to force unresolved wording. Redundant queued rechecks #1151/#1152 were cancelled before processing to avoid wasting local media-worker capacity.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-4 Telegram continuation checkpoint, resume only from immutable word index **639** after explicit user instruction.

Source94 phase-4 continuation notification:
- eventId **392**;
- HTTP 202 / returned PENDING;
- canonical processing control issue #1148; duplicate #1153 resolved to the cached same result;
- exact next immutable word index: **639**.

Phase 4 is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.

### Active next-Short source94 Pass 1 phase 5 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **801**;
- reviewed words: **802 / 1877 (42.73%)**;
- next index: **802**;
- cumulative confirmed correction decisions: 15;
- cumulative unresolved Pass-1 ambiguities: 5.

Phase-5 review used the persisted verification context, supporting English-dub/subtitle context evidence and actual source94 analysis-proxy frames from control issue #1154.

Important phase-5 decisions:
- index 760 `jiu-jutsu` -> `jujutsu`;
- indexes 771-772 restore omitted `one` in `except one`;
- indexes 663-665 sword-break overlap remains ambiguous because supporting transcripts conflict on the exact overlapped wording and visuals cannot establish lexical content.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-5 Telegram continuation checkpoint, resume only from immutable word index **802** after explicit user instruction.

Source94 phase-5 continuation notification:
- control issue #1155;
- eventId **393**;
- HTTP 202 / returned PENDING;
- exact next immutable word index: **802**.

Phase 5 is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.

### Telegram notification presentation upgrade committed; deploy pending — 2026-10-07

User decision: increase Content Platform Telegram notification capacity from the
historical short-body caps to a conservative 4000-visible-character total
message budget and make notifications more presentable with a real title.

Repository implementation:
- `TelegramMediaJobNotificationSender` now budgets up to 4000 visible
  characters per Telegram `sendMessage`, leaving headroom below Telegram's
  4096-character upstream limit;
- the first/title section is rendered bold with Telegram HTML `parse_mode`;
- dynamic title/body content is HTML-escaped before transport;
- supplied paragraph breaks are preserved;
- long platform bodies are truncated only at the overall 4000-character
  boundary, with title and elapsed-time footer preserved;
- the previous 180-character generic-body and 140-character failed-render error
  sender caps are removed;
- explicit task titles are now honored when supplied, otherwise the existing
  friendly generated task title remains the fallback;
- existing inline action buttons remain unchanged;
- tests were added for 4000-character budgeting, explicit task titles, HTML
  escaping/bold-title rendering and detailed errors.

Relevant commits:
- formatter implementation: `cfb32a40850970e527a00399681261796f7783fa`;
- formatter tests: `bafb2d97da61e91bca17ad7548244c9cf524ebcb`;
- notification docs: `23d71530ee69e719f94c61f74d087f83704ce7e8`;
- capability index: `b5d71ec29fe690a7799feea5efcd948a7cfca28d`.

Deployment state:
- control issue #1159 accepted the local updater request;
- updater status remained `UPDATE_PENDING` with the old deployed SHA
  `a32596abbc1089075db2cac5fb2b8ae84bdfc86d`;
- listener status subsequently returned `STOPPED` with no heartbeat in control
  issue #1163;
- therefore do not claim this Telegram formatter is deployed yet;
- restart the manual work-session updater listener, then continue the already
  pending update request rather than creating a duplicate deployment;
- blocker notification issue #1164 was accepted into the notification outbox as
  eventId 395 / PENDING.

After the listener is active again, verify the local updater tests/build,
confirm the deployed SHA advances to the current branch, then send one real
`notification.send` test containing a custom title, paragraph breaks and
literal HTML-sensitive characters to prove the runtime presentation path.

### Active next-Short source94 Pass 1 phase 6 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **964**;
- reviewed words: **965 / 1877 (51.41%)**;
- next index: **965**;
- cumulative confirmed correction decisions: 18;
- cumulative unresolved Pass-1 ambiguities: 7.

Phase-6 review used the persisted verification context, supporting English-dub/subtitle evidence and actual source94 analysis-proxy frames from control issue #1158.

Important phase-6 decisions:
- 884 `soul` -> `sole`;
- 943-945 restore the omitted Maki response `Wait! What are you talking about? Just come back here!`;
- 963 `Jiu-Jutsu` -> `Jujutsu`;
- 870-879 remains ambiguous because the baseline and English-audio ASR are grammatically broken while subtitle/context supplies only semantic reconstruction;
- 894-897 remains ambiguous because the omitted `This ... sucks` line differs on the word `really` across supporting sources.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-6 Telegram continuation checkpoint, resume only from immutable word index **965** after explicit user instruction.

Source94 phase-6 continuation notification:
- control issue #1165;
- eventId **396**;
- HTTP 202 / returned PENDING;
- exact next immutable word index: **965**.

Phase 6 is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.

### Telegram presentation upgrade deployed — 2026-10-07

The previously pending Telegram notification formatter upgrade is now live.

Deployment result:
- updater listener recovered and processed the existing pending update request;
- local deploy gate passed 91 tests with 0 failures/errors;
- deployed platform SHA:
  `38b1ece09e53d98aa275d48b52ef25a7ea04e33f`;
- compare checks confirmed this deployed SHA descends from the Telegram formatter,
  formatter-test and capability-documentation commits.

Live behavior now includes:
- 4000-visible-character total Telegram notification budget;
- explicit compact title support;
- bold title rendering through safe Telegram HTML;
- preserved body paragraph breaks;
- escaped dynamic HTML-sensitive content;
- removal of the old 180-character generic-body and 140-character failed-render
  sender caps;
- existing inline action buttons remain supported.

Runtime smoke test:
- control issue #1169 submitted a 752-character INFO notification with an
  explicit title, multiple paragraphs and literal HTML-sensitive text;
- Spring accepted it as durable outbox eventId 397 / HTTP 202 / PENDING;
- the current control surface exposes outbox acceptance but not a final Telegram
  provider-delivery receipt, so future chats must distinguish those states.

No GitHub-hosted Actions were used; the normal local updater gate remained the
authoritative validation/deployment path.

### Active next-Short source94 Pass 1 phase 7 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **1128**;
- reviewed words: **1129 / 1877 (60.15%)**;
- next index: **1129**;
- cumulative confirmed correction decisions: 21;
- cumulative unresolved Pass-1 ambiguities: 7.

Phase-7 review used the persisted verification context, supporting English-dub/subtitle evidence and actual source94 analysis-proxy frames from control issues #1168 and #1170.

Important phase-7 decisions:
- remove duplicate overlapping `pact.` at 976-981;
- 1010 `Jiu-Jutsu` -> `Jujutsu`;
- extend the originally planned phase boundary through index 1128 because WhisperX omitted the entire `Big sister? / Mai! / Wake up!` grief passage between immutable indexes 1121 and 1122;
- restore that omitted passage and correct `Spirits were exercised?` -> `The cursed spirits were exorcised?` over the existing authoritative timing span without inventing per-word timestamps;
- retain `Okay, I get it!` at 1079-1082 because a single conflicting automated transcript's possible leading `It's` is not strong enough to override the baseline in Pass 1.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-7 Telegram continuation checkpoint, resume only from immutable word index **1129** after explicit user instruction.

Source94 phase-7 continuation notification:
- control issue #1171;
- eventId **398**;
- HTTP 202 / returned PENDING;
- exact next immutable word index: **1129**.

Phase 7 is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.

### Active next-Short source94 Pass 1 phase 8 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **1286**;
- reviewed words: **1287 / 1877 (68.57%)**;
- next index: **1287**;
- cumulative confirmed correction decisions: 25;
- cumulative unresolved Pass-1 ambiguities: 8.

Phase-8 review used the persisted verification context, supporting English-dub/subtitle evidence and actual source94 analysis-proxy frames from control issue #1173.

Important phase-8 decisions:
- 1167 `Genichi` -> `Jinichi`;
- 1238-1240 normalize to singular/canonical `The Kukuru Unit`;
- 1241-1256 restore omitted `the Unit` in the unit-membership narration over the existing immutable timing span;
- 1273 `hay` -> `Hei`;
- 1161 remains PASS1_AMBIGUOUS because sources disagree on the exact cut-off challenge after `Come!`.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-8 Telegram continuation checkpoint, resume only from immutable word index **1287** after explicit user instruction.

Source94 phase-8 continuation notification:
- control issue #1174;
- eventId **400**;
- HTTP 202 / returned PENDING;
- detailed notification formatting was used as required by the current notification policy;
- exact next immutable word index: **1287**.

Phase 8 is complete and intentionally paused. Do not resume source94 caption work until the user explicitly asks to continue.


### Active next-Short source94 Pass 1 phase 9 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **1453**;
- reviewed words: **1454 / 1877 (77.46%)**;
- next index: **1454**;
- cumulative confirmed Pass-1 correction decisions: **34**;
- cumulative unresolved Pass-1 ambiguities: **10**.

Phase-9 review used the persisted verification context, supporting English-dub/subtitle evidence and actual source94 analysis-proxy frames from control issues #1176-#1179.

Important phase-9 decisions:
- 1319 malformed `Surrather` -> `Surround her!`;
- 1352-1355 restore `Hey, how's it coming along?`;
- 1362-1365 normalize to `That's Chojuro's technique.`;
- 1367 and 1371 `hay` -> canonical `Hei`;
- 1388 `High` -> `High's`;
- 1397-1403 restore `How is she still moving after taking Chojuro's attack?`;
- 1404-1405 `She's passed` -> `She's fast!`;
- 1424 `Genichi` -> `Jinichi`;
- 1406-1410 remains ambiguous because supporting sources disagree on omitted guard-line words;
- a confirmed real dialogue block exists inside the ~81.79s WhisperX timing gap between indexes 1420 and 1421. Exact missing dub wording/timing remains unresolved and must not be fabricated.

The timing-gap quality limitation was sent through the platform notification path via control issue #1181. A focused local lexical recheck was requested via #1180 but is supporting evidence only and was not treated as direct listening.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-9 Telegram continuation checkpoint, resume only from immutable word index **1454** after explicit user instruction.

Phase 9 is complete and intentionally paused once the required ACTION_REQUIRED notification is recorded. Do not advance source94 beyond Stage 11 until full Pass 1 + Pass 2 verification is READY.

Source94 phase-9 notification reconciliation:
- transcript-gap blocker notification: control issue #1181, eventId **402**, HTTP 202 / returned PENDING;
- focused local lexical recheck #1180 failed HTTP 500 and was not used as evidence;
- phase-complete ACTION_REQUIRED notification: control issue #1182, eventId **403**, HTTP 202 / returned PENDING;
- exact resume index: **1454**;
- wait for explicit user continuation before further Pass-1 caption work.

### Active next-Short source94 Pass 1 phase 10 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected source remains sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **1616**;
- reviewed words: **1617 / 1877 (86.15%)**;
- next index: **1617**;
- cumulative confirmed Pass-1 correction decisions: **41**;
- cumulative unresolved Pass-1 ambiguities: **10**.

Phase-10 review used the persisted verification context, English-dub/subtitle supporting evidence and actual source94 analysis-proxy frames from control issues #1184-#1185.

Important phase-10 decisions:
- malformed Zenin-clan name tokens were normalized to `Zenin`;
- the collapsed count token was restored to the corroborated spoken count plus the first omitted `You!`, using the existing broad timing anchor only;
- `Satu` -> `Satoru`;
- Naoya's two repeated self-comparison lines were repaired to the corroborated wording;
- `Projections Source` -> `Projection Sorcery`;
- `Force is wait time speed` -> `Force is weight times speed`;
- no new ambiguity was added; subtitle-only translation variants were not allowed to override dub-supported wording.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-10 Telegram continuation checkpoint, resume only from immutable word index **1617** after explicit user instruction.

Phase 10 is complete and intentionally paused once the required ACTION_REQUIRED notification is recorded. Do not advance source94 beyond Stage 11 until full Pass 1 + Pass 2 verification is READY.

Source94 phase-10 notification reconciliation:
- phase-complete ACTION_REQUIRED notification: control issue #1186, eventId **405**, HTTP 202 / returned PENDING;
- exact resume index: **1617**;
- wait for explicit user continuation before further Pass-1 caption work.

### Active next-Short source94 Pass 1 phase 11 — 2026-10-07

Active production run: `docs/short-production-runs/2026-10-07-next-short-001.md`.
Selected concept remains **Maki's massacre needs three verdicts, not one**, sourceContentId 94 / JJK S03E04.

Stage 11 caption-validation progress:
- immutable WHISPER_X / distil-large-v3 word count: 1877;
- Pass 1 explicitly reviewed through index **1783**;
- reviewed words: **1784 / 1877 (95.05%)**;
- next index: **1784**;
- cumulative confirmed Pass-1 correction decisions: **45**;
- cumulative unresolved Pass-1 ambiguities: **10**.

Phase-11 review used the persisted verification context, English-dub/subtitle supporting evidence and actual source94 analysis-proxy frames from control issues #1188-#1189.

Important phase-11 decisions:
- `124th` -> `1/24th` for Projection Sorcery;
- malformed `old man now, Beto` -> canonical `old man Naobito`;
- remove the overlapping `were are` alternative and use dub-supported `You are creating 24 motions per second`;
- restore the omitted mother/Naoya ending dialogue over the existing 1773-1783 timing span without fabricating per-word timing;
- no new ambiguity was added.

Direct model-consumable audio remains unavailable and was not claimed.

Durable ledger: `docs/transcript-verification/source-94-pass1-ledger.json`. After the phase-11 Telegram continuation checkpoint, resume only from immutable word index **1784** after explicit user instruction.

Phase 11 is complete and intentionally paused once the required ACTION_REQUIRED notification is recorded. Do not advance source94 beyond the current Stage-11 caption gate until the remaining Pass-1 words are reviewed.

Source94 phase-11 notification reconciliation:
- detailed ACTION_REQUIRED notification was submitted as control issue #1190;
- #1190 was still waiting at the checkpoint because prior short-monitor notification #1187 remained open in `CONTENT CONTROL PROCESSING`;
- no outbox eventId or provider-delivery claim is made until #1190 records a result;
- exact resume index remains **1784**;
- the caption phase itself is complete; only notification-path acceptance is delayed.


### Source94 next-Short caption verification — Pass 1 complete (2026-10-07)

The active next-Short run `docs/short-production-runs/2026-10-07-next-short-001.md` remains in SOP Stage 11 for JJK S03E04 / sourceContentId 94.

Pass 1 is now durably complete:
- immutable reviewed indexes: **0-1876**;
- reviewed words: **1877 / 1877 (100%)**;
- confirmed correction spans: **46**;
- unresolved Pass-1 ambiguity spans: **14**;
- next phase after explicit user continuation: **Pass 2 from immutable word index 0**;
- do not advance to Episode Intelligence, creative planning or rendering until the two-pass verification reaches READY.

The final Pass-1 phase discovered a second major timing-coverage defect: real English-dub epilogue speech exists inside the ~67.935s gap between index 1783 ending at ~1519.603s and index 1784 starting at ~1587.538s. Actual proxy frames and supporting English-dub evidence confirm the missing Maki/Mai epilogue, but there are no immutable word anchors inside the gap. The closing baseline also contains ASR garbage/hallucination over ending-theme/credit material and an early misaligned duplicate of preview-like words before the true preview begins around ~1671s. These findings are intentionally unresolved rather than given fabricated timings.

Reusable rule: caption validation must check **coverage/timestamp continuity and non-dialogue/foreign-language regions**, not only lexical spelling. Missing real dialogue without timing anchors and song/credit ASR hallucinations are production-caption blockers until a timing-safe resolution exists.


### Source94 next-Short caption verification — Pass 2 phase 1 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 / sourceContentId 94.

The user explicitly authorized Pass 2 to begin. Pass 2 phase 1 is now durably complete:
- immutable indexes reviewed: **0-140**;
- Pass-2 coverage: **141 / 1877 words (7.51%)**;
- next immutable index: **141**;
- source timing authority: WHISPER_X / distil-large-v3;
- no timing/index identity changed.

Second-pass outcome:
- index 0 remains unresolved because supporting evidence conflicts on a leading `Well,`;
- indexes 1-107 reconfirm unchanged;
- indexes 108-109 reconfirm `shadow of Okkotsu`;
- indexes 110-140 reconfirm unchanged.

New durable ledger: `docs/transcript-verification/source-94-pass2-ledger.json`.

Pass 2 is deliberately independent of Pass 1: earlier corrections are revalidated rather than automatically accepted. Actual persisted proxy frames for 102-170s were re-consumed in this Pass-2 chat. Direct model-consumable audio remains unavailable and was not claimed.

Do not advance source94 beyond Stage 11 until Pass 2 covers all 1877 indexes and the remaining ambiguity/timing-gap issues are reconciled sufficiently for the final verification contract.


### Source94 next-Short caption verification — Pass 2 phase 2 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 / sourceContentId 94.

Pass 2 phase 2 is durably complete:
- immutable indexes reviewed this phase: **141-300**;
- cumulative Pass-2 coverage: **0-300 / 1877 words (16.04%)**;
- next immutable index: **301**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguities: **1**;
- cumulative confirmed Pass-2 correction spans: **5**.

Second-pass results independently reconfirm:
- `Zenning` -> `Zenin`;
- omitted `in` in `it was in Naobito's will`;
- `Sotaru` -> `Satoru`;
- cleanup of the malformed `Does it even No matter ... Zenian Zenin ...` sentence to `Does it even matter what the members of the Zenin clan think about it?`;
- all remaining indexes 141-284 are unchanged after explicit second review.

Actual persisted proxy frames from 169-219s were re-consumed in the current Pass-2 chat. Direct model-consumable audio remains unavailable and was not claimed.

Durable Pass-2 ledger: `docs/transcript-verification/source-94-pass2-ledger.json`. Do not advance beyond Stage 11 until Pass 2 covers the full 1877-word baseline and all remaining ambiguity/timing-gap issues are reconciled.


### Source94 next-Short caption verification — Pass 2 phase 4 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 4 is durably complete:
- immutable indexes reviewed this phase: **461-626**;
- cumulative Pass-2 coverage: **0-626 / 1877 words (33.40%)**;
- next immutable index: **627**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **4**;
- cumulative confirmed Pass-2 correction spans: **14**.

Important second-pass decisions:
- reconfirm `Soturu` -> `Satoru` at 479;
- reconfirm singular `clan` -> plural `clans` at 488;
- keep 490-491 ambiguous rather than forcing `will fall` versus
  `we would fall behind`;
- remove the overlapping low-confidence `I've` from 505-515;
- reconfirm `Saturu` -> `Satoru` at 529;
- reconfirm `to` -> `the` at 553;
- keep index 589 ambiguous between `fault` and contextually plausible
  `vault`;
- reconfirm the malformed 602-626 Ogi/Naobito question as the complete
  English-dub question without changing timing anchors.

Evidence used:
- immutable verification context from control issue #1145;
- stored analysis-proxy frames from control issue #1149 / 316-401s, re-consumed
  for scene continuity;
- fresh Dailymotion English-audio transcript checks;
- fresh SubtitleCat / ForeverDreaming context checks.

Direct model-consumable audio remains unavailable and was not claimed. The
durable Pass-2 ledger is
`docs/transcript-verification/source-94-pass2-ledger.json`.

Do not advance beyond SOP Stage 11. The required ACTION_REQUIRED phase
notification is now confirmed delivered:
- control issue: **#1210**;
- Spring event: **#410**;
- terminal delivery check: **#1211**;
- provider/outbox status: **DELIVERED** on attempt 1.

Resume only from immutable word index **627** after explicit user continuation.


### Source94 next-Short caption verification — Pass 2 phase 6 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 6 is durably complete:
- immutable indexes reviewed this phase: **802-964**;
- cumulative Pass-2 coverage: **0-964 / 1877 words (51.41%)**;
- next immutable index: **965**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **7**;
- cumulative confirmed Pass-2 correction spans: **19**.

Notable decisions:
- preserve 870-879 as ambiguous rather than inventing missing connective wording;
- reconfirm `soul` -> `sole` at 884;
- preserve 894-897 as ambiguous because the missing dialogue is confirmed but
  supporting sources disagree on whether `really` is spoken;
- reconfirm the omitted Maki response in 943-945;
- reconfirm `Jiu-Jutsu` -> `Jujutsu` at 963.

Actual proxy frames from control issue #1158 were re-consumed for the matching
483-647s scene range. Fresh Dailymotion English-audio plus ForeverDreaming /
SubtitleCat context checks were used as supporting lexical evidence. Direct
model-consumable audio remains unavailable and was not claimed.

Resume only from immutable word index **965** after the next explicit user
continuation.


Source94 Pass 2 phase 6 notification is terminally delivered:
- control issue **#1213**;
- Spring event **#412**;
- terminal status check **#1214**;
- delivery status **DELIVERED** on attempt 1;
- next immutable Pass-2 word index remains **965**.

This phase is intentionally paused at the requested boundary. Resume only from
index 965 after explicit user continuation.


### Source94 next-Short caption verification — Pass 2 phase 7 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 7 is durably complete:
- immutable indexes reviewed this phase: **965-1128**;
- cumulative Pass-2 coverage: **0-1128 / 1877 words (60.15%)**;
- next immutable index: **1129**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **8**;
- cumulative confirmed Pass-2 correction spans: **22**.

Important decisions:
- reconfirm duplicate removal in `This goes beyond just pacts.`;
- reconfirm `Jiu-Jutsu` -> `Jujutsu` at index 1010;
- promote indexes 1079-1082 to ambiguity because supporting English-dub /
  subtitle streams disagree on the leading wording before `I get it!`;
- independently reconfirm the large missing grief sequence inside the
  726.846s-768.618s timing gap: `Big sister?`, repeated `Mai!` /
  `Wake up!` calls, then `The cursed spirits were exorcised? What? My body
  remembers.`;
- preserve immutable timing authority and do not fabricate per-word timestamps
  inside that missing-dialogue gap.

Actual proxy frames from #1168/#1170 were re-consumed for the matching 649-774s
scene range. Fresh Dailymotion English-audio and ForeverDreaming / SubtitleCat
context checks were used as supporting lexical evidence. Direct model-consumable
audio remains unavailable and was not claimed.

Resume only from immutable word index **1129** after the next explicit user
continuation.


Source94 Pass 2 phase 7 notification is terminally delivered:
- control issue **#1216**;
- Spring event **#414**;
- terminal status check **#1217**;
- delivery status **DELIVERED** on attempt 1;
- next immutable Pass-2 word index remains **1129**.

Resume only from index 1129 on the next continuation.


### Source94 next-Short caption verification — Pass 2 phase 8 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 8 is durably complete:
- immutable indexes reviewed this phase: **1129-1286**;
- cumulative Pass-2 coverage: **0-1286 / 1877 words (68.57%)**;
- next immutable index: **1287**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **9**;
- cumulative confirmed Pass-2 correction spans: **25**.

Important decisions:
- preserve index 1161 as ambiguous instead of choosing between the competing
  cut-off Ogi challenge variants;
- reconfirm `Genichi!` -> `Jinichi!` at index 1167;
- reconfirm singular/canonical `The Kukuru Unit.` at indexes 1238-1240;
- **do not carry forward** Pass 1's proposed `the Unit` insertion at
  indexes 1241-1256: both WhisperX and the strongest supporting English-audio
  transcript omit those words, while only subtitle/context sources include them;
- reconfirm `hay.` -> `Hei.` at index 1273;
- preserve immutable timing authority and do not fabricate missing token timing.

Actual proxy frames from control issue #1173 were re-consumed for the matching
774-870s scene range. Fresh Dailymotion English-audio plus ForeverDreaming /
SubtitleCat context and canonical terminology checks were used as supporting
lexical evidence. Direct model-consumable audio remains unavailable and was not
claimed.

Resume only from immutable word index **1287** after the next explicit user
continuation.


Source94 Pass 2 phase 8 notification is terminally delivered:
- control issue **#1220**;
- Spring event **#417**;
- terminal status check **#1221**;
- delivery status **DELIVERED** on attempt 1;
- next immutable Pass-2 word index remains **1287**.

Resume only from index 1287 on the next continuation.


### Source94 next-Short caption verification — Pass 2 phase 9 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 9 is durably complete:
- immutable indexes reviewed this phase: **1287-1453**;
- cumulative Pass-2 coverage: **0-1453 / 1877 words (77.46%)**;
- next immutable index: **1454**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **12**;
- cumulative confirmed Pass-2 correction spans: **34**.

Important decisions:
- reconfirm `Surrather.` -> `Surround her!` at 1319;
- newly record the short unanchored command before index 1339 as ambiguous:
  supporting sources agree speech exists in the 1.184s gap but disagree between
  `Get her!` and `Surround her!`;
- reconfirm `Hey, how's it coming along?`, Chojuro/Hei terminology,
  `Jujutsu High's`, the Chojuro attack question and `She's fast!`;
- preserve 1406-1410 as ambiguous rather than forcing subtitle-only leading/
  trailing words;
- independently reconfirm the **81.79s** 1420->1421 missing-timing dialogue
  blocker with fresh transcript/subtitle evidence and actual proxy frames;
- reconfirm `Genichi.` -> `Jinichi.` at 1424;
- preserve immutable timing authority and do not fabricate per-word timing in
  either unanchored gap.

Actual proxy frames from #1176-#1179 were re-consumed for the matching 870-1240s
scene range. Fresh ForeverDreaming and SubtitleCat evidence was checked. The
previously captured Dailymotion English-audio transcript evidence was retained
only as recorded supporting dub evidence because current web search did not
rediscover that transcript page. Direct model-consumable audio remains
unavailable and was not claimed.

Resume only from immutable word index **1454** after the next explicit user
continuation.


Source94 Pass 2 phase 9 notification is terminally delivered:
- control issue **#1223**;
- Spring event **#419**;
- terminal status check **#1224**;
- delivery status **DELIVERED** on attempt 1;
- next immutable Pass-2 word index remains **1454**.

Resume only from index 1454 on the next continuation.


### Source94 next-Short caption verification — Pass 2 phase 10 (2026-10-07)

The active next-Short run remains in SOP Stage 11 for JJK S03E04 /
sourceContentId 94.

Pass 2 phase 10 is durably complete:
- immutable indexes reviewed this phase: **1454-1616**;
- cumulative Pass-2 coverage: **0-1616 / 1877 words (86.15%)**;
- next immutable index: **1617**;
- timing authority remains WHISPER_X / distil-large-v3;
- cumulative unresolved Pass-2 ambiguity spans: **13**;
- cumulative confirmed Pass-2 correction spans: **41**.

Important decisions:
- reconfirm `Zip... Zenning` -> `Zenin`;
- reconfirm the collapsed count at index 1512 as
  `Three, four, five, nine, ten, eleven. You!`;
- reconfirm `Satu` -> `Satoru`;
- reconfirm the Naoya boast and canonical `Projection Sorcery`;
- keep the English-dub Projection Sorcery explanation instead of inserting
  subtitle-only qualifiers/interleaved counting;
- reconfirm `Force is wait time speed.` ->
  `Force is weight times speed.`;
- newly preserve a second English-dub `The one to stand among them is me!`
  occurrence as timing-unsafe omitted dialogue in the **10.908s** WhisperX gap
  from 1321.038s to 1331.946s before index 1599. Fresh Dailymotion English-audio
  evidence lists the boast twice; no per-word timing was fabricated for the
  second occurrence.

Actual proxy frames from #1184/#1185 were re-consumed for the matching
1237-1340s sequence. Fresh Dailymotion English-audio, ForeverDreaming and
SubtitleCat evidence was checked. Direct model-consumable audio remains
unavailable and was not claimed.

Resume only from immutable word index **1617** after the next explicit user
continuation.


Source94 Pass 2 phase 10 notification is terminally delivered:
- control issue **#1226**;
- Spring event **#421**;
- terminal status check **#1227**;
- delivery status **DELIVERED** on attempt 1;
- next immutable Pass-2 word index remains **1617**.

Resume only from index 1617 on the next continuation.
