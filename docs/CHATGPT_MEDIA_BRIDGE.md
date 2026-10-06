# ChatGPT Media Bridge

Updated: 2026-10-06

## Status

## Production decision — 2026-10-07

**Secure MCP Tunnel is no longer part of the active Content Platform production
path.**

Reason:
- the tunnel successfully provided private MCP connectivity;
- the bridge successfully returned MCP `AudioContent(audio/mpeg)`;
- the active ChatGPT connector still did not expose that AudioContent to the
  model as listenable/model-consumable audio;
- audio listening was the production reason for keeping the tunnel.

Therefore:
- do not start, configure, deploy, health-check or depend on the tunnel for
  normal Short production;
- do not spend further engineering time on tunnel audio unless ChatGPT/OpenAI
  later exposes model-consumable MCP audio and it can be empirically proven;
- the tunnel/media-bridge history below is retained only as historical reference
  and possible future reuse;
- the existing optional tunnel code/config is dormant and is not being removed
  wholesale in this rollback because the user asked to remove only the tunnel
  changes introduced in the immediately preceding phase;
- the 2026-10-07 `mcp.tunnel.status` false-READY fix and its regression test
  were explicitly reverted before redeployment by user decision.

Any older section below describing the tunnel as preferred, operational, READY,
or future production infrastructure is historical and superseded by this
decision.

CODE_AVAILABLE_RUNTIME_TUNNEL_INACTIVE — the read-only media bridge code remains
in the repository, but the latest live runtime check in this ChatGPT session did
not have a usable media-bridge tunnel/tool connection.

Direct local control-path extraction is operational: control issue #1106
successfully returned a real 12-second ANALYSIS_PROXY clip as `audio/mpeg`.
However, that path delivered the clip as base64 inside text, not as
model-consumable audio. Therefore ChatGPT must not claim it heard the clip.

The previously implemented MCP bridge is still the intended way to return true
`AudioContent`, but the current session does not expose
`get_analysis_proxy_audio` as an available ChatGPT tool and the current local
tunnel sidecar is not reachable. Caption verification continues to use the
approved contextual fallback until a genuine model-consumable audio round trip
is revalidated.

## Why this exists

Cloudflare R2 is already a working temporary private object bridge for rendered Shorts and, by explicit user decision, whole persisted analysis proxies. R2 upload and signed-access generation are not sufficient by themselves for ChatGPT review: a signed MP4/MP3 URL must still be delivered to ChatGPT as actual model-consumable media rather than as text/base64/metadata only.

The platform therefore needs one reusable, narrow, read-only ChatGPT-facing media bridge.

## Goals

The bridge must:

- be free or stay inside a practical free tier if possible;
- avoid exposing the user's laptop, local Spring API, media worker, filesystem or R2 credentials directly to the public Internet;
- let ChatGPT autonomously fetch temporary approved media without asking the user to manually upload files;
- support analysis-proxy audio review for caption validation;
- support rendered-Short video/audio review after generation when that broader artifact scope is explicitly enabled;
- reuse existing local-first R2 lifecycle, TTL and cost guards;
- return actual media content to ChatGPT, not a URL/base64 string that the model cannot consume as media;
- remain read-only from ChatGPT's perspective;
- expose platform IDs/ranges rather than arbitrary bucket keys or filesystem paths;
- fail closed on invalid IDs, expired artifacts, missing local authority, out-of-duration ranges or unsupported media;
- preserve all current control-agent/media-worker/R2 endpoints additively.

## Required first vertical slice

Prove the smallest complete path before expanding the integration:

1. sourceContentId 87 (JJK S02E02) already has an AVAILABLE whole analysis proxy in private R2;
2. request one exact English-dub audio range from the approved proxy; the first test should be long enough to prove the transport but there is no 45-second application cap;
3. bridge resolves the approved proxy and extracts/reuses the bounded audio clip;
4. bridge returns the clip to ChatGPT as actual audio content (for example MCP AudioContent with `audio/mpeg`);
5. ChatGPT confirms it can genuinely consume/listen to that media;
6. only then begin caption-validation Pass 1 Phase 1.

Do not use another Whisper/large-v3 pass as the verification substitute.

## Intended capability surface

Keep the initial bridge deliberately small:

- `get_analysis_proxy_audio(artifactId, startSeconds, endSeconds)`
  - accepts any exact range inside the approved analysis proxy;
  - has no application-enforced maximum clip duration;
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
- extract exact proxy-audio ranges locally with no application-enforced duration ceiling;
- upload rendered Shorts to private R2;
- notify the user when artifacts are ready.

Live test #1106 proved the extraction layer itself is not the blocker: a real
analysis-proxy range returned HTTP 200 with `audio/mpeg` and audio bytes.

The missing capability is the final **model-consumable** ChatGPT-facing audio
transport in the current session. Base64/text delivery is insufficient.

Live tunnel observability test #1112 also exposed a separate bug:
`mcp.tunnel.status` reported `READY` even though both `/healthz` and `/readyz`
failed with DNS/name-resolution errors because the tunnel sidecar was not
running. The cause was that a missing HTTP status was coerced to zero and zero
was incorrectly treated as a successful status. Repository commits
`df5f1a520e72` and `8af15e4aef63` fix this to report `UNAVAILABLE` and add
a regression test. The fix is now deployed inside runtime SHA
`766a41d85adcc8a0e48dfa9a2551bb4b554541bf`. Live control issue #1133
confirmed the inactive/missing tunnel sidecar now reports `UNAVAILABLE` with
the failed health/readiness endpoint details.

Until a real AudioContent/media round trip is validated in the active ChatGPT
tool surface, do not claim that ChatGPT can autonomously hear proxy/rendered
audio merely because extraction, base64 transport, or a signed URL succeeded.


## Selected architecture — 2026-10-05

Primary architecture:

`local media-worker -> local read-only media-bridge MCP -> OpenAI Secure MCP Tunnel -> ChatGPT`

This is preferred over a public cloud media service.

Why:
- the media worker already owns the approved artifact roots, FFmpeg extraction, timestamps and fingerprints;
- no duplicated FFmpeg/transcoding implementation is required;
- no inbound laptop/firewall port is required;
- the MCP server stays private;
- the tunnel connection is initiated outbound to OpenAI;
- the bridge can return MCP `AudioContent` / `ImageContent` directly;
- no additional always-on VM is required;
- R2 remains available for phone/browser access and remote artifact lifecycle, but ChatGPT can request only the exact proxy-audio range needed for the current review instead of downloading the whole proxy.

### Local implementation

Deployed local bridge baseline:
- deployment SHA: `6d45f0edc0510a25d7e05e66bac5787a93f71d78`;
- service: `content-platform-media-bridge`;
- host binding: `127.0.0.1:8092`;
- private Docker target: `http://media-bridge:8092/mcp`;
- existing Spring focused suite remained green: 87 tests, 0 failures/errors;
- media-worker tests passed;
- media-bridge image built and its unit tests passed.

Current MCP tools:
- `get_analysis_proxy_audio(artifact_id,start_seconds,end_seconds)`
  - calls the existing safe media-worker audio endpoint;
  - accepts any exact in-artifact time range; there is no application hard cap;
  - no Whisper/ASR;
  - returns actual MCP `AudioContent` with `audio/mpeg`;
- `get_review_frames(...)`
  - supports artifact types allowed by bridge configuration;
  - returns actual MCP `ImageContent`;
- `get_review_metadata(...)`.

Tunnel-visible artifact access now defaults to
`MEDIA_BRIDGE_ALLOWED_ARTIFACT_TYPES=ANALYSIS_PROXY`. Because the bridge never
accepts filesystem paths and the media worker resolves ANALYSIS_PROXY IDs only
beneath `/app/analysis-proxy`, the default MCP connection cannot read generated
videos, raw episodes, arbitrary local files or arbitrary URLs. Broader artifact
types require an explicit configuration change.

### Autonomous tunnel sidecar

Repository code now also includes an optional Compose service:
- service: `media-bridge-tunnel`;
- official image pinned to `ghcr.io/openai/tunnel-client:v0.0.15`;
- restart policy: `unless-stopped`;
- MCP target: `http://media-bridge:8092/mcp`;
- local operator UI/health: `127.0.0.1:8093` only;
- Compose profile: `media-bridge-tunnel`.

The updater automatically starts this sidecar when both local, non-repository
configuration values are present:

```text
CONTENT_PLATFORM_MCP_TUNNEL_ID=...
CONTENT_PLATFORM_MCP_TUNNEL_API_KEY=...
```

Never commit these values. Never paste the runtime API key into chat.

The sidecar/updater automation was added after deployment SHA
`6d45f0edc051...`; it requires one later normal platform deployment before it
becomes the active runtime configuration.

## One-time account-side setup still required

A human account owner must:
1. confirm the ChatGPT account/workspace has custom MCP access, then create/manage a Secure MCP Tunnel in OpenAI Platform tunnel settings;
2. ensure the tunnel is associated with the ChatGPT workspace/personal account
   that will use it;
3. create a runtime API key with the required tunnel permission;
4. store the tunnel ID/API key only in the local Content Platform `.env`;
5. connect a ChatGPT developer-mode app using **Tunnel** and select that tunnel.

After those values are local, normal Content Platform deployment automatically
starts the tunnel sidecar. No terminal process should need to stay open solely
for the media bridge.

Account-side availability is an external dependency. As of 2026-10-06, OpenAI's
current ChatGPT documentation lists Pro for custom MCP read/fetch access and
Business/Enterprise/Edu for full MCP; Plus is not listed for custom MCP
developer-mode connectivity. Re-check the official OpenAI documentation before
account changes because this availability can change.

## Runtime API key setup — 2026-10-06

OpenAI's Secure MCP Tunnel docs use the term **runtime API key** for the
credential consumed by `tunnel-client`. This is not a separate special key
type in the documented key-management UI; use a normal OpenAI Platform API key
owned by an identity that has the required organization-level tunnel
permissions.

Required permission model:
- create/edit tunnel: organization-level **Tunnels Read + Manage**;
- run `tunnel-client` and select/use the tunnel in ChatGPT: organization-level
  **Tunnels Read + Use**.

Recommended setup:

**Do not use the global API-key `Read Only` preset for `tunnel-client`.**
That preset grants read permissions across API endpoints, while the Secure MCP
Tunnel client performs both polling and response posting on
`/v1/tunnel/*`. OpenAI documents the organization-level runtime requirement as
**Tunnels Read + Use**. These are separate permission layers: "Read Only" on the
API key is not equivalent to "Tunnels Read + Use" on the organization role.

Prefer a **Restricted** project API key. If the key editor exposes tunnel
endpoint permissions, allow only the tunnel operations needed by
`tunnel-client` and set unrelated API endpoints to None. If the current key
editor does not expose tunnel-specific endpoint controls, do not assume the
Read Only preset is sufficient; use a dedicated short-lived key for the tunnel
client and keep the identity's organization RBAC limited to **Tunnels Read +
Use**. Re-check the current OpenAI key UI/docs before broadening the key.

1. in OpenAI Platform, select the same Platform organization that is associated
   with the target ChatGPT workspace/account;
2. ensure the user/role used for the runtime credential has **Tunnels Read +
   Use**; if the same user will create the tunnel, it also needs **Manage**;
3. create a dedicated standard project API key named something like
   `content-platform-tunnel-client`;
4. if the API-key permission editor exposes tunnel-specific endpoint scopes,
   restrict the key to only the tunnel control-plane operations it needs and set
   unrelated endpoints to None; otherwise use a dedicated short-lived key and
   rely on the narrow organization tunnel RBAC while validating the client;
5. never use an organization Admin API key for `tunnel-client`;
6. copy the secret once and store it only in the local Content Platform
   `.env` as `CONTENT_PLATFORM_MCP_TUNNEL_API_KEY`; never commit or paste it
   into chat;
7. store the created tunnel identifier separately as
   `CONTENT_PLATFORM_MCP_TUNNEL_ID`;
8. rotate/revoke the key if it is exposed or once the tunnel is retired.

The tunnel client authenticates to OpenAI over outbound HTTPS on
`/v1/tunnel/*`. A runtime key does not itself invoke a model; model/API billing
is a separate concern from tunnel transport.

## ChatGPT MCP app attached and callable — 2026-10-06

The ChatGPT-side MCP app is now attached successfully under the app name
`content platform MCP`.

Verified from the active ChatGPT conversation:
- all three expected tools are present:
  `get_analysis_proxy_audio`, `get_review_frames`,
  `get_review_metadata`;
- a real metadata call for S02E02 proxy
  `anime-analysis-942952424ae41b06-7c80c32d4d.mp4` succeeded through the
  tunnel and returned the persisted proxy fingerprint, 140008100-byte size,
  1435.04-second duration, 854x480 video, 24000/1001 frame rate, and
  `audioPresent=True`;
- a GENERATED_VIDEO metadata probe failed at runtime;
- deployed configuration still defaults
  `MEDIA_BRIDGE_ALLOWED_ARTIFACT_TYPES=ANALYSIS_PROXY`, so the generic
  GENERATED_VIDEO enum visible in the MCP schema is not an effective runtime
  permission in the current deployment;
- the ChatGPT app permission setting is `Use my default`, and the account
  default is `Allow low-risk actions`.

Current security scope is intentionally accepted by the user for now:
- the runtime is type/root scoped to ANALYSIS_PROXY, not single-artifact scoped;
- any valid analysis-proxy artifact ID under the approved root can be requested
  if known;
- no single-artifact allowlist is required at this stage unless the user later
  asks to tighten it.

The OpenAI Platform API-key endpoint permissions themselves are not visible to
ChatGPT. A working tunnel proves sufficient tunnel permissions, but cannot prove
that unrelated API permissions were disabled on the key.

## Direct MP4 upload audio experiment — 2026-10-06

The user directly uploaded
`toji-gojo-engagement-bait-v11-final-polish.mp4` into ChatGPT and asked for an
audio-only listening test without reading video captions.

Empirical result in the active chat runtime:
- the uploaded MP4 is accessible as a mounted file artifact;
- ffprobe confirms a real embedded AAC stereo audio stream at 48 kHz;
- file duration is approximately 101.299 seconds;
- no video frames/captions were inspected for this test;
- no Whisper/ASR transcription was run;
- the active chat runtime did **not** expose the embedded audio track to the
  model as direct consumable audio.

Therefore a normal MP4 file attachment, on this current surface/runtime, does
not solve independent direct-audio listening. It may still be useful for visual
inspection or for other ChatGPT surfaces that natively ingest video/audio, but
do not assume embedded audio is available to the model merely because the MP4
was uploaded.

## Direct ChatGPT video-file fallback — 2026-10-06

OpenAI's current ChatGPT help documentation says video files can be attached
through supported upload methods, and explicitly notes that video/audio analysis
may be incomplete. This is a separate native ChatGPT ingestion path from the MCP
connector.

For the current caption-verification experiment, a short MP4/MOV clip with its
English-dub audio track may be uploaded directly into the chat. Use a short,
known range first. The purpose of the test is to determine empirically whether
the active ChatGPT file-upload path gives the model useful access to the spoken
audio (or only a transcript/visual interpretation) before relying on it for
word-level verification.

Do not assume success merely because the video attachment uploads. Ask the model
to identify exact spoken wording from the clip without first showing it the
WhisperX text, then compare against the baseline. If the model cannot reliably
access/understand the audio track, fall back to the approved contextual
verification workflow rather than spending more engineering time on transport.

## Cloud transcription option without laptop ASR compute — 2026-10-06

A separate OpenAI-hosted transcription path is technically available through
the OpenAI Audio Transcriptions API. This would move speech-to-text inference
off the user's laptop/GPU and onto OpenAI infrastructure.

Current documented file-transcription options include `gpt-transcribe`,
`gpt-4o-transcribe`, `gpt-4o-mini-transcribe`, and `whisper-1`.
The recommended ordinary file-transcription model is `gpt-transcribe`.
The API accepts common audio/video containers including MP3, MP4, M4A, WAV and
WebM, with a 25 MB per-file request limit.

Important project policy:
- this is **not currently wired into ChatGPT or the Content Platform**;
- it requires an OpenAI API key and is API-billed;
- do not enable or call it without explicit user approval;
- it would avoid local ASR inference compute, though lightweight local
  FFmpeg extraction/chunking may still be used to prepare <25 MB audio ranges;
- current published estimated transcription pricing is approximately
  $0.0045/min for `gpt-transcribe`, $0.003/min for
  `gpt-4o-mini-transcribe`, and $0.006/min for
  `gpt-4o-transcribe`; re-check pricing before enabling.

This would provide an independent cloud ASR opinion, not direct raw-audio
listening by the ChatGPT text model. WhisperX remains authoritative for timing
and indexes unless the project explicitly changes that contract.

## Current ChatGPT audio capability boundary — 2026-10-06

For this active text/file-upload surface, the assistant cannot directly hear an
arbitrary uploaded audio track or the embedded audio track of an uploaded MP4.
Those attachments arrive as files/artifacts, and the active model interface does
not expose their waveform/audio stream as direct model input.

This does **not** mean ChatGPT as a product has no audio capability. Voice,
Dictation and Record are separate native product paths. OpenAI documents that
Standard Voice and Dictation transcribe audio before generating/responding, while
Live Voice uses a dedicated live audio model. Therefore "ChatGPT can work with
audio" and "this text/file-upload chat can independently listen to an attached
audio file" are different claims.

For Content Platform caption verification, do not treat a normal MP3/WAV/MP4
attachment in this current surface as direct-listening evidence unless the
runtime explicitly exposes that audio to the model.

## MCP AudioContent versus ChatGPT audio-input clarification — 2026-10-06

The failed direct-listening test does **not** show that the connector transcribed
the MCP audio. The bridge returned a two-part MCP result: a text descriptor plus
an `AudioContent(audio/mpeg)` block. The active ChatGPT connector exposed the
text descriptor to the model but did not expose the audio block. No transcript
of that requested 0-60 second clip was returned, so there is no evidence that
the connector silently ran speech-to-text; the safer interpretation is that this
ChatGPT MCP surface currently omits/does not route MCP audio content to the model.

This must be distinguished from native ChatGPT audio/voice inputs. Some native
ChatGPT voice/dictation paths are documented by OpenAI as transcribing the audio
before the assistant responds. If the user directly uploads/records audio in a
ChatGPT surface that accepts it, the assistant may receive a transcript or other
native audio representation depending on that surface. That can still answer
"what was said", but a transcript-only path is not independent raw-audio
verification of WhisperX.

## Audio delivery validation note — 2026-10-06

A 0-60 second S02E02 `get_analysis_proxy_audio` call completed through the
connected MCP app. The bridge implementation returned a correct MCP
`AudioContent(type="audio", mime_type="audio/mpeg")` alongside its text
descriptor, but the active ChatGPT connector surfaced only the text descriptor
to the conversation. Tunnel/tool connectivity is verified; direct model
listening is not.

By explicit user decision, this is the stopping point for audio-transport
engineering for now. Do not spend more time redesigning/repackaging the bridge
solely to make this connector expose audio. Caption verification may proceed
using the approved contextual fallback documented in
`docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`: immutable WhisperX timing and
word indexes plus full transcript context, online-available CC/subtitles,
canonical names/terminology, proxy visual context and other trustworthy evidence,
with a second complete pass and AMBIGUOUS for unresolved wording.

## Live tunnel validation — 2026-10-06

The Secure MCP Tunnel is now operational on the local Content Platform.

Validated through the deployed read-only control action `mcp.tunnel.status`:
- tunnel-client `/healthz`: HTTP 200, `live`;
- tunnel-client `/readyz`: HTTP 200, `ready`;
- local stack deployment SHA:
  `673a5ccd5b90d17c49d981a5d94c461defc90236`;
- updater detected configured tunnel credentials and started the
  `media-bridge-tunnel` sidecar automatically.

This proves the local tunnel client is running, healthy and ready to poll/forward
MCP traffic. It does **not** by itself prove the ChatGPT MCP app is installed.

Current ChatGPT-side validation in the same conversation:
- no `get_analysis_proxy_audio`, `get_review_frames` or
  `get_review_metadata` tools are exposed to the conversation yet;
- ChatGPT app permissions report `Content Platform Media Review` as
  **not installed**;
- therefore the next account-side step is to create/install the MCP app using
  **Plugins -> Add -> Create MCP App -> Tunnel** and select the working tunnel,
  then start a new chat with the app enabled.

Permission audit boundary:
- the bridge itself exposes only the three read-only media tools documented
  below;
- ChatGPT cannot inspect the actual endpoint permission grants of the user's
  Platform runtime API key. A READY tunnel proves the key has sufficient tunnel
  access, but does not prove the key lacks unrelated API permissions;
- if the key was created as **All** rather than **Restricted**, that is broader
  than required and should be replaced/limited;
- the runtime identity needs only organization-level **Tunnels Read + Use** for
  steady-state operation. **Tunnels Manage** is not needed by tunnel-client
  after the tunnel already exists;
- keep Responses, Models, Files, Assistants, Fine-tuning and other unrelated API
  endpoint permissions disabled on the dedicated tunnel key when the key editor
  permits endpoint-level restriction.

## Exact tunnel exposure / security boundary — 2026-10-06

The Secure MCP Tunnel does **not** expose the laptop, Docker daemon, filesystem,
media-worker HTTP API, Spring API, database, shell, R2 credentials, YouTube
credentials, Telegram credentials or local network as general-purpose access.

The tunnel points only at the `content-platform-media-bridge` MCP endpoint.
The bridge currently advertises exactly three read-only MCP tools:

1. `get_analysis_proxy_audio(artifact_id,start_seconds,end_seconds)`
   - analysis-proxy audio only;
   - exact requested time range inside the artifact;
   - returns actual `audio/mpeg` AudioContent plus artifact/fingerprint/range
     text;
   - no ASR, writes, deletes or rendering.
2. `get_review_frames(artifact_type,artifact_id,start_seconds,end_seconds,max_samples)`
   - returns sampled JPEG/PNG/WebP frames;
   - with the current default bridge configuration, only
     `ANALYSIS_PROXY` is accepted even though the underlying function type also
     knows about `GENERATED_VIDEO`.
3. `get_review_metadata(artifact_type,artifact_id)`
   - returns artifact fingerprint, size, duration, resolution, frame rate and
     audio-present status;
   - current default scope is `ANALYSIS_PROXY` only.

The bridge accepts artifact IDs, not arbitrary filesystem paths. The media
worker resolves ANALYSIS_PROXY artifacts only beneath its approved
`/app/analysis-proxy` root and rejects path traversal.

Important current scope detail: the default restriction is **root/type scoped**,
not **single-file scoped**. Therefore a connected ChatGPT MCP app can request any
valid analysis-proxy artifact under the approved analysis-proxy root if it knows
or is given that artifact ID. It cannot list that directory through the current
MCP tool surface, but possession/guessing of another valid artifact ID could
allow reading that proxy's metadata/frames/audio.

Data that actually crosses the tunnel only when a tool is invoked includes the
tool request arguments and the returned requested metadata, frame bytes or audio
bytes. Whole proxy files are not automatically uploaded or mirrored merely
because the tunnel is connected.

For a stricter security model, add a second allowlist such as
`MEDIA_BRIDGE_ALLOWED_ARTIFACT_IDS` or a persisted approval manifest so that
the bridge can be restricted to one or a small explicit set of proxy artifact
IDs at a time. Prefer this tighter mode if the user wants "only this exact
episode/proxy" exposed rather than the whole analysis-proxy root.

## Billing note — 2026-10-06

OpenAI's current Secure MCP Tunnel documentation does **not** publish a
separate tunnel transport price or per-request tunnel fee. Creating a
`tunnel_id` or a runtime API key is authentication/configuration and is not,
by itself, evidence of billable model usage.

Keep the billing paths distinct:
- when the tunnel is used by ChatGPT through a custom MCP app/plugin, model
  usage follows the user's applicable ChatGPT plan/workspace billing and limits;
- when the same tunnel is used through the OpenAI Responses API or another API
  surface, the underlying API/model calls are billable under normal API pricing;
- local Content Platform compute, Docker, FFmpeg and local network traffic do not
  become OpenAI API usage merely because `tunnel-client` is running.

Do **not** claim the tunnel is guaranteed free forever. Before any change that
could create new API-billed usage, re-check current OpenAI pricing/billing docs
and ask the user first. For the current ChatGPT Desktop caption-validation goal,
prefer the ChatGPT custom-MCP path rather than introducing Responses API calls.

## Free / near-free analysis

### Preferred: OpenAI Secure MCP Tunnel

The tunnel removes the need to rent a public server and does not expose the
local MCP server publicly. Treat actual OpenAI account entitlement/usage pricing
as account-specific; do not claim a separate tunnel fee is zero without current
billing evidence. Architecturally it eliminates a separate hosting bill.

### Cloudflare Worker + R2 fallback

Cloudflare remains the best cloud-only fallback because the project already uses
R2 and R2 Standard includes a monthly free tier with free Internet egress.

Do not run FFmpeg in a Workers Free request. The current Workers Free CPU limit
is too small for media transformation. A Worker may be used only as a narrow
authenticated relay for already-produced bytes/R2 objects.

### Cloudflare Tunnel fallback

If Secure MCP Tunnel is unavailable for the user's OpenAI account/workspace,
Cloudflare Tunnel can provide outbound-only reachability to the same local MCP
bridge. This adds MCP authentication/public-endpoint design work, so it is the
fallback rather than the primary path.

## 2026-10-06 restricted-audio bridge deployment

The restricted direct-audio bridge changes are now deployed locally at
`95e3e67b723ad328a2ca2f21c95f7bf5539633d4`.

Validated by the normal local deployment gate:
- Spring focused/full local suite: 87 tests, 0 failures/errors;
- media-worker notification/review tests passed;
- media-bridge unit tests passed;
- candidate stack deployed successfully;
- tunnel-visible bridge scope defaults to `ANALYSIS_PROXY` only;
- direct proxy-audio ranges are no longer capped at 45 seconds by application code.

The first candidate deployment was correctly blocked because one legacy
media-bridge frame test still requested `GENERATED_VIDEO` under the new
ANALYSIS_PROXY-only default scope. The test was corrected without weakening the
security policy, and the retry deployed successfully.

The remaining blocker is account-side transport configuration. Runtime currently
reports: media bridge tunnel not configured; the local MCP bridge remains
available only on host loopback.

## ChatGPT Desktop local-plugin transport — 2026-10-06

A repo-local Desktop plugin is now packaged as the preferred no-public-exposure
transport when ChatGPT Desktop supports local MCP plugins for the user's account:

- plugin: `plugins/content-platform-media-review/plugin.json`;
- MCP wiring: `plugins/content-platform-media-review/mcp.json`;
- repo marketplace: `.agents/plugins/marketplace.json`;
- MCP URL: `http://127.0.0.1:8092/mcp`;
- server remains loopback-only;
- default bridge artifact scope remains `ANALYSIS_PROXY` only.

The Codex CLI is **optional**, not required. On the user's current Windows
machine the `codex` executable is not installed/on PATH, so do not block this
integration on that command.

The user's actual Windows ChatGPT Desktop UI exposes **Add -> Create MCP App**,
with **Server URL** and **Tunnel** connection tabs.

Important correction from the 2026-10-06 live test:
- entering `http://127.0.0.1:8092/mcp` under **Server URL** fails with
  "Couldn't create MCP app. Try again.";
- this is expected because ChatGPT's Server URL connection is resolved from
  OpenAI's hosted service and cannot directly call a developer-machine
  loopback/private MCP server;
- OpenAI's current documentation explicitly requires **Secure MCP Tunnel** for
  private/on-prem/developer-machine MCP servers that should remain non-public.

Therefore the correct flow for this project is:
1. keep the local bridge bound to `127.0.0.1:8092`;
2. create an OpenAI Secure MCP Tunnel in Platform tunnel settings;
3. associate it with the same personal ChatGPT workspace/account and Platform
   organization;
4. create a runtime tunnel API key with Tunnels Read + Use;
5. place only the tunnel ID/runtime key in the local Content Platform `.env`;
6. let the existing `media-bridge-tunnel` sidecar connect outbound to OpenAI;
7. in **Plugins -> Add -> Create MCP App**, choose the **Tunnel** tab, select
   the tunnel, use No authentication for the MCP app itself, accept the risk
   warning, and create it.

Do not instruct the user to put localhost/127.0.0.1 in the **Server URL** tab
again.

Alternative repo-local path: when ChatGPT Desktop/Codex is opened against the
trusted local repository, it can discover
`$REPO_ROOT/.agents/plugins/marketplace.json` directly. The CLI command
`codex plugin marketplace add ...` is only a convenience for explicitly
registering a marketplace source; it is not a runtime requirement.

After installing/creating the plugin, restart ChatGPT Desktop if needed and test
in a new Desktop chat. Local MCP plugin tools do not become available in
web/mobile merely because the plugin is saved to the account.

The Desktop UI does not make the Server URL path local merely because ChatGPT
Desktop is running on the same machine. For this private bridge, Secure MCP
Tunnel is required unless OpenAI introduces a separately documented local MCP
runtime path. The tunnel still keeps the bridge private and requires no inbound
firewall/public listener.

## Validation gate

Tunnel/app connectivity is considered operational after the verified S02E02
metadata and audio-tool calls. Direct model listening remains unsupported by the
active connector despite the bridge returning MCP AudioContent; this no longer
blocks caption validation under the user-approved contextual fallback.

First test:
- sourceContentId: 87;
- proxy artifact:
  `anime-analysis-942952424ae41b06-7c80c32d4d.mp4`;
- use the authoritative verification-context range for Caption Validation Pass 1
  Phase 1;
- confirm the model can consume the audio;
- only then classify/persist words as audio-verified.



## Whole-artifact versus bounded-review semantics — 2026-10-05

Direct analysis-proxy audio delivery has **no application-enforced 45-second
limit**. The authoritative analysis proxy remains one whole stable local
artifact for the episode. ChatGPT should retain/reuse its artifact identity and
request deterministic exact ranges from that same proxy as each validation
phase advances. Smaller ranges are a precision/resource choice, not a transport
invariant. The platform must not re-upload, retranscribe or regenerate the proxy
between phases.

This is intentionally preferable to pushing the full ~140 MB proxy through
every MCP tool result:
- one stable source identity/fingerprint is preserved;
- each phase transfers only the evidence the model needs;
- retry/failure scope stays small;
- no large base64/MCP response is required;
- caption verification stays aligned to exact WhisperX ranges.

If ChatGPT/OpenAI later exposes a documented model-consumable video-content
transport for MCP, the bridge may additionally expose the complete approved
video artifact. Until that is validated, do not assume that returning a large
MP4 blob/resource means the model can inspect it as video.

The bridge itself is local-artifact access, not arbitrary Internet fetching.
Its default tunnel-visible authority is limited to media-worker-approved
ANALYSIS_PROXY artifacts beneath `/app/analysis-proxy`. GENERATED_VIDEO access
exists in the underlying review API but is blocked by the MCP bridge unless that
artifact type is explicitly enabled. Internet media should continue to enter the platform
through explicit acquisition/ingestion workflows or existing web tooling rather
than through an unrestricted URL-fetch MCP tool.


## Potential resource-separated review flow for the current laptop

This is a **design candidate, not yet implemented**.

The currently deployed MCP bridge delegates review extraction to the existing
media worker. That is functionally useful, but the desired long-term design for
the current 8-GB / ~4-GB-Docker laptop is to separate lightweight review access
from the heavy production lane so background preprocessing can continue.

Potential flow:

`finalized local artifacts -> lightweight read-only review service -> MCP bridge/tunnel -> ChatGPT`

while independently:

`background preprocessing -> serialized heavy lane`

and:

`creative render -> highest-priority heavy-lane work`.

The review service must not load torch, WhisperX, CTranslate2 or another ML
model. It should read only finalized artifacts and perform only lightweight
operations concurrently. Heavy review work (video transcode, broad shot
analysis, long decode) should join the same serialized/admission-controlled
heavy lane rather than compete with WhisperX/rendering.

Caption validation should reuse the same immutable proxy/audio artifact across
phases. One logical phase may consume one long range or several smaller audio slices.
There is no application-level duration ceiling on direct audio extraction; tool
payload size, request timeout and review precision remain operational
considerations.

A seek-friendly cached English-dub audio sidecar is a strong future optimization
for this hardware because it can reduce repeated MP4 decode/transcode during
caption review.

Before enabling concurrent review + preprocessing, benchmark real memory peaks.
See `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.

No code should be written for this separation until the user explicitly asks.



## Hardware-placement update after stress benchmark — 2026-10-05

The media bridge is logically independent from Docker. Its current Docker
deployment is an operational packaging choice, not an architectural
requirement.

On the current 8-GB host / ~4-GB-Docker laptop, worst-case benchmarking showed
that heavy model + heavy FFmpeg overlap can produce a real memory-exhaustion
failure. Therefore a future host-native bridge/tunnel is worth considering so
transport/control overhead does not consume the constrained Docker budget.

Any host-native bridge must remain:
- read-only;
- allowlisted to finalized Content Platform artifacts;
- free of ML/model dependencies;
- single-operation for current hardware;
- authenticated through the Secure MCP Tunnel;
- unable to fetch arbitrary local paths or arbitrary Internet URLs.

No migration from the currently deployed Docker bridge is approved yet.

Stress evidence also establishes that:
- sustained four-minute bounded audio review is practical;
- 2-minute max-frame review is practical;
- 2-minute shot/face analysis is heavy and must not be treated as review-lane
  work;
- heavy Distil/WhisperX + another heavy media job is NO-GO.

See `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md`.



## Current Docker media-bridge container — exact role

The running `content-platform-media-bridge` container on host-loopback port
`8092` is an MCP adapter, not a second media worker.

Current responsibilities:
- expose the Content Platform MCP server on `127.0.0.1:8092`;
- accept narrow read-only MCP tools such as analysis-proxy audio, review frames
  and review metadata;
- call the existing media-worker HTTP review endpoints over the private Docker
  network;
- decode the worker's JSON/base64 payloads;
- return actual MCP `AudioContent`, `ImageContent` and text to ChatGPT.

It does **not** currently:
- run WhisperX itself;
- render Shorts;
- create proxies;
- own FFmpeg media extraction;
- access arbitrary Internet URLs;
- replace the main media worker.

The optional `media-bridge-tunnel` sidecar points to
`http://media-bridge:8092/mcp`.

Therefore:
- the core Content Platform can preprocess/render without the 8092 bridge;
- ChatGPT's current planned Secure-MCP media access needs an MCP bridge somewhere;
- if the tunnel is not configured, the 8092 service is only locally available
  and has no ChatGPT consumer;
- future implementation may keep it in Docker, move the tiny adapter to the
  Windows host, or disable/start it on demand;
- do not remove or move it until the final bridge deployment choice is approved.

## Scheduling decision update — preprocessing yields to review

The earlier concurrent light-review proposal is superseded.

On the current laptop, all user-driven media review should be treated as
interactive priority work. Background preprocessing runs only during idle time
and yields at the next safe persisted boundary before review/render media work
starts.

This means the MCP bridge may remain lightweight, but requests flowing through
it are allowed to trigger exclusive media-lane ownership.

Examples:
- caption-validation audio fetch -> pause/yield background preprocessing;
- broad frame/video review -> pause/yield preprocessing;
- shot analysis -> pause/yield preprocessing;
- rendered-Short inspection -> pause/yield preprocessing.

Simple MCP metadata/status reads do not need to acquire the heavy media lane.

See `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md` for the scheduler design.



## Temporary operating decision: R2 + Telegram + direct ChatGPT upload

Status update — 2026-10-05:

The autonomous MCP media bridge remains future work, but it is **not a blocker**
for current media review.

Until MCP is fully connected and empirically validated, use this accepted
human-assisted bridge:

`local artifact -> guarded private R2 -> Telegram signed-link action -> user phone download -> direct ChatGPT file upload`

For rendered Shorts:
- use the existing temporary rendered-Short R2 object;
- user may open/download via the Telegram `Watch Short` action;
- for complete ChatGPT review, upload the actual MP4 into the conversation.

For whole analysis proxies:
- use the existing explicit <=96-hour R2 proxy exception;
- provide a concise Telegram `Download Proxy` signed-link action;
- user downloads the MP4 and uploads it directly to ChatGPT;
- ChatGPT can then inspect the actual uploaded media and continue review in
  logical phases using that same uploaded file.

Do not use third-party R2 mobile applications as the normal path and do not put
R2 credentials on the phone merely to support review.

### MCP status under this decision

MCP is still desirable for full autonomy because it can eventually remove the
manual phone download/direct-upload step.

However:
- do not block caption/media QA waiting for MCP;
- do not claim R2 signed URLs alone are model-consumable;
- do not overbuild the bridge before testing actual OpenAI media transport
  behavior;
- preserve the deployed 8092 adapter for now unless a later implementation
  decision explicitly changes it.

The direct uploaded MP4 is the authoritative ChatGPT review input for this
temporary workflow.

## Tunnel viability conclusion — 2026-10-07

Current decision: **do not make further tunnel implementation/configuration
changes merely to solve audio listening.**

The earlier tunnel work proved two different things:

1. **Secure MCP Tunnel can work as transport.**
   - The local tunnel client previously reached healthy/ready state.
   - ChatGPT successfully discovered/called the Content Platform media-review
     MCP app after the account-side app was connected.
   - A real `get_analysis_proxy_audio` call completed through that connected
     MCP path.

2. **The active ChatGPT connector did not make MCP AudioContent audible to the
   model.**
   - The bridge returned the correct MCP result containing both a text
     descriptor and `AudioContent(audio/mpeg)`.
   - The active ChatGPT conversation exposed the text descriptor but omitted
     the audio block from model input.
   - Therefore tunnel connectivity was successful while direct listening still
     failed.

A tunnel restart/reactivation would therefore restore private MCP reachability
but, based on the validated behavior, would **not by itself solve direct audio
perception**. The limiting layer is the ChatGPT client/connector's handling of
MCP audio content, not the Content Platform's audio extraction and not the
network tunnel.

OpenAI's current product/developer documentation continues to describe Secure
MCP Tunnel as the supported way to make private/on-prem/developer-machine MCP
servers reachable from supported OpenAI products. It does not provide a
guarantee that arbitrary MCP audio tool-result content is delivered to the
ChatGPT text model as an audible/model-consumable audio modality.

Operational rule:
- keep the bridge/tunnel code for future reuse;
- do not spend production time reactivating or redesigning it solely for audio;
- only revisit direct-audio tunnel work when the active ChatGPT surface exposes
  a model-consumable audio result, or current OpenAI documentation explicitly
  documents such support and it can be empirically revalidated;
- the current production workflow should continue using direct local visual
  review plus the approved caption/audio evidence fallback rather than waiting
  on tunnel audio.

The user explicitly asked that this phase make **no tunnel changes**. The
2026-10-07 deployment work changes only the already-written
`mcp.tunnel.status` observability bug so an unreachable sidecar reports
`UNAVAILABLE` instead of false `READY`; it does not start, configure or alter
the tunnel transport.



### Phase 2 final validation — 2026-10-07

No tunnel configuration or tunnel transport implementation was changed in this
phase.

Validated runtime:
- deployment #1128 completed successfully at
  `766a41d85adcc8a0e48dfa9a2551bb4b554541bf`;
- control issue #1126 proved deployed `review.frames` accepts
  `maxSamples=60` against a local GENERATED_VIDEO;
- control issue #1133 proved the tunnel status observability fix: because the
  sidecar is currently not running/reachable, `mcp.tunnel.status` correctly
  returns `UNAVAILABLE` rather than false `READY`.

Tunnel/audio conclusion:
- Secure MCP Tunnel is technically viable for making the private local MCP
  bridge reachable to supported OpenAI products;
- this was already empirically proven earlier when the tunnel reached
  healthy/ready state and ChatGPT successfully invoked the bridge's audio tool;
- however the active ChatGPT connector surfaced only the textual portion of the
  MCP result and did not expose the returned `AudioContent(audio/mpeg)` block
  as model-consumable audio;
- therefore reactivating the same tunnel today would restore tool reachability,
  but there is no evidence it would make the model able to hear the audio;
- the missing capability is at the ChatGPT host/connector media-delivery layer,
  not the tunnel network path and not Content Platform audio extraction.

Do not spend more project time on tunnel audio until the ChatGPT surface changes
or OpenAI explicitly documents and exposes model-consumable MCP audio results
that can be empirically validated.

### Rollback deployed — 2026-10-07

The temporary tunnel-status observability change from the prior phase has been
reverted and the rollback is live at
`a32596abbc1089075db2cac5fb2b8ae84bdfc86d`.

The deployment retained the 60-frame local rendered-video review capability,
which was revalidated after rollback through control issue #1144.

This document keeps older tunnel implementation/validation sections only as
historical reference. They are not instructions to start or depend on the
tunnel in current production.

