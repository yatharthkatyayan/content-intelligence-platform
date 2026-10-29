# Ancient Runes Giant Chest → Pastoral Forest: native source-resolution HD drone A1 (2026-10-29)

## Owner objective
Fly a smooth 2.5D drone toward/through giant chest and reveal the already created Pastoral Forest, **without a blocky/pixelated video**. Preserve the accepted Ancient Runes nine-layer foreground giant+backdrop and S02 matching chest portal at the initial camera frame. All video encoding and proof MUST be through owner's Windows media worker using GitHub [CONTROL] issues; no ChatGPT-local MP4.

## Verified historical status
- Source A camera-zero + portal S02 actual Windows PNG `generated/images/scene-renders/configurable-multiplane-v1/scene-ancient-runes-giant-v2-portal-s02-fit-pastoral/opening.png`, Windows render #8293, inspect #8294, replay verify #8295.
- S02 Pastoral World is a deliberately tiny **0.064x miniature** framed inside giant's cyan aperture. Merely magnifying that output picture would be extremely pixelated.
- Original full-size 8-layer Pastoral scene from `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/forest-boy-leg-gap-behind-mountain-c1.json`; native independent SHA-pinned PNG source assets.
- Existing single-scene drone endpoint is **720p only** and the existing portal endpoint is **static only**. Do not claim either alone solves requested HD World A→B flight.
- Historical Ancient Runes arch→Pastoral covered edit #8261/#8268 was 960x540 and a black cut, not accepted for this chest.

## New reusable HD approach
- Code: `media-worker/app/multiplane_portal_flight.py` with read-only QA, imported by `media-worker/app/application.py`, bounded action routing in `control-agent/app.py`, index in `docs/PLATFORM_CAPABILITIES.md`, tests in `media-worker/tests/test_multiplane_portal_flight.py`.
- Asset-provenance: SHA-lock all original Ancient Runes source cutouts and both Mini World B and Full World B source images; force exact per-layer IDs, sha and Z between B versions; never change image bytes, never upscale previous video or giant portal thumbnail.
- Flight exact immutable request `media-worker/assets/scene-packs/ancient-runes/metadata/giant-chest-pastoral-hd-drone-a1.json`. Full **1920×1080**, **15fps**, **6.4s** (96 frames), H264 veryfast animation CRF17, silent test. Frame zero uses camera (0,0,0) and existing projected giant mini portal. Source-aligned curved ease to camera (x2.2,y-2.5,z13) by 3.5s, keeping giant image enlargement ~35/(35-13)≈1.59× rather than zooming 10× into 1410×1116 source art. From 3.5–5.4s the projected chest iris expands while the actual source-backed Pastoral Forest eight-plane world is smoothly re-registered from miniature to full establishing view, not raster-upscaled from 100px. Last second advances modestly into Pastoral from original camera zero. Encodes original PNG cutouts at each frame with source-preserving perspective warps; six sample JPEGs are decoded **from the final MP4** for QA.
- **Reality constraint:** A giant from 1410×1116 source cannot magically gain pixel detail at close distances. Underlying source limitations and stylized painted raster strokes may still be visible. The iris is an *editorial transition*, not a verified physical camera traversing actual 3D stone thickness or the original tiny hole; do not falsely claim literal portal collision clearance.
- Last QA must inspect decoded frame samples around chest entrance, iris edge and forest reappearance, verify MP4 SHA / FFprobe native 1080p / fps / frames, source exact-match and inspect on Windows. If busy/costly, do bounded phase and record exact error instead of producing a pretend render.

## Status
`IMPLEMENTATION_COMMITTED`; `WINDOWS_DEPLOYMENT_AND_RENDER_PENDING` until verified receipts.
