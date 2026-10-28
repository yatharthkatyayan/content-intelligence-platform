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
