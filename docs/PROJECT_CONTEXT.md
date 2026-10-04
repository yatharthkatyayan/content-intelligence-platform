# Content Platform Project Context

Updated: 2026-10-04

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
- JJK Season 2 episodes 1-21 are downloaded locally;
- current analysis proxies map to S02E01-S02E04;
- S02E05-S02E21 are available locally for targeted preprocessing when justified;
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

Implemented in the repository on 2026-10-05.

The user does not receive a phone notification merely because an episode
preprocessing workflow is QUEUED. Queue state remains visible in persisted
workflow/admin state.

The persisted anime workflow now emits compact events for:
- actual preprocessing-stage STARTED and COMPLETED;
- mandatory transcript-verification WAITING/completion;
- external Episode Intelligence WAITING/completion;
- preprocessing READY;
- application-restart recovery and meaningful retries;
- permanent preprocessing-stage failure.

Per-chunk WhisperX progress stays in logs rather than producing phone spam.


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

### Current JJK S03E09 GPU preprocessing run

Updated on 2026-10-05.

- JJK S03E09 is sourceContentId 95.
- Local file: `[Yameii] Jujutsu Kaisen - S03E09 [English Dub] [CR WEB-DL 1080p H264 AAC] [BA885113].mkv`.
- Runtime: ~1420.01s, 1920x1080, 24000/1001, English AAC dub.
- Embedded subtitle tracks include English Signs and English Closed Captions;
  neither is authoritative over WhisperX.
- Paid GPU instance: `b39e441f-b68a-4aef-b8f3-7bcaf9485847`.
- Allocated GPU: RTX 3060 12 GB at ₹15/hour.
- CUDA/WhisperX bootstrap completed successfully: torch 2.8.0+cu128,
  CTranslate2 4.8.2, CUDA available, WhisperX import OK.
- NVENC is unavailable on the provider node but is non-blocking for this
  preprocessing path; analysis proxy uses libx264.
- Attempts to obtain advertised RTX 5070 / RTX 3080 Ti nodes were substituted
  by GridShare to the same RTX 3060 node; the platform mismatch guard rejected
  and auto-stopped those substitute allocations.
- Current next operation: upload S03E09, start observable benchmark/preprocessing,
  verify WhisperX/GPU progress, fetch/import durable artifacts, then stop GPU.
- Do not redeploy the control agent while this paid GPU run is active.


### Proxy-first deployment state — 2026-10-05

The proxy-first GPU preprocessing implementation is committed on
`feature/engagement-bait-cross-episode-render` but is intentionally **not yet
deployed** while the current S03E09 paid-GPU `gridshare.worker.upload-episode`
operation is active.

Do not assume the currently running control-agent/media-worker containers
already expose `gridshare.worker.upload-analysis-proxy` or analysis-proxy
`v2-audio-copy`. After the active upload/run is safely completed or stopped,
deploy the branch before using the new path.


### Transcript verification is now an explicit preprocessing stage — 2026-10-05

The anime workflow now models full-episode transcript verification as a real
Stage 1 gate:

`AUDIO_PREPROCESSING -> TRANSCRIPT_VERIFICATION -> VIDEO_PREPROCESSING ->
EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

New workflow status:
- `WAITING_FOR_TRANSCRIPT_VERIFICATION`.

The workflow persists `transcript_verified_at` (Flyway V36). After WhisperX
audio preprocessing completes, the processor waits at transcript verification
until a READY full-episode artifact exists. Submitting a READY verification
records the completion time and automatically resumes the workflow.

This closes the previous loophole where rendering was blocked by verification
but the workflow itself could still call preprocessing complete without it.

### Live preprocessing/GPU audit — 2026-10-05

Latest control-state audit:
- current paid GPU instance:
  `b39e441f-b68a-4aef-b8f3-7bcaf9485847`;
- CUDA/WhisperX bootstrap had already completed successfully;
- legacy full S03E09 upload control issue #468 is still PROCESSING;
- because `gridshare.worker.upload-episode` is synchronous, the single control
  agent cannot service later status actions until that transfer returns;
- fresh status requests were queued as issues #470 (S02E17/source 93),
  #471 (S03E04/source 94), and #472 (GPU instance);
- therefore no newer live local-workflow result is yet available.

Last confirmed local workflow states before the control-agent blockage:
- S02E17 / sourceContentId 93 / workflowId 8:
  PROCESSING / AUDIO_PREPROCESSING;
- S03E04 / sourceContentId 94 / workflowId 9:
  QUEUED / AUDIO_PREPROCESSING.

Do not present those two local states as fresh once the queued status issues have
returned; update this document with the newer results.

Notification reliability/proxy-first changes remain committed but must not be
assumed deployed until the active legacy GPU transfer is safely complete and
the platform update is applied.


### Action-item verification status — 2026-10-05

The full-episode transcript verification workflow is now implemented and CI
validated:
- explicit `TRANSCRIPT_VERIFICATION` preprocessing stage;
- `WAITING_FOR_TRANSCRIPT_VERIFICATION` status;
- persisted `transcript_verified_at` via Flyway V36;
- AUDIO_PREPROCESSING advances into verification rather than directly to video;
- missing READY verification pauses Stage 1;
- submitting READY verification resumes preprocessing automatically;
- creative and moment queue APIs also fail closed without READY verification;
- validation run 37235450604 completed successfully, including Spring compile,
  control-agent tests, PowerShell parse and Compose validation.

The GPU notification reliability fix is committed but is still **not deployed**
because the currently running legacy synchronous GPU upload is occupying the
control agent. The local media worker being busy is not the intended cause of
missing GPU notifications; GridShare notifications post directly to the Spring
notification outbox. The committed fix retries transient callback failures.

Current live-control situation:
- issue #468 remains PROCESSING in legacy `gridshare.worker.upload-episode`;
- fresh status queries #470 (source 93), #471 (source 94), #472 (GPU) are queued
  behind it;
- issue #473 is queued to stop the legacy GPU instance once the blocking upload
  returns, before any WhisperX benchmark is started on the full episode;
- after that stop, deploy the proxy-first + notification + transcript-stage
  changes before restarting GPU preprocessing.


### GPU auto-finalization validation — 2026-10-05

The automatic GPU audio lifecycle and notification-isolation changes are now CI
validated.

Workflow run 37236098202 completed successfully:
- Spring compile: success;
- control-agent build/tests: success;
- updater PowerShell parse: success;
- Docker Compose validation: success.

Separate control-agent test run 37236098180 also passed.

The runtime behavior is:
- observable GPU START notification is emitted at real launch;
- no fake immediate COMPLETED for `bootstrap-start` or `benchmark-start`;
- benchmark terminal success automatically fetches required artifacts locally;
- fetched transcript/summary/proxy are verified and manifested locally;
- `gridshare.worker.fetch-artifacts` always stops the paid GPU afterward;
- local artifact import happens after GPU stop;
- terminal COMPLETED is emitted only after finalization succeeds;
- background/bootstrap/benchmark failure attempts automatic GPU shutdown;
- bounded artifact-fetch failure also stops the GPU to prevent idle charges.

These changes are committed but remain pending runtime deployment while legacy
issue #468 is still holding the currently deployed control-agent process.


### Scheduled processing lanes are isolated — 2026-10-05

A root cause of cross-feature blocking was identified: Spring's default scheduled
execution lane was being shared by long-running processors.

The platform now uses separate schedulers:
- `animeWorkflowTaskScheduler` — one thread, preserves serialized episode
  workflow processing;
- `mediaProcessingTaskScheduler` — one thread, preserves the intentional
  one-media-job-at-a-time model;
- `analyticsTaskScheduler` — one thread for YouTube analytics refresh;
- `notificationTaskScheduler` — lightweight dedicated poll lane;
- `notificationDeliveryExecutor` — multi-threaded Telegram/outbox delivery
  workers with SKIP-LOCKED claims.

A long local WhisperX/media call must no longer prevent media-job polling,
analytics, or Telegram notification delivery.

The currently deployed pre-change process may still be blocked; this scheduler
separation takes effect after the pending platform deployment.


### Current legacy GPU upload recovery decision — 2026-10-05

The current RTX 3060 is not running WhisperX/audio preprocessing. The workflow
never reached `gridshare.worker.benchmark-start`; control issue #468 is still
inside the legacy synchronous full-episode SCP upload.

Therefore the GPU should be stopped rather than allowed to remain billable.
Issue #473 is already queued to stop instance
`b39e441f-b68a-4aef-b8f3-7bcaf9485847`.

Because the deployed control agent predates the new priority side channel, #473
cannot execute until #468 exits (the legacy SCP subprocess has a 7200-second
timeout).

Recovery queue after #468:
- #470 -> read source 93 status;
- #471 -> read source 94 status;
- #472 -> read GPU status;
- #473 -> stop GPU;
- #474 -> request deployment of the latest branch.

The updated application now auto-requeues any anime workflow left PROCESSING by
an application restart, so S02E17 does not require a manual database reset after
deployment. S03E04 is already queued.

For immediate manual recovery of this one legacy incident only, restarting the
`content-platform-control-agent` container kills the stuck local SCP while
leaving Spring/media-worker data intact; persisted command state then prevents
blind replay and allows the queued stop/deploy sequence to continue.

### Notification isolation repository validation — 2026-10-05

The corrected notification architecture is repository-validated:
- API/control-plane Docker startup is decoupled from media-worker startup;
- Spring notification polling fans out into dedicated concurrent delivery
  workers using SKIP-LOCKED claims;
- persisted anime preprocessing emits meaningful episode lifecycle events;
- routine QUEUED/chunk-level noise remains suppressed;
- GitHub Actions run `37239838557` passed 44 tests with zero
  failures/errors/skips.

Runtime deployment remains pending because the intentionally manual update
listener is currently STOPPED (control issue #478). This is expected work-session
behavior, not a broken scheduled updater.

