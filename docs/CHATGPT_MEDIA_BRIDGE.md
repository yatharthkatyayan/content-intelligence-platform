# ChatGPT Media Bridge

Updated: 2026-10-05

## Status

IN_PROGRESS — required before ChatGPT-owned direct-audio caption validation and autonomous rendered-Short media QA can be considered operational.

## Why this exists

Cloudflare R2 is already a working temporary private object bridge for rendered Shorts and, by explicit user decision, whole persisted analysis proxies. R2 upload and signed-access generation are not sufficient by themselves for ChatGPT review: a signed MP4/MP3 URL must still be delivered to ChatGPT as actual model-consumable media rather than as text/base64/metadata only.

The platform therefore needs one reusable, narrow, read-only ChatGPT-facing media bridge.

## Goals

The bridge must:

- be free or stay inside a practical free tier if possible;
- avoid exposing the user's laptop, local Spring API, media worker, filesystem or R2 credentials directly to the public Internet;
- let ChatGPT autonomously fetch temporary approved media without asking the user to manually upload files;
- support analysis-proxy audio review for caption validation;
- support rendered-Short video/audio review after generation;
- reuse existing local-first R2 lifecycle, TTL and cost guards;
- return actual media content to ChatGPT, not a URL/base64 string that the model cannot consume as media;
- remain read-only from ChatGPT's perspective;
- expose platform IDs/ranges rather than arbitrary bucket keys or filesystem paths;
- fail closed on invalid IDs, expired artifacts, missing local authority, overlong ranges or unsupported media;
- preserve all current control-agent/media-worker/R2 endpoints additively.

## Required first vertical slice

Prove the smallest complete path before expanding the integration:

1. sourceContentId 87 (JJK S02E02) already has an AVAILABLE whole analysis proxy in private R2;
2. request one bounded 30-45 second English-dub audio range;
3. bridge resolves the approved proxy and extracts/reuses the bounded audio clip;
4. bridge returns the clip to ChatGPT as actual audio content (for example MCP AudioContent with `audio/mpeg`);
5. ChatGPT confirms it can genuinely consume/listen to that media;
6. only then begin caption-validation Pass 1 Phase 1.

Do not use another Whisper/large-v3 pass as the verification substitute.

## Intended capability surface

Keep the initial bridge deliberately small:

- `get_analysis_proxy_audio(sourceContentId, startSeconds, endSeconds)`
  - maximum bounded range, initially <=45 seconds;
  - returns model-consumable audio;
- `get_rendered_short(mediaJobId)`
  - resolves only a completed approved rendered artifact;
  - returns model-consumable video/media when the ChatGPT connector runtime supports it;
- optional later:
  - representative frames / bounded video clips when they materially improve QA.

The bridge must not expose arbitrary R2 object listing, arbitrary URLs, arbitrary filesystem reads, upload/write/delete controls, shell execution, or credentials.

## Storage and lifecycle authority

Local storage remains authoritative.

R2 remains temporary private review/cache storage:
- rendered Shorts retain their existing <=72-hour remote lifecycle;
- analysis proxies retain their explicit <=96-hour exception;
- manual early proxy deletion remains supported;
- expired/deleted remote copies can be rehydrated only from verified authoritative local files;
- existing R2 storage/operation hard guards remain mandatory.

The bridge must not create a second durable media store.

## Autonomy requirement

The desired steady state is:

`render/preprocess -> local authoritative artifact -> temporary guarded R2 -> ChatGPT media bridge -> ChatGPT reviews actual media -> persisted review/decision -> notification/action`

This should allow ChatGPT to inspect new rendered Shorts and bounded analysis-proxy audio without user file uploads or local manual commands.

## Hosting/transport selection criteria

Before implementation, compare current free/near-free options and choose the smallest solution that satisfies:

- public HTTPS endpoint suitable for a ChatGPT connector/MCP integration;
- no always-on paid VM;
- secure secret storage;
- authentication/authorization;
- streaming/binary media support;
- enough request/body/runtime limits for bounded audio and rendered-Short review;
- Cloudflare R2 compatibility;
- operational simplicity;
- observability and fail-closed behavior.

Cloudflare-hosted options should be evaluated first because R2 is already in use, but adoption is not automatic: free-tier runtime/request/streaming limits must be checked against actual media sizes and ChatGPT connector requirements.

## Current blocker

The Content Platform can:
- create/reuse analysis proxies;
- upload whole proxies to guarded private R2;
- produce signed URLs;
- extract bounded <=45-second proxy audio locally;
- upload rendered Shorts to private R2;
- notify the user when artifacts are ready.

The missing capability is the final ChatGPT-facing binary media transport.

Until the first real AudioContent/media round trip is validated, do not claim that ChatGPT can autonomously inspect R2-only video/audio.
