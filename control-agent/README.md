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

## Supported actions

- control-agent.update
- control-agent.update-status
- gridshare.account
- gridshare.instances
- gridshare.gpus
- gridshare.instance.status
- gridshare.instance.launch
- gridshare.launch-best-gpu
- gridshare.instance.stop
- gridshare.worker.fetch-artifacts
- gridshare.worker.benchmark
- gridshare.worker.upload-episode
- gridshare.worker.bootstrap
- local-media.search
- local-media.inspect
- local-media.visual-context
- local-media.shot-analysis
- episode.ingest
- episode.preprocess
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
- media.render-repo-file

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
2. `gridshare.worker.bootstrap` uploads only the approved media-worker
   preprocessing code, installs GPU dependencies, and runs `gpu-smoke.py`.
3. `gridshare.worker.upload-episode` copies one episode from the read-only
   local anime mount to the GPU scratch disk and verifies SHA-256 on both ends.
4. `gridshare.worker.benchmark` starts the remote media worker and executes
   the large-v3 WhisperX + analysis-proxy benchmark for that uploaded episode.
5. `gridshare.worker.fetch-artifacts` copies benchmark/transcript/proxy
   artifacts back to durable local storage, builds a SHA-256 manifest, verifies
   required artifact classes exist, and by default stops the GPU only after
   that verification succeeds.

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


## Automatic host updater

The control agent no longer depends on the local media-worker service. GitHub
and GridShare control remains available while Spring Boot and the local
media-worker are stopped.

A Windows scheduled task acts only as a hidden request watcher for explicit platform updates
without granting the container access to the Docker socket or unrestricted
host execution.

Install it once from the repository root:

    powershell -ExecutionPolicy Bypass -File .\ops\install-control-agent-updater.ps1

The installer:

- registers a current-user Scheduled Task;
- runs once at logon and every two minutes by default;
- stores updater state under
  `%LOCALAPPDATA%\ContentPlatform\Updater`;
- creates a separate deployment clone instead of modifying the developer
  checkout.

Each update cycle:

1. fetches the configured `CONTENT_CONTROL_GITHUB_REF` branch into the
   isolated deployment clone;
2. builds a candidate control-agent image;
3. runs the complete control-agent unit suite against that image;
4. preserves the currently running agent while build/tests execute;
5. tags the tested candidate as `content-platform-control-agent:local`;
6. recreates only `content-control-agent` using `--no-deps --no-build`;
7. verifies the replacement container remains running;
8. automatically restores the previous stable image if replacement fails.

The updater deliberately does not rebuild or start Spring Boot, Postgres, or
the local media worker.

The deployment clone also supplies the latest approved `media-worker`
preprocessing files mounted read-only into the control agent. Durable episode
media and cloud artifacts continue to come from the main machine paths defined
in the main checkout's `.env`.

Logs:

    %LOCALAPPDATA%\ContentPlatform\Updater\logs\updater.log

To change the poll cadence:

    powershell -ExecutionPolicy Bypass -File .\ops\install-control-agent-updater.ps1 -IntervalMinutes 5

To uninstall the task:

    powershell -ExecutionPolicy Bypass -File .\ops\uninstall-control-agent-updater.ps1

To also remove the isolated deployment clone/state:

    powershell -ExecutionPolicy Bypass -File .\ops\uninstall-control-agent-updater.ps1 -RemoveDeploymentClone


## Explicit platform updates

The local deployment no longer fetches GitHub commits on an idle timer.

The Windows task `ContentPlatformControlAgentUpdater` remains installed only as
a hidden request watcher. When no request file exists, it exits immediately
without running `git fetch`, checking commits, building images, or recreating
containers.

Use the control action:

    {
      "version": 1,
      "action": "control-agent.update",
      "idempotencyKey": "platform-update-<unique-id>",
      "args": {
        "reason": "Apply the current Content Platform changes"
      }
    }

The control agent writes the request into the shared updater state. The hidden
Windows watcher consumes that request on its next trigger and performs the
existing isolated-clone/test/build/deploy/rollback flow.

Check progress with:

    {
      "version": 1,
      "action": "control-agent.update-status",
      "args": {}
    }

This keeps Git/network/build activity explicitly initiated while preserving the
ability for ChatGPT to update the local stack without requiring the user to run
PowerShell manually.


### Watcher cadence

Because launching Windows PowerShell from Task Scheduler can briefly flash a
console even when `-WindowStyle Hidden` is used, the request watcher is not run
at logon and now checks only every 30 minutes.

Idle watcher runs still perform no Git fetch, commit comparison, Docker build,
or deployment. Those operations remain gated by an explicit
`control-agent.update` request.

The tradeoff is that an explicit deployment request can wait up to about
30 minutes before the host watcher consumes it. Batch repository changes before
requesting deployment.
