# Reusable workflow: reference illustration to multiplane scene

**Purpose.** Given an original flattened image and its Windows path, recreate the same initial camera-zero composition from *complete*, reusable PNG/SVG illustration cards, placed at fixed XY positions and meaningful Z depths. Render/verify on the owner's Windows worker. Do not make per-object code or redeploy for placement.

## A. Inspect and inventory
1. Read latest active GitHub branch, AGENTS.md and prior run ledgers. Confirm reference SHA, size, preview and aspect ratio on Windows; source library is `C:\contentplatform\contentplatform\generated\images`, not Downloads.
2. Describe the major visual regions and overlap graph. Treat complete sky/mountains/meadow as broad flat scenery cards; separate only salient actors, trees, rocks, objects and visual-depth boundaries. Minimize unnecessary layers.
3. Search existing categorized image library first, check source PNG/SVG, full silhouettes, alpha, dimensions, SHA, provenance. Reuse a complete tree PNG twice if suitable; give each instance an independent pose/Z.
4. If assets do not exist, extract only when the complete source object is genuinely visible. Hidden pixels CANNOT be recovered from a flattened image; create plausible complete art by supervised editing/inpainting/generation as needed, matching linework/color/style. Do not extract only visible cloud/tree fragments. Give PNG objects clean transparent edges; SVG only when worthwhile. Register named complete assets with original/derived SHA and source/provenance.

## B. Position and reproduce initial view
5. Estimate each source transparent object's alpha bounding rectangle and match it to the intended reference silhouette. Compute first `screenX,screenY,scaleX,scaleY` from bbox ratios and offsets; for scenery align sky, horizon and large silhouette boundaries.
6. Assign Z: larger Z farther, smaller Z nearer. Derive an overlap/depth order from the artwork. Important: nearer imagery only hides farther imagery where opaque alpha pixels ACTUALLY overlap in the initial reference. Example: pine behind meadow shrub line; ensure source trunk projects down into the shrubline, not floating above it.
7. Use the **existing deployed generic scene renderer**, `media.multiplane-scene.render`, passing `revision`, `canvas`, and SHA-pinned `layers` with asset paths and screen-space pose/Z. SVG layers additionally require `rasterSize`. No custom Python/Java endpoints.
8. Pinhole camera conversion already implemented: if intrinsic source pixels are `Iw,Ih`, reference canvas `W,H`, source scales `sx,sy`, `pw=Iw*sx`, `ph=Ih*sy`, focal `f=(W/2)/tan(FOV/2)`, world coordinates are `x=(screenX+pw/2-W/2)*Z/f`, `y=(H/2-screenY-ph/2)*Z/f`, `width=pw*Z/f`, `height=ph*Z/f`. This preserves position/size at camera (0,0,0) when changing Z.
9. Render initial full resolution on Windows. Visually compare each major silhouette, scale, horizon, colors, alpha edge, missing regions and occlusion to original. Adjust **only the JSON poses** and make new immutable revisions until matched. Approve broad scenery first, then salient foreground elements. Do NOT optimize moving camera before owner approves the initial view.

## C. Save, verify and animate
10. Save: original reference SHA/dimensions, complete cutout paths/SHAs, layer order/depth, per-object original image-space pose and exact XYZ/physical sizes, art-source metadata, first-frame output PNG, independent replay result. Worker writes `generated/images/scene-renders/configurable-multiplane-v1/{revision}/opening.png` and `world-scene.json`. Use existing inspect/verify control actions: technical hash replay is not visual accuracy.
11. After owner approves still, define camera-only path and render actual MP4 on **their Windows worker** to immutable `generated/videos`; inspect sampled original worker frames and independently verify ffprobe MP4 data, SHA and fixed-world sources. Keep original scene art fixed; camera travel and Z-depth adjustments are new scene/flight JSON versions.
12. **Latest verified behavior (2026-10-28):** the optional generic `flight.keyframes` camera mode has ALREADY been deployed and Windows-verified without any `mountains` ID/Z38 assumption (A2 #8057/#8058), with arbitrary timed XYZ/yaw/pitch/roll, actual foreground plane crossing (A3 #8065/#8066), and author-directed boy-leg-gap to beyond-mountain C1 (#8093/#8094). The older legacy `startCameraXYZ/endCameraXYZ` request remains intentionally forest-specific for compatibility; it is NOT the new-scene API. The generic `flight.layerAnimations` mode has also been Windows-verified over independently moving pine artwork (#8084/#8085). **Remaining**: a flat mountain has no volumetric backside or prepared next-world view; user-directed transitions require complete second world artwork and a reusable connected-shot timeline. Beware finite painted-asset viewport coverage and whole-quad near-plane dropout; six saved samples cannot certify precise alpha-gap crossing at all frame times. See `docs/ORIGINAL_ANIMATION_CHANNEL_REMAINING_ENGINEERING_2026-10-28.md` for the current engineering backlog.

## Owner interaction and acceptance
Minimum user input: **original image + exact Windows path**. Optional: destination aspect ratio and the desired primary focus/camera direction. I handle source inventory, classification, reusable artwork preparation (where possible), initial size/XYZ estimation, Windows renders, quality comparisons, JSON refinement and saved world state.

Ask owner ONLY for: substantial ambiguous reconstructed hidden artwork or missing inaccessible assets; meaningful creative/style decisions; confirmation of uncertain third-party usage permissions; **review of opening composition**; intended travel/reveal if requesting a video. Do not ask for manual coordinate calculations, source renaming or repeated approvals of trivial pose changes.

## Known lessons (V7/V8)
- Cropped fragments are NOT complete cutouts; missing clouds/trunks must be completed before being hidden by depth.
- Reuse assets in the canonical Windows folder; don't search Downloads or regenerate needlessly.
- No new code/deploy for moving, sizing or adding a cutout; scene JSON and existing generic renderer suffice.
- Depth ordering without actual alpha overlap will not conceal tree trunks.
- Aim for initial reference match first and meaningful *moderate* parallax spacing second.
- Show real Windows results, never an inaccessible assistant-only video.

Baseline evidence: `docs/short-production-runs/2026-10-27-configurable-png-svg-multiplane-v1.md`, `docs/short-production-runs/2026-10-27-forest-pine-trunk-occlusion.md`, `docs/short-production-runs/2026-10-28-forest-v8-compact-depth-slower-flight.md`.
