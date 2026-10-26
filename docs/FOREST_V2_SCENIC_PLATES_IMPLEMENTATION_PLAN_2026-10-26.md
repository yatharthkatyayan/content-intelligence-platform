## 2026-10-27 visual-similarity acceptance correction — supersedes pixel-perfect gating

The owner now wants the 2.5D frame-0 image to **look approximately like the original illustration**, not to reproduce every pixel, RGB color or minute alpha-contour. Whole-frame RGB MAE and edge fit are troubleshooting signals only; do not optimize rendering or redraw many assets simply to reduce them. Visually compare original and reconstructed opening at normal size, using overlay/individual-object close-ups selectively. Fix large obvious wrong forms, relative scale, screen placement, occlusion, ridge/ground/path and overall scene balance; accept minor leaf/branch/rock-edge/color differences if it unmistakably reads as the same landscape. The two skinny golden trees and boy/right pine verified corrections are retained; prioritize conspicuous left foreground olive tree and both rock groups, then the mid pine and backing only to the degree the mismatch is noticeable.

A near-match must still be demonstrated with a real side-by-side comparison and explicit **owner artistic acceptance**. It does **not** need mathematically identical per-object silhouette masks or a numerical RGB threshold. Preserve all candidate versions, source fingerprints, ten XYZ/Z/physical sizes, camera/lens and deterministic opening SHA replay; never silently alter world coordinates or conflate replay with visual approval. Only generate hidden backing where tested camera movement exposes it. Once the owner accepts the overall composition and validated camera volume has sufficient environmental coverage, V2 animation may proceed via the Windows worker without an exhaustive pixel-identity campaign. Earlier stricter references in this document are superseded for the **artistic approval gate**, not for world-space/depth/replay integrity.

## 2026-10-27 reproducible original-reference V2 scene candidate milestone

Real Windows native full-source calibration and individual silhouette comparison progressed beyond earlier approximation: the two actual **slim gold trees** were recovered as independent original-pixel-aligned transparent source cutouts, replacing only the *two* erroneous broad mid olive *candidate* instances. The boy and front-right pine use bounded validated source-ink offsets; all ten fixed XYZ/Z/width/height positions and reference/cutout SHA are **versioned and saved in GitHub** [`reference-gold-candidate-world-v1.json`](../media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/reference-gold-candidate-world-v1.json) plus immutable Windows counterpart. Original RGB mean absolute error against exact `1672×941` reference improves from `34.678` to `32.094`, but masks/hidden art and full scene **do not yet match all silhouettes**. Exact candidate scene replay **PASSED** via real [Windows #7600](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7600): ten depths/poses, two gold PNG hashes and exact same opening PNG SHA. The project's rule is to capture this reproducible world record after every calibrated candidate, and to separately label artistic quality status; saved pose does not imply approved reference match. Next: source-faithful left-foreground olive and rock silhouettes, mid pine, skyline and ground underpainting, then per-object masks/overlay and explicit owner visual approval before versioning the final scene. [Actual run ledger](short-production-runs/2026-10-27-forest-reference-silhouette-and-depth-lock.md). No V2 animated MP4.

## 2026-10-27 reference silhouette code and reusable scene lock implementation

The owner's frame-0 requirement is a **real original-vs-reconstructed silhouette alignment**, not merely authored `visualBoxPx` equation consistency. Code now staged: `media-worker/app/forest_v2_reference_alignment.py` discovers exact 1672×941 user-uploaded original using pinned pixel SHA, generates t0 1672×941 native V2 reconstruction, source/target blended overlay, reference/projected side-by-side, difference and per-cutout bbox; computes visible alpha outline vs reference contrast-edge agreement and candidate shifts WITHOUT silently applying them. A flattened original does not include separate object-instance masks; edge correspondence is a QA proxy, and **visual review is required** before calling silhouettes matched. Save all 10 actual world XYZ/depth/width/height values, camera, asset/layout SHAs, original file SHA, projected opening image SHA in immutable `replayable-world-depth-snapshot.json`, then verify deterministic replay via `reference-replay-verify`. The candidate GitHub versioned full scene spec already exists at `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/replayable-depth-world-candidate-v1.json`, with `approved=false`. Exact [status/worker issue receipts and approval gates](short-production-runs/2026-10-27-forest-reference-silhouette-and-depth-lock.md). **Do not say full original is already accessible on Windows until source discovery returns pinned SHA, or auto-approve based only on pixel MAE.** Original nine PNGs, seven SVGs, old MP4 and four V2 scenic stills must remain immutable.

# Forest V2 — Coverage-complete scenic plates + transparent object cutouts

**Owner decision:** 2026-10-26  
**Status:** approved design/next-render implementation plan; NOT implemented, deployed, or rendered yet.  
**Current baseline:** actual owner-Windows V1 camera-only PNG MP4, `forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`, 1280×720/20 fps/6s, SHA-256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`, verified [render #7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492), [metadata #7493](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493), [actual decoded frame QA #7494–#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7494).

## 0. Binding owner's newest design rule

> **Every scenic plate must be complete for the supported camera volume, not merely the starting frame.**  
> **Use complete scenic coverage plates for environment layers and separate transparent cutouts for discrete objects.**

The original full-frame forest with the white-haired boy is the **frame-0 composite target**. Backing scenery is painted *as whole environment bands*, not extracted as only the visible ridge, treeline, grass island or colored silhouette. In the owner-supplied reference comparison, `sky_sun_clouds.png` already fills the frame; `mountains_hills_far.png` and `forest_treeline_midground.png` retain transparent regions beneath their scene shapes; `ground_meadow.png` has transparent edge holes. For the next **coverage-plate version**, independently reconstruct the far and mid landscape's artwork *downward to a valid continuous base* where they need to cover newly exposed space, with enough horizontal/vertical overscan for the bounded camera volume. Keep natural transparent skyline/treetop contours **above**, but avoid unintended transparent holes **below** environment formations. In addition, make a separately authored **world-horizontal opaque ground underlay**: simply filling a camera-facing mountain/midground plate down to bottom pixels **is not sufficient** to create a 3D traversable terrain surface for downward/oblique drone views.

The owner explicitly approves a **free virtual drone** able to translate in world X/Y/Z and use yaw/pitch/roll as supported by the authored world; natural close-pass perspective enlargement or cropped boy is *not itself a fault*. The V2 milestone is **coverage and spatial integrity**, not endpoint choice or choreography. All world art remains fixed; only the camera moves. No per-layer faux motion, billboard-following, character walk, wind, moving clouds, fade to mask missing artwork or auto-recentering.

This is a reusable engine contract for future illustrated scenes; avoid special-case patchwork solely for the current forest.


## Asset-regeneration inventory resolved 2026-10-26

**Confirmed actionable art list:** regenerate/extend **exactly 2** existing environment sources as additive, source-aligned V2 **complete scenic plates**: `mountains_hills_far.png` → `mountains_far_complete_v2.png` and `forest_treeline_midground.png` → `forest_mid_complete_v2.png`. **Create 1 new illustrated opaque horizontal-world ground underlay**: `terrain_underlay_complete_v2.png`. Keep `ground_meadow.png` as independent alpha detail over it (do not regenerate the old original). Keep five discrete props and opaque sky unchanged. **All 9 originals remain immutable**; **7 of those 9 are still used unchanged** while two scenic plates use derived versions. Original mountain/mid layered art exists behind moving foreground, so author only missing lower coverage/overscan, not replacement backgrounds that destroy the approved scene. See [complete nine-asset audit, exact filenames and regeneration conditions](short-production-runs/2026-10-26-forest-v2-cutout-regeneration-inventory.md).

**Required source visual QA before committing a derivative:** the original owner-provided mountain and meadow images clearly show transparent lower/outer margins; the mid-forest file's separate PNG pixels were **not** re-fetched from Windows during this audit (the manifest/SVG structure and previous docs support the need for completion). Inspect that exact source's alpha/visible areas before art reconstruction, then verify the final derived plate against it. Do not pretend the original full-size PNG masters are inside GitHub—they live under the Windows media worker's verified generated images folder. Future additional assets only after bounded camera-volume QA reveals actual missing coverage.

## 1. Preserve existing approved work

- Keep all **nine original exact-source PNGs** and the seven true SVG path masters, installed and verified in owner-Windows `generated/images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/`. Do **not** re-download/re-vectorize/regenerate the boy, olive/pine trees, rocks, mid forest, mountains or sky by default.
- Keep ten original authored world object instances from `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json` as the composition baseline. Do not overwrite that V1 source layout.
- Keep the V2 **static** PNG-versus-SVG alpha registration fix, `stickman-renderer/forest-png-svg-compare-v1.mjs`; do not reopen the resolved source-canvas/alpha-pivot mismatch.
- Preserve V1 media worker `media-worker/app/forest_approach_b_camera_v1.py`, deployed control action, all original source assets, source SHA, stills and old MP4s. Use **additive versioned** files and a different immutable V2 video name.
- The existing foreground cutout silhouettes are **good enough for the forward camera** (documented in [the cutout audit](short-production-runs/2026-10-26-forest-existing-cutouts-visual-sufficiency-audit.md)); that does not prove arbitrary side/back views.
- Historical frame analysis [120-frame audit](short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md) remains evidence; previous subjective instructions to cap boy size/end at mountain are superseded by the owner's newer free-drone rule.

## 2. Scene-role taxonomy and source-specific changes

| Approved source | V2 role | New authored/validated work |
| --- | --- | --- |
| `sky_sun_clouds.png` RGB | `SCENIC_SKY_ENVIRONMENT` | Already complete in opening view. Validate angular coverage for supported yaw/pitch and add style-matched static overscan or cylindrical/sky-dome environment mapping only if a test pose uncovers gaps. |
| `mountains_hills_far.png` RGBA | `SCENIC_FAR_PLATE` | Keep original mountain ridge top; **extend/paint missing far landscape below the ridge down to coverage base** and left/right margins for tested view volume. Original mountain image remains immutable; derivative plate has own SHA/metadata. Distant terrain may be static upright scenic art, not falsely claimed world-floor geometry. |
| `forest_treeline_midground.png` RGBA | `SCENIC_MID_PLATE` | Keep top treeline silhouettes and artist-approved colors; **restore illustrated continuation below the bushes/trees** with adequate depth band underpaint and margins. Preserve the separate near trees. Check whether mid-band lower section should be visible or occluded by real terrain from oblique camera poses. |
| `ground_meadow.png` RGBA | `TERRAIN_DETAIL_OVERLAY` | Preserve original painted grass/path as fixed source decal, **not** the only solid ground. Do not force its transparent decorative silhouette to be opaque. |
| **New, style-matched, source-derived/reviewed asset** | `OPAQUE_TERRAIN_UNDERLAY` | Complete, opaque, physically world-horizontal terrain texture/mesh under the meadow overlay, with sufficient XYZ extent/UV coverage for supported drone poses; no arbitrary flat-green paint, screen-space stretching or sky showing below the ground. Include provenance and reconstructed-region flags. |
| `character_white_hair_walking.png` RGBA | `OBJECT_CUTOUT` | Reuse frozen 2D character; author shoe/foot source-pixel grounding anchors and test across views; closeups permitted. |
| `tree_olive_hero.png`, `tree_pine_hero.png` RGBA | `OBJECT_CUTOUT` | Reuse in all authored instances; add root/ground-contact anchors, ensure genuine transparent gaps and no card halo. New static side/back illustrations only when coverage QA proves necessary. |
| `rocks_leaves_left.png`, `rocks_shrubs_right.png` RGBA | `OBJECT_CUTOUT` | Reuse and add rock-floor contact anchors; preserve natural silhouette alpha and correct depth occlusion. |

**Important nuance:** A `SCENIC_FAR_PLATE` or `SCENIC_MID_PLATE` should have deliberate see-through space **above** its skyline/treetop and complete paint coverage for its required lower region. Filling every plane with one opaque rectangular frame would occlude legitimate geometry and parallax. The stack must create depth **and** cover every reachable ray, with true terrain where the camera can look down.

## 3. Scene-pack and asset-authoring deliverables (additive)

Planned paths, with *source binaries generated only as new verified assets and saved by the owner's Windows worker / curated image source folder*:

1. **New:** `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/scenic-coverage-world.json`
   - immutable reference composition and lens,
   - asset `id/role/sourceId/sourceSha256/derivedSha256/provenance/alphaPolicy`,
   - extended scenic-plate masks and UVs, physical XYZ/world transform/normal/mesh,
   - visible skyline, **required lower coverage and overscan**, near/mid/far occlusion order,
   - discrete object source-pixel contact pivots and stationary instance positions,
   - bounded `supportedCameraVolume` (not a mandate to use a particular flight trajectory),
   - `validation/approved` flags and explicit gaps or unpainted views.
2. **New:** `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/derived-assets-manifest.json` — records original SHA and **each new completed far/mid plate + terrain underlay** SHA, original vs extended pixel regions, creator/source and review state. No silent inpainting of originals.
3. **Derived visual assets:** versioned files under owner Windows `generated/images/scene-packs/pastoral-forest/approach-b-v2/derived/`, for example `mountains_far_complete_v2.png`, `forest_mid_complete_v2.png`, `terrain_underlay_complete_v2.png`. The **approved original** nine PNGs remain intact. New binary assets are not claimed to exist until rendered/inspected; this document only defines them.
4. Build **from current original 1672×941 image**, using layer-aligned artwork rather than naive "replace transparent with green": lock composite start pose and preserve illustrated contour, overlap and perspective. Produce visible side-by-side reference and composite-difference diagnostics before V2 MP4.
5. Each scenic plate should contain intentional underpaint behind visible foreground shapes and deliberately extend to bottom and sides of its **required supported-view footprint**. Non-covered regions outside tested range must be identified in metadata and not silently passed as full free-flight support.

## 4. Renderer/validation implementation sequence (versioned)

### Phase A — finished scenic source art and reference composite

- Implement general scene roles/loaders; load approved sprites unchanged and new versioned scenic plates.
- Build completed far plate, mid plate, continuous textured ground underlay, preserve original meadow as detail overlay.
- Calibrate contacts and top/bottom overlap to match opening art; no unintended double-art, ghost trees or horizon mismatch.
- **Acceptance:** reference-like opening still with no terrain-sky holes; temporarily hide foreground objects and see independent complete far/mid landscape, without alpha gaps in required lower image regions; full source SHA/derived provenance inspection.
- **Files:** new V2 scene pack and assets above, plus new `media-worker/app/forest_scenic_coverage_v2.py` for reusable load/geometry operations and tests `media-worker/tests/test_forest_scenic_coverage_v2.py`.

### Phase B — correct fixed-world renderer

- Keep one perspective camera transform for all world elements, with translation XYZ and yaw/pitch/roll supported. No re-centering of objects, plane auto-facing or per-depth manual speed.
- Render true horizontal terrain + original meadow decal and upright/mesh scenic planes at their own real depths using correct **per-pixel visibility/depth**, so trees/roots/ground are occluded correctly from novel views.
- Fix V1 `_composite_quad()`: if a quad intersects the camera near plane, clip/project visible polygon **rather than dropping its whole artwork**. Address antialiased/transparent edges, texture filtering and black fringes with premultiplied-safe source handling.
- Treat the camera's full frustum and scene extents as actual supported-view geometry; a blue sky pixel where ground should appear is a failure, while legitimate sky above the horizon and large near-camera object size are valid.
- **Files:** new `media-worker/app/forest_approach_b_camera_v2.py`, new `media-worker/tests/test_forest_approach_b_camera_v2.py`; extract reusable geometry helpers if appropriate instead of copying the entire V1 module. Leave V1 unchanged.

### Phase C — camera-volume QA before MP4

- Define a **bounded** but useful first V2 `supportedCameraVolume` in the new scene manifest. The owner does **not** need to choose a film destination now. Sample forward/back +X/-X +Y/-Y, slight roll, look-down/up and sideward orbits inside the authored coverage set.
- For every reference/sample pose: measure unintended zero-alpha/sky-under-ground pixels, scene/terrain seams, new unpainted edge exposure, side-card visibility limits, depth mis-ordering, grounded contact shifts, source resolution/aliasing, near-plane invalid geometry; record exactly **where and which plate** needs additional artwork.
- Require reference still and sampled poses to be rendered/inspected on the owner's Windows media worker before video, with a persisted JSON coverage report and immutable diagnostic PNGs. Avoid false claims of full 360° camera freedom from a single flat source; enlarge supported volume by additional static artwork when tests identify a gap.
- **Files:** new `media-worker/app/forest_approach_b_camera_v2_validation.py`, `media-worker/tests/test_forest_approach_b_camera_v2_validation.py`; versioned read-only/controlled diagnostics routes only when implemented; update `media-worker/app/application.py`, `control-agent/app.py`, `docs/PLATFORM_CAPABILITIES.md` only with real routes.

### Phase D — first V2 video and acceptance

- Reuse the **proven** GitHub issue-backed Windows control-agent guarded deployment + exact deployed SHA check, then an immutable `generated/videos/forest-approach-b-png-drone-scenic-plates-windows-v2.mp4`; **never use assistant-local video files as final delivery**.
- Use one chosen **diagnostic traversal** through already validated coverage for first V2, without imposing a cinematic destination or cap on close-up boy/trees. Determine duration/codec/FPS after geometry preflight; 24/30fps is optional polish and should not obscure acceptance.
- Independent host `review.metadata`/FFprobe/full SHA, dense decoded view checks for first frame, far/mid separation, near passes, low/high/side looks and terminal frame. All ten original object world transforms and new scenic geometry remain constant across time.
- Preserve user-generated sources and previous output; `artisticApproved=false` until the user has seen and accepted the result.
- **Files:** new V2 renderer and tests, new bounded no-path-override media route/control action (register only when real), new `docs/short-production-runs/2026-10-26-forest-approach-b-v2-scenic-plates-run.md` for exact results.

## 5. V2 stop/go checks — no false completion

- [ ] Opening full illustration matches approved reference in intentional silhouettes/positions.
- [ ] Sky complete for supported camera angles; far/mid scenic plates **painted down to needed coverage base** plus safe overscan.
- [ ] Opaque world-ground underlay prevents blue sky under meadow from all tested poses, with original grass/path detail preserved.
- [ ] Far/mid backing imagery exists when trees/hero/rock foreground is hidden or moves offscreen, with no blank lower portions.
- [ ] Correctly grounded feet/roots/rocks and perspective-accurate per-pixel visibility; all props unchanged.
- [ ] Near-plane intersections are safely clipped; no whole-quad pop, rectangular boundary, alpha halo or disocclusion blank.
- [ ] Bounded free-drone multi-view QA and coverage report pass, including side/vertical changes; unsupported views are disclosed.
- [ ] No requirement to shrink close-up hero, move props, choose final story destination or regenerate good sprites.
- [ ] Actual immutable Windows-only V2 film after implementation, exact deployed SHA, host metadata/SHA and frame readbacks; V1 remains available for comparison.

## 6. Project references

- [Canonical owner-approved multilayer direction](MULTILAYER_DEPTH_VIDEO_DIRECTION.md)
- [How Disney's independent painted layers map to free-drone scene building](DRONE_MULTIPLANE_CUTOUT_CONSTRUCTION_FROM_OPENING_FRAME_2026-10-26.md)
- [Current forest cutouts confirmed reusable](short-production-runs/2026-10-26-forest-existing-cutouts-visual-sufficiency-audit.md)
- [V1 full 120-frame audit](short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md)
- [Existing Windows original sources, stills and first camera-video receipt](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md)
- [Reference camera/ground contact design](REFERENCE_CAMERA_AND_DEPTH_CALIBRATION.md)
- [Existing V1 worker source](../media-worker/app/forest_approach_b_camera_v1.py)

**This is an implementation plan and approved scenic plate requirement, NOT evidence that V2 artwork or MP4 now exists.**

## 2026-10-27 required V2 QA — actual reference overlay, not just back-projection arithmetic

**Owner question:** "when placing images, are you seeing where each cutout is getting placed compared to the original reference?" **Accurate implementation answer: NO pixel-level reference visual match is enforced.** Existing authored `visualBoxPx` per object is *derived by human layout judgement* against reference illustration `Pastoral Walk Through Rolling Hills(3).png`, and `verifySceneLayout` checks algebraic inverse projection/affine placement of those stored boxes with tolerance `1e-4`; it **does not open the original reference image, extract masks, measure rendered-image alignment, or compare an overlay**. `stickman-renderer/forest-png-svg-compare-v1.mjs` renders PNG and SVG from the same coordinates and compares two styles, **not either one against the actual source reference**. `forest_v2_scene_preview.py` saves four resulting frames and SHA; `test_forest_v2_scene_preview.py` validates alpha/bottom coverage and labels, **not visual placement fidelity**. The layout JSON itself states it is an approximate illustration rather than pixel-identical reconstruction. Prior Windows source-readback checked actual middle/late scenic imagery, while opening/near full previews were too large for visual review in that session. The V2 opening must NOT be labeled reference-matched based only on math/provenance/file-hash checks.

**Required independent, reusable, non-destructive reference-alignment gate before marking scene V2 artistically approved or video-ready:**

1. **Locate original complete reference** from the user's existing Windows scene assets, verify exact source filename, dimensions and original SHA. No assumed path, generated substitute, or claiming the fully composed reference is the same as `sky_sun_clouds.png`. If the image is not accessible, report explicitly; do not claim reference-relative pixel QA.
2. **Render t=0 at reference native resolution 1672×941**, not a rescaled 1280×720 movie preview. Render exact current V2 scene; do not move cards per frame to correct mismatch.
3. Produce immutable **reference | projected composition | 50% blend | edge/disagreement heatmap** images plus a source SHA + scene SHA/pose + per-object JSON report. Use a content-controlled Windows readback endpoint that returns bounded 640px thumbnails; do not embed 100KB JPEG data into a GitHub issue comment where it may truncate.
4. Compare **per-object** desired reference silhouette/landmarks versus the projected alpha (not just `visualBoxPx`): mask intersection/union, pixel center shift (dx/dy), scale/aspect error, boundary distance at canopy/shoes/trunks/ridge/path and physically grounded contact. For the full illustration, measure image visual difference only on intentionally shared artwork. New restored backing pixels, graphic style differences, shadows and updated terrain should be separately flagged for human review, **not blindly penalized as geometry error**.
5. Compare **occlusion order and contact** (boy behind/in front of the correct trees; mountain behind treeline; rocks touch terrain), and check that the original opening reference itself is the visual truth. If original source art is genuinely different from an approved derived cutout, distinguish *asset fidelity problem* from *wrong world pose*; fix only the correct root cause.
6. **Automated QC:** report thresholds and a clear `alignmentApproved=false` until a representative actual source-vs-rendered overlay is inspected. Set per-object acceptance thresholds after first baseline measurement rather than inventing unsupported values; require explicit unresolved diffs and human review if mismatch is material.
7. Preserve original nine PNGs, seven SVG masters, V1 images/film and V2 installed scene images. Add a new versioned *diagnostic* stage/manifest and tests without re-rendering a video merely to discover alignment defects.

**Important:** math proving that Z/width/height project to a *manually selected* box is not evidence that the selected box matches the original illustration. A successful PNG↔SVG comparison is not a source-reference comparison. This is a missing first-frame quality gate, not a reason to redo source import or the world-space sizing architecture.

