# Build Disney-style illustrated layers from a reference opening frame — for a free-flying drone camera

## 2026-10-26 NEWEST owner-approved scene taxonomy — coverage complete scenic plates

The owner reviewed four actual source samples (full forest-with-boy composition, full-frame sky, `mountains_hills_far.png` showing a black/transparent region BELOW the ridge, and `ground_meadow.png` showing a black/transparent region outside/below the painted patch). **Their explicit rule is that scenery must have a complete image, including the artwork hidden below its visible skyline/treeline, and no gap to the required bottom of the image/plate.** A floating partial mountain, midground or ground scenery fragment is inadequate as a backing level for drone travel. Continue and reconstruct (with reviewed, style-matched art) whole **far and mid scenic coverage plates** down through the required lower region and with sufficient **overscan for the supported camera volume**. Use the initial composite as the frame-0 visual target.

The distinction is essential: **(a)** continuous covered scenic/environment plates with intentional sky-transparent upper contours, and **(b)** complete standalone transparent cutouts for discrete things (boy, trees, rocks, bushes). Do not paint opaque rectangular backgrounds into objects or indiscriminately erase legitimate upper alpha on scenery; lower scene coverage needs real consistent illustrated terrain/forest content and proper depth. `ground_meadow.png` stays a decorative alpha overlay, above an additional authored full-coverage static horizontal ground texture/mesh. Preserve the existing original art and provenance; don't regenerate existing satisfactory cutouts.

Validate **coverage for the supported camera volume** (side, up/down, yaw/pitch/roll within *authored* coverage), not only frame 0. Camera freedom still cannot conjure unpainted 2D backside surfaces, so report and reconstruct genuinely missing regions. Future destination and camera choreography are separate decisions. Full [Forest V2 file-by-file scene-plate implementation, render and QA plan](FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md). This owner rule supersedes prior advice that a far/mid isolated silhouette plus separately visible sky is automatically sufficiently complete simply because it worked in the first forward camera test.



**Owner decision:** 2026-10-26. **Status:** design/research + next reusable scene-construction priority; **no code change, deployment or new render authorized by this discussion**.
**Supersedes:** prior instruction to avoid large boy close-ups, force a scenic destination/end framing, stop the drone before cutouts become large, or constrain the baseline to fixed XY + Z. Historical frame statistics remain factual, but do not prescribe the owner's creative choices.
**Existing implementation:** `media-worker/app/forest_approach_b_camera_v1.py`; verified real owner Windows film `generated/videos/forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`, SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`; previously decoded all 120 frames. The physically plausible near/far scale difference (boy 3.25× / mountain 1.10×) **is desired and should not be suppressed**. The visible blue below an incomplete alpha-island meadow, missing physical ground contacts and projection/clipping breaks **are genuine scene-construction faults**.

## 1. What Disney artists actually made

The Walt Disney Family Museum's [guide](https://www.waltdisney.org/sites/default/files/030114_MultiplaneGuideFINAL.pdf), [multiplane museum panel](https://www.waltdisney.org/sites/default/files/walt-disney/walt-disney.html), [Pinocchio feature](https://www.waltdisney.org/blog/machine-imagination-walt-disneys-pinocchio-and-multiplane-camera) and Disney's [D23 encyclopedia](https://d23.com/a-to-z/multiplane-camera/) agree on the central production technique:

- Artists **created artwork independently for foreground, middle-ground, background**; landscape details were painted in oils on **transparent glass levels**, with empty/clear regions revealing fully illustrated levels behind them. Character animation could use transparent celluloid cels over backgrounds. **Not necessarily literal cut-paper cutouts**; a "cutout" in our modern vocabulary means a self-contained transparent illustrated scene element/partial plane.
- The stack was physically separated; technicians adjusted levels and exposed successive frames through a camera to generate depth-parallax. Not all levels independently moved in every shot; the visual result depends on distance and controlled relative image motion.
- The opening "whole painting" was a **composite of several separately constructed images**. An original modern single screenshot **cannot reveal the hidden portions** of trees, hills, ground and sky covered by foreground art. We must reconstruct the layers behind or separately author them; cropping only visible pixels cannot make a camera-traversable world.
- The physical stand and its historical trajectories are a *reference*, not a movement constraint. Our one virtual drone is free to translate in **X/Y/Z and orient yaw/pitch/roll** when the scene has adequate view coverage. Do not incorrectly claim the original Disney system was limited to optical zoom or absolutely fixed XY: the museum documents elaborate lateral travelling setups in Pinocchio.

Historical distinction: [Metropolitan Museum conservation analysis](https://www.metmuseum.org/de/essays/disney-cels) describes opaque painted colors on **clear cels** for moving figures, vs separate painted static backgrounds; Lotte Reiniger's earlier physical silhouette system did use cut cardboard. The objective is a *complete layered painting*, not necessarily a literal scissors workflow.

## 2. Scene-completeness invariant — current top priority

**The environment must not visually break while the camera travels through a supported 3D region.** "Break" includes holes exposing an unrelated background (the current ground island), unseen/unpainted regions exposed behind front objects, sprite-card rectangles/halos, disappearing cutouts at near plane, wrong depth order, ungrounded feet/roots, gaps between ground sections, texture stretch, mismatched horizon, cutout backfaces at new view angles, projection discontinuity or accidental empty scene.

The **camera position/direction and near-pass distance are creative choices**; the engine must never silently "solve" scene gaps by moving, scaling, rotating or hiding a fixed object to follow the viewer. A tree/hero that fills the whole viewport is an allowed natural perspective outcome. A deliberate tight pass may crop a subject; cropping by itself is not a technical failure. The challenge is **continuity and completeness of painted world material**.

**Technical honesty:** One flattened reference frame does not contain all surfaces visible from arbitrary viewpoints. A single planar tree is edge-on when viewed from the side, and has no authored backface; unlimited drone directions cannot be guaranteed from that one source. Support 6-DOF drone control in the engine, and as the set of reachable views expands, **author additional view-specific art, crossed quads, shallow mesh/ribbon billboards with fixed orientations, terrain geometry, or new backgrounds**, as required. These remain fixed-world objects, not camera-following billboards. Report insufficient scene coverage as an authoring gap; do not restrict the camera globally to +Z by default.

## 3. How to build a source scene from its initial composed illustration

1. **Initial frame / visual layout.** Treat the full 1672×941 original scene as an artist-authored **compositing target**, not as a complete reusable photographic texture. Lock an initial lens/pose and record semantic masks, paint boundaries, real gaps, occlusion graph, horizon, ground contacts and object-instance IDs. The current 55° camera and ten reference-based XYZ placements are a useful baseline, **not unique physical depth recovered from one image**.
2. **Separate painted glass equivalents.** Extract or produce each instance's real illustrated alpha shape, rather than cropping a bounding box with an opaque rectangle. Paint full tree canopies/trunks, foliage groups, rocks, hero, ridges and mountain silhouette. Include enough artwork beyond visible opening-frame edges to survive nearby perspective. Keep original painterly lineart and thin contours with anti-aliased alpha/premultiplied-safe padding; no rectangular white/light edge halos. Store **unobscured full asset masters** and exact source SHA.
3. **Restore what the original view hides (critical).** Remove near objects from the underpainting/back plate; reconstruct the **entire** tree line, mountain, sky, terrain and other surfaces behind every removed foreground silhouette. The occluded content was **never present as visible pixels** in the original input. It must come from separately supplied art, licensed curated assets, reviewed AI-assisted extension/inpainting or hand-painted continuations. Record reconstructed regions distinctly from original pixels.
4. **Author true background underpainting.** Separate visual roles: **distant sky/environment** (continuous world-relative backdrop with safe coverage on camera rotation), **distant hills** (large complete overlapping scenery), **mid forest** (complete grouped scenic silhouettes with underlayers), **near illustrated props** (separate transparency cutouts), and **terrain**. Every upstream layer must cover the newly visible regions after the foreground card slides aside. No hidden sky gap or raw alpha where opaque ground should be.
5. **Author continuous fixed ground from illustrated art.** The current `ground_meadow.png` is an **RGBA meadow silhouette decoration, not an opaque flyable terrain material**; mapping the same alpha-island straight onto Y=-1.30 explains visible blue sky at the bottom. Keep the approved meadow as a *detail/decal cutout*, and create/reuse an additional **style-matched continuous painted meadow underlay/ground tile or authored stitched atlas** from approved artwork. This is a static textured horizontal/low-poly surface spanning the intended drone-accessible world plus overscan; it must cover all camera rays reaching the ground. Ground is a cutout/asset-based world surface, **not a synthetic one-color matte or a separate moving image**. Map dirt path and grass to coherent world locations; no seams or repeated blotches when flying overhead. The sky must never fill pixels that should ray-hit ground.
6. **Ground every sprite at a real world contact.** Author one or more **foot/root/rock-bottom/contact anchors** per cutout in its OWN source coordinates. Given the reference-view desired projection, choose plausible fixed XYZ and a terrain surface contact location that meet. Do not infer root position from the bottom of a large transparent bounding box, nor require every cutout's rectangular lower edge to lie at the same world Y. Vegetation may sit behind or in front of path depending on actual contact and 3D depth.
7. **Paint overlap beyond masks.** Give backing sky/forest/meadow scenes enough extra margin to cover actual perspective disocclusions during drone movement; many assets intentionally overlap at their seams. **Test with foreground temporarily hidden** to verify every backplate is complete. No sudden vanishing after source planes are passed.
8. **Assign immutable world transforms.** Place extracted cutouts as quads/groups/ground surfaces with fixed X/Y/Z, mesh orientation, appropriate scale and ground contact; compositing at C0 must reconstruct the initial frame at chosen tolerance. Preserve the full world's object hashes throughout the camera test. No manual per-depth scroll multiplier.
9. **Support novel viewpoints with real visibility.** Use one camera view/projection transform for fixed geometry; proper near-plane polygon clipping and per-pixel Z-depth visibility, especially where world-horizontal ground and upright tree/hero intersect. Choose fixed view-dependent scene representation (additional painted planes / shallow proxy meshes) for side and overhead views, without auto-facing the drone.
10. **Validate the world independently of a final video route.** Use a *camera volume*, not one authored ending: evaluate dense sample XYZ translations, near passes, high/low views, mild and stronger yaw/pitch/roll, sideward movement, overflight and backlook. For every generated diagnostic pose, check all rays have appropriate scene material and no unexpected hole/alpha region, no plane-edge silhouette exposed unnaturally, proper contact and occlusion, and continuous unmodified source textures. If a pose cannot be represented faithfully with the existing artwork, return a **specific missing asset/hidden-paint patch** for art completion, not an arbitrary ban on drone motion. Save fixed-view sample stills and coverage report first, then experiment with chosen camera paths later.

## 4. Applying this to the existing forest (not regenerating already-approved masters)

| Current asset from approved source pack | Disney-like art role | How to make drone-complete without moving it |
| --- | --- | --- |
| `sky_sun_clouds.png` | Far painted sky level | Preserve full source; extend static sky-world coverage for X/Y and rotations if the camera sees past original edges; keep the sun/clouds still |
| `mountains_hills_far.png` | Long-distance painting | Complete the ridge and lower landscape behind the treeline; overscan past initial 1672px canvas |
| `forest_treeline_midground.png` | Midground painting | Complete underdrawn trees and foliage behind the boy/foreground; expand edges where new viewpoints expose them; optionally split internally by meaningful true Z only |
| `tree_olive_hero.png` / `tree_pine_hero.png` | Close and mid painting on clear glass | Keep original true silhouette and line art, add anchors and unseen stems/branches if required; existing forest contains repeated fixed instances of those masters |
| `character_white_hair_walking.png` | Character on transparent cel | Frozen single pose during camera-only experiment; close-ups/cropping are allowed; add foot-contact anchors, no per-frame body shift |
| `rocks_leaves_left.png` / `rocks_shrubs_right.png` | Foreground painted glass | Keep real alpha geometry; color under black/gray outlines; ground contact; backing meadow/forest must be complete when occluded pixels reveal |
| `ground_meadow.png` | Terrain **decoration** | **Do not use its alpha island as the only ground.** Preserve it as authored decal over a second full-coverage, approved/style-matched fixed terrain base texture or reconstructed source art; register to foot/root contacts |
| **New missing-only art** | Continuations of previously hidden painted levels | Add only what the view-volume coverage QA shows is missing, with distinct IDs, provenance and review flags; never declare original nine PNGs missing |

This does not require changing the approved PNG/SVG source masters or the current V1 Windows video. A **versioned additive scene-pack derivation** is appropriate when implementation is requested; record which texture regions are original vs reconstructed, source hashes, and artistic approval.

## 5. Reusable asset metadata and scene design

Do not hardcode a "pastoral forest only" fix. For each reusable source-image or layer, the future scene pack should have fields such as:

```json
{
  "assetId": "tree_pine_hero",
  "role": "PAINTED_ALPHA_PLANE",
  "sourceSha256": "<approved-source-hash>",
  "maskPath": "approved/trees/tree_pine_hero-alpha.png",
  "restoredRegions": [],
  "sourcePixelPivot": [0.5, 0.95],
  "worldTransform": {
    "position": [1.7, 0.2, 3.75],
    "orientationDegrees": [0, 0, 0],
    "size": [0.80, 1.42]
  },
  "groundContactAnchors": [[0.5, 0.98]],
  "validViewCoverage": "TO_BE_MEASURED",
  "backsideOrAdditionalViews": [],
  "provenance": "APPROVED_ORIGINAL"
}
```

This is a **proposed data contract**, not a currently deployed serializer or exact correction to the existing placement values. Similar roles for `OPAQUE_TERRAIN_UNDERLAY`, `PAINTED_TERRAIN_DECAL`, `DISTANT_SKY_ENVIRONMENT`, `PAINTED_BACKPLATE`, `PAINTED_ALPHA_PLANE`. Reconstructed new artwork needs source/material provenance, sha and explicit approval.

## 6. What to test next, without choosing a destination or camera choreography

**Priority A (scene completeness):** build the backdrop without foreground objects and confirm complete hidden forest/hills/sky; supply a proper continuous fixed ground underlay + overlay artwork and contact-anchored anchors. Preserve the style of the original first frame; eliminate unintended blue below ground.

**Priority B (renderer correctness):** near-plane clipping, depth-aware foreground and terrain compositing, arbitrary 6-DOF camera transform, no disappearing whole cutout at a plane crossing, correct alpha and physical contact.

**Priority C (view-volume diagnostic):** a randomized/deterministic bounded grid of camera poses throughout the scene; record coverage, disocclusion, occlusion, card-edge risks, source magnification/aliasing information and exact missing-paint regions. No shot ending assumed and **large close-up scale not considered a defect**.

**Defer:** target endpoint, specific hero avoidance, picturesque end-frame, duration or trajectory tuning, next-scene reveal/transition, environmental sway/leaf/cloud motion and SVG MP4 parity.

**Acceptance for this stage:** the initial painting remains coherent; camera can freely probe the authored valid 3D volume and see only illustrated complete geometry without holes/pops/cardboard exposures that require unpainted data; any view that needs unavailable artwork produces an actionable gap report, not false success. Complete free-flight fidelity for every possible orientation cannot be promised from a single initial frame, but scene authoring can iteratively extend supported coverage.

## 7. References and audit provenance

- [Walt Disney Family Museum, Multiplane Educator Guide](https://www.waltdisney.org/sites/default/files/030114_MultiplaneGuideFINAL.pdf) — independent near/mid/far painted levels, tests, relative movement, false global zoom.
- [Walt Disney Family Museum, exhibition text](https://www.waltdisney.org/sites/default/files/walt-disney/walt-disney.html) — oil paintings on glass at multiple depths.
- [Walt Disney Family Museum, Pinocchio](https://www.waltdisney.org/blog/machine-imagination-walt-disneys-pinocchio-and-multiplane-camera) — separate scenic paintings, complex tracking, lateral moves.
- [Disney D23 encyclopedia](https://d23.com/a-to-z/multiplane-camera/) — glass background painting and levels.
- [The Metropolitan Museum of Art, painted animation cels](https://www.metmuseum.org/de/essays/disney-cels) — transparent character cels vs static painted backgrounds, preservation details.
- [Single-View View Synthesis with Multiplane Images (CVPR 2020)](https://single-view-mpi.github.io/) — modern single-view MPI synthesis and disocclusion challenge (general research, not proof we implemented it).
- [3D Photography Using Context-Aware Layered Depth Inpainting (CVPR 2020)](https://openaccess.thecvf.com/content_CVPR_2020/papers/Shih_3D_Photography_Using_Context-Aware_Layered_Depth_Inpainting_CVPR_2020_paper.pdf) — filling hidden content behind a single source view.
- [120-frame Windows MP4 visual audit](short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md) — factual observed v1 ground hole, world contact, near-plane/dropout risk and parallax measurements.
- [Original nine-PNG / seven-SVG asset and film ledger](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md) — immutable materials, exact first film and user corrections.
