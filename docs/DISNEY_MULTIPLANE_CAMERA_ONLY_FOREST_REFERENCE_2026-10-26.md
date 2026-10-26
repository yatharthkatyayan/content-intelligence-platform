## 2026-10-26 VERIFIED FIRST CAMERA-ONLY VIDEO — supersedes historic "not rendered" notes below

**Owner requested implementation + Windows rendering, both completed for the FIRST PNG technical baseline.** New isolated module `media-worker/app/forest_approach_b_camera_v1.py` uses source-verified nine PNGs, ten frozen 3D card placements, source-only distant sky, real fixed horizontal-source meadow Y=-1.30 and one shared 55° perspective world camera. The first flight is a gentle 0→3.53 Z push with slight camera +X 0→0.14; no per-prop motion, first-stage foreground approach only. Windows control action `media.multiplane-depth-travel.forest-approach-b-camera-v1.render` is installed at deployed SHA `a419620d55135bf334f5e2b7353af171667a63e0` [#7491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7491). Actual H.264 Windows MP4 [#7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492) **HTTP200 1280×720/20fps/6s**, SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`, 2,135,660 bytes, path `C:\\contentplatform\\contentplatform\\generated\\videos\\forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`. Independently verified [metadata #7493](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493) and actual Windows MP4 frames at 0.2s [#7494](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7494), 3.0s [#7495](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7495) and 5.6s [#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7496). Terminal successful technical baseline, **NOT final creative approval**: later camera view overscales/crops the boy at screen-left. Further camera path/viewport corridor and visual finishing required. The separate animated SVG comparison, boy-leg gap and mountain crossing remain unimplemented for Approach B. Read the [actual run ledger](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md) for complete evidence. Historical pre-implementation paragraphs below remain as dated audit notes, not the current status.

# Disney multiplane camera reference — camera-only Approach B forest test

**Decision date:** 2026-10-26  
**Status:** owner-approved creative/engineering direction; **documentation only** in this record. The new Approach B cutouts have verified Windows static stills, but **no Approach B moving-camera forest MP4 has been rendered or creatively approved**.  
**Primary owner instruction:** “Use camera movement only for the first multiplane forest test. Keep all cutouts fixed in world space.”

## 1. Reference and end goal

Use the historic Disney **multiplane camera** as an *engineering and visual reference*, not as an artwork or source-licensing model: separate painted/illustrated foreground, midground and background elements at different physical depths, allowing a moving camera to produce real relative perspective/parallax and occlusion.

Our version is a **2.5D illustrated world** made from approved transparent PNG or true-vector SVG masters. It begins as one composed, recognizable, reference-like pastoral forest illustration and becomes an apparent environment that the audience flies **into**, not a horizontally scrolling picture or a sequence of independently animated cards.

The digital extension beyond a traditional forward multiplane shot is a **single camera** that may move along +Z and steer to any usable X/Y opening, with deliberate global camera aim when necessary. Artistically: preserve the illustrated flat-image style while creating convincing *physical travel through* the artwork, **not photorealistic 3D CGI**.

This is a **camera-only baseline experiment**, separate from later environmental animation (wind, floating leaves, clouds moving, swaying trees) or later additional illustrated scene volumes.

## 2. Hard invariants for the FIRST forest experiment

1. **Only the camera changes over time.** Every cutout/prop has one immutable world-space transform `(worldX, worldY, worldZ, worldScale, orientation, pivot/groundContact)`. Props do not translate, resize, rotate, fade, sway or recenter individually to clear the camera. Background sky artwork, ground, rocks, grass, clouds *within the artwork*, hills, branches, trees and the white-haired walking-pose boy all remain fixed; the boy's pose is frozen. No synthetic wind/particle animation.
2. **One shared perspective camera and one world coordinate system.** The same view/projection transform applies to every cutout and to terrain. No per-layer scrolling speeds, Ken Burns scale hacks, mandatory fades, per-plane reset or snapping a new object to center after a pass. Perspective and true occlusion account for apparent on-screen motion.
3. **Frame 0 must reproduce the approved source illustration as closely as supported by the actual authored source assets.** Fix/correct source-art registration and compositional depth/placement **before** the flight, never per animation frame. The owner has not yet approved the forest opening composition as a final faithful match.
4. **Allow real Z travel with genuine XY gap routing.** Maintain a continuous, purposeful mainly forward (+Z) camera path; steer horizontally and vertically through actual free openings. Avoid unnecessary camera yaw/roll, rotation-driven billboard/cardboard reveals, and near-plane magnification. Do not orient flat planes dynamically toward the camera.
5. **No fake pass-through.** Keep tree trunks, skin, rocks and hills opaque in their silhouettes; transparency belongs only in genuinely empty/transparent cutout regions. If the viewport-wide opening is not usable, select another camera route or deliberately rebuild the static scenery with approved assets before rendering; do not teleport or part objects.
6. **Every visible element is approved source artwork.** For this Approach B comparison the sky and meadow are supplied original source PNGs, not procedural painted gradients or newly invented ground illustrations. The sky can act as a fixed distant environment; the meadow must become fixed, correctly projected horizontal/terrain geometry for motion.
7. **The first video is a controlled diagnostic.** Prefer a gentle continuous forward push with only small XY steering to pass foreground elements and minimal orientation change. Later candidate routes can attempt the actual between-legs opening, second tight gap and mountain overflight, retaining the same frozen-world principle; do not claim these advanced passages have been proven with the newer Approach B assets.
8. **All requested MP4 encoding, QA and delivery happen only on the owner's Windows media worker through GitHub issue-backed control actions** and immutable Windows `generated/videos/` outputs. No ChatGPT temporary/sandbox render, overwritten r1–r8 MP4, automatic YouTube upload, or unrequested deployment.

## 3. Proposed fixed world: current authored opening calibration (NOT measured 3D ground truth)

Current source of truth: `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json`.

- Reference/canvas: **1672 × 941**, landscape ~16:9.
- One opening pinhole camera: `position=(0,0,0)`, `yaw=pitch=roll=0°`, **55° horizontal FOV**, `fx≈1605.941 px`.
- **10 fixed world-prop instances** from **7 genuine path-only SVG masters** (also matched to 7 user-approved original PNG props), with the following authored Z order:

| Fixed prop instance | Z |
| --- | ---: |
| `rock_cluster_left` | 2.6 |
| `rock_cluster_right` | 2.7 |
| `olive_left_frame` | 3.4 |
| `pine_right_frame` | 3.75 |
| `walking_boy` | 5.1 |
| `pine_left_mid` | 8.8 |
| `olive_right_mid` | 10.5 |
| `olive_left_mid` | 11 |
| `mid_forest_group` | 17 |
| `mountain_group` | 38 |

The above are **authored relative depths**, not inferred physical distances. One source screenshot cannot uniquely establish metric Z: choose depth to preserve frame-0 projection, plausible grounded overlap, sufficient parallax, readable source details, legitimate camera clearances, and good end frames.

For a fronto-parallel static quad at depth `D`, use a single lens: `fx=(W/2)/tan(FOVx/2)`, and perspective `u=cx+fx*Xc/Zc`, `v=cy-fy*Yc/Zc`. If the camera rotates, transform every world point to camera coordinates using the *same* global camera rotation/pose and use proper perspective/homography; a screen-space Y offset is not a true downward camera pitch.

**Visible hierarchy:** near framing trees/rock clusters; frozen hero; mid trees; coherent far treeline; far hills; fixed supplied sky environment; fixed supplied meadow promoted from static camera-facing plate to actual ground surface. Group small background features when they form one visual landscape rather than turning every leaf into a near-camera plane.

## 4. Verified source state as of latest branch inspection — DO NOT REOPEN completed asset blockers

Repository: `yatharthkatyayan/content-intelligence-platform`, active `feature/engagement-bait-cross-episode-render`; checked latest commit `587c25fac67a88b64599852417a17ceb35fbd0fe` (2026-10-26 14:15:47 UTC). The default `main` is not the latest implementation branch.

**Canonical Windows originals:** `C:\\contentplatform\\contentplatform\\generated\\images`, already available to the media worker as `/app/generated/images`. **Do not rediscover using Downloads as the primary path.** [Inventory #7455](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7455) verified all original **nine** PNG sources (7 prop cutouts plus `sky_sun_clouds.png` and `ground_meadow.png`) against original SHA-256; [discovery #7466](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7466) reported **9/9 READY**, [install #7467](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7467) installed immutable sources, [status #7468](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7468) independently verified them. Seven original vector SVG masters were also installed and verified earlier [#7403](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7403)/[#7404](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7404).

**Verified stills:** [V1 render #7469](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7469), independent PNG/SVG frame readback [#7470](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7470)/[#7471](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7471); and, critically, **V2 native-alpha silhouette registration already FIXED** the mismatch in the naive V1 comparator. V2 implementation commit `0ca62c10796e50672f5990c72348cf7bb2e11048`, actual Windows deployment [#7478](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7478), completed still render [#7479](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7479), independent saved-file inspections [#7480](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7480)/[#7481](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7481).

V2 fixed still files (under Windows `generated/images/scene-packs/pastoral-forest/approach-b-png-v1/preview/`):
- `forest-approach-b-alpha-registered-windows-v2-png.png`: 1672×941, SHA256 `7795fb94ff565d37ef473d4414a202fcdb13daa8e1defb27b8448b21cd629a25`.
- `forest-approach-b-alpha-registered-windows-v2-svg.png`: 1672×941, SHA256 `6c49a4dea129f1e36a8341403fc492ba53ff32e7296191f4ddd756c24b2128ea`.
- Companion `forest-approach-b-alpha-registered-windows-v2.json` records SHA and registration transforms.

**Important supersession:** A previous audit correctly diagnosed **V1** using an SVG-derived transform on larger native PNG canvases (olive tree could appear ~38% larger in each dimension, hiding the boy), **but it is no longer an unresolved bug**. V2 measures each PNG's alpha silhouette, fits it once to the authored opening visual box, keeps world XYZ/Z and camera fixed, and is Windows-verified. Avoid repeating this fix or calling all nine PNG assets missing. V2 still awaits the owner's **creative approval** and does **not** establish moving 2.5D flight.

## 5. Real code: what works and what remains

| Capability | Verified state | Authoritative code/evidence |
| --- | --- | --- |
| Fixed-world camera motion through alpha gaps and arbitrary XY | **Proven in word r4/r5**, Windows MP4 | `media-worker/app/word_multiplane.py`, `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md` |
| Forest fixed planes + forward Hermite XY camera, boy leg/second gap/mountain center-ray checks | **Proven in old forest r8**, visually not approved | `media-worker/app/cartoon_forest_depth_r8.py`, `docs/short-production-runs/2026-10-26-cartoon-forest-r8-reframed-run.md` |
| Source-backed SVG/PNG forest opening, shared nominal camera/depth | **Windows static V2 verified**, not artistically approved | `stickman-renderer/forest-png-svg-compare-v1.mjs`, `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json` |
| SVG/PNG alpha/pivot alignment | **V2 implemented and verified**; do not re-fix old V1 bug | `stickman-renderer/forest-png-svg-compare-v1.mjs::registeredAffineForBox` and `renderComparisonRegistered` |
| World-horizontal textured meadow/terrain | **Not implemented** for Approach B flight; still a flat image plate | `stickman-renderer/forest-png-svg-compare-v1.mjs` receipt `groundIsStaticPlateNotYetWorldTerrain=true` |
| Genuine pitched/rotated 3D camera across ground and cutout planes | **Not implemented as integrated Approach B renderer** | r8 `lens_look_down()` shifts pixels; it is not a world-to-camera rotation |
| Viewport-wide collision, visibility, magnification and leg-aperture clearance over entire flight | **Not yet proven** for Approach B | r8 center-alpha checks and later QA docs are insufficient |
| Camera-only Approach B PNG versus SVG MP4 comparison | **Not rendered** | V2 produced static PNGs and receipt, `videoRendered=false` |
| Automatically next-world forest transition | **Future scope**; not part of first controlled camera-only shot | `docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md` |

**Earlier rendered forest r8 is an engineering reference, not a finished visual:** [render #7382](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7382), [metadata #7383](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7383), [sampled frames #7384–#7388](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7384). At ~3.25s huge shrubs obscure the environment; ~5.275s oversized mountain art dominates; ~10.5s mountains appear isolated on a matte. Its global `lens_look_down` is a camera-screen offset, not true 3D pitch. The newer real Approach B V2 still is more compositionally coherent, but no motion-clip acceptance can be inherited from r8.

## 6. Next implementation plan (ordered; no premature rework)

**Phase A — composition approval and static-world preflight**
1. Compare **V2 PNG and V2 SVG** Windows stills against the original reference, paying attention to boy visibility, framing, trees/rocks, midground richness, object grounding and silhouette edges. Owner chooses the preferred source type or mixed per-asset policy; do not presume SVG must win because it is scalable.
2. Improve only genuine creative deficiencies with original/approved assets and reviewed missing-region reconstruction; preserve original files, source provenance and immutable V2 stills. Keep exact starting camera and freeze final prop transforms before camera motion.
3. Verify both formats use consistent **silhouette pivots/foot contacts**, normals, physical aspect ratio, world depth, and projection scale. Note that exact initial bbox matching alone does not validate the physical depth or terrain.

**Phase B — shared 2.5D camera + terrain**
4. Introduce one reusable world-scene representation (immutable textured quads/groups, ground surface, sky/environment, source material references, source image alpha, pivot/physical bounds) rather than re-creating the forest in a new renderer or turning all cards into a single flattened image. Render exact frame 0 using the new projection pipeline.
5. Map the already-approved `ground_meadow.png` to a **fixed horizontal/terrain surface**, keeping the painted sky as a distant static environment. Match camera eye/horizon, hero foot contacts, and near/far silhouettes without fake per-prop adjustments.
6. Reuse accepted word r5 forward Z + C1 Hermite XY camera path design; implement one consistent view/projection matrix with restrained true pitch only as needed. No source-plane auto-facing, no per-depth hand-set animation speed.

**Phase C — camera-only diagnostic, then optional more ambitious routes**
7. First **Test A**: an initial-image-matched continuous forward push with small safe XY steering, with all PNG/SVG/sky/ground objects fixed. Confirm authentic parallax/occlusion; pass some foreground objects without giant blur/flat cardboard edges.
8. Inspect static multiview frames BEFORE MP4: start; first foreground approach; nearest pass; any gap crossing; mid/far composition; ending. Use an **image/viewport clearance envelope**, not only one 3–12 px alpha-clear camera center: check solid/empty silhouette coverage, minimum gap sizes, camera near-plane and focus, readability, source detail under maximum projection, and no blank/accidental opaque wall frames. Preferred near-object effective source-resolution headroom is >=2 native pixels per final displayed pixel when possible; true SVG remains geometry path art, not new 3D volume.
9. After successful Test A, assess Test B route through the boy's *genuine two-leg opening*, another meaningful static gap, and over the hills. Require natural passage visuals and a meaningful final destination; a mathematically passable 1-pixel alpha spot is not a pass.
10. When explicitly requested, produce **new immutable PNG-versus-SVG camera-only MP4(s)** using the **real Windows media worker** and same camera/world conditions; independently verify terminal HTTP200 worker receipt, FFprobe duration/resolution/FPS, complete file SHA and representative decoded frames. Old videos remain untouched. Do not declare the creative goal achieved before owner viewing/approval.

**Do not start** wind, falling leaves, moving clouds, animated grass, character walking cycles, multi-scene transitions, publication, or broad renderer rewrite during this diagnostic phase. These may be separate later approvals.

## 7. Acceptance tests that must eventually exist

- **Camera-only immutability:** hash world objects/transforms and source alpha before/after frame sequence; zero per-object keyframes; sky/ground fixed.
- **Frame 0 reference:** same asset bbox/alpha/pivots, reprojection tolerances and image composition for SVG/PNG variants; avoid comparing raw SVG canvas bounds against larger native PNG canvas dimensions.
- **Unified camera transform:** translation, true optional yaw/pitch and consistent projection of terrain and planar cutouts; frame-0 static still equivalence and continuous trajectories.
- **Parallax/occlusion:** nearer objects move more on screen under same camera translation than farther objects; correct back-to-front ordering through real transparency; no source prop visibility pop at arbitrary Z.
- **Route safety/quality:** actual full relevant view envelope around apertures (boy legs, secondary opening), no severe near-field sprite blowup, texture sharpness/fill/subject visibility at dense samples.
- **Scene/art continuity:** planted roots, plausible ground contact, coherent far vista after foreground passes, no blank landing, no duplicate/ghosted flattened reference imagery.
- **Windows evidence:** exact source/deployed revision, immutable MP4 + sidecar SHA, actual decoded QA at requested times and owner acceptance. Passing code tests is not equal to a visually accepted film.

## 8. Documentation ownership and references

- **Creative/production canon:** [MULTILAYER_DEPTH_VIDEO_DIRECTION.md](MULTILAYER_DEPTH_VIDEO_DIRECTION.md)
- **Initial 3D camera calibration:** [REFERENCE_CAMERA_AND_DEPTH_CALIBRATION.md](REFERENCE_CAMERA_AND_DEPTH_CALIBRATION.md)
- **Cutout grouping and LOD:** [SCENE_COMPOSITION_AND_ASSET_LOD.md](SCENE_COMPOSITION_AND_ASSET_LOD.md)
- **Actual V1/V2 Windows stills, source SHA and receipts:** [2026-10-26-forest-approach-b-png-vs-svg-cutouts.md](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md)
- **Historical camera proof:** [MULTIPLANE_DEPTH_TRAVEL_POC.md](MULTIPLANE_DEPTH_TRAVEL_POC.md)
- **Historical r8 QA:** [2026-10-26-cartoon-forest-r8-reframed-run.md](short-production-runs/2026-10-26-cartoon-forest-r8-reframed-run.md)

**This record documents the user's newest Disney-camera comparison and first-test camera-only decision. It does not authorize code deployment or claim a new render.**
