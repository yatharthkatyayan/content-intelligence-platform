# Multiplane Depth Travel POC — 2026-10-25

## Owner instruction and scope

Owner requested actual implementation of a media-worker POC: a camera starts with a single composite 2D image made from roughly seven layered images, then travels into the image, past the first layer, through successive layers, ending beyond the seventh layer. Owner explicitly said ordinary 2D artwork suffices and asked for the best quality feasible. This request **authorizes an isolated new prototype**, not changes to existing approved anime/AMV/Fishing presets, previous videos or YouTube publishing.

Status: **GitHub code staged; Windows host render and runtime QA not yet verified.** This document preserves the conversation and runtime handoff. Do not conflate a git commit with a locally rendered MP4.

## Historical precedent and project preflight

- Active branch was verified as feature/engagement-bait-cross-episode-render; main is stale. Read root AGENTS.md; docs/AGENT_BOOTSTRAP.md; docs/PHASE_RULES/INDEX.md; docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md; docs/HISTORY_FIRST_AND_AUDIO_CAPTION_COMPLETION_CONTRACT.md; and the original depth-travel concept.
- Closest prior renderer precedent: media-worker/app/aml_neon_brush_preview.py, which renders bounded Pillow-created 2D compositing frames, encodes with FFmpeg, uses immutable host output, SHA-256 and ffprobe. Real Windows-host render and independent QA demonstrated in docs/short-production-runs/2026-10-24-fishing-cleaver-toji-geto-graded-hd-r4-terminal-delivery.md, including GitHub control issues #6985–#6989.
- Dockerfile already supplies ffmpeg; requirements.txt already supplies Pillow. New POC adds no GPU, external service, model or paid assets. No original episode audio/captions or source rights involved.

## Changed files

1. media-worker/app/multiplane_depth_travel.py — new isolated POC renderer and FastAPI router.
2. media-worker/app/application.py — registers new router; existing main.py and render-creative are unchanged.
3. media-worker/tests/test_multiplane_depth_travel.py — request validation, transparency, traversal, sandboxing and lightweight real FFmpeg output/manifest tests.
4. docs/MULTIPLANE_DEPTH_TRAVEL_POC.md — request, validation and honest current execution status.

Endpoint: POST /api/v1/media/multiplane-depth-travel/poc

### First demo request, seven automatically generated 2D portal planes

~~~json
{
  "formatType": "MULTIPLANE_DEPTH_TRAVEL_POC_V1",
  "outputName": "multiplane-seven-portals-vertical-r1.mp4",
  "demo": true,
  "durationSeconds": 6.0,
  "fps": 24,
  "renderSize": "PORTRAIT_1080",
  "driftX": 0.012,
  "driftY": -0.006
}
~~~

The built-in demo draws seven differently colored 2D transparent portal arches and a synthetic far background. The virtual camera travels forward in Z, applying depth-specific perspective scaling and small XY parallax drift; the first plane magnifies out of view, then the next, and so on. The composite is constructed back-to-front, through actual transparent holes rather than blending seven flattened full-frame pictures. Output is intentionally silent.

**Expected worker-local host results** (not yet observed):
- generated/videos/multiplane-seven-portals-vertical-r1.mp4 (1080×1920, 24 fps, 6 seconds)
- generated/videos/multiplane-seven-portals-vertical-r1.json (SHA, frames, resolution, size, measured duration, layer/camera metadata)

Filename is immutable; rerunning the same name returns HTTP 409, not an overwrite.

### Windows worker command after guarded deployment

~~~powershell
$body = @{
  formatType = "MULTIPLANE_DEPTH_TRAVEL_POC_V1"
  outputName = "multiplane-seven-portals-vertical-r1.mp4"
  demo = $true
  durationSeconds = 6.0
  fps = 24
  renderSize = "PORTRAIT_1080"
  driftX = 0.012
  driftY = -0.006
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "http://localhost:8090/api/v1/media/multiplane-depth-travel/poc" -ContentType "application/json" -Body $body
~~~

### Local unit/FFmpeg smoke test

~~~bash
cd media-worker
python -m unittest discover -s tests -p 'test_multiplane_depth_travel.py'
~~~

### Custom 2D art mode

Put seven 9:16 transparent PNGs in generated/images/multiplane-poc/ on the worker host. Provide them in front-to-back order with **increasing depth**; all supplied image paths are relative to that directory, not arbitrary filesystem paths or URLs.

~~~json
{
  "formatType": "MULTIPLANE_DEPTH_TRAVEL_POC_V1",
  "outputName": "multiplane-custom-seven-r1.mp4",
  "demo": false,
  "durationSeconds": 6,
  "fps": 24,
  "renderSize": "PORTRAIT_1080",
  "layers": [
    {"image": "01-near.png", "depth": 1.2},
    {"image": "02-door.png", "depth": 2.4},
    {"image": "03-character.png", "depth": 3.6},
    {"image": "04-room.png", "depth": 4.8},
    {"image": "05-hallway.png", "depth": 6.0},
    {"image": "06-street.png", "depth": 7.2},
    {"image": "07-distance.png", "depth": 8.4}
  ]
}
~~~

Artwork requirements: transparent/empty areas in near planes for the camera to pass through; object cutouts and hidden/background regions reconstructed when necessary; no fully opaque front sheet. POC provides a generic fallback backplate, not source-derived inpainting.

### Boundaries and exit criteria

- Supported output: 540×960 preview or 1080×1920 full portrait; 24 or 30 fps; 3–8 seconds. Exactly seven planes.
- The layer renderer uses inverse affine resampling without allocating enormous full-scene zoom bitmaps. Layers are removed once their central opening has enlarged past the frame; a fully opaque plane would visibly pop and is unsuitable.
- No true volumetric 3D, automated segmentation/inpainting, motion blur, camera collision, TTS, source audio, subtitles, video-to-video transition or CreativePlan integration in this isolated POC. These are later quality iterations.
- Test requests cannot read arbitrary paths; no HTTP input; custom source images must be sandboxed in generated/images/multiplane-poc/.
- POC does not include publication or monetization clearance.

**Exit gate:** independently run unit/FFmpeg test, verify deployed worker SHA and reachable endpoint, perform one real Windows HTTP200 render, read back actual MP4 and matching JSON SHA/ffprobe metadata, inspect start/middle/end and the moments the camera passes each of seven planes. User visually accepts the effect before it becomes a reusable production preset. No render, deploy or playback may be claimed before that evidence exists.
