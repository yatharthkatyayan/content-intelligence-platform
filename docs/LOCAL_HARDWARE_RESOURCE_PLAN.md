# Local Hardware Resource Plan

Updated: 2026-10-05

## Purpose

This document defines the hardware-aware execution plan for the current Content
Platform laptop and separates it from future higher-throughput hardware scope.

No implementation is authorized by this document. It records the design and
resource constraints only. Do not change queueing, worker concurrency, Docker
limits, WhisperX configuration or review-service execution until the user
explicitly asks for implementation.

## Remote-ASR relief path — Groq Free experiment

As of 2026-10-06, the media worker can move dubbed-anime ASR inference to Groq
Free `whisper-large-v3` while preserving the existing local transcript
persistence contract.

In Groq mode, local `AUDIO_PREPROCESSING` no longer loads torch/WhisperX/
CTranslate2. Each normal ~60-second source window still uses a small FFmpeg
operation to extract the selected English-dub audio, then sends that WAV to Groq
and persists the returned word timestamps. This removes the dominant local ML
memory/CPU cost but does **not** make the stage zero-cost locally.

Until live validation is complete:
- keep `local_whisperx` as the repository default/fallback;
- do not delete WhisperX/model caches;
- keep one-heavy-lane safety rules for proxy generation/video preprocessing/
  creative rendering;
- Groq HTTP waiting itself is not a heavy local ML operation, but each FFmpeg
  extraction still participates in local media scheduling;
- if Groq becomes the operational default, revisit whether the strict
  WhisperX-specific overlap restrictions are still needed for remote-ASR
  windows, using measured resource behavior rather than assumptions.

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

Direct `review.audio` delivery no longer has an application-enforced
45-second limit. One logical validation phase may cover multiple minutes /
hundreds of words and may use one longer audio range or several ordered slices
from the same immutable proxy fingerprint. Smaller slices remain a precision
and resource-management choice, not a transport invariant.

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



## First live overlap benchmark — 2026-10-05

Scope: **non-invasive functional benchmark only**. No production code, Docker
limits, queue behavior, model configuration, worker count or concurrency settings
were changed.

### What was active

SourceContentId 106 / workflow 21 was confirmed actively:

- status: `PROCESSING`;
- stage: `VIDEO_PREPROCESSING`;
- retryCount: 0;
- errorMessage: null;
- analysis proxy already complete;
- audio preprocessing already complete;
- video preprocessing still in progress.

This gave a real background heavy-lane workload without starting a synthetic
benchmark job.

### Review target

S02E02/sourceContentId 87 finalized analysis proxy:

`anime-analysis-942952424ae41b06-7c80c32d4d.mp4`

Fingerprint:

`3d4879683347de51366c36b429a58462492cdca240a2f9a82e09cb777b384b3a`

Proxy metadata:
- size: 140,008,100 bytes;
- duration: 1435.04 seconds;
- video: 854x480 @ 24000/1001;
- audio present: true.

### Operations tested while source 106 video preprocessing remained active

1. `review.metadata`
   - result: HTTP 200;
   - no preprocessing retry/error observed.

2. `review.audio`
   - range: 40.0s-70.0s;
   - duration: 30 seconds;
   - result: HTTP 200;
   - returned real `audio/mpeg` payload;
   - no preprocessing retry/error observed afterward.

3. `review.frames`
   - range: 40.0s-70.0s;
   - maxSamples: 1;
   - result: HTTP 200;
   - returned one real image payload;
   - no preprocessing retry/error observed afterward.

After the audio and frame operations, source 106 still reported:

- status: `PROCESSING`;
- stage: `VIDEO_PREPROCESSING`;
- retryCount: 0;
- errorMessage: null.

### What this benchmark proves

This test provides real evidence that the current stack can service:
- metadata reads;
- one 30-second proxy-audio extraction;
- one single-frame extraction;

while a real background **video preprocessing** workflow remains active, without
an immediate workflow failure/retry/corruption signal.

Therefore a very small LIGHT_REVIEW lane appears technically feasible during
VIDEO_PREPROCESSING on the current machine.

### What this benchmark does NOT prove

It does **not** prove that review extraction is safe while
`distil-large-v3`/WhisperX is resident.

Reasons:
- no episode was in AUDIO_PREPROCESSING/WhisperX during this test;
- the existing control plane has no Docker/container/process memory telemetry;
- therefore peak RAM/headroom was not measured;
- the repository already contains a real `Cannot allocate memory` event from
  preprocessing history.

Do not infer memory safety merely from successful process/container startup.

### Current recommendation after benchmark

**PROVISIONAL GO**:
- metadata/transcript/manifests;
- already-produced small media payloads;
- one bounded audio extraction;
- one single-frame extraction;

may be considered candidates for a LIGHT_REVIEW lane during VIDEO_PREPROCESSING.

**NO-GO / UNPROVEN**:
- any review overlap while local WhisperX is actively loaded;
- multiple simultaneous review extractions;
- multi-frame/broad visual analysis;
- long video decode/transcode;
- shot/face analysis;
- any second ASR/model process;
- creative render + preprocessing overlap.

Until a WhisperX-specific overlap benchmark is available, use the conservative
rule:

`WhisperX active -> metadata/transcript reads only; defer FFmpeg-based review extraction`.

This benchmark is not sufficient justification to implement queue/concurrency
changes yet. It only establishes that the lightweight-review concept is viable
enough to continue evaluating.

### Follow-up benchmark needed before implementation decision

When the normal background queue naturally reaches an
`AUDIO_PREPROCESSING` / local `distil-large-v3` stage, repeat only:

1. metadata read;
2. one 30-second audio extraction;

against a different already-finalized proxy.

Stop immediately on:
- OOM/memory allocation errors;
- WhisperX child failure;
- retry increment;
- meaningful preprocessing stall/failure.

Container/process RAM telemetry would improve confidence, but adding such
instrumentation requires explicit user approval because the current control plane
does not expose it.



## Worst-case overlap benchmark — 2026-10-05

This benchmark intentionally pushed the current 8-GB / ~4-GB-Docker laptop
beyond the initial light-review test, using existing runtime endpoints only.
No production code, Docker limits, queue policy, model choice, batch size or
worker count was changed.

### Sustained audio review during background preprocessing

Against the finalized S02E02 analysis proxy, six consecutive 40-second
`review.audio` requests were executed, covering 0-240 seconds total.

Result:
- 6/6 returned HTTP 200;
- total requested review audio: 240 seconds / 4 minutes;
- each request produced real `audio/mpeg`;
- the background preprocessing lane remained operational during the run.

During this sequence, source 108 completed its active
`VIDEO_PREPROCESSING` stage successfully and reached
`WAITING_FOR_CAPTION_VALIDATION` with retryCount=0 and no error.

Interpretation:
- sustained bounded audio extraction is feasible while video preprocessing is
  running;
- this is substantially stronger evidence than the earlier single 30-second
  audio test.

### Broad two-minute visual review

While source 101 was actively `PROCESSING / ANALYSIS_PROXY`, the review path
was stressed with:

1. `review.frames`
   - window: 0-120 seconds;
   - maxSamples: 18 (endpoint maximum);
   - result: HTTP 200.

2. `review.shots`
   - one scene covering 0-120 seconds;
   - loads the CPU anime face detector and performs shot-range analysis;
   - result: HTTP 200;
   - runtime was several minutes.

Interpretation:
- a two-minute / maximum-sample frame sweep is technically viable;
- the two-minute shot-analysis path is **not LIGHT_REVIEW** despite succeeding;
  its long runtime and model/CPU work classify it as HEAVY_REVIEW.

### Synthetic Distil-v3 memory stress

To test the most dangerous current-machine case without changing code, a real
uncached `review.audio-transcript` request was run against S02E02:

- window: 0-45 seconds;
- model: `distil-large-v3`;
- cacheHit: false;
- result: HTTP 200.

This genuinely loaded and ran the local Distil/WhisperX path.

At the same time, source 101 was actively retrying
`ANALYSIS_PROXY` generation.

After this overlap, source 101 failed and returned to QUEUED at retryCount=4
with an explicit FFmpeg memory failure:

`Cannot allocate memory`

including:
- demuxing failure;
- MP4 trailer write failure;
- output close failure.

Source 101 had already exhibited independent source/proxy instability before
this benchmark (duration mismatch/read issues), so the benchmark cannot prove
that Distil overlap was the sole cause of the failure.

However, the exact failure during the heavy-overlap test is memory exhaustion.
Given:
- the 4-GB Docker budget;
- prior memory-pressure history;
- the synthetic Distil job was genuinely uncached;
- the concurrent heavy proxy process failed with `Cannot allocate memory`;

the platform must fail closed and treat this combination as unsafe.

### Final current-machine concurrency conclusion

**PASS / candidate for LIGHT_REVIEW overlap**
- metadata/manifests/transcript reads;
- repeated bounded audio extraction;
- representative frame extraction;
- even a 2-minute / 18-frame sweep appears viable during FFmpeg/video
  preprocessing.

**HEAVY but executable alone / serialized**
- 2-minute shot analysis with CPU face detection;
- broad shot/face analysis;
- long video decode/transcode;
- local ASR/model inference;
- creative rendering;
- analysis-proxy generation;
- video preprocessing.

**FAIL / NO-GO for overlap on current hardware**
- local `distil-large-v3` inference concurrent with another heavy FFmpeg media
  operation;
- creative render concurrent with WhisperX/preprocessing;
- any second ML/ASR process concurrent with the heavy production lane;
- multiple heavy review operations.

Current policy should therefore be:

`one heavy lane only`

with optional lightweight review overlap.

A render request may preempt background preprocessing only at a safe persisted
boundary. Heavy review should follow the same heavy-lane admission rules.

### Multi-review concurrency limitation of this benchmark

The current GitHub control agent serializes normal review actions, so this test
could create a sustained review burst but could not produce true simultaneous
multiple review requests.

Do not claim multi-review concurrency is validated.

For the current laptop, this is acceptable because the recommended LIGHT_REVIEW
design should use a single-operation concurrency cap anyway.

### Whole-video transport limitation

The existing review API does not expose a raw/bounded video-clip transport
endpoint. Therefore this benchmark could stress:
- four minutes of audio extraction;
- two minutes of maximum-sample frame review;
- two minutes of full shot/face analysis;

but it could not benchmark returning a literal two-minute MP4 clip without
adding code.

Do not implement a video-clip endpoint merely for benchmarking. If such a
capability is later proposed, classify video transcode/clip generation as heavy
until separately benchmarked.

### Media bridge placement implication

The MCP/media bridge does **not** inherently need to run inside Docker.

Current Docker deployment is primarily operational convenience:
- image packaging;
- restart policy;
- private Docker networking to the media worker.

On the current machine, Docker has only ~4 GB available and heavy media work is
already memory-constrained.

Potential future optimization, subject to explicit user approval:
- run the tiny read-only MCP bridge and Secure MCP Tunnel client on the Windows
  host;
- keep heavy Spring/Postgres/media-worker workloads inside Docker;
- let the host bridge read approved finalized artifacts directly or call a
  narrow local endpoint;
- keep the bridge free of ML/model dependencies.

This would avoid spending Docker memory on control/review transport and would
make the review lane more independent from the heavy Docker media lane.

Do **not** remove/move the currently deployed Docker media bridge yet. Exact
bridge/container memory usage has not been measured, and no implementation
change is authorized by this benchmark.

### Decision after worst-case benchmark

The light-review concept remains viable, with a much clearer boundary:

- YES: light read/audio/frame review may overlap normal preprocessing;
- NO: heavy review/ML should overlap preprocessing;
- YES: benchmark evidence supports continuing design work;
- NO: current evidence does not justify parallel heavy-worker implementation.



## Superseding scheduling decision — preprocessing is idle-only — 2026-10-05

This section supersedes the earlier candidate design that allowed LIGHT_REVIEW
to overlap background preprocessing.

By explicit user decision, the current 8-GB / ~4-GB-Docker laptop should use a
simpler and safer resource policy:

**background preprocessing runs only while the platform is otherwise idle.**

When user-driven media work is requested, preprocessing yields and the requested
work owns the machine's media capacity.

This decision is motivated by:
- the very small current Docker memory budget;
- prior pre-existing `Cannot allocate memory` failures before the stress test;
- the desire to avoid a fragile distinction between "light enough to overlap"
  and "too heavy to overlap";
- the fact that review needs may expand from a short audio extraction to several
  minutes of audio, broad frame inspection, shot analysis or video review;
- the requirement that interactive review/render work should remain responsive.

The source-101 memory failure observed during stress testing must **not** be
documented as a newly discovered root cause. Source 101 already had memory/read/
duration failures before the benchmark. The stress test only reinforced the
decision to avoid relying on concurrent heavy work.

### Current-machine execution model

Treat media capacity as one exclusive interactive/heavy lane plus one idle
background producer.

Priority:

`USER_INTERACTIVE_MEDIA / REVIEW / RENDER > BACKGROUND_PREPROCESSING`

Background preprocessing:
- may run while the system is idle;
- must not start a new atomic preprocessing unit after an interactive media
  request becomes pending;
- if already inside one safe/non-interruptible atomic unit, finish that unit;
- persist/checkpoint completion;
- transition to a resumable paused/yielded state;
- must not increment retry count merely because it yielded;
- must not mark the episode FAILED merely because it yielded.

Interactive media work includes:
- ChatGPT proxy audio retrieval for caption validation;
- frame/video review;
- shot/face analysis;
- rendered-Short QA;
- creative rendering;
- other user-requested FFmpeg/model/media operations.

After interactive work is finished:
- wait until the platform is idle again;
- resume the oldest/next eligible background preprocessing job from its persisted
  stage/chunk;
- reuse completed proxy/audio/video/transcript artifacts;
- never restart an episode from the beginning merely because it yielded.

### What does NOT need to pause preprocessing

Do not treat every API call as interactive media work.

These should remain independently serviceable:
- notification delivery;
- control/status reads;
- GitHub/control-agent coordination;
- database reads;
- simple workflow/queue status checks;
- other operations that do not materially consume the constrained media/ML
  resources.

The resource scheduler should protect **media compute**, not freeze the entire
platform.

### Review lane classification

For the current laptop, there is no longer a concurrency distinction between
LIGHT_REVIEW and HEAVY_REVIEW for scheduling purposes.

Some review operations are objectively cheap, but all user-driven review media
operations should receive exclusive priority over background preprocessing.

This intentionally trades a little theoretical throughput for:
- predictable memory use;
- simpler scheduling;
- fewer OOM edge cases;
- responsive ChatGPT review;
- easier reasoning and recovery.

The benchmark remains useful because it proved that the review operations
themselves can run on the laptop. It should no longer be interpreted as a reason
to overlap them with preprocessing.

### Idle/resume design requirements

Future implementation should define an explicit activity lease rather than
guessing from CPU use.

Conceptual states:

- `BACKGROUND_ACTIVE`
- `YIELD_REQUESTED`
- `PAUSED_FOR_INTERACTIVE`
- `INTERACTIVE_ACTIVE`
- `IDLE_COOLDOWN`
- `BACKGROUND_RESUMING`

Suggested behavior:
1. preprocessing is running;
2. interactive review/render request arrives;
3. scheduler sets `YIELD_REQUESTED`;
4. current atomic preprocessing unit finishes;
5. progress is persisted;
6. preprocessing releases the media lane;
7. interactive work runs;
8. when no interactive media lease/request remains, begin a short idle cooldown;
9. resume background preprocessing from the persisted continuation point.

The exact cooldown should be benchmarked/selected during implementation; do not
hard-code a value in design documentation.

### Render priority within interactive work

Creative render remains high priority.

Suggested interactive ordering:

`CREATIVE_RENDER > ACTIVE_USER_REVIEW > OTHER_INTERACTIVE_MEDIA > BACKGROUND_PREPROCESSING`

Do not interrupt an already executing atomic render/review operation merely to
start another one unless a future explicit cancellation model is designed.

### Review audio notifications

Review artifact operations are internal/editorial tools and should remain silent
on the phone.

The current media-worker silent-notification set already includes metadata,
frames, transcript review and shot review, but currently omits
`REVIEW_ARTIFACT_AUDIO`.

Required future implementation:
- add `REVIEW_ARTIFACT_AUDIO` to the silent notification policy;
- preserve task logs/observability;
- do not send STARTED/COMPLETED/FAILED Telegram messages for routine review-audio
  extraction;
- caption-validation **phase completion** notifications remain required because
  those are meaningful user milestones.

No code change is authorized yet.



## Detailed idle-only scheduler design — 2026-10-05

Design only. No code is authorized yet.

### One physical media slot

For the current laptop, model the constrained media capacity as one exclusive
machine-level media slot.

All media-compute classes use the same slot:

- BACKGROUND_PREPROCESSING;
- CREATIVE_RENDER;
- INTERACTIVE_REVIEW;
- other user-driven media work.

Control/status/notification/database operations do not use this slot.

The media worker remains the single heavy executor. A separate heavy review
worker is not required.

### Coordinator ownership

The preferred future control point is a durable Spring-owned media-capacity
coordinator because Spring already owns persisted workflow/job state.

Conceptually persist one machine media lease with:
- ownerType;
- ownerId/sessionId;
- priority;
- acquiredAt;
- lease/heartbeat expiry;
- yieldRequested;
- state.

The exact schema/API is implementation detail, but ownership must survive
process restarts and must not rely only on an in-memory mutex.

### Priority

Recommended priority:

1. CREATIVE_RENDER
2. ACTIVE_USER_REVIEW
3. OTHER_INTERACTIVE_MEDIA
4. BACKGROUND_PREPROCESSING

Do not preempt one already-running interactive atomic operation with another
unless explicit cancellation semantics are designed later.

### Background preprocessing admission

The anime workflow scheduler may claim/start background media work only when:
- no interactive/render lease is active;
- no higher-priority media request is pending;
- the media slot is idle.

Once a higher-priority request arrives:
- mark yieldRequested;
- do not begin the next preprocessing atomic unit;
- let the current atomic unit finish;
- persist/cache its result;
- release the media slot;
- leave the episode in a resumable non-failure state.

### Existing safe boundaries

Repository inspection shows useful persisted boundaries already exist.

AUDIO_PREPROCESSING:
- full-episode preprocessing is split into ~60-second windows with overlap;
- each completed WhisperX window is persisted/cached;
- future yield check belongs between windows;
- never kill the isolated WhisperX subprocess mid-window merely to preempt.

VIDEO_PREPROCESSING:
- episode analysis is split into ~60-second chunks;
- each completed chunk is persisted in the video-analysis chunk cache;
- future yield check belongs between chunks.

ANALYSIS_PROXY:
- currently one monolithic FFmpeg operation;
- no internal persisted chunk boundary exists;
- if interactive work arrives while proxy generation is already running,
  finish that proxy invocation, validate/persist it, then yield;
- do not kill/restart proxy creation by default.

CREATIVE_RENDER:
- interactive/high-priority;
- once started, let its atomic render finish unless explicit cancellation is
  designed later.

### Review session lease

A single ChatGPT review task often needs multiple media calls.

Example caption-validation phase:
- verification context;
- several ordered audio slices;
- optional frames;
- persisted correction/coverage result.

Do not release the media slot between every audio slice in one logical review phase. That would
allow background preprocessing to restart between calls and cause resource
thrashing.

Instead, one logical review phase should acquire an INTERACTIVE_REVIEW session
lease, renew it while the phase is active, perform all required review media
calls, persist the phase, then release it.

After the required phase-complete notification is emitted and ChatGPT waits for
the user's explicit continue, the review lease is released and background
preprocessing may resume automatically.

### MCP bridge interaction

The 8092 MCP adapter should not independently decide concurrency.

Future request flow:

1. ChatGPT calls media bridge;
2. bridge identifies whether the operation needs media capacity;
3. bridge requests/renews an interactive media lease from the Spring coordinator;
4. coordinator requests preprocessing yield when necessary;
5. bridge waits until the media slot is granted;
6. bridge calls the existing media-worker review endpoint;
7. result is converted to MCP media content;
8. bridge releases or renews the review-session lease.

Pure metadata/status calls may bypass the media lease.

### Idle resume

Background preprocessing resumes only when:
- no interactive media lease is active;
- no render/interactive request is pending;
- any short idle cooldown has elapsed.

Resume from persisted stage/chunk/window caches. Do not increment retryCount for
a normal priority yield.

### Notification behavior

Routine scheduler transitions should be low noise.

Do not send phone notifications for:
- preprocessing yielded for review;
- preprocessing resumed after review;
- individual review audio/frame calls.

Keep meaningful notifications:
- episode lifecycle milestones already defined by platform policy;
- rendered Short ready;
- caption-validation phase complete;
- failures requiring user attention.



## 4K anime-aware super-resolution decision — 2026-10-08

The source94 4K finishing benchmark established a new heavy-media constraint.

Current local production worker:
- uses CPU-only PyTorch;
- has no installed Anime4K/Vulkan production runtime;
- shares the approximately 4-GB Docker memory envelope;
- already operates under the one-heavy-lane rule because prior overlap testing
  produced real memory-allocation failures.

Decision for current hardware:
- deterministic FFmpeg 4K finishing is allowed only as serialized heavy work;
- accepted deterministic source94 candidate is Lanczos x2 + CAS 0.18;
- do **not** add Real-ESRGAN CPU inference to the normal media-worker image;
- do **not** add a Vulkan/Anime4K dependency merely for the current benchmark;
- do **not** run neural SR concurrently with WhisperX, preprocessing, rendering
  or another heavy operation;
- do not use a paid GPU without explicit user approval.

Anime-aware neural SR remains future/stronger-hardware scope. If revisited,
benchmark it in an isolated process/runtime with bounded clips first and require
a visibly material improvement over CAS 0.18 before accepting the dependency
and compute cost.
