# Phase 2 — Independently animated cutout objects over generic free-flying camera

## Owner goal and status
Following Phase 1 user-Windows verified R4/R5-derived generic six-axis movement in A1/A2/A3, implement next missing capability: independently animate a cutout while the drone/camera moves on its own timeline. Example ultimate intended production effect: maple leaves FALLING in the middle of an illustrated forest, at different depths, while drone glides past and through the gaps. Maintain original forest opening at camera 0, complete background/cutout art, world-space depth, and alpha occlusion.

User directed to keep working through time-consuming stages and update docs; no automatic channel publication.

## Reuse and bounded first test

The Windows curated catalog `media.asset-library.catalog`, control #8073, listed 14 cataloged assets but **no ready maple leaf PNG/SVG**. Original decorative maple art should be separately created/generation-approved and SHA-pinned before visual product use. DO NOT fake leaf image by cropping a partial source into an opaque rectangle. Do not hardcode leaf-specific behavior.

**Technical first proof**: animate an *existing source-hash-pinned complete forest pine SVG/PNG cutout* with small anchored sway/rotation; it is already available under Windows `generated/images`, so no asset pipeline or unauthorized creative generation is needed for the motion-engine test. Reuse generic scene world positions, static other cutouts and same R4/R5-derived camera timeline. Keep original frame-zero same, independent 2D object-pose sampling (e.g., 8/12fps stepped) versus camera 15/24fps. This is a mechanism proof only, not final falling leaves, and should remain visually plausible/grounded.

## Generic design

- Accept **optional data-only `flight.layerAnimations`** array of per-layer tracks keyed by an authoritative layer `id`, each with source-preserving independent keyframes (time, translation XYZ relative to world pose, limited rotation and scale), pose sample cadence, and pivot type (bottom-center for grounded tree or center for floating leaves). Reject unknown IDs and malformed/oversize settings; never mutate source PNG/SVG bytes or move unrelated props.
- Evaluate motion at each output frame while camera is independently determined by the existing generic 6-axis spline. Animate world-space quads and composit with existing generic projector and alpha; don't make moving props permanent screen-space overlays. Preserve exact initial frame at zero when tracks begin with identity. Honor draw order and actual depth.
- Keep legacy camera-only JSON/output immutable, make animated mode explicit in manifest/receipt and verification. Avoid new renderer for tree/leaf type; future maple leaves use the same track format and editor/Creative Director generates only vetted asset IDs and keyframe properties.
- Verify local code tests, guarded Windows deployed SHA, real Windows worker MP4, independent SHA/FFprobe and six actual sample frames (first frame matches baseline), distinguish camera vs object motion. Do not claim dynamic maple leaves exist until actual art and Windows render are real.
- In later phase, generate or license style-consistent complete transparent maple leaf cutouts and register them as first-class assets; can add multiple copies at distinct world Z levels and independent swaying/falling/rotating pose tracks, testing center-frame near-field occlusion and parallax.

## Phase boundaries
Phase 1 is complete technically and documented in `docs/short-production-runs/2026-10-28-generic-free-flight-camera-phase1.md`. Its final caveat: 2.5D art has bounded paint coverage; extreme oblique or look-behind motion may expose unpainted cards and near-plane clipping issues. Phase 2 must not silently hide those limitations. Phase 2 has not yet been deployed or validated when this plan was first written.

## Engineering and deployment checkpoint

- Source code committed: media-worker/app/multiplane_layer_motion.py (generic identity-locked layer tracks, 2..24Hz stepped pose clock, C1 offsets/rotation/scale, grounded BOTTOM_CENTER pivot, per-layer independent world-space quad transformation).
- Integration in media-worker/app/multiplane_scene_config.py accepts optional flight.layerAnimations ONLY with generic camera keyframes, sorts dynamic original world quads by actual animated Z while retaining source alpha, returns explicit animated status and V2 manifest; old V1 camera-only output and APIs retain exact original behavior when no tracks are supplied.
- Focused tests: media-worker/tests/test_multiplane_layer_motion.py; static opening pixel identity, motion actually changes frame independently of camera movement, pivot stays grounded, invalid data fails closed, optional FFmpeg H264 immutable receipt test.
- Real Windows fixture prepared: media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/forest-generic-independent-pine-sway-b1.json. Replays verified A2 eight-layer forest (far_hills generic id), original six camera keyframes and adds six-pose-per-second original pine sway for 8s (one registered tree, source and SHA unchanged).
- Capability docs updated docs/PLATFORM_CAPABILITIES.md with exact data contract and staged status.
- Guarded updater request [#8074](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8074) accepted HTTP202 UPDATE_REQUESTED. This is NOT evidence of deployed source, passed actual Python tests or animated Windows MP4. Wait for deployed SHA and worker health, then submit one immutable Windows B1 render, inspect/verify. No maple leaf art has been generated/installed yet.
