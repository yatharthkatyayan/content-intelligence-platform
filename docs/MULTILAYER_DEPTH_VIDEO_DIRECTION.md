> **2026-10-26 OWNER'S ABSOLUTE VIDEO RENDER/DELIVERY RULE — HIGHEST PRIORITY:** For **every user-requested video render, rerender, animation preview, edit, or final export in this Content Platform project**, the ONLY acceptable execution and delivery environment is the **owner's Windows/local media worker**, triggered through the established **GitHub issue-backed control agent** and saved under its **Windows-mounted `generated/videos/`** (or other user-confirmed Windows-worker destination). **NEVER render the requested MP4 in ChatGPT's sandbox, `/mnt/data`, Python/Jupyter, the assistant container, or other temporary/local-to-assistant storage; NEVER substitute a sandbox video or deliver a sandbox link as the video.** This applies to technical prototypes and short tests too. The user cannot access assistant-side temporary files and has repeatedly rejected local-render substitutions. Repo/source editing, static code/test/manifest inspection and documentation can be done in the assistant environment, but the actual VIDEO ENCODE must run in the Windows worker. Prior ChatGPT-local examples (forest r2/r3/r3b, etc.) are **historical failed deliveries, never precedents for new video tasks**. **Check and use the already-proven Windows control-agent route FIRST, rather than repeatedly asserting that access is unavailable.** If control-agent deployment/render fails or is temporarily blocked, diagnose status via GitHub, check historical known-success control actions, recover and resume the same guarded job; do not silently switch to sandbox rendering or falsely claim completion. If genuinely unavailable after checking, state the precise blocker and that NO Windows-rendered MP4 was delivered. Require an actual agent render HTTP receipt + independent Windows FFprobe/metadata/decoded-frame QA, and return the exact Windows path. Never claim success from code/manifest creation alone. Do not start duplicate expensive jobs, overwrite accepted videos, or use a local demonstration as a substitute. **OWNER'S WORDING:** "i don't want your local memory video, i want the video to be rendered using the local media worker always." This rule supersedes all older notes presenting sandbox generation as a fallback.

# Multilayer Depth Videos — Canonical Owner-Approved Direction

## 2026-10-26 FIRST ACTUAL APPROACH B CAMERA-ONLY FOREST VIDEO — technically Windows verified

Owner-requested new PNG-only camera flight completed on the actual Windows media-worker. True globally shared perspective projection and fixed horizontal sourced meadow geometry now exist in `media-worker/app/forest_approach_b_camera_v1.py`; all 10 SVG-authored XYZ placements and 9 SHA-verified original PNG source masters stay fixed while a single camera moves forward +Z with slight X clearance. Deployed `a419620d55135bf334f5e2b7353af171667a63e0` with successful local tests [#7491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7491). Actual new immutable `generated/videos/forest-approach-b-png-camera-only-multiplane-windows-v1.mp4` is **6s 1280x720 20fps**, full SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75` [#7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492); independently verified [#7493–#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493). The opening, 3s, 5.6s actual frame samples show natural foreground enlargement/occlusion and persistent landscape. Technical demonstration succeeds, **owner artistic approval pending**; ending boy becomes too large/partly left-clipped. Next iteration should adjust camera path/corridor and inspect full viewport, not re-import assets or modify/fade props. Animated SVG parity, character-leg and mountain gates are later scope.

## 2026-10-26 LATEST Disney-style multiplane baseline — camera movement ONLY

**Owner decision (supersedes optional environmental movement for FIRST forest camera test):** The historic Disney multiplane camera is our reference for making an illustrated 2D forest read as a real depth-staggered 2.5D environment. For the **first** new Approach B comparison, **only the shared perspective camera moves**; every cutout stays immutable in world XYZ, orientation, physical scale and placement through the entire shot. This includes trees, boy (frozen pose), foliage, rocks, ground/paths, mountains and any clouds shown in the stationary sourced sky. **No falling/drifting leaves, swaying grass/branches, cloud motion, character locomotion, per-layer speed cheats, depth-plane centering/reset, camera-facing billboarding, invented wind or procedural motion.** Apparent object motion comes only from camera-driven perspective scaling, parallax, alpha occlusion and foreground pass-by.

**First diagnostic**: reconstruct/approve the opening composition; map the approved meadow source art to a fixed horizontal/terrain surface and sky to a fixed distant environment; reuse the working word r5 continuous +Z camera with small deliberate arbitrary X/Y gap steering; begin with a gentle forward camera push, no dramatic rotations. All render variants (PNG and SVG) must have the same world transforms and camera track, with one accurate world-to-camera transform (including proper physical pitch if used, not a screen-space pixel-lookdown shortcut). Prove the first-frame match, meaningful whole-viewport pass clearances, coherent ground contact, natural parallax/occlusion, source resolution near the camera and a nonblank destination before asking for a more ambitious boy-leg/second-gap/mountain-overflight shot. Do not mix in the future major-layer-to-next-layer reveal during this baseline.

**Verified current state, not a plan to redo earlier work:** Seven SVG masters already verified on Windows; **nine original PNG cutouts including sky+meadow** found first in the existing mounted `C:\\contentplatform\\contentplatform\\generated\\images` (not Downloads) and independently installed/verified (#7455/#7466–#7468). PNG/SVG **V1 static stills** rendered and inspected (#7469–#7471). The V1 source-canvas/alpha-pivot mismatch was **already corrected by V2 native alpha-silhouette registration** in `stickman-renderer/forest-png-svg-compare-v1.mjs`, Windows-deployed and rendered/inspected (#7478–#7481). Latest two separate **V2 static** PNG/SVG images at 1672×941 are validated; **their visual composition has not been owner-approved**. The meadow is **still a flat source-image plate, NOT a world-horizontal terrain**. **No moving-camera Approach B forest MP4** or viewport-wide gap-flight proof exists. Do not mark camera-only multiplane forest production complete because r8/word r5 technical MP4s exist; r8 was an older imperfect atlas-art proof.

**Full technical audit, precise latest evidence, projected depth plan, remaining work and required tests:** [Disney multiplane camera-only forest reference](DISNEY_MULTIPLANE_CAMERA_ONLY_FOREST_REFERENCE_2026-10-26.md). Historical sections below are retained to preserve decision and failure history; their original "not yet installed / missing PNG" statements have been superseded by the live Windows success receipts in this newest reference and the V2 run ledger.

## 2026-10-26 first Approach B true-vector cutout and static inverse-camera composition milestone

Seven transparent AI-generated forest PNG cutouts have now been **vectorized into true path-based SVG masters**, not PNG-embedded SVG. A self-contained static forest SVG assembled from those paths and ten fixed depth placements, plus sampled alternate camera viewpoint SVGs, has been produced as the downloadable chat artifact `forest-approach-b-true-svg-scene-kit-v1.zip`. The initial front-facing camera has 55° horizontal FOV, and the renderer-stage world X/Y and quad dimensions are inverse-projected from the proposed screen-space composition at assigned semantic depth; identical reference-view projection does not prove inferred real-world metric depths. All source files, SVGs, preview PNGs, original reference, hash manifest, source scripts and non-video visual QA are in the kit. Exact file inventory, confirmed SVG alpha/leg interval and initial camera reprojection check, limitations and Windows asset-catalog import blocker are recorded in [first static forest vector scene ledger](short-production-runs/2026-10-26-forest-approach-b-true-vector-static-v1.md).

**Status: first static proposal, not visually approved, no new video.** The generated SVG kit is a chat artifact and is **not yet in GitHub or the Windows media-worker asset catalog**; the live Windows catalog #7389 listed 14 older assets only. It must be transferred to a durable Windows image library and integrated with an opt-in path-safe SVG scene-pack loader before worker-based previews or MP4. Use the uploaded source picture for visual review, fix any artistically inaccurate asset silhouettes or misplaced foreground panels, then construct the actual shared camera/ground geometry before camera-flight animation. Never claim the technical static SVG preview is a Windows-rendered video.



## 2026-10-26 reference-camera and inverse-depth calibration — composition before trajectory

The owner is now explicitly working on **how to choose the exact scene depth and initial camera angle so different fixed-depth cutouts combine into a visually flat opening image**. Use the reusable [Reference-View Camera and Depth Calibration](REFERENCE_CAMERA_AND_DEPTH_CALIBRATION.md) contract rather than eyeballing arbitrary depths in the r8 forest script. A single flat illustration does **not** uniquely determine metric Z, so select one shared starting camera and desired reference-space silhouettes, assign candidate semantic depths constrained by the eventual camera route and by source texture quality, then **inverse-project** each asset's world X/Y and physical quad size. That construction makes the initial picture match from a single lens while preserving true parallax during camera travel. Start fronto-parallel (global camera yaw/pitch/roll≈0 relative to upright cards), with one shared field-of-view, contact/horizon model and immutable prop normals—not billboards continually rotating to face the camera. If a later shot involves a camera pitch/yaw change, use an actual 3D camera orientation/homography instead of fake per-card movement or a screen-space Y offset.

Prioritize *screen-image reconstruction AND fly-through feasibility*: accurate sprite pivot/alpha, coherent original/reference layers and approved reconstruction of missing occluded art, contact-ground consistency, leg/secondary gap silhouette/viewport clearance, target parallax, and max close-pass magnification versus true original SVG/raster detail. Example calibration for the current 1672×941 pastoral reference at a **hypothetical** 55° HFOV and 1.7-unit boy height gives a plausible boy depth about 5.1 units and initial camera eye height about 1.07 units; **these are chosen assumptions, not recovered physical facts**. The next implementation, if requested, should be generic for any scene under the approved hybrid Approach B.



## 2026-10-26 scene composition and source-detail budgeting — before more camera tuning

The owner has explicitly prioritized **scene composition before camera choreography** and flagged that treating *every little detail as its own near-camera prop* is visually counterproductive, especially when existing source PNGs appear blurred close to the lens. The dedicated [Scene Composition and Asset LOD plan](SCENE_COMPOSITION_AND_ASSET_LOD.md) is the current **proposal for review**, not a locked creative invariant or an authorization to render: roughly 8–14 high-value independent interacting cutouts, 2–4 grouped mid/far clusters and at most one sourced distant plate/neutral matte, around 4–7 meaningful depth zones for a ~10–12s major scene. The forest pilot should prioritize one hero, clear framing objects, grouped coherent treelines and scenery rather than 20 unrelated cutouts. If the sky or other visual source is missing, **do not invent it**.

For close-up props, preview/validate their **native cropped PNG or true source-vector resolution against the maximum projected screen size along the *whole* camera route**, with preferred >=2 source pixels per maximum output pixel in both dimensions for crisp linework. Original current packed atlas sizes are too small for severe near-pass magnification (walking boy 341×660, rocks 380×227), and r8's enlarged overscan image does NOT create true texture detail. Recover/verify higher-resolution originals where available, or replan physical depth/clearance to avoid blown-up soft cutouts; never claim simply resampling a low-res sprite makes it genuinely sharp. Alpha clearance at the camera center alone is insufficient: check subject readability, meaningful **viewport-wide** opening, line-art crispness, actual composition at sampled frames, and a nonempty final landscape. Keep all prop transforms static; the camera alone still owns visible motion.



## 2026-10-26 consolidated vision: illustrated world as an explorable fixed-space drone shot

**Concise owner-intent understanding after Windows r8:** Build *an authored 2.5D illustrated environment that starts as one coherent reference-like composition, then the viewer experiences entering that flat-looking picture as a small camera/drone*. This is **not** independent prop animation, a Ken Burns zoom, randomly scattered cutouts, or separate unrelated layers swapping scenes. Our eight existing curated cartoon source props are physical planar artwork with independent permanent world depth and XY positions; from the specific initial virtual lens they project into the supplied pastorally composed first frame. Foreground cutouts frame the image, the walking-pose white-haired boy is the focal middle plane, bushes and small trees stand at different intermediate depths, source mountain/hill artwork is far back. **Only reuse available source assets.** Never invent sky/cloud/sun/grass imagery if none is available; a plain unillustrated encode matte is allowed, but is not a substitute for coherent scene art.

**Motion grammar: exact accepted numbered-word r4/r5 style.** Stage/freeze all props once and only move the shared camera, continuously mainly +Z, with deliberate arbitrary XY moves (and when required camera-height/elevation/lens-direction changes, no bob). Object enlargement, parallax, occlusion, disappearance at frame edges and reveals happen naturally under that one projection, without independently moving, scaling, fading, recentering or replacing the props. A pose such as the boy's walking step is *held as a frozen cutout* for the initial static-world validation; any future walk cycle is a separate editorial approval.

**One shot in this order:** (a) compelling original 16:9 forest illustration, with recognizable full composition rather than isolated props or acres of blank matte; (b) approach/clear its planted cropped tree and rock foreground; (c) *unambiguously* thread a narrow real transparent opening **between the boy's two legs** (not across his body or to one side), preserving enough of his recognizable legs around the passing view so the viewer understands the stunt; (d) steer through a second genuinely tight clearance between static foreground/middle props while revealing farther layers; (e) climb over the existing mountain, adjust the physical camera's viewpoint/look direction if needed, and (f) smoothly brake to a final **meaningful landscape composition**, not a blank background. This is **the first major world layer**; do not add an unrelated copied second grove until explicitly requested.

**The crucial acceptance distinction:** technical point-ray alpha clearance and immutable plane hashes are **necessary, insufficient**. The viewer must see a coherent visual path at 0%, before/through/after leg passage, second slot, mountain approach, and final stop. The *whole viewport and camera collision/clearance envelope* must be checked at sampled times (landmark visibility, subject recognizability, coherent overlaps and no visual wall of single-sprite pixels). A mathematical alpha-clear center can still yield an undesirable frame filled by a tree trunk or mountain polygon; r7 and r8 actual Windows-decoded videos proved this. Empty endings, overgrown near cutouts, unexplained giant sprite details, inconsistent perspective/grounding, and inaccurate opening framing are creative failures despite correct receipts and world-space transforms. Validate storyboard/decoded frames first, then full Windows MP4, and don't call the film visually accepted without the owner's review.

**Production control:** only the user's Windows media-worker through the discovered GitHub issue-backed control agent creates any requested MP4, stored under Windows `generated/videos/`; every revision gets an immutable filename, terminal render receipt, independent Windows metadata/SHA and decoded frames. Preserve prior reference/renders. Most recent technical output r8 fixes the *blank mountain ending* but is **not creatively approved**: mid-flight sprites still overfill the viewport and the first frame is an approximation rather than a faithful reconstruction of the supplied composition. The next creative iteration must prioritize deliberate leg/second-gate viewport choreography and visual storytelling, not simply passing alpha tests.



> **2026-10-26 OWNER CORRECTION AFTER UPLOADING AND DIRECTLY COMPARING WINDOWS FOREST r4 AND WORD r5:** Forest r4 is **CREATIVELY REJECTED** as incoherent; its valid MP4, two-scene visibility counts and physical Z gate crossing do **not** mean visual acceptance. The reference `multiplane-words-full-xy-drone-r5(1).mp4` is the accepted *fixed-world camera grammar*. The requested forest is **a single coherent illustrated environment assembled from world-fixed independent elements; the CAMERA ALONE flies through the fixed scene**. Do not re-render unchanged r4 or confuse a billboard collection above a stationary screen-painted lawn with an environment. All static scenery, characters/props by default, mountains, ground features, path and shadows have stable physical world positions; apparent movement, perspective enlargement, parallax and occlusion arise from ONE continuous camera motion, not from individual sprite translation/scale cheats. Local object animation must be expressly chosen and anchored to its fixed world transform; no auto-bob or sideways drift for the next demonstration. The new quality gate is **scene coherence and spatial persistence**, in addition to real passage. Complete diagnosis and r5 design requirements below; [forest r4 actual Windows run plus owner rejection](short-production-runs/2026-10-26-cartoon-forest-forward-z-windows-r4.md).

## 0 — 2026-10-26 coherent fixed-world correction (owner-approved intent; not yet implemented)

### Evidence and divergence
- Owner uploaded and compared two actual MP4s: Windows forest `cartoon-forest-forward-z-multilevel-depth-windows-r4.mp4` (1280×720, 24fps, 10s) and numbered word `multiplane-words-full-xy-drone-r5(1).mp4` (1080×1920, 24fps, 8s). The word experiment reveals successive *stationary in-world letterforms* only as the continuous camera approaches and passes them. The forest's 0–4s segment instead shows a ground-level row of relatively tiny sprites with a disproportionately empty sky; the walking-boy sprite rapidly grows until the shoe overtakes the frame around 3s; cropped mountain wedges loom disconnected from a unified landscape. From 5–9s the second grove looks like small duplicated cutouts scattered along an invariant painted horizon. This is not an authored coherent space.
- The r4 renderer `media-worker/app/cartoon_forest_depth_r4.py` already assigns `Prop(x, ground, z, height)` once in `stage()` and scales by `FOCAL/(o.z-cameraZ)`. **Do not falsely claim all props' world coordinates currently update every frame.** The architectural problem is different: `backdrop(t)` paints sky, sun, clouds, multiple grass strips and a road at *unchanging screen pixels*; these are **not** on the same geometric world/ground plane as the near/mid/rear sprites. `_appearance()` calculates screen Y from a baseline instead of a shared calibrated ground plane; sprite sizes and foot contacts do not convincingly conform to the background perspective. `o.bob` moves characters in Y and `o.drift` moves the walking boy in screen X, violating the new **all-static by default** demonstration.
- `assets_with_gate()` divides a single hill PNG using rectangle crops `crop((0,0,mid+8,h.height))` / `crop((mid-8,0,h.width,h.height))`, yielding straight open vertical cut edges. Both halves are then independently enlarged near the gate. Actual silhouettes must be designed/masked as distinct hills or mountain sides, not sliced rectangles. The same eight source illustrations are reused in both groves with insufficient differentiation and without a precomposed spatial plan.
- R4's visibility assertion counts projected asset instances (`projected_visible_scene2()` and `counts["239"]["scene2"]`), NOT coherent scenery, grounded contact, meaningful subject readability, correct occlusion, or convincing connected valley reveal. These are necessary technical checks but **never** sufficient to call a film acceptable.

### Correct authoring model
1. **Art-direct one coherent master spatial composition first.** Assemble start-frame, mid-approach, gate view and next-world view from a shared art style, scale system, map and actual world geometry. Objects must belong to places (trees rooted in soil, rock masses near terrain, characters on a path, hill edges surrounding a navigable valley). Preserve the same lighting palette, outline weight, camera-height assumptions and atmospheric depth. Avoid random scatter or repeating the same arrangements at a new Z.
2. **Author a world-space scene graph:** static objects have immutable `worldX, worldY/groundHeight, worldZ, worldScale, anchorPoint/footContact, layer/occlusion, assetId` through the film. Near/medium/far objects and their relevant background parts are all placed in one global coordinate system. Default all `localMotion = NONE`, including people, for the next fixed-world validation. If character walking is later approved, animate pose around a stable root transform, not translate a full still cutout to fake the fly-through.
3. **Make terrain/path actual scenery with depth.** Far sky/clouds can be an effectively infinite distant matte (no visible fixed screen-space contradictions); hills, mountain silhouettes, walkable ground, path, grass, shadows and object contacts must be registered to the same world camera, ideally a projected ground mesh/planes with 2D textured or polygonal art. A full-screen static stripy grass/horizon plate with world-space trees overlaid is explicitly disallowed as the primary world. A distant environment matte is acceptable only when it behaves consistently with depth/horizon and doesn't hide/reappear unnaturally.
4. **Use a single projection and occlusion model.** Fixed camera pose + known focal and lens, ground contact and image anchor constraints; camera-driven parallax, consistent scale and correct near-over-far visibility. Keep sprites solid and alpha clean. Approaches should not blow a character's shoe up across the entire frame unless explicitly planned as a deliberate near pass; stage human scale/Z and camera trajectory to protect readability.
5. **One continuous +Z camera, with deliberate XY navigation.** Use the word r4's non-stopping world-following movement and r5's genuine passable gaps anywhere in XY; maintain physically plausible clearances through fixed mountain silhouettes and around props. Do not manually move, fade, recenter, pop, or rescale individual objects to make camera transit easier. The second designed world must be visible *through* the gap before a real spatial pass.
6. **Visual first, then technical metrics.** Before any new Windows r5 render, inspect representative view compositions at start, early near pass, main subject, gate, actual crossing and Scene 2. Reject disconnected/misaligned elements, floating roots, duplicated/projection-incompatible art, fake constant ground/horizon, visually clipped mountain faces, large empty sky, subject dominating unintentionally, and a second world that reads as scattered tiny objects. Only after these pass, measure 16:9 output, duration, camera monotonicity, visibility and host hash/frame QA.
7. **Preserve all existing videos.** Forest r4 remains an immutable technical record and a user-rejected artistic iteration; word r5 remains reference, not something to overwrite. No code changes, deployment or Windows render have been requested or performed in this documentation-only correction. Any subsequent MP4 must be rendered **only by the Windows media worker**, at a new immutable path via GitHub control agent.

### Why this is consistent with the prior r1→r5 word evolution
- Word r2's sideways shove and fade were rejected: **stationary objects** are revealed by camera approach, not objects moving away.
- Word r3's per-word stops/recentering were rejected: **one camera** with constant scene identity.
- Word r4 was accepted for continuous motion through fixed planes: **global world coordinates**.
- Word r5 expanded to any clear XY gap: **camera steers**, objects do not rearrange.
- The forest r4 implementation borrowed the travel curve but not the **environmental/world-space integrity and composed image continuity**. Future design should transfer the accepted fixed-world and projection contract *before* another render.


**Status:** **AUTHORITATIVE creative direction, 2026-10-25**. When the owner says **"multilayer depth videos"**, **"multilayer videos"** in this specific creative context, or **"multilevel/multilayer edit"**, apply this specification by default. This is the *updated and more specific* definition of the existing `MULTILEVEL_MULTILAYER_VIDEO` category, not a new unrelated format. It supersedes the primarily horizontal tracking established in the first cartoon forest r1 test and supersedes any guidance treating a major scene's backdrop as a dead end.

> **Multilayer depth videos = flying through stacked illustrated worlds, where each completed layer naturally opens into the next scene behind it.**

This statement is the owner's explicit approved shorthand, not merely an assistant's interpretation. **Do not make the owner explain it again.**

## 1 — Non-negotiable film grammar

1. The dominant camera movement is **forward through world depth along the Z axis**. Smaller, purposeful X/Y changes are permitted **only** to thread naturally available gaps, frame the subject and steer through the world. Side-scrolling horizontal parallax is **not** this format's primary movement.
2. The audience experiences **travelling INSIDE** an illustrated world, not watching a camera pan across a wallpaper of cutouts. Large foreground elements pass close to the lens and leave frame; smaller midground and far objects become progressively larger as they approach.
3. Every **major layer is a complete, recognizable illustrated scene volume**. It contains many smaller, independent *sublayers* and reusable alpha-cutout objects: a location, subject/action, environment and a designed way forward. A major layer is **not** one flat card, one opaque PNG, or one arrow cloud.
4. The back of the current major layer is a **designed reveal gate**. Hills, mountains, ruins, structures, smoke, banners, branches, walls or their negative-space openings should visually guide the camera into the next environment. Far-back elements are not a permanent opaque dead end.
5. The **next major scene is already staged farther along Z** behind the previous scene. It becomes visible **before** the previous scene has entirely left the screen, through a true opening, parallax gap, occlusion change or other intentional physically legible aperture.
6. Transition is a **single uninterrupted camera journey**—no hard slide swap, opaque foreground dissolve, mandatory fade, teleport, per-sublayer stop or recenter. The rear objects of Scene N may temporarily continue framing the near objects of Scene N+1.
7. Maintain clearly different **story/compositional beats** inside each scene; do not throw hundreds of identical objects randomly in an undifferentiated cloud. Give the viewer something specific to notice before each depth reveal.
8. Preserve sharp, readable artwork. Independent props are **real RGBA cutouts with transparent exterior and solid opaque interiors**: tree trunks, skin, metal, wood and solid cloth never turn ghostlike to make a reveal happen. Smoke and other genuinely translucent atmospherics may use partial alpha. Depth atmosphere affects RGB/contrast/focus and real smoke layering—not the opacity of solid props.

### Exact owner intent, restated

- "The camera **moves into / through** [Scene 1] and reveals the next scene **behind those mountains in the back**."
- "Flying through stacked illustrated worlds, where each completed layer naturally opens into the next scene behind it" is **exactly** how the owner imagines the finished video.
- The owner explicitly said to stop treating the first forest test like a camera travelling **horizontally** across a walking scene.

## 2 — Standard five-zone blueprint for EVERY major scene

Think of these five zones as a reusable **design grammar**, not five obligatory full-frame slides or five stops. They overlap in Z and in time.

| Zone | Contents | Camera/visual role | Exit condition |
|---|---|---|---|
| **A. Foreground frame** | Large clipped near trees, leaves, poles, stones, arrows, architecture, etc. | Establish close depth, texture and scale; camera slips around/past them | They expand, move past the image edges and expose the action |
| **B. Mid-scene content** | Main character/action or consequential event; mid-scale independent props | Give this world its own story rather than a decorative fly-through | Story beat is understandable; camera continues approaching |
| **C. Background reveal gate** | Mountain valley, holes between hills/branches, pass in walls/ruins, smoke opening | A back-layer silhouette marks a natural passage; *not a permanent backdrop* | An actual opening/clearance exists at the chosen world XY |
| **D. Transition depth zone** | Parting framing shapes and disappearing near edges, with late props still visible | Camera crosses the gate without snap/stop/recenter or clipping solid shapes | Scene N begins to fall behind the moving camera |
| **E. Next-scene preload/reveal** | Clearly distinct scene already placed deeper on the same Z world axis | Let the next world appear **while Scene N is still framing it** | Viewer can recognize Scene N+1 before fully entering it |

Avoid treating a random empty patch of sky as a completed cinematic reveal: the next *specific* world must become legible, with its own distinctive environment, not just a blank background.

## 3 — How layers, props, perspective and scene transitions work

The underlying authoring hierarchy is:

```
Film / continuous shared world and camera
  Major Scene 1 (e.g., illustrated woodland)
    Foreground framing zone  -> many nearby separate PNG prop instances
    Mid-scene story zone     -> character, actions, supporting trees/rocks
    Rear reveal-gate zone   -> mountains / cliffs / valley opening
    Transitional overlap    -> some old-world props + early new-world props
  Major Scene 2 (e.g., a new valley or clearing), farther along Z
    Its own foreground -> action -> reveal gate -> transition
  Major Scene 3 (and onward), still deeper
```

- **Source asset** = one semantically named, content-hashed reusable transparent original image, e.g. a pine tree or character. It is never flattened into the entire frame.
- **Prop instance** = an independent placement of that asset with own world X/Y/Z, scale, facing/orientation appropriate to 2.5D, depth/focus, optional local animation. Reuse originals safely without recognizable copy-paste patterns. One single-arrow PNG can produce many aligned projectiles when volley choreography calls for it.
- **Sublayer** = a visually coherent group of multiple props inside a major scene, often at interleaved Z coordinates. It is **not** a separate paused camera clip.
- **Major scene** = a complete event or environment, containing a meaningful approach and reveal. The original word test's `ONE -> TWO -> THREE` destination/passage rhythm applies at the **major-scene** level, with many internal sublayers, not mechanically at every tree or dust speck.
- **Background plate** = allowed for very distant lighting/sky, but it cannot permanently occlude the next scene. If a full background image contains characters and props already, use it only as a reference; otherwise it will cause duplicates.

### Camera and image rules inherited from accepted word r4/r5

**Permanent motion invariants:** one world, one globally coordinated forward timeline, strictly forward Z at scene crossings, smoothly varying X/Y (C1 or better continuous spline), world-fixed props, camera steering through actual transparent spaces anywhere in XY, meaningful near-pass scale expansion and early next-scene visibility. **No per-layer recenter**, no sliding word/prop offscreen to cheat the reveal, no start-stop easing for each band. Only overall film/sequence pacing may change speed.

Word r5 allowed safe holes in any area of XY rather than a mandatory center corridor. In real illustrated environments, select spatial waypoints and validate clearance against **all solid/moving object silhouettes**, not only one 2D mask pixel. Camera may bank/ascend/descend to a side valley opening, but **net journey remains into Z**, not horizontal tracking.

Do **not** mechanically copy the original word test's 8-second, seven-plane, portrait-specific numeric `Z` coordinates or camera focal length into new stories. Use its **behavioral contract**, adapting speed and lens to long-form horizontal 16:9 or the separately chosen deliverable aspect ratio.

### What "the mountains open into the next scene" means

A mountain backdrop must be built or separated into usable near/far geometry (such as two real RGBA hillside silhouettes with a navigable middle valley opening, staged at different Z positions). Approaching this gap should produce true enlargement and edge parallax; the valley behind should already contain Scene 2 trees/sky/objects at deeper Z. The camera passes **between/outside the real mountains**, not through an opaque painted mountain face or a flat cross-dissolve. Keep the mountain pieces coherent and anchored: do not make the mountains slide aside merely to clear the camera.

The next world must be reasonably clear when revealed. Do not allow foreground props to suddenly disappear because a sprite hit a Z threshold; use actual out-of-frustum passing/physical occlusion.

## 4 — Canonical example: pastel cartoon forest walk, Scene 1 -> Scene 2

**Visual language:** the owner's uploaded pastoral-walk screenshot: clean dark outlines, muted teal sky, saffron/beige/olive fields, sage and ochre trees, distant pastel hills, gray stones, white-haired hoodie character. This reference was a **complete opaque composition**; the video must instead use the eight separately registered transparent source cutouts.

**Scene 1 — first illustrated woodland.**
- Foreground: tall partial olive-canopy tree left, tall evergreen right, foreground rocks and grass clumps, independently placed at nearer Z.
- Midground: white-haired hoodie character moving along the path; smaller trees, bushes and stones at medium Z. This story content remains readable as the camera approaches; do not exaggerate a sliding static sprite into a fully rigged walk cycle.
- Back: layered hills/mountains, *not a solid wallpaper*, arranged to offer a discernible center/side valley entrance with true clearance.
- Camera: primarily increases Z; close props broaden and pass screen edges, midground content becomes salient, mountains approach and frame the opening.

**Reveal between worlds.**
- Scene 2 (a visibly different grove/valley) is already placed behind the hill gap, deeper on the SAME coordinate system.
- Viewer glimpses Scene 2's mountain/tree/subject arrangement before all Scene 1 elements disappear.
- Camera crosses the valley threshold without cutting, fading solids, moving the hills aside or resetting the camera axis.

**Scene 2 — second illustrated valley/grove.**
- Its own foreground frame, mid-scene activity, back reveal gate, and eventual Scene 3 preload when designed.
- All scene props remain individually movable/reusable for later compositions; avoid reusing the **same visible arrangement** as Scene 1 or the reveal will not feel meaningful.

This is a **sample scene grammar**, not a mandate to copy the character/forest into Ramayana. Different story worlds use appropriate original props, but the Z-forward approach/reveal logic remains identical.

## 5 — Application to the long-form Ramayana / Battle of Lanka

The initial **Major Layer 1: Foreground Chaos** remains the eight overlapping semantic depth bands previously planned (micro-atmosphere, giant hero arrows, near volleys, debris, banners, distant volleys, heavy wreckage, dust/smoke exit). They make ONE major environment the camera actually flies through. Its distant smoky opening functions as the reveal gate into a separately authored Major Layer 2 (fighting armies) farther along Z. Individual projectiles can have directional animation, but they must be **structured volleys**, not randomly scattered arrows. Solid arrow opacity and edge quality are binding.

The user's Ramayana film remains **horizontal 16:9 long-form**. The 18–22 second initial Layer 1 target is only a creative starting point, not a hard global camera time. Do not start/claim Major Layer 2 production without explicit user direction.

## 6 — Formal acceptance gates for future video versions

- **Z motion:** camera actually advances through substantial world depth; XY is secondary and purposeful.
- **Major-scene sequence:** recognizable Scene N beginning, internal content and Scene N+1 reveal—not a single side-scrolling panorama.
- **Gate:** natural geometric opening/passage, large foreground edge passes, actual depth and safe collision corridor.
- **Preload:** new scene is visible through/beyond old scene **before** the transition ends; new scene is not introduced by a hard cut.
- **Momentum:** uninterrupted forward motion and smooth XY, no pause or re-center after any sublayer/major layer.
- **World persistence:** props do not teleport or disappear on crossing an invisible Z band; original first-layer elements move out of view by correct parallax/occlusion.
- **Visual fidelity:** crisp outlined/cartoon edges for cartoon films; detailed real-alpha images for cinematic war scenes; solid interior opaque, real smoke partially transparent.
- **Composition:** new world must be distinctly richer than a bare sky or a few tiny icons; avoid disproportionate blank top-half frames, tiny unreadable characters, pasted-up mountains or abrupt flat crop edges.
- **Verification:** validate source file integrity/rights, authored XY/Z instance manifest, an early/transition/late sampled-frame montage, output FPS/ratio/duration/sha, and actual playback in the **Windows** media-worker output location whenever a video is being delivered to the owner. Never claim a ChatGPT sandbox file is a Windows-rendered deliverable.

## 7 — What has *actually* happened vs the artistic direction

- **Word r4/r5:** accepted **movement reference** for natural continuous depth passes and real XY clearance.
- **Pastel woodland r1 on Windows:** verified 10.0s, 1280×720, 24fps Windows render, but predominantly sideways tracking/landscape; **technically completed, no longer representative of the owner's newly locked primary direction**.
- **Pastel woodland r2 in ChatGPT local runtime:** separate **6.0s, 1280×720, 12fps**, silent prototype from the existing cutouts. It tests an authored Z-forward camera and *two* scene plans separated by split left/right hill/mountain assets; **NOT** rendered or installed on the Windows media worker, **NOT** user-accepted as a polished result. It still looks sparse and the intended second scene is not yet strongly visible in sampled frames. [Honest local r2 record](short-production-runs/2026-10-25-cartoon-forest-depth-multilevel-z-r2-local.md).
- **Current task:** documentation sync to actual GitHub source of truth. This does **not** constitute a new Windows video render, deployment, publishing event or implemented production-wide camera director.

## 8 — Cross-references and permanence

- [Creative category and complete word r1-r5 decisions](MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md)
- [Video creative category index](VIDEO_CATEGORIES.md)
- [Current versioned category direction v2](video-categories/multilevel-multilayer-video.v2.json)
- [Word camera/alpha experiment historical decisions](MULTIPLANE_DEPTH_TRAVEL_POC.md)
- [Real Windows cartoon forest r1](short-production-runs/2026-10-25-cartoon-forest-walk-multilevel-r1.md)
- [Honest **local-only** forest r2 experiment](short-production-runs/2026-10-25-cartoon-forest-depth-multilevel-z-r2-local.md)
- [Multiplane original-alpha prop scene framework](MULTIPLANE_TRANSPARENT_PROP_SCENE_REVEAL_2026-10-25.md)
- [Ramayana foreground high-detail prop blueprint](short-production-runs/2026-10-25-lanka-foreground-chaos-premium-rgba-asset-batch-plan.md)

**For future agents:** This document is the default definition of “multilayer depth videos”; older notes treating horizontal tracking or a static mountain background as the creative destination are now **historical prototypes**, not the approved format.

## 2026-10-26 quality gate after owner watched real first camera-only forest MP4 — ALL 120 frames

**Owner feedback: concept is coming to life, but quality fixes needed.** Exact owner-uploaded real 6s/20fps Windows PNG camera-only video SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75` was decoded and reviewed at all **120** frames, with camera-model crosschecks and documented Disney camera principles. Full forensic QA is [the 120-frame audit](short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md). **NEW P0:** the approved source meadow alpha shape visibly terminates before the lower frame edge, showing blue sky underneath like a floating island even at t0; the authored flat Y=-1.30 terrain does not physically contact the boy (lowest quad Y≈-1.081) or other tree roots; fix authored terrain continuity/contact, **not** by moving props per frame. The camera moves to Z3.53 and makes the boy **3.25×** as large while mountains correctly stay ~1.10×; frozen boy becomes cropped at frame85 and stays half-visible for the rest of the shot rather than revealing a richer forest or a deliberate destination. **NEW V2 priority:** full continuous sourced ground, world-ground registration, stable composed camera corridor/near-pass with resolved scenic destination, intermediate depth-reveal objects as needed, correct depth-aware terrain occlusion/near-plane clipping and LOD, then new immutable Windows 24/30fps video only after static multi-view passes. Preserve world-fixed cutouts and **camera-only** first-test invariant; no weather, leaf sway, character gait, faux per-plane zoom, or asset reimports. **Current V1 is a technical baseline and visually NOT approved.**
