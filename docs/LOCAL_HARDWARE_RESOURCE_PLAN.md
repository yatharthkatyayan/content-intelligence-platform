# Local Hardware Resource Plan

Updated: 2026-10-05

## Purpose

This document defines the hardware-aware execution plan for the current Content
Platform laptop and separates it from future higher-throughput hardware scope.

No implementation is authorized by this document. It records the design and
resource constraints only. Do not change queueing, worker concurrency, Docker
limits, WhisperX configuration or review-service execution until the user
explicitly asks for implementation.

## Current machine constraint

Current operating hardware, by explicit user statement:

- laptop RAM: 8 GB total;
- Docker Desktop allocation: approximately 4 GB;
- local anime WhisperX model: `distil-large-v3`, intentionally chosen instead
  of `large-v3` because of the machine's memory limits.

Repository/runtime evidence confirms memory is already a first-class constraint:

- `docker-compose.yml` sets `WHISPERX_BATCH_SIZE=1`;
- local CPU WhisperX uses `distil-large-v3`;
- WhisperX runs in an isolated child process so torch/WhisperX/CTranslate2/model
  memory is reclaimed by the operating system immediately after each job;
- anime audio preprocessing is already chunked at 60-second windows with overlap;
- video preprocessing is already chunked at 60-second windows and persists chunk
  state for reuse/resume;
- prior Season 2 preprocessing has produced real `Cannot allocate memory`
  failures during FFmpeg/proxy work;
- therefore the current Docker allocation must be treated as a hard practical
  resource envelope, not as spare capacity.

Do not assume that because two containers can start they can safely perform two
heavy media operations simultaneously.

## Feasibility conclusion

A media-review lane **can** coexist with background preprocessing on the current
machine if and only if the review lane is kept lightweight and explicitly
resource-aware.

Safe/likely concurrent operations:
- MCP request routing;
- metadata reads;
- transcript/timing/database reads;
- reading finalized manifests/fingerprints;
- small bounded audio extraction from an already-finalized proxy/audio sidecar;
- returning already-created frames/images/audio to ChatGPT.

Operations that should **not** normally overlap with active local WhisperX or a
creative render on this 4-GB Docker budget:
- a second ML model load;
- any second Whisper/ASR job;
- full-video re-encoding;
- long/high-resolution video clip transcodes;
- expensive face/shot analysis over large ranges;
- multiple concurrent FFmpeg jobs;
- review work that decodes the full episode unnecessarily.

The goal is not "two media workers at once." The goal is one heavy production
lane plus one tiny read-only review/control lane.

## Recommended current-machine architecture

Three logical lanes, but only one heavy-compute lane:

### 1. Heavy production lane

Owns:
- analysis-proxy generation;
- local `distil-large-v3` WhisperX;
- video preprocessing;
- creative rendering;
- other CPU/RAM-heavy FFmpeg work.

This lane remains serialized on the current laptop.

### 2. Priority/admission controller

Desired priority:

`CREATIVE_RENDER > INTERACTIVE_HEAVY_REVIEW > BACKGROUND_PREPROCESSING`

Important current-hardware refinement:

- background preprocessing may run continuously when the machine is otherwise
  idle;
- a render request must stop admission of new preprocessing units;
- preprocessing yields only at a safe persisted boundary;
- a currently executing non-interruptible 60-second WhisperX/FFmpeg unit is
  allowed to finish rather than being killed mid-artifact;
- after that safe unit completes, render gets the heavy lane;
- after render completes, background preprocessing resumes from persisted
  stage/chunk state;
- pause/yield must not increment retry count or mark preprocessing FAILED.

For the current 4-GB Docker envelope, do **not** run render and WhisperX at the
same time.

### 3. Lightweight ChatGPT review lane

This lane must be independent from the heavy production queue but constrained to
low-memory operations.

It may run while preprocessing is active only for:
- metadata/manifests;
- transcript/timing access;
- small audio slices from finalized media;
- already-created review images/frames;
- lightweight file/fingerprint checks.

It must have a single-operation concurrency cap on the current hardware.

If a requested review operation is heavy, it should be classified as
`INTERACTIVE_HEAVY_REVIEW` and use the same heavy lane/admission rules instead
of competing with WhisperX/rendering.

## Caption-validation plan on current hardware

Caption validation does not require another ASR model.

Preferred flow:

1. preprocessing produces/reuses one finalized analysis proxy;
2. preprocessing produces the authoritative WhisperX transcript using local
   `distil-large-v3`, batch size 1;
3. optionally persist/reuse an English-dub audio sidecar from the same proxy so
   later review does not repeatedly decode the MP4 container;
4. when the episode reaches CAPTION_VALIDATION, ChatGPT receives transcript
   word indexes/timestamps;
5. the review lane serves bounded audio slices from the finalized proxy/audio
   sidecar;
6. ChatGPT independently checks the spoken words;
7. verification progress/corrections are persisted;
8. background preprocessing of other episodes may continue because caption
   review itself does not load WhisperX.

The <=45-second existing review-audio limit is not the caption phase size and is
not an architectural media limit. One logical validation phase may cover
multiple minutes / hundreds of words and use several ordered audio slices from
the same immutable proxy fingerprint.

### Resource rule during WhisperX

While local WhisperX is actively loaded:
- allow metadata/transcript reads freely;
- allow at most one very small audio-extraction operation only after a real
  benchmark demonstrates adequate headroom;
- until that benchmark exists, the conservative policy is to serve cached/audio
  sidecar bytes without transcoding, or wait for the current 60-second WhisperX
  child to exit before launching FFmpeg extraction;
- never launch video re-encoding or another model concurrently.

This is intentionally conservative because the repository already contains a
real memory-exhaustion failure.

## Review artifact optimization

For this hardware, prefer preprocessing once and reading many times.

Useful durable lightweight artifacts:
- whole analysis proxy;
- English-dub audio sidecar or equivalent seek-friendly cached audio artifact;
- immutable WhisperX aligned transcript;
- video-analysis chunks;
- representative/precomputed frames where useful;
- manifests/fingerprints.

The review lane should reuse these artifacts rather than recomputing them.

A cached audio sidecar is especially valuable because caption review becomes
mostly disk I/O + bounded byte delivery instead of repeated full-container
decode/transcode.

## Resource admission policy to implement later

Before implementation, benchmark the current laptop under controlled workloads.

Measure at minimum:
- Docker memory usage at idle;
- Spring API + PostgreSQL + control-agent + media-bridge baseline;
- media-worker memory while proxy FFmpeg runs;
- media-worker/child memory during local `distil-large-v3` WhisperX;
- video-preprocessing peak;
- creative-render peak;
- one 30-45 second audio extraction peak;
- one representative frame extraction peak.

Then define a current-machine admission policy based on measured peak memory,
not guesses.

Suggested behavioral policy, pending benchmark:

- `LIGHT_REVIEW`: may overlap background preprocessing if measured headroom is
  safe;
- `HEAVY_REVIEW`: serialized with preprocessing/render;
- `BACKGROUND_PREPROCESSING`: lowest heavy-lane priority;
- `CREATIVE_RENDER`: highest heavy-lane priority.

If free Docker memory falls below the measured safety margin, review extraction
must queue rather than risk an OOM.

Do not raise Docker memory or increase WhisperX batch/model size implicitly.
Any hardware/config change must be explicit.

## Recommended implementation order after user approval

No code should be written until the user explicitly asks.

When approved:

1. **Benchmark only**
   - add/execute observability for real Docker/container/process memory peaks;
   - establish safe overlap thresholds.

2. **Resource classes / admission design**
   - classify tasks as LIGHT_REVIEW vs HEAVY_COMPUTE;
   - preserve one serialized heavy lane;
   - render has priority over background preprocessing.

3. **Review-service separation**
   - move lightweight finalized-artifact reads/audio delivery out of the media
     worker request path;
   - keep direct read-only access to finalized artifacts;
   - one review operation at a time on current hardware;
   - no torch/WhisperX/model dependencies in the review service.

4. **Optional audio-sidecar optimization**
   - persist/reuse selected English-dub audio once;
   - avoid repeated MP4 decode for caption review.

5. **Preemption/yield**
   - stop claiming new background units when render is ready;
   - finish current atomic unit;
   - render;
   - resume from persisted chunk/stage.

6. **Validate mixed workload**
   - run background preprocessing;
   - request ChatGPT caption audio;
   - request a render;
   - confirm preprocessing yields safely;
   - confirm review/control remains responsive;
   - verify no OOM and no lost preprocessing state.

## Current-machine throughput expectation

The present laptop should be optimized for **reliable serial heavy work**, not
parallel heavy throughput.

The practical target is:

- one heavy media/ML operation at a time;
- continuous background utilization when no render is waiting;
- fast render priority at safe boundaries;
- lightweight ChatGPT review/control concurrently where measured safe;
- aggressive artifact reuse so expensive work is performed once.

This should improve useful throughput versus paid-GPU workflows that spend large
amounts of time provisioning/uploading while still respecting the local memory
ceiling.

## Future better-hardware scope

When the platform moves to materially stronger hardware, revisit this policy
instead of carrying current constraints forever.

Potential improvements:
- increase Docker/worker memory allocation;
- evaluate `large-v3` or a stronger transcription model if quality materially
  improves;
- increase WhisperX batch size only after benchmark;
- allow more than one heavy preprocessing worker if CPU/GPU/RAM permit;
- allow simultaneous render + preprocessing where hardware isolation supports
  it;
- run review video extraction/shot analysis concurrently;
- GPU-accelerated local preprocessing/rendering;
- dedicate separate CPU/GPU worker pools;
- configurable queue concurrency based on measured resources;
- retain the same persisted priority/checkpoint architecture so scaling hardware
  does not require redesigning workflow state.

Higher-spec hardware should improve throughput, not change correctness rules:
local/durable artifacts, idempotency, persisted checkpoints, render priority,
caption validation, notification isolation and cost controls remain.

## Decision summary

For the current 8-GB / ~4-GB-Docker laptop:

- YES: background preprocessing + lightweight ChatGPT review can coexist;
- NO: two heavy media/ML pipelines should not run concurrently;
- NO: local `large-v3` should not be introduced just because the review bridge
  exists;
- render should preempt background preprocessing at safe persisted boundaries;
- review should be split into lightweight concurrent operations and heavy
  serialized operations;
- benchmark actual memory peaks before enabling overlap;
- future stronger hardware gets a separate throughput-expansion plan.

