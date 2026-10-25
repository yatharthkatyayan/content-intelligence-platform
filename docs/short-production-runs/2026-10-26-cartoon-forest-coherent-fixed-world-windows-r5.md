# 2026-10-26 — Cartoon forest r5: coherent fixed world, camera-only travel

## Owner authorization and acceptance target
Owner explicitly instructed continuation **and Windows media-worker rendering** after rejecting Windows forest r4 as visually incoherent. Owner's corrected instruction: build one world; all trees, landscape, characters, path, hill/mountain geometry and props have immutable spatial positions; movement on screen comes **only** from the single moving camera. Use the approved word r4/r5 continuous forward-Z and unrestricted valid XY openings, no prop movement, no recenter, no pause.

## History-first preflight
- Current source branch `feature/engagement-bait-cross-episode-render`, post-documentation-head `c6306d14dc67e05e95b4b1678d619d0ad161e2e4`. Default `main` may be stale.
- Read `AGENTS.md`, `docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md`, `docs/MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md`, historical word r1–r5 decisions in `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`, Windows forest r4 ledger, `media-worker/app/cartoon_forest_depth_r4.py`, `media-worker/app/cartoon_forest_multilevel.py`, `media-worker/app/application.py`, `control-agent/app.py`, r4 tests and `docs/PLATFORM_CAPABILITIES.md`. Existing branch control-action and Windows render #7309/#7316/#7317/#7318 are the proven method; previously missing capability documentation caused 185-test failure until corrected.
- Existing SHA-verified, reusable eight-source forest atlas `5d9664954bee26421f11c69ac5346c84fa6672176a1bb9517665c759f51f9951`. Keep r1 and r4 outputs immutable and original images/catalog unchanged.
- Cause of r4 rejection: sprites use approximate projection with bob/drift while painted sky/grass/path are glued to screen pixels; oversized boy approaches center and mountains are sliced by straight edges. 13 scene2 sprites being visible did not prove coherence.

## Planned r5 technical correction
Create an isolated worker module `media-worker/app/cartoon_forest_depth_r5.py` with a single `CameraPose` and pinhole projector. Model terrain/path as world-ground polygons using the **same** projection as anchored original cutout props; anchored far ridges/gate use world-coordinate art and a real open valley. All stage objects are frozen dataclasses with world X, Y, Z and physical height, static alpha sprites and persistent foot contacts. Objects do not drift, bob, teleport, change authored coordinates, or become transparent at crossing; actual parallax follows the camera. Main character is authored *off the camera travel corridor* so a close pass does not engulf the full frame. A single monotone Z camera flies from woodland to another coherently planted grove through the geometric hill aperture. Reuse native 1280x720, 24fps, 10s H264 silent output. Preserve original r4.

**Only accepted output target**: Windows local media worker `generated/videos/cartoon-forest-forward-z-coherent-world-windows-r5.mp4`, scene manifest in `generated/scene-plans`. Encode only via GitHub issue-backed control agent after guarded update and status verification. Demand real HTTP200 render receipt, Windows metadata+SHA, and decoded-frame early/mid/gate/late visual QA. Code/issue staging alone is NOT a video deliverable.

## Execution record
**Pending implementation and Windows validation.** Do not mark complete before receipts.
