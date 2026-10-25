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

## r2 terminal host result and independent QA (completed after original handoff blocker)

- A fresh `control-agent.update-status` [#7280](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7280) returned **IDLE**, Windows deployed `c35480531c3eaa6e4af9c52f98e44b2799e5756b`, worker healthy, zero Spring test failures. The prior safety-blocked issue creation did **not** mean the original guarded deployment failed; previous assistant should have retried later instead of stopping.
- New Windows render issue [#7281](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7281) terminal **HTTP200**, exact output `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r2.mp4`, 1280x720, 24fps, 216 frames, 9.000s, H264/silent, 78 detailed-arrow instances, 6,952,709 bytes, SHA256 `ff95c55bd1492614a5ddcd04a1119009d744b63ce79bd17a3bb75e02c741fb80`; immutable r1 preserved.
- Independent host metadata [#7282](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7282) confirmed same SHA, bytes, dimensions/fps, duration and lack of audio. Native frames [#7283](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7283) at ~2.325sec show detailed/opaque arrows with different scale; [#7284](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7284) at ~6.7sec shows an **empty sky** — visually unacceptable long tail.
- Renderer visibility counts explain issue: frame0=75, frame22=60, frame55=38, frame100=14, frame145=1, frame190=0, frame215=0. With final group Z only to 9.28 while camera ends at 10.4, the flight outruns all staged arrows by ~6.5sec. **Technical render pass; creative exit composition FAIL.**
- Preserve r2 artifact/history. Next correction should create a distinct immutable r3 carrying a deliberately authored deeper trail of arrows that remains visible until the exit without recreating the random endless arrow wallpaper of r1. Maintain 100% solid interior alpha and word-r4/r5 global path.

## r3 late-frame repair execution status

- New immutable `media-worker/app/lanka_premium_arrow_volley_r3.py` extends opaque arrow scene from 78 to **106 individually transformed sprites** by adding 28 staged depth-bridge instances between Z9.4 and Z13.65; retains word-style camera and high-detail original source asset. New fixed r3 Windows control action / endpoint registered in `control-agent/app.py` and `media-worker/app/application.py`; new clearance/late visibility/regression tests added. r1 and r2 outputs unchanged.
- Windows guarded deployment [#7285](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7285), healthy SHA `5a2b2de4d64a1d6659fd3e405f348d02e0afe8b6`, verified [#7288](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7288); 185 Spring tests passed.
- **Windows r3 render job started** [#7289](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7289) under a single idempotency key. Expected `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r3.mp4`; **do not claim existence or visual approval before terminal HTTP200 and independent decoded-frame checks**.

## R3 TERMINAL RESULT + INDEPENDENT WINDOWS QA — 2026-10-25

**Done, immutable, verified on Windows.** Guarded deployment [#7285](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7285), deployed commit `5a2b2de4d64a1d6659fd3e405f348d02e0afe8b6`, healthy worker/status [#7288](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7288). The real media-worker render [#7289](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7289) returned HTTP **200**:
- MP4: `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r3.mp4` (Windows worker actual media mount)
- Format: **1280×720 (16:9)**, **24fps**, **216 frames**, **9.000 seconds**, H.264 / silent
- Source: same original premium arrow PNG SHA `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`
- 106 independent 2.5D sprite placements; 4 earlier depth stages + new 28-sprite extended exit bridge. No video overwrite and no Layer 2.
- File size **9,829,704 bytes**; SHA256 **`f0f3abf87f0c06985f1d9d0b00926599c4c3d2044cd03a01fd040137130d31e9`**
- Render-side projected visibility counts: frame0=103, frame22=88, frame55=66, frame100=42, frame145=29, frame190=15, frame215=13. Compare r2 last frames both 0: critical empty-tail problem **fixed**.
- Independent Windows metadata [#7290](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7290) confirmed same full SHA, frame size/rate, duration, and no audio.
- Independently decoded Windows frames [#7291](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7291) at **4.15s** and [#7292](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7292) at **8.079s** show actual near/mid/distant detailed arrows, opaque arrowhead/shafts, and multiple arrow silhouettes at the formerly empty late time. The art is still mostly one repeating arrow shape over a basic gradient; this remains an **improved test of a single arrow sublayer**, not approved final long-form quality.

**Outcome:** User's original r2 request *did* result in a Windows r2, then a separate r3 fixed an independently detected compositional defect. Owner's player-visible final comparison should use r3 while retaining r1 and r2. Future cinematic work needs fuller styled backdrop, more arrow variants and genuine prop-local motion and natural transitions into later major sublayers. None of that is falsely claimed complete, and no upload/publication occurred.
