# GridShare GPU preprocessing benchmark

This benchmark validates whether cloud GPU preprocessing is worth integrating
into the Content Platform before changing production orchestration.

## Target configuration

- NVIDIA GPU with at least 16 GB VRAM for the first test
- 30+ GB system RAM preferred
- WhisperX model: large-v3
- device: cuda
- compute type: float16
- batch size: 8 initially
- one heavy ASR process at a time
- CPU FFmpeg/video work may overlap only after the baseline is measured

## Files

- Dockerfile.gpu
- docker-compose.gpu.yml
- gpu-smoke.py
- gpu-benchmark.py

## What the benchmark measures

gpu-benchmark.py calls the existing media-worker endpoints for one local
episode:

1. /api/v1/media/local-episode/inspect
2. /api/v1/media/local-episode/dub-transcript
3. /api/v1/media/local-episode/analysis-proxy

It writes the full transcript JSON and a compact timing summary under
/workspace/benchmarks.

Shot-analysis timing remains a separate benchmark because the production
application supplies story/scene windows to that endpoint.

## Before processing an episode

Run the GPU smoke test inside the final worker image:

    python /app/gpu-smoke.py

The result must report:

- cudaAvailable = true
- the expected NVIDIA GPU
- a successful real float16 CUDA matrix multiplication
- WhisperX import OK
- CTranslate2 import/device discovery

If the CUDA kernel test fails, stop the GridShare instance rather than
downloading large-v3.

## Benchmark command

Once the worker is serving on port 8090 and an episode is available under
/app/local-media:

    python /app/gpu-benchmark.py \
      --episode "relative/path/to/episode.mkv"

Example output files:

    /workspace/benchmarks/<episode>-<timestamp>-transcript.json
    /workspace/benchmarks/<episode>-<timestamp>-summary.json

## Batch-size tuning

Do not start multiple large-v3 processes on the 16 GB GPU initially.

Benchmark in this order:

1. batch size 8
2. batch size 12, only if VRAM has comfortable headroom
3. batch size 16, only if batch 12 remains stable

Measure actual runtime and VRAM before increasing concurrency.

## Cost comparison

For each run record:

- GridShare GPU model
- quoted INR/hour rate
- total instance cost
- WhisperX elapsed seconds
- analysis-proxy elapsed seconds
- total elapsed seconds
- transcript word count
- transcript quality against the existing local result

The first benchmark should use an episode we already processed locally so the
cloud result can be compared directly.

## Storage limitation

GridShare instance workspace checkpointing is not our long-term media/model
storage strategy. Large episode files and model caches should eventually move
to object storage so compute instances can be disposable.

For the first benchmark, instance-local disk is sufficient.


## First GridShare launch strategy

For the first paid benchmark, do not publish the private Content Platform source
inside a public container registry.

Launch this public base image on the selected NVIDIA node:

    pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime

Then copy only the media-worker preprocessing files from the local laptop into:

    /workspace/content-platform-media-worker

Required files/directories:

- app/
- requirements.gpu.txt
- gpu-smoke.py
- gpu-benchmark.py
- gridshare-bootstrap.sh

Run:

    chmod +x /workspace/content-platform-media-worker/gridshare-bootstrap.sh
    /workspace/content-platform-media-worker/gridshare-bootstrap.sh

Then:

    source /workspace/content-platform-media-worker/gridshare-runtime.env
    python /workspace/content-platform-media-worker/gpu-smoke.py

Only after the smoke test reports OK should an episode be uploaded and large-v3
downloaded.

This first worker intentionally excludes anime-face-detector. Version 0.1.0
requires Python 3.12, while the official PyTorch 2.8 CUDA runtime uses Python
3.11. The cloud benchmark is therefore scoped to WhisperX and analysis-proxy.
Shot/framing analysis remains a separate stage until we decide whether to keep
it local/CPU or give it a dedicated Python 3.12 worker.
