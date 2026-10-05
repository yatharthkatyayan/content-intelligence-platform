# Content Platform Project Context

Updated: 2026-10-05

This is the short handoff document for new Content Platform chats. Read this
before planning or changing the project.

For detailed operating rules also read:

- `AGENTS.md`
- `docs/PLATFORM_CAPABILITIES.md`
- `docs/PROJECT_CONTINUITY.md`
- `docs/FUTURE_CHAT_HANDOFF.md`
- `docs/FUTURE_SCOPE.md`
- `docs/CURRENT_ANIME_SHORTS_STATE.md`
- `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`
- `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`
- `docs/ENGAGEMENT_BAIT_BASELINE.md`
- `docs/GPU_CREATIVE_RENDER_BENCHMARK.md`
- `docs/MEDIA_JOB_NOTIFICATIONS.md`
- `docs/PLATFORM_NOTIFICATIONS.md`
- `docs/RENDERED_SHORT_ACCESS.md`

## Repository operating mode

GitHub is the Content Platform code source of truth.

Current working branch:

    feature/engagement-bait-cross-episode-render

Normal development changes are made directly in the connected repository.
ZIP-file handoffs are retired unless the user explicitly asks for one.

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
allowlisted `review.audio` capability exposes only bounded <=45-second audio
from the persisted analysis proxy and returns the proxy fingerprint plus exact
source timestamps. Full/focused independent ASR review remains useful evidence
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

Do not launch local/GPU `large-v3` or use `review.audio-transcript(-full)` as the caption-verification second opinion. Existing review endpoints remain supported; the pending engineering task is an additive transport that makes the already-working bounded `review.audio` MP3 extraction directly consumable by ChatGPT without breaking endpoint contracts.


### Whole-proxy R2 review lifecycle — 2026-10-05

Whole persisted analysis proxies are now approved as temporary private R2 review artifacts for ChatGPT audio/caption validation. The local proxy remains authoritative. Proxy remote TTL defaults to/maxes at 96 hours, supports explicit early deletion, and can be rehydrated later from local without regenerating proxy/WhisperX work. This lifecycle is independent of rendered Shorts, whose remote retention remains capped at 72 hours. Proxy storage shares the existing R2 9 GB and operation-budget safety guards.

## Live preprocessing snapshot — 2026-10-05 evening

Live control-agent `episode.status` checks on 2026-10-05 establish the current JJK preprocessing state:

- S02E01 / sourceContentId 86 is `READY / PREPROCESSING_COMPLETED`; analysis proxy, audio, video, transcript verification and Episode Intelligence are complete.
- S02E02-E12 (sources 87, 88, 89, 90, 91, 96, 97, 92, 98, 99, 100), S02E14-E17 (102, 103, 104, 93), and S02E23 (109) are `WAITING_FOR_CAPTION_VALIDATION / CAPTION_VALIDATION`. Their analysis proxy, audio and video preprocessing are complete; they must not advance until the mandatory ChatGPT-owned two-pass direct-proxy-audio word-by-word verification is READY.
- S02E13 / source 101 is `QUEUED / ANALYSIS_PROXY`, retry 2. The last error is proxy duration mismatch: source 1436.660s vs proxy 1435.132s.
- S02E18 / source 105 is `PROCESSING / VIDEO_PREPROCESSING`; analysis proxy and audio are complete and video preprocessing is the active persisted stage.
- S02E19 / source 106 is `QUEUED / ANALYSIS_PROXY`, retry 1. The generated proxy was truncated (source 1420.016s vs proxy 94.109s), so this requires proxy retry/diagnosis.
- S02E20 / source 107 is `QUEUED / VIDEO_PREPROCESSING`; analysis proxy and audio are complete and video remains pending behind the active preprocessing lane.
- S02E21 / source 108 is `QUEUED / ANALYSIS_PROXY`, retry 1 after Matroska/H264 read errors plus an FFmpeg `Cannot allocate memory` mux failure.
- S02E22 remains blocked with no valid ingested source because the local file fails Matroska/EBML parsing.
- GridShare live inventory shows no running paid GPU instances; the visible instances are stopped/error, so there is no current idle GPU billing leak.
- Outside the Season 2 batch, S03E04 / source 94 is `WAITING_FOR_CAPTION_VALIDATION`. S03E09 / source 95 is ingested but has no episode workflow (`episode.status` returns 404), so it is not fully preprocessed.

Important interpretation: `WAITING_FOR_CAPTION_VALIDATION` means the expensive proxy/audio/video preprocessing is complete, but the episode is **not** fully production-ready. The persisted canonical order remains `ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING -> CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.



### ChatGPT media bridge is now active work — 2026-10-05

R2 upload is operational for rendered Shorts and whole analysis proxies, but signed URLs alone do not make the media model-consumable in the current ChatGPT runtime. The next platform capability is a reusable read-only ChatGPT media bridge. It must be free/free-tier where practical, must not expose the user's laptop or R2 credentials, and must return actual media content to ChatGPT. The first validation target is bounded audio from S02E02/sourceContentId 87's AVAILABLE R2 proxy. See `docs/CHATGPT_MEDIA_BRIDGE.md`.



### Media bridge architecture selected and local adapter deployed — 2026-10-05

The best current architecture for autonomous ChatGPT media access is:
`media-worker -> local MCP media bridge -> OpenAI Secure MCP Tunnel -> ChatGPT`.

The local bridge is deployed at
`6d45f0edc0510a25d7e05e66bac5787a93f71d78` and can convert existing safe
review endpoints into real MCP AudioContent/ImageContent. The repository also
contains an optional official tunnel-client v0.0.15 Compose sidecar that will
auto-start when local tunnel ID/runtime-key values exist; that sidecar code is not yet runtime-deployed; the manual update listener was rechecked and is currently LISTENING (PID 848, 2-second poll).

R2 remains temporary private artifact storage/phone access. It is no longer the
preferred path for bounded caption-listening when the authoritative local proxy
already exists. Cloudflare Worker/R2 is the fallback relay if OpenAI Secure MCP
Tunnel is unavailable.

End-to-end status remains IN_PROGRESS until ChatGPT receives a real S02E02 audio
content block through the tunnel. See `docs/CHATGPT_MEDIA_BRIDGE.md`.



### Current-machine hardware plan recorded — 2026-10-05

The Content Platform laptop has 8 GB RAM with approximately 4 GB allocated to
Docker. Local preprocessing intentionally uses `distil-large-v3` and
`WHISPERX_BATCH_SIZE=1`; the repo already contains real preprocessing
`Cannot allocate memory` failures. Therefore current throughput design must
assume little memory headroom.

The accepted **potential** architecture is one serialized heavy media/ML lane
plus a lightweight independent ChatGPT review/control lane. Background
preprocessing may continuously consume the heavy lane when idle; a render must
take priority and background work should yield at a safe persisted unit/stage.
Lightweight review may overlap only after real memory benchmarking confirms safe
headroom. Heavy review joins the serialized heavy lane.

The currently deployed MCP bridge still delegates extraction to the media
worker; separating finalized-artifact review into a tiny read-only service is
future design only and is not authorized for implementation yet.

A dedicated current-hardware design is now authoritative at
`docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`. Stronger future hardware should improve
concurrency/model quality without changing workflow correctness/invariants.



### First current-laptop light-review benchmark — 2026-10-05

A non-invasive live overlap test was completed with source 106 actively
PROCESSING / VIDEO_PREPROCESSING. While that background stage remained active,
S02E02's finalized proxy successfully served:
- review.metadata;
- one 30-second review.audio extraction (HTTP 200, audio/mpeg);
- one single-frame review.frames extraction (HTTP 200).

Source 106 remained PROCESSING / VIDEO_PREPROCESSING afterward with retryCount=0
and errorMessage=null.

Interpretation: this is a provisional functional pass for a very small
LIGHT_REVIEW lane during VIDEO_PREPROCESSING. It is **not** evidence that review
FFmpeg work is safe while local distil-large-v3 WhisperX is resident. No
WhisperX stage was active during the test and current control actions expose no
Docker RAM telemetry. Until a WhisperX-specific benchmark succeeds, defer
FFmpeg-based review extraction while WhisperX is active and allow only
metadata/transcript reads.

Full evidence and limits:
`docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.



### Worst-case local review benchmark result — 2026-10-05

The current 8-GB / ~4-GB-Docker laptop was stress-tested without code/config
changes.

Results:
- six consecutive 40-second proxy-audio extractions (4 minutes total): PASS;
- 2-minute visual sweep at maxSamples=18: PASS;
- 2-minute shot/face analysis: PASS but took several minutes and is classified
  HEAVY_REVIEW;
- uncached 45-second `distil-large-v3` review transcription: PASS itself;
- concurrent source-101 ANALYSIS_PROXY work then failed with explicit
  `Cannot allocate memory` and moved to retry 4.

Source 101 already had independent file/proxy instability, so causality is not
proven. The memory error occurring during the deliberate heavy-overlap test is
nevertheless sufficient to make heavy overlap a fail-closed NO-GO on this
hardware.

Current design boundary:
- LIGHT_REVIEW may overlap preprocessing;
- all ML/ASR, render, proxy generation, broad shot analysis and other heavy work
  share one serialized heavy lane;
- do not overlap local Distil/WhisperX with another heavy FFmpeg task.

The media bridge itself does not inherently need Docker. Host-running the future
tiny bridge/tunnel is a potential optimization to preserve Docker RAM, but the
current Docker bridge must not be moved/removed without explicit approval and
measurement.

See `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.

