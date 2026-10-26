# Reference-view inverse projection and authored depth calibration — reusable multilayer 2.5D scenes

**2026-10-26 actual implementation explainer with annotated front-view/side-view diagrams:** [How forest opening pixels become fixed depth cards](FOREST_OPENING_IMAGE_AND_DEPTH_CALIBRATION_EXPLAINER_2026-10-26.md) documents every actual JSON-assigned Z, the 55° camera, worked 537-pixel boy reverse-projection example and true/unknown depth distinction. In current V1/V2, no AI uniquely infers metric Z or optimizes these ten distances; all are authored reference-aligned perspective values. Full composition reference is separate from the renderer-generated t=0 scene. The current 4 V2 output frames are static, not an animated V2 MP4.


## 2026-10-26 newest scenic-coverage calibration (owner-locked)

Reconstruct frame 0 from **scenic coverage plates + transparent discrete object cutouts**. The user requires that *each scenic plate remain covered for its entire supported drone camera volume*, not just at the initial view. For current forest far/mid artwork, reconstruct illustrated underpainting **down to each plate's required bottom** and enough margin on every side; keep genuine transparent sky regions above ridge/trees. The sky is already a full opening frame, but out-of-frame angular overscan must be tested. Ground meadow alpha is a decorative overlay on **a new opaque horizontal/terrain surface**, not the sole terrain or a screen-facing replacement. Each additional derived artwork region must have source/provenance + approved/reconstructed labels. Actual supported viewpoint tests determine how much new backing art is necessary; do not claim a flat filled rectangle or a single-view silhouette guarantees arbitrary 6-DOF views.

Use existing initial 55° camera, verified ten world prop positions and clean cutout alpha as the V1 composition baseline; keep transforms fixed during a test. Add far/mid lower-scene extent and ground-contact pivots to the versioned scene metadata, then validate against representative and dense camera-volume probe poses. Avoid solving missing painted data by moving, scaling, auto-facing props or restricting natural perspective closeups. The **exact next asset/renderer/test/Windows MP4 steps** live in [Forest V2 implementation plan](FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md). Destination/choreography still deferred. No new code or media output in this documentation update.



## NEW 2026-10-26 free-drone + painted scene-construction correction

The owner clarified that this is **not a fixed-XY physical Disney apparatus**, but an unconstrained virtual **6-DOF drone camera** moving through fixed illustrated cutouts. All scene objects remain immutable; approaching a boy/rock/tree close enough to fill or crop the camera view is **desired true perspective and is not a failure**. We are building generalized **scene construction** for multiple later stories; destination, route and end framing are intentionally not chosen yet. The nonnegotiable technical gate is **no breaks as the drone moves**: complete background underpaint behind foreground alpha, sufficient authored/extended scenery coverage, continuous world-space illustrated floor with ground-contact anchors, true near-plane clipping, depth-compliant terrain occlusion and artwork for any new viewpoints. 2D source images alone do not determine unique 3D depth or reveal unseen reverse sides; mark those as art gaps to fill, never fake a single-view card into 360° fidelity.

Read [Disney glass-paint production and first-frame cutout reconstruction specification](DRONE_MULTIPLANE_CUTOUT_CONSTRUCTION_FROM_OPENING_FRAME_2026-10-26.md); older suggestions for "gentle forward test" and "small XY steering" below are merely historical example trajectories, **not constraints on future camera freedom**. The original PNG cutouts and V1 Windows footage are preserved unchanged.



**Status:** engineering / creative design proposal, 2026-10-26. Current owner goal is **scene composition first, before further Windows render or camera choreography**. Owner-approved default layering is **Approach B (hybrid)** from `docs/SCENE_COMPOSITION_AND_ASSET_LOD.md`. This note describes how to find a coherent camera and fixed world-space XYZ/scale/orientation for *any uploaded scene*, so the initial camera projects the staggered cutouts into one apparently flat, accurate reference image. This is a general engine design, **not** a claim that a single image contains physically recoverable metric depth, a promise to render, or an authorization to edit video.

## 2026-10-26 implementation status and Disney multiplane camera-only lock

**Owner-approved FIRST moving forest test:** only the camera may move. No environmental or character movement of any kind, no independent parallax multipliers, and no per-prop adjustments/continuous billboarding. See the [up-to-date detailed Disney multiplane reference, inspected code and Windows V2 receipts](DISNEY_MULTIPLANE_CAMERA_ONLY_FOREST_REFERENCE_2026-10-26.md) and [canonical multilayer direction](MULTILAYER_DEPTH_VIDEO_DIRECTION.md).

The exact frame-0 calibration at 55° HFOV / 1672×941 with **10 immutable world instances from 7 SVG cutout masters** is implemented and was verified in the Windows static scene. Source PNGs, sky and ground were **located in existing mounted Windows `generated/images` and nine PNGs SHA-verified/installed (#7455, #7466–#7468)**; original PNG/SVG static comparison #7469–#7471 ran. The old mismatch from comparing native PNG alpha/canvas bounds using SVG-affines was **already repaired in V2**, measuring registered PNG alpha silhouettes once against the authored visual boxes, with real Windows verified V2 PNG/SVG stills (#7478–#7481). **Do not reopen this fixed registration or repeat old Downloads-only discovery.** This is **not** evidence of owner visual approval, true dynamic world projection, or completed camera animation.

**Still unimplemented for Approach B:** ground meadow source texture mapped to a world-horizontal/terrain surface; a shared real 3D camera rotation/perspective/homography for both ground and vertical cards; dense whole-viewport clearance/visibility, maximum magnification and environmental continuity checks; first matched-frame-0 continuous +Z (optional minor XY) camera-only video in both selected source variants. The `cartoon_forest_depth_r8.py::lens_look_down` pixel offset is a historic approximation, **not** a proper camera pitch. Keep sky artwork fixed as a distant environment and never independently animate its cloud pixels in this first test.

## 1. Fundamental identifiability: exactly matching one image does not determine depth

A single image constrains screen-space projection, *not* a unique 3D scene. For every cutout, many combinations of distance, physical size and location project identically from one camera. **Never say we found the uniquely correct absolute distance by AI or by pixel measurements alone.** Select a physically plausible or deliberately stylized scene from a family of exact reference-view reproductions using supplementary constraints:
- foreground/mid/hero/far ordering and occlusion edges;
- one or more scale anchors (e.g. assumed character height, known door size) if meaningful;
- ground-contact anchors, a plausible camera-eye height and a shared horizon / ground plane, where compatible with stylized art;
- intended camera openings, collision/clearance and eventually major-layer transition;
- controlled parallax strength, composition/readability at all important future camera poses;
- native SVG/PNG detail and maximum planned raster projection along the route;
- artist-authored fixes for any ambiguous or aesthetically bad ordering.

**Only the first camera view is required to reproduce the flat illustration.** During the flight, different depths must naturally separate. Any hidden image area exposed later requires an approved, style-matched clean background/reconstructed layer—not moving the props, and not silently inventing details. The owner explicitly allows choosing scene art and filling missing regions with reviewed creative assets.

## 2. Lock the opening camera BEFORE inferring/assigning scene geometry

Use **one shared pinhole camera**, never separate pseudo-camera/screen-space offsets per prop. For target reference image width W, height H:
- Choose render resolution and **horizontal field-of-view** `FOVx` (e.g. 50–60° as an initial search band, **not a fixed universally correct angle**); with square pixels `fx = (W/2) / tan(FOVx/2)` and `fy = fx`, `cx=W/2`, `cy=H/2`. The corresponding vertical FOV is determined by H and fy.
- Choose initial world camera pose `C0=(x0,y0,z0)`, initial orientation `R0` and nominal eye height. For an illustrated orthographic-looking flat source, begin with a **fronto-parallel optical axis**, `yaw=0, pitch=0, roll=0` relative to the intended cutout planes. Then gently search pitch/eye height/focal length **only if** the reference's ground/horizon/scale cues require it; keep the SAME pose for all objects.
- Every 2D planar cutout is placed as an **immutable 3D quad** in a vertical world plane with fixed world transform; set the initial normal parallel to the start-camera image plane, so no cutout appears skewed in frame 0. **Never continually auto-face/billboard toward the moving camera**: rotating a cutout to follow camera heading violates the owner's fixed-world rule.
- The ground/path is **not another upright billboard**. It is a physically horizontal or suitably modeled terrain surface, projected with the same camera. Distant sky is environment/plate material, not a fly-past prop. Approach B groups distant forest/hills, and leaves only camera-interactive props individually staged.
- An illustration may not be drawn to strict photographic perspective; for it, prioritize exact intentional initial appearance and coherent contacts over forcing contradictory metric dimensions. In a stylized scene, the world's scale is often arbitrary until an explicit physical anchor is chosen.

## 3. Exact inverse projection: choose a depth D, calculate X/Y and object dimensions

Using Y-up world and pixel coordinates v-down, convert each reference-asset anchor `(u,v)` at **camera-space depth** D into world location:

```text
q = ( (u-cx)*D/fx,
      -(v-cy)*D/fy,
      D )
Pworld = C0 + R0 * q
```

The forward projection is `p=R0^T*(Pworld-C0)`, `u=cx+fx*p.x/p.z`, `v=cy-fy*p.y/p.z`; require `p.z>0`. For a fronto-parallel cutout appearing `w` by `h` pixels at frame 0, choose:

```text
worldWidth  = w*D/fx
worldHeight = h*D/fy
```

Anchor at **actual silhouette foot-contact points or registered asset pivots** (not transparent atlas-canvas centers); preserve polygon alpha, original aspect ratio and hole boundaries. Use the same inverse projection on at least 2–4 landmarks/corners to reconstruct each fixed quad. If camera starts with pitch/yaw, use the world-space R0 formula, not ad hoc Y offsets. The 2D quad stays fixed across time.

**Demonstrated invariance:** doubling distance D and the corresponding X/Y offsets and world width/height by 2 produces the **same first frame**. But a translation of the camera now creates a *different amount of parallax*, so choosing D is a storytelling/geometry decision with observable future consequences.

## 4. Numerical example using the attached pastoral forest reference (illustrative assumptions only)

Previous owner reference `Pastoral Walk Through Rolling Hills(3).png` is recorded as 1672×941, approx 16:9. Assume a horizontally centered camera, FOVx=55°, square pixels, `fx=fy≈1606px`, and interpret the boy as about 1.7 stylized world meters tall. He covers *approximately* 57% of the frame height (~536px) and is centered at about 39% of image width:
- `Dboy≈fy*1.7/536≈5.1m`.
- `Xboy≈(0.39W-cx)*Dboy/fx≈-0.58m` from camera optical axis.
- The feet appear roughly at `v≈0.86H`. With level camera and a locally flat ground assumption, the inferred eye height is about `(v-cy)*Dboy/fy≈1.07m`.
- These numbers are **a candidate calibration, not measured ground truth**. An artist may intentionally use stylized/non-metric scale and different eye height if it better preserves the actual composition and physically usable fly-through aperture.

Illustrative first-pass depth order, subject to solver adjustment, NOT hard-coded scene distances:

| Content role | Candidate camera-space D | Why |
| --- | --- | --- |
| Edge-frame tree/rock/foliage | 2.5–5m | strong but controlled foreground parallax, often half-off-screen |
| Hero walking boy | approx. 5.1m | one potential scale anchor, leg aperture must be verified |
| Flanking trees / shrubs | 6–12m | visible parallax with hero but reasonable readability |
| Distant shrub/treeline clusters | 12–24m | preserve one coherent band; no close pass |
| Mountain groups | 25–60m or arbitrary scenic depth | meaningful skyline and overflight endpoint |
| Actual sky environment | infinite/special | no finite fly-through plane |

There is no requirement for equal Z spacing, fixed number of planes, or treating every leaf as its own independent cutout. **A large foreground tree in stylized art need not satisfy photographic tree-height scaling; do not distort the approved illustration just to assert physical meters.** When realistic dimensions and source illustration scale contradict, store `scaleConfidence=STYLIZED` and preserve the visual intent.

## 5. Determine depths as a constrained optimization, not a random list

For every grouped/individual scene component, collect:
- **reference-space** image-space alpha mask, crop bbox, silhouette landmark anchors, target u/v, projected w/h, shading/palette/line style, overlap order, visible image fraction, ground-touch anchor;
- **asset-space** native/vector raster size, alpha aperture geometry, pivot, license/provenance, missing/occluded regions;
- **world-space** semantic depth class, continuous variable D, authored world transform, ground/normal constraints, min/max allowable parallax and closest camera distance;
- **camera** shared C0/R0/FOV, allowed future camera path envelopes, scene-transition zone if needed.

Then solve / adjust depths and camera *jointly* with prioritized constraints:
1. **Hard:** at t=0, per-cutout silhouette/anchor projects to target within tolerance, and compositing/alpha produces no severe missing holes. Exact reproduction where suitable cutout assets, clean background and masks exist.
2. **Hard:** static world transforms and camera-only motion, no billboard-to-camera rotation, no discrete per-plane recenter.
3. **Hard:** if a flight is planned, at the requested gate Z the camera **actually traverses the intended recognizable opening** with required camera radius and a safety margin; no opaque part may block the flight. Inspect projected opening width across approach frames, not center-ray transparency alone.
4. **Hard:** the camera may travel over the mountain at an intentional position; the final view must show intentional real scenery, not a flat blank or an overgrown PNG.
5. **Quality:** ground roots/shadows appear registered and occlusion order is coherent; minimize visible 2D style seams; prefer grouped distant scenery.
6. **Quality:** minimize near-field blur/overscale and extreme hard-card foreshortening; compare original SVG/native bitmap resolution with maximum projected size at all future frames; prefer >=2× detail headroom where possible.
7. **Quality:** choose parallax ratios that visibly establish fore/mid/far depth without every object becoming a giant visual obstruction; keep camera speed/path curvature smooth.

Implement a repeatable optimizer: propose semantic depth order, set one initial camera/lens candidate, back-project each object exactly, then evaluate multi-view snapshots and geometric/mask constraints. Search D, FOV, camera-eye height and limited object-group Z ordering with an objective such as:
`L = a*referenceRenderError + b*occlusionError + c*groundContactError + d*cameraGapPenalty + e*textureMagnificationPenalty + f*viewportCoveragePenalty + g*parallaxStoryPenalty`.
Use large penalties for the hard rules. A small candidate grid / coarse-to-fine search plus human visual review is preferred over pretending an AI model can read unique ground-truth depths from a cartoon picture.

## 6. Important distinction: initial camera *angle* versus later pitch/yaw

For frame 0, `0°` pitch/yaw relative to the cutout planes is the safest default: all artwork faces the lens and looks like the desired **flat image** despite large D offsets. A small global camera tilt can be tried only if **the same** projection is applied to every card and the ground, and the resulting first image remains faithful.

For later exploration:
- Pure camera XY/Z translation with initial orientation held is exactly the **approved word r5 inverse-affine plane projection**, sufficient for frontal passages through gaps.
- If the camera genuinely rotates (e.g. pitches down after flying over the mountain), recompute the **one global camera orientation matrix**; each fixed original quad is projected through its proper homography/perspective transform (or shared 3D rendering pipeline). Rotation is a **camera operation**, not a flat screen-space Y offset, per-prop warp or automatic card reorientation.
- Avoid large grazing angles to billboard cards; if a wide turn is planned, use an appropriate real terrain/geometry asset, an approved multiview prop, or transition to a new coherent environment at an author-approved occlusion point. SVG vector quality cannot make a 2D card geometrically volumetric.
- `media-worker/app/word_multiplane.py::_r3_warp` and `_r4_hermite_camera_xy` provide the accepted fixed-planes translation/camera grammar. Existing forest r8 backprojection `_position_on_source()` approximates this using arbitrary Z and screen-height parameters; `lens_look_down()` applies a flat 2D pixel-offset rather than a calibrated 3D pitch. Future reusable system must replace that shortcut with true one-camera rotation/quads before claiming physically correct overflight.

## 7. Proposed reusable components, without re-implementing proven foundations

For implementation authorization later, design small composable responsibilities:
- `ReferenceCompositionSpec`: reference image ID, output aspect, cutout/group masks, 2D desired landmarks/bboxes, intended occlusion graph and background reconstruction status.
- `InitialCameraCalibration`: intrinsics HFOV/fx/fy, one C0/R0, horizon/ground cues, camera height, world units and optional physical scale anchor/confidence.
- `DepthLayoutSolver`: candidate depth/group assignment, inverse projection, static quad transforms, ground contacts and objective/constraint scoring.
- `FlythroughFeasibilityPlanner`: boy leg aperture and secondary negative spaces, clearance/viewport-wide QA, source LOD/magnification and continuous camera corridor feasibility, optional final scene handoff.
- `CompositionInspector`: frame-0 pixel/alpha diff, before/during/after several near passes, silhouettes/grounding, sharpness histogram and end-frame composition. Produce a **non-video manifest and static scene preview only in an explicitly authorized execution task**; final film must still be encoded solely by Windows media worker.

Maintain immutable world asset transforms after `DepthLayoutSolver` acceptance. New scene selection, hidden-area filling, approved novel assets and next-environment boundaries are creative inputs to the same generic pipeline, not special hardcoded forest requirements.

## 8. Staged approval before new full render

1. **Choose/approve hybrid cutout groups and source assets**, including clean background/occluded region reconstruction needs.
2. **Lock initial camera and anchor model**, generate exact initial-image reconstruction.
3. **Propose depth ranges and register inverse-projected fixed transforms**. Allow artist to adjust constraints, not move things frame-by-frame.
4. **Inspect a depth/parallax contact sheet at few deliberately chosen virtual camera poses**, including approximate leg alignment, tree corridor and mountain approach, validating texture sharpness.
5. Once that world looks coherent at multiple viewpoints, plan the final one-camera flight and only **then** invoke GitHub issue-backed Windows media worker for an immutable new video upon explicit request. No render authorized by the present calibration-planning conversation.

**Primary canon:** `docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md`; **scene budget/LOD:** `docs/SCENE_COMPOSITION_AND_ASSET_LOD.md`; historical tested worker `media-worker/app/cartoon_forest_depth_r8.py`; accepted fixed-plane camera code `media-worker/app/word_multiplane.py`.
