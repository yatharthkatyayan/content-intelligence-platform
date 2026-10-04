# GPU Creative Render Benchmark

Updated: 2026-10-04

## Goal

Determine whether NVIDIA GPU encoding materially reduces anime Short render
time without lowering the video or audio quality that matters for engagement
and average view duration.

Quality is the gate. A faster render is not accepted if it produces visibly
worse line art, gradients, motion, captions, or source-detail retention.

## Current baseline

The production creative renderer currently uses:

- H.264 libx264
- preset: veryfast
- CRF: 18
- yuv420p / BT.709
- 1080x1920
- source frame rate (normally 24000/1001 for anime)
- AAC 192 kb/s
- EBU R128 final audio master at -14 LUFS / -1.5 dBTP target
- Kokoro narration for current engagement-bait Shorts

The existing GPU worker was originally built for WhisperX preprocessing. Before
a creative-render test it must also match the production TTS/runtime and expose
an NVENC encoder path.

## Required inputs for one fair benchmark

Use the exact same:

1. CreativePlan JSON;
2. local source episode files referenced by the plan;
3. source-dialogue word timing data;
4. narration text, narration voice, playback rate and pauses;
5. fonts and caption renderer;
6. audio bed / SFX settings;
7. output resolution and frame rate.

Do not compare a GPU/espeak render against a CPU/Kokoro render. Audio must be
kept equivalent so the only intended variable is the video encoder.

## GPU worker requirements

- NVIDIA GPU with NVENC support;
- NVIDIA driver exposed to the container;
- FFmpeg build containing h264_nvenc;
- current Content Platform media-worker branch;
- Kokoro package/model/voice available;
- TTS_ENGINE=kokoro and the same narration voice/config as the CPU render;
- source episodes mounted read-only;
- generated/output directory mounted persistently.

Creative rendering itself does not require 16 GB VRAM. 8 GB is generally ample
for encoding alone, but 12-16 GB is preferable when sharing the worker with
Kokoro/other Torch workloads. WhisperX large-v3 remains the heavier VRAM reason.

## Benchmark order

### A. CPU control

Render one representative finished Short using the production baseline:

- libx264
- veryfast
- CRF 18

Record:
- end-to-end wall time;
- per-scene render time if available;
- finalization time;
- file size / video bitrate;
- integrated LUFS and true peak.

### B. GPU candidate

Keep every filter, caption, scene, TTS, audio and timeline decision unchanged.
Swap only the video encoder to h264_nvenc.

Start with a high-quality configuration equivalent to:

- preset p6 or p7;
- high-quality tune where supported;
- constant-quality/VBR CQ in the approximately 17-19 range;
- yuv420p / BT.709.

Do not add CUDA crop/scale/filter rewrites in the first test. The current
FFmpeg graph includes ASS captions, blur and compositing, so the cleanest first
measurement isolates hardware encoding. GPU filters can be evaluated later only
if NVENC alone is not enough.

### C. Quality gate

Compare CPU and GPU outputs on:
- fast action;
- dark gradients;
- bright gradients;
- fine anime line art / hair;
- blurred-background compositions;
- portrait crops;
- burned-in captions.

Check:
- side-by-side frame crops;
- file bitrate/size;
- VMAF/SSIM on representative ranges when useful;
- no caption/timing differences;
- identical narration/source-audio choices;
- EBU R128 loudness remains effectively unchanged.

Adopt GPU final rendering only when the speedup is meaningful and the visual
difference is not practically perceptible for YouTube Shorts after platform
transcoding.

## Decision rule

A small encoder-only speedup is not enough reason to complicate production.
If scene filtering, TTS, captions or I/O dominate total runtime, keep CPU x264
for final rendering and use the GPU for preprocessing/WhisperX.

If NVENC substantially cuts end-to-end render time while passing the quality
gate, make the encoder configurable and keep libx264 CRF 18 as the deterministic
fallback.


## 2026-10-05 preprocessing bootstrap observation

JJK S03E09 GPU preprocessing used GridShare instance
`b39e441f-b68a-4aef-b8f3-7bcaf9485847`, an RTX 3060 12 GB at ₹15/hour.

Validated bootstrap result:
- status: COMPLETED;
- stage: CUDA_SMOKE_COMPLETE;
- elapsed: 1507.785 seconds (~25 minutes);
- torch: 2.8.0+cu128;
- CUDA available: true;
- CTranslate2: 4.8.2;
- WhisperX import: OK;
- large-v3 / cuda / float16 / batch 8;
- NVENC unavailable, but non-blocking for transcript/proxy preprocessing.

The bootstrap duration is now a material cost/performance issue. At the observed
₹15/hour worker rate, ~25 minutes of bootstrap alone costs roughly ₹6.28 and
delays useful episode work.

Optimization direction: prefer a prebuilt/cache-warm Content Platform GPU worker
image that already contains the validated FFmpeg/Python/WhisperX/CUDA stack.
The runtime smoke test should remain, but dependency installation should not be
repeated for every disposable GPU when a validated image can avoid it.
