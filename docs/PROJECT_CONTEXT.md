# Content Platform Project Context

Updated: 2026-10-04

This is the short handoff document for new Content Platform chats. Read this
before planning or changing the project.

For detailed operating rules also read:

- `AGENTS.md`
- `docs/PROJECT_CONTINUITY.md`
- `docs/FUTURE_SCOPE.md`
- `docs/CURRENT_ANIME_SHORTS_STATE.md`
- `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`
- `docs/ENGAGEMENT_BAIT_BASELINE.md`
- `docs/GPU_CREATIVE_RENDER_BENCHMARK.md`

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

There is no scheduled PowerShell updater while idle.

When ChatGPT needs to deploy repository changes, the user manually starts:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

ChatGPT should check `control-agent.listener-status` first.

If the listener is stopped, ask the user to start it.

When the work session is finished, ChatGPT should request
`control-agent.listener-stop` so the PowerShell listener exits.

## Current media-review access

For now:

- analysis proxies should be inspected through local Content Platform
  review/control tooling;
- the user will upload the finished rendered Short into the active ChatGPT chat
  for full final visual/audio review;
- no external object-storage provider is configured;
- do not block current creative work on a remote full-video bridge.

Future review-access improvements are tracked in
`docs/FUTURE_SCOPE.md`.

## Continuity requirement

Every meaningful project decision, code change, validation result, learned
failure, operational change, creative baseline change, blocker or next step
must be written into the repository context before the work is considered
complete.

A fresh chat should be able to continue from the repository without asking the
user to re-explain the project.

See `docs/PROJECT_CONTINUITY.md`.

## Current immediate work

Safe local analysis-proxy review access has been implemented in the repository
and is pending deployment/real-artifact validation.

Implemented review capabilities:
- discover approved analysis proxies/generated videos;
- inspect metadata/fingerprint;
- request timestamped representative frames from an exact range;
- request shot analysis/framing decisions for exact ranges;
- access only allowlisted artifact roots, never arbitrary filesystem paths;
- use control actions `review.artifacts`, `review.metadata`,
  `review.frames`, and `review.shots`.

The proxy is the default editorial source for story/scene discovery. The
original 1080p episode remains the precision source for targeted final
verification and rendering.

Finished Shorts will be uploaded by the user into ChatGPT for complete final
visual/audio review for now.

Next validation step: deploy the current branch through the manual work-session
listener, run the focused unit gate, discover an actual cached analysis proxy,
retrieve real frames, and verify that ChatGPT can inspect them.

Accepted future work also includes task-completion notifications, a unified
persistent renderer queue, richer review bundles, and the quality-gated GPU
render experiment. See `docs/FUTURE_SCOPE.md`.
