# Content Control Agent

The Content Control Agent bridges private GitHub issues to the local Content
Platform HTTP APIs.

It is not a remote shell. Only actions explicitly mapped in app.py can run.

## Command source

The agent polls open issues in the configured private repository. A command
issue title must begin with:

    [CONTROL]

The issue body must contain one JSON object, either raw JSON or inside a JSON
Markdown code fence.

Example:

    {
      "version": 1,
      "action": "episode.preprocess",
      "idempotencyKey": "jjk-s02e05-preprocess-v1",
      "args": {
        "sourceContentId": 90
      }
    }

Mutating actions require idempotencyKey. Completed results are cached in SQLite.
If a previous mutating attempt is still marked PROCESSING after an interruption,
the agent will not replay it automatically.

## Canonical capability index

Future ChatGPT sessions should read `docs/PLATFORM_CAPABILITIES.md` before
asking the user to perform manual operational work. That file is the canonical
cross-platform action/endpoint/tool index and must be updated whenever an
allowlisted action or important operational capability changes.

## Supported actions

- control-agent.update
- control-agent.update-status
- control-agent.listener-status
- control-agent.listener-stop
- gridshare.account
- gridshare.instances
- gridshare.gpus
- gridshare.instance.status
- gridshare.instance.launch
- gridshare.launch-best-gpu
- gridshare.instance.stop
- gridshare.worker.fetch-artifacts
- gridshare.worker.benchmark
- gridshare.worker.benchmark-start
- gridshare.worker.benchmark-status
- gridshare.worker.upload-episode
- gridshare.worker.upload-analysis-proxy
- gridshare.worker.bootstrap
- gridshare.worker.bootstrap-start
- gridshare.worker.bootstrap-status
- local-media.search
- local-media.inspect
- local-media.visual-context
- local-media.shot-analysis
- review.artifacts
- review.metadata
- review.frames
- review.audio
- review.audio-transcript-full
- review.audio-transcript
- review.shots
- media.job
- media.jobs
- episode.ingest
- episode.preprocess
- episode.transcript-verification-context
- episode.transcript-verification.submit
- episode.transcript-verification
- episode.status
- episode.editorial-context
- episode.analysis-proxy
- episode.intelligence.submit
- episode.creative
- moment.plan
- moment.materialized-candidates
- moment.jobs
- moment.queue
- moment.queue-all
- moment.final-plan.get
- moment.final-plan.submit
- media.render
- media.derpy-episode03.batches.summary (read-only, no args; Batch 1..8 folder discovery)
- media.derpy-episode03.batches.page (read-only; args batch 1..8 and page 0..39; 4 image thumbnails)
- media.derpy-episode03.batches.detail (read-only; args batch 1..8 and index 0..119; enlarged preview)
- media.derpy-episode03.batches.promote-approved (Batch 2 I018–I025 only; SHA-guarded replacement; archive superseded PNGs in place; requires idempotencyKey)
- media.derpy-episode03.batches.rename (mutating, SHA-guarded PNG scene filename repairs, requires idempotencyKey)
- media.night-city.assets.page (read-only; args `{"page":0}`, 0–19; owner `generated/images/night city` images, 6 metadata/preview tiles per page; no source modifications)
- media.asset-library.organize (fixed scoped 14-asset semantic naming and byte-preserving copies; source originals remain)
- media.asset-library.catalog (read-only image library index and tags)
- media.multiplane-depth-travel.words.r5.render (fixed no args; full XY vertical and diagonal valid alpha gap traversal, immutable r5)
- media.multiplane-depth-travel.words.r4.render (strict no-args, fixed word planes, continuous physical drone flight, immutable r4)
- media.multiplane-depth-travel.words.r3.render (no arguments; actual transparent-hole camera flythrough, fixed layers, immutable r3)
- media.multiplane-depth-travel.words.r2.render (no arguments; readable-hold corrected depth passes, immutable r2)
- media.multiplane-depth-travel.words.render (no arguments; pinned ONE through SEVEN original chrome PNGs; immutable Windows MP4)
- media.multiplane-depth-travel.cinematic-gothic.render (no arguments; seven pinned local Gothic scene PNGs, 8-second portrait original-only immutable MP4)
- media.multiplane-depth-travel.image-inventory (read-only PNG dimensions/alpha/name inventory scoped to generated/images)
- media.multiplane-depth-travel.poc (original 7-layer 2D portal demo; no args = immutable r1; only revision=r2 allowed for improved late-layer timing)
- media.render-repo-file
- media.stickman-motion-test-v1.render (no args, 6-second original motion only; immutable host MP4)
- media.ep03.remotion-preview30-v3.render (fixed no-args: real original I001–I012 art, scene-specific Remotion graphics and generated original sound effects, 30s landscape MP4 with audio; immutable v3)
- media.ep03.remotion-preview30.render (fixed no-args, first 12 pre-existing local EP003 PNGs, 30s silent 1920x1080 Remotion MP4; no source art regenerated)
- media.stickman-svg-motion-v1.render (no args; true full-resolution resvg/FFmpeg vector animation)
- media.stickman-svg-motion-v1.preview (read-only bounded PNG proof)

Large JSON payloads should use repoFile. The agent fetches that JSON from the
private repository using the configured GitHub token and ref.

## GitHub token

Create a fine-grained GitHub personal access token scoped only to this private
repository.

Minimum repository permissions:

- Contents: Read
- Issues: Read and write
- Metadata: Read

Put the token only in the local .env file:

    CONTENT_CONTROL_GITHUB_TOKEN=github_pat_xxx

Do not commit the token.

## Local endpoints

The Docker defaults are:

- Spring Boot: http://host.docker.internal:8080
- media-worker: http://media-worker:8090

Spring Boot can keep running directly on Windows. No public tunnel or inbound
port forwarding is required.

## Start

    docker compose up -d --build content-control-agent

Logs:

    docker compose logs -f content-control-agent

Tests:

    docker compose run --rm content-control-agent python -m unittest test_app

## Safety boundary

The agent does not accept arbitrary URLs, HTTP methods, shell commands, or
filesystem commands. Adding another remote action requires changing the
whitelist in app.py.


## Local media discovery

The local anime library is mounted read-only into the control-agent container.
`local-media.search` only returns supported video files under that mount, and
`local-media.inspect` delegates to the media worker's existing inspection
endpoint. Neither action provides arbitrary filesystem access.


## GridShare cloud GPU control

The control agent can manage a deliberately constrained subset of GridShare
instance lifecycle operations. The GridShare API key is read only from the
local environment and is never included in GitHub command issues.

Local .env:

    GRIDSHARE_API_KEY=gs_live_...
    GRIDSHARE_API_BASE=https://gridshare.in

Read-only actions:

- gridshare.account
- gridshare.instances
- gridshare.instance.status

Mutating actions:

- gridshare.instance.launch
- gridshare.instance.stop

Launches require an idempotencyKey and are restricted by code to:

- exactly one GPU
- minimum VRAM of at least 12 GB
- disk size between 20 and 200 GB
- exposed ports 8090 and/or 8888 only
- GridShare's approved PyTorch image or an approved
  ghcr.io/yatharthkatyayan/* image
- an allowlisted set of WhisperX environment variables

Example status command:

    {
      "version": 1,
      "action": "gridshare.instances",
      "args": {}
    }

Example constrained launch:

    {
      "version": 1,
      "action": "gridshare.instance.launch",
      "idempotencyKey": "gpu-benchmark-5070ti-v1",
      "args": {
        "minVramGb": 16,
        "diskGb": 50,
        "image": "gridshare/pytorch:latest",
        "exposedPorts": [8090],
        "env": {
          "WHISPERX_MODEL": "large-v3",
          "WHISPERX_DEVICE": "cuda",
          "WHISPERX_COMPUTE_TYPE": "float16",
          "WHISPERX_BATCH_SIZE": "8"
        }
      }
    }

Do not put GRIDSHARE_API_KEY or any other secret in a GitHub control issue.


Live GPU inventory uses GridShare's SDK-backed marketplace endpoint:
GET /nodes/marketplace with available_only=true and optional min_vram_gb/city.


### Atomic best-GPU launch

Use `gridshare.launch-best-gpu` for normal cloud preprocessing work rather
than manually fetching inventory and launching a node in separate commands.

The action runs entirely inside one control-agent execution:

1. fetches the live GridShare marketplace;
2. keeps only available CUDA nodes satisfying the requested VRAM, system RAM,
   reliability, and hourly-rate constraints;
3. ranks candidates by measured GPU throughput, then reliability, VRAM, and
   price;
4. launches the strongest qualifying candidate immediately;
5. verifies the actual provisioned node against that candidate;
6. automatically terminates any substituted or non-compliant instance;
7. tries the next ranked candidate when the prior attempt is rejected.

The action defaults to the CUDA-only image:

    pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime

Example:

    {
      "version": 1,
      "action": "gridshare.launch-best-gpu",
      "idempotencyKey": "anime-preprocess-worker-v1",
      "args": {
        "minVramGb": 11.5,
        "minSystemRamGb": 12,
        "maxHourlyRateInr": 40,
        "minReliabilityScore": 2.5,
        "maxAttempts": 4,
        "diskGb": 50,
        "exposedPorts": [8090],
        "env": {
          "WHISPERX_MODEL": "large-v3",
          "WHISPERX_LANGUAGE": "en",
          "WHISPERX_DEVICE": "cuda",
          "WHISPERX_COMPUTE_TYPE": "float16",
          "WHISPERX_BATCH_SIZE": "8"
        }
      }
    }

For the current anime preprocessing benchmark, the recommended constraints are
approximately 11.5 GB minimum VRAM, 12 GB minimum host RAM, and a ₹40/hour
ceiling. This lets the selector prefer a 5070 Ti when one is free, then fall
back to a 5070 or another compliant CUDA GPU instead of waiting on a particular
node.


### Disposable GPU worker lifecycle

Cloud GPU disks are scratch space only. The control agent supports a complete
preprocessing lifecycle without manual SSH:

1. `gridshare.launch-best-gpu` selects and launches the strongest qualifying
   CUDA worker.
2. `gridshare.worker.bootstrap-start` uploads only the approved media-worker
   preprocessing code and starts dependency/CUDA bootstrap asynchronously.
   Poll `gridshare.worker.bootstrap-status` while it runs.
3. Create/reuse the analysis proxy locally. The proxy compresses video but
   preserves the selected English-dub audio with bitstream copy.
4. `gridshare.worker.upload-analysis-proxy` copies that smaller approved proxy
   from the analysis-proxy mount to GPU scratch and verifies SHA-256 on both ends.
   `gridshare.worker.upload-episode` remains legacy/diagnostic and should not be
   the normal WhisperX transfer path.
5. `gridshare.worker.benchmark-start` starts the remote media worker and
   large-v3 WhisperX + analysis-proxy benchmark asynchronously. Poll
   `gridshare.worker.benchmark-status` while it runs.
6. `gridshare.worker.fetch-artifacts` copies benchmark/transcript/proxy
   artifacts back to durable local storage, builds a SHA-256 manifest, verifies
   required artifact classes exist, and by default stops the GPU only after
   that verification succeeds.


Paid GPU work must remain observable. The status actions report the local SSH
process PID, inferred stage, elapsed time, log size/age/tail, current
`nvidia-smi` utilization and VRAM, active GPU compute processes, artifact
count/bytes, and a `stallSuspected` flag. Do not treat a launched GPU as
healthy merely because the instance is running. If bootstrap/benchmark fails,
or `stallSuspected=true`, stop the GridShare instance promptly before
debugging or retrying. The synchronous `gridshare.worker.bootstrap` and
`gridshare.worker.benchmark` actions remain only for compatibility; normal
paid preprocessing should use the observable start/status actions.

The control agent container mounts:

- the local anime library read-only at `/app/local-media`;
- the repository's `media-worker` directory read-only at
  `/app/repo-media-worker`;
- the user's SSH directory read-only at `/app/ssh`;
- durable cloud artifacts read/write at `/app/cloud-artifacts`.

The default host artifact folder is:

    ./cloud-artifacts

Override it with:

    CONTENT_CONTROL_CLOUD_ARTIFACT_HOST_PATH=D:/content-platform-data/cloud-artifacts

GPU scratch artifacts are not authoritative. A preprocessing run is only safe
to release after `gridshare.worker.fetch-artifacts` returns
`ARTIFACTS_VERIFIED_LOCALLY`.

The durable bundle contains at least:

- WhisperX large-v3 transcript JSON;
- aligned word timings embedded in the transcript artifact;
- benchmark summary with model/config/runtime metadata;
- analysis proxy media;
- SHA-256 manifest covering all copied files.

Raw extracted audio, temporary FFmpeg intermediates, virtual environments,
model downloads, and CUDA scratch files remain disposable.


## Manual work-session host updater

The Content Platform does not use a scheduled Windows updater while the machine
is idle.

GitHub/control-agent commands remain available through the running control-agent
container, but host Git fetch/build/deploy requires a manually started
PowerShell listener. This is intentional so no PowerShell window appears when
ChatGPT is not actively working.

The updater state and isolated deployment clone live under:

    %LOCALAPPDATA%\ContentPlatform\Updater

### Install/update the manual tools

From the repository root:

    powershell -ExecutionPolicy Bypass -File .\ops\install-control-agent-updater.ps1

Despite the legacy filename, this command no longer installs a Scheduled Task.
It:

- removes the old `ContentPlatformControlAgentUpdater` task if it exists;
- installs the bootstrap/listener/one-shot updater tools under
  `%LOCALAPPDATA%\ContentPlatform\Updater`;
- writes the configured repository path and branch to `config.json`;
- leaves nothing running in the background.

### Start a work session

When ChatGPT says repository changes need to be deployed, start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

Keep that PowerShell window open during the active coding/deployment session.

The listener:

- checks only the local update-request file;
- performs no Git fetch/build until ChatGPT explicitly sends
  `control-agent.update`;
- then uses the isolated deployment clone, tests, image builds, deployment and
  rollback flow;
- remains running for later explicit updates during the same work session.

### Listener status

ChatGPT can query:

    {
      "version": 1,
      "action": "control-agent.listener-status",
      "args": {}
    }

The listener publishes a heartbeat under the shared updater directory so the
control agent can report `LISTENING` or `STOPPED`.

### Stop the work session

The listener is user-managed and may remain running across an active work
session. ChatGPT must not stop it automatically merely because one task or
response is finished.

Only when the user explicitly asks to stop the listener, ChatGPT may send:

    {
      "version": 1,
      "action": "control-agent.listener-stop",
      "idempotencyKey": "listener-stop-<unique-id>",
      "args": {}
    }

The listener sees the local stop request and exits cleanly. The user may also
press Ctrl+C in the listener PowerShell window.

After it exits there is no scheduled task and no automatic PowerShell process.

### Explicit platform update

While the listener is running, ChatGPT sends:

    {
      "version": 1,
      "action": "control-agent.update",
      "idempotencyKey": "platform-update-<unique-id>",
      "args": {
        "reason": "Apply the current Content Platform changes"
      }
    }

Check deployment progress/state with:

    {
      "version": 1,
      "action": "control-agent.update-status",
      "args": {}
    }

### One-shot alternative

If only one deployment is needed and a persistent work-session listener is
unnecessary, first create the explicit update request and then run:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\run-control-agent-update-once.ps1"

That command processes the pending request and exits.

### Deployment behavior

Each explicit update:

1. fetches the configured `CONTENT_CONTROL_GITHUB_REF` into the isolated
   deployment clone;
2. checks out the fetched commit without modifying the developer checkout;
3. builds the control-agent, Spring API and media-worker candidates;
4. runs the control-agent unit suite;
5. keeps rollback images for the currently stable stack;
6. deploys the tested images;
7. checks platform health;
8. automatically restores the previous stable stack if replacement fails.

Logs:

    %LOCALAPPDATA%\ContentPlatform\Updater\logs\updater.log

To stop any listener and remove legacy scheduled state:

    powershell -ExecutionPolicy Bypass -File .\ops\uninstall-control-agent-updater.ps1

To also delete the isolated deployment clone/state:

    powershell -ExecutionPolicy Bypass -File .\ops\uninstall-control-agent-updater.ps1 -RemoveDeploymentClone



## Review artifact access

The review actions provide read-only editorial access to approved media roots
through the media worker. They do not provide arbitrary filesystem access.

Supported artifact types:

- `ANALYSIS_PROXY` — files under `ANALYSIS_PROXY_ROOT` whose file names use
  the `anime-analysis-*` convention;
- `GENERATED_VIDEO` — rendered videos under `MEDIA_ROOT/videos`.

Available actions:

- `review.artifacts` — discover reviewable artifacts and metadata;
- `review.metadata` — inspect one artifact's duration/resolution/frame rate,
  audio presence and fingerprint;
- `review.frames` — sample representative timestamped JPEG frames from an
  exact time range;
- `review.shots` — run shot/face/framing analysis over exact ranges.

Each frame/shot response includes the artifact identity/fingerprint and exact
source timestamp so editorial decisions can be carried into the final
CreativePlan without timestamp ambiguity.

The analysis proxy is the default editorial copy. The original full-resolution
episode remains authoritative for targeted final crop/detail validation and
final rendering.


### Whole-episode transcript verification

For English-dub anime, production uses WhisperX timing as authoritative. Subtitle
and CC text is supporting evidence only.

After full-episode WhisperX preprocessing and before normal creative/render work:

1. fetch `episode.transcript-verification-context`;
2. self-review every WhisperX word for the complete episode;
3. submit full contiguous coverage through
   `episode.transcript-verification.submit`;
4. inspect `episode.transcript-verification`;
5. proceed only when the verification is READY with no ambiguous spans.

This is reusable episode preprocessing; do not correct only the selected Short
range.


### Automatic paid-GPU audio finalization

Normal `gridshare.worker.benchmark-start` calls must include the local source
identity (`sourceContentId`, `sourceRelativePath`) in addition to the uploaded
proxy's `remoteRelativePath`.

The background benchmark owns its terminal lifecycle:
- remote WhisperX/proxy work finishes;
- artifacts are fetched to `CLOUD_ARTIFACT_ROOT`;
- transcript/summary/proxy presence and local SHA manifest are verified;
- the paid GridShare instance is stopped automatically;
- the local bundle is imported into the normal transcript/proxy caches;
- only then is terminal COMPLETED notified.

`gridshare.worker.fetch-artifacts` always stops the paid instance after a
verified local copy. Disabling that stop is not supported for normal audio
preprocessing.

Background bootstrap/benchmark failures also attempt automatic GPU shutdown.

GPU lifecycle notifications are emitted directly by the control agent through
the Spring notification outbox and are independent of media-worker queue
activity.


### Priority side channel

The control agent has a dedicated priority polling lane for operations that must
remain responsive while a normal control action is long-running:

- `notification.send`
- `media.notification-test`
- `episode.status`
- `gridshare.instance.status`
- `gridshare.worker.bootstrap-status`
- `gridshare.worker.benchmark-status`
- `gridshare.instance.stop`
- `control-agent.update`
- `control-agent.update-status`
- `control-agent.listener-status`

This prevents long uploads or provider calls from blocking notification
delivery, status inspection, emergency GPU shutdown, or deployment requests.

For legacy deployments that predate this side channel, a synchronous SCP may
still block the whole agent. If immediate recovery is required, restarting only
the `content-platform-control-agent` container terminates that local SCP
process. Persisted idempotency state prevents blind replay; queued status/stop/
update commands can then drain. Do not restart the media worker solely to
recover the control agent.

## Notification diagnostics and priority timeout

The priority control lane includes:
- `notification.send`;
- `notification.status`;
- `notification.event`;
- notification test/status operations;
- updater/listener status;
- emergency GPU status/stop operations.

Remote HTTP calls on this lane use
`CONTENT_CONTROL_PRIORITY_REQUEST_TIMEOUT_SECONDS` (default 10 seconds).
Long media requests continue to use `CONTENT_CONTROL_REQUEST_TIMEOUT_SECONDS`
(default 1800 seconds).

Examples:

```json
{"version":1,"action":"notification.status","args":{}}
```

```json
{"version":1,"action":"notification.event","args":{"eventId":397}}
```

These diagnostics never return `TELEGRAM_BOT_TOKEN` or the raw chat ID.

### Emergency recovery when the control agent is not polling

A Docker restart is only a first recovery attempt. Verify recovery by creating a
fresh harmless control issue and confirming that the agent adds a
`CONTENT CONTROL PROCESSING` comment.

If fresh priority and non-priority probes both remain untouched, the control
agent is not polling GitHub and therefore cannot execute
`control-agent.update` for itself. Use the installed one-shot host updater:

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

This uses the normal isolated-clone updater, tests, image builds, deployment,
health check and rollback behavior. PostgreSQL remains the durable authority for
notification/outbox and workflow state; do not restart PostgreSQL solely to
recover control polling.

The 2026-10-07 recovery validated this path with deployed SHA
`0734cb4f7a64c2275dfdd87c7a4a40e131fa8cbc`, 94 passing tests, a clean
notification queue (0 PENDING/RETRY/FAILED), and a fresh Telegram smoke event
that reached `DELIVERED` on the first attempt.

## Fresh YouTube API gate (2026-10-17 source feature; verify deployment)

The read-only control action `youtube.analytics.live-preflight` accepts `{"trigger":"NEXT_SHORT_START","days":28}` before every Short's P01 discovery, or `{"trigger":"SCHEDULE_RECOMMENDATION","days":28}` before every proposed Studio posting time. Every invocation GETs Spring `/api/v1/youtube/analytics/live-preflight`, which fetches **direct Google Data API** owned-channel status/region/privacy/video counters and **direct Google Analytics API** day/video/country results. The old `youtube.analytics.videos`, `youtube.analytics.sync` and DB-only schedule tables are not sufficient. Private/region-blocked/distribution-censored results are kept separate; copyright Content ID claims and manual Studio-only schedules remain operator checks. On failure the gate returns `LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED`; no stale DB fallback or claimed scheduling optimum.

Known production control commands `episode.creative`, `moment.plan`, `moment.queue`, `moment.queue-all`, `media.render` and `media.render-repo-file` also run an independent `NEXT_SHORT_START` preflight automatically **before** business execution and reject unverified responses; this is distinct from the P01 agent's explicit start check. `publication.scheduling-recommendations` invokes its own distinct fresh scheduling preflight in Spring. All of these are read-only checks; no automatic YouTube upload or schedule action is authorized. The source change is **not a live deployed pass**, so run the existing local update + Java 25/JUnit and Python unittest checks and authenticated read-only preflight before relying on it. Full policy: `docs/YOUTUBE_LIVE_API_PREFLIGHT.md`.

- `media.stickman-film01.mirror-acting-v1.render`: fixed no-args original 8s resvg acting internal video, immutable Windows output; no full 120sec movie produced.
- `media.stickman-film01.mirror-acting-v1.preview`: read-only, fixed no-args original SVG art inspection, bounded two PNG stills.
