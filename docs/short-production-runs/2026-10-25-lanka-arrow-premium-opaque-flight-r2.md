# Windows arrow foreground r2 — locked work order and validation (2026-10-25)

**Owner instruction:** continue fixing arrow r1 and render a NEW immutable r2 on their Windows media worker, using the working GitHub-backed control-agent. Horizontal 16:9. Do not modify or overwrite r1 or start the subsequent major scene.

## Prior decisions read
- [Full r1→r5 word history](../MULTIPLANE_DEPTH_TRAVEL_POC.md): 2D source alpha/true holes, fixed world anchors, globally monotone forward Z, one C1 Hermite XY camera, valid clearance anywhere in XY, no stops/automatic recentering/fades or sideways prop motion, naturally staged incoming depth.
- [Lanka creative category](../MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md): whole L1 is an explorable environment with overlapping eight thematic sublayers, not eight cards; arrow experiment tests hero near misses, near volley and deeper volley only; Layer 2 not implemented.
- [Direct comparative review](2026-10-25-lanka-word-r5-vs-arrow-r1-comparative-review.md): r1 generic sinusoidal XY / linear forward Z makes constant cloud without scene-wide reveal; original arrow alpha incorrectly multiplied by random .75..1 per-instance and depth haze up to .38, ghosting solid shafts and arrowheads. Solid sprites must fully occlude (source feather edge antialias may remain), atmospheric depth alters RGB/focus/smoke, not prop alpha.

## r2 technical implementation target
1. Preserve the *exact* user-preferred rich arrow source (SHA256 `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`). No crude SVG substitution. First pass may use a single source with multiple instances. The four existing volley assets are optional, not required if their incorporation delays quality/Windows render.
2. Clean the mask edges of the prepared rendering sprite **without overwriting original PNG**: confident interior alpha near 250→255; fully transparent outside; soft antialias around detailed feathers. Solid material pixels alpha=255, even far away, plus proper single alpha composite against RGB (not paste with image + per-object fades).
3. Stage separate arrow corridors: a few clearly readable large hero near misses, a near volley grouping, an opening, a denser deeper volley grouping, a final thinning/open approach to the forthcoming L1 debris/flag sublayers. Use intentional depth envelopes, varied direction/size, and an authored XY path whose waypoints have real geometric clearance; don't scatter objects arbitrarily through Z beyond the camera endpoint.
4. Carry r4/r5 word behavior: smooth globally monotone forward Z curve with nonzero velocity at internal passes; continuous Hermite XY control with positive and negative X/Y movement, no per-group eases, no recenter, no camera hard jumps. Render near/far true parallax with no artificial fading of solids.
5. Fixed `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r2.mp4` and accompanying JSON/scene manifest, without overwriting r1. Use 1280×720/24fps as comparable r1 output unless validation forces a documented change. Guarded deployment, FFmpeg render on Windows and independent `review.metadata` / decoded-frame QA before declaring success.
6. Record visual acceptance limitations, including effects still missing (real 3D mesh, audio, other prop families). This is arrow-only r2, not the finished 8-sublayer Foreground Chaos environment.

**State before this work:** design approved by owner by explicit instruction to render r2; implementation and Windows MP4 still pending. Update with actual GitHub deployment and Windows worker receipts after execution.

## Phase A result — r2 source implementation and guarded deployment request

**Implemented and committed:**
- `media-worker/app/lanka_premium_arrow_volley_r2.py` — dedicated new immutable r2 Windows renderer with exactly 78 detailed RGBA arrow instances grouped into *hero-near-misses*, *near-volley*, *mid-flight-volley*, and *trailing-far-arrows*. The arrow art is still the same SHA-pinned 2172×724 source and is not overwritten or vector-regenerated.
- `media-worker/app/application.py` registers the r2 endpoint; `control-agent/app.py` registers fixed `media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render` no-custom-arguments action.
- `media-worker/tests/test_lanka_premium_arrow_volley_r2.py` and `control-agent/test_lanka_premium_arrow_volley_r2_control.py` check alpha, opacity, sampled compositing, physical path clearance, continuous Hermite XY, per-instance identity, and safe route registration.
- `docs/PLATFORM_CAPABILITIES.md` includes a new isolated route/status. Existing r1 implementation and 9-second rendered Windows output are unchanged.

**Guarded Windows update:** [#7277](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7277) was accepted as `UPDATE_REQUESTED` (HTTP202). Readbacks [#7278](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7278) and [#7279](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7279) initially displayed the prior deployed SHA `3e3b38e5f30d21c38d66ebed15a45c41ecff51ac` and showed the new candidate `c35480531c3e...` entering control tests; **they did not verify a terminal healthy r2 deployment** at those poll times.

**Current unverified boundary:** the tool blocked subsequent attempts to create a further control status issue, so no successful r2 Windows render/MP4/SHA has been claimed. **No r2 player file is verified yet.** Do not claim output exists because an endpoint was coded or updater accepted a request. Next execution step once control is operational: inspect terminal `control-agent.update-status`, address any failed worker regression tests, invoke once `media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render`, then verify `review.metadata` and decoded sampled frames. Never duplicate an active render job or overwrite r1.
