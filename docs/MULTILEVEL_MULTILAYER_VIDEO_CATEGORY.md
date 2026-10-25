> **2026-10-25 OWNER'S FINAL CREATIVE DIRECTION — REQUIRED, supersedes side-scroll interpretation:** When owner says **"multilayer depth videos"**, this specifically means **"flying through stacked illustrated worlds, where each completed layer naturally opens into the next scene behind it."** The dominant camera travel is **forward on +Z**; independent props constitute near/middle/background inside each complete major scene; its **far mountains/walls/objects are a real reveal gate**, with the **next distinct world already placed farther behind it** and visible before this one fully clears. X/Y movement is for valid passage/framing, NOT a primarily horizontal panorama. The complete five-zone structure, material/camera gates and corrected local r2 history are canonical in **[Multilayer Depth Video Direction](MULTILAYER_DEPTH_VIDEO_DIRECTION.md)** and **[v2 category config](video-categories/multilevel-multilayer-video.v2.json)**. The first 10s Windows forest `r1` is a legitimate historical side-track demo, not the locked direction; the local 6s/12fps `r2` stopped BEFORE passing mountain gates (Z10.685 vs gateZ11.8/12.1), NOT an approved completed transition and NOT rendered on Windows. **Never make owner restate this definition.**

> **2026-10-25 ADDITIONAL PROVEN CATEGORY EXAMPLE — PASTEL FOREST WALK:** The separate horizontal 16:9 cartoon woodland test now has a **verified actual Windows media-worker output**, `generated/videos/cartoon-forest-walk-multilevel-landscape-r1.mp4`, generated from 8 authentic alpha-cutout art sources/23 independent scene instances (walking boy, near/middle/far trees, bushes, rocks and hills) with global smooth XY/Z tracking. [Full source/Windows SHA/frame verification](short-production-runs/2026-10-25-cartoon-forest-walk-multilevel-r1.md). This is a *quieter scenic version of the same Multilevel/Multilayer category* and does not alter the separate Ramayana long-form film's goal or completed tests. Walk pose is an animated moving/bobbing cutout, not a bone-rigged gait.

# Multilevel / Multilayer Video — Category and Camera/Scene Contract

**Category ID:** `MULTILEVEL_MULTILAYER_VIDEO`  
**Slug:** `multilevel-multilayer-video`  
**Updated:** 2026-10-25  
**Owner goal:** a film of successive *major* cinematic environments, each composed of many spatially arranged transparent props across numerous overlapping sublayers. A virtual camera FLIES through every major environment and discovers the next one without a reset. The first film concept is the **Battle of Lanka in the Ramayana**, a **horizontal 16:9 long-form** work.

This is the **canonical owner-intent / production-spec document**, not a claim that the generic multilevel director/editor is implemented or the long-form Ramayana finished. The category and source-code taxonomy are now registered; the proof renders remain isolated experiments.

## 1. What is a video in this category?

A **Multilevel / Multilayer Video** is a continuous cinematic 2.5D scene journey, built out of carefully authored original transparent cutouts rather than a slideshow or a collection of unrelated image cards.

Scene structure:

```text
Film (one continuous camera/world)
├── Major Layer 1: Foreground Chaos (Ramayana)
│   ├── Sublayer 1: micro atmosphere / ash
│   ├── Sublayer 2: oversized near-miss arrow props
│   ├── Sublayer 3: near volley of independently instanced arrows
│   ├── Sublayer 4: broken weapon/impact debris
│   ├── Sublayer 5: ripped banners/cloth
│   ├── Sublayer 6: deeper, smaller volley
│   ├── Sublayer 7: heavy shield/chariot wreckage
│   └── Sublayer 8: translucent dust/smoke exit
│       ↳ visual opening makes Major Layer 2 appear behind it
├── Major Layer 2: the fighting armies (FUTURE, NOT YET PRODUCED)
│   └── its own planned sublayers and visual story beats
└── Major Layer 3+: focal dramatic reveals (FUTURE, NOT YET PRODUCED)
```

### Four different concepts must never be confused

1. **Major Layer / Scene:** a large story environment that we travel *through* (like an entire word in the typography diagnostic, except more complex and with internal detail). **THIS** is the proper semantic counterpart of the ONE → TWO → THREE reveal rhythm.
2. **Sublayer / Depth band:** one *logical* family of elements *inside* a major scene. These bands overlap and may have many distinct depth coordinates; crossing a band **never** restarts or eases the camera.
3. **Source prop:** a reusable, tightly cut alpha PNG (one arrow/cloth/shield/fragment) with descriptive name, origin, full image SHA and searchable catalog tags.
4. **Prop instance:** one independent occurrence of a source PNG with its own fixed world-space XYZ, scale, 2D orientation, occlusion, visibility and optional authored physical motion. One original arrow can create a full arrow storm, like many objects sharing a mesh/material in Blender. It is **not** a flat precomposed cluster; 2.5D transforms do not magically provide 3D geometry when viewed edge-on.

The final opaque sky / landscape background is **not** embedded in transparent prop images. It is a separately rendered distant environment.

## 2. Full chronology: every word-video decision and what it taught us

Historical source of truth: [Multiplane Depth Travel POC and owner decisions](MULTIPLANE_DEPTH_TRAVEL_POC.md); live source `media-worker/app/word_multiplane.py`. Existing original seven 941×1672 PNGs are fingerprint-pinned on the Windows worker and remain unmodified. Owner acceptance supersedes earlier implementation ideas.

| Experiment | What was built / observed | Owner's disposition | **Permanent lesson for this category** |
|---|---|---|---|
| **Synthetic portals r1/r2** | Transparent flat painted/portal layers grow as camera appears to travel through image planes. | r2 was visually acceptable as initial technical foundation. | Original 2D art is sufficient to create credible 2.5D *near/far travel*. Coherent artwork and natural perspective matter more than a real 3D engine at first. |
| **Gothic cathedral POC** | Six transparent scene cutouts + one distant opaque moonlit background produced a cohesive 8s path (drapery → arch → banners → statues → courtyard → ruins → landscape). | Cinematic concept verified on real Windows worker; owner acceptance of exact final art was not claimed. | Build consistent scene geography, original cutouts and a stable final environment plate. Each source must be inventoried, alpha-tested and hashed. |
| **Word r1** | Seven ONE→SEVEN images appeared in order; initial near-plane scale too large, letters cropped before they became readable. | Readability defect. | Establish scene/subject at a meaningful visible size and provide a brief readable approach before the dramatic near pass. No automatic over-cropping. |
| **Word r2** | Reduced entrance scale (~0.78), staged readable hold; previous word slid to the side / faded to show next. | Readability improved, but **sideways layer movement / artificial fade rejected**. | Scene props **remain in world space**. Reveal the next scene through a real geometric/transparency opening, not by shoving the foreground image away. |
| **Word r3** | Actual source alpha counters and inter-letter gaps navigated. The following word was visible *through* the current word. However Z used per-word easing and scenes were cumulatively centered for camera. | Real holes accepted as improvement; **pauses between planes and per-plane recenters rejected**. | Camera physically follows valid openings; no independent local speed curves or reset to the next layer's center. No final static hold just to manufacture readability. |
| **Word r4** | Fixed Z=1…7 planes at common world XY center; one uninterrupted global Z function and **C1-continuous cubic Hermite camera XY** through actual openings. Nonzero forward velocity across all interior crossings. Next word may naturally appear off-center. | Owner: **r4 looks good**, accepted flight behavior and no-stop/no-recenter principle. | This is the **accepted base movement contract**. Maintain camera momentum, global timeline, physical world placement, alpha occlusion, next-scene previews and real perspective. |
| **Word r5** | Expanded the same r4 flight to valid openings *anywhere in XY*, deliberately testing upper, lower, diagonal and off-center routes. Actual alpha and neighborhood clearance were validated. | The XY freedom is required; owner later said the **letter video feels smoother and better paced than the arrow r1**. Some stress-test off-center letters may lose legibility; don't treat every stress-test frame as ideal camera choreography. | Keep unlimited **valid** XY navigation, but select waypoints for composition/reveals rather than random wandering or forcing every top/bottom extreme. |

### Specific r3 correction we must not regress

A genuine **negative-space passage** means:
- Foreground opaque source pixels block whatever is behind;
- A real transparent hole, between-letter gap or clear region between two discrete props shows the next depth before the camera enters it;
- The camera travels into the opening; it is not an alpha fade, crossfade, swipe, sideways prop shift, or after-the-fact picture replacement;
- If the selected point is solid, reject/reroute the **camera**, not the solid prop.

### Specific r4 accepted camera behavior

Original word r4/r5 code uses:
- Global shot length `T=8s`, seven fixed depth planes near Z=1..7, virtual camera travel to `Z_end=6.2`.
- `z(t) = 6.2 * (1 - (1 - t/8)^1.6)`; Z is monotone, has nonzero forward velocity at all six interior plane crossings; slowdown applies globally near the *end*, NOT on arrival at each word.
- Full-world XY waypoints joined by cubic **C1 Hermite** with carried tangents, so lateral momentum does not reset at layer crossings.
- Word crossing times from actual source geometry: ~0.833s (ONE), 1.728s (TWO), 2.709s (THREE), 3.813s (FOUR), 5.134s (FIVE), 7.065s (SIX); SEVEN is a final destination rather than an artificial stop/reset.
- Projections grow rapidly as `focal/(planeZ-cameraZ)` when close. Their scale change plus true occlusion is what creates flying-forward perceived speed. The subject may naturally crop only when passing close; it must be recognizable before then.
- Scenes and word art never translate or re-center as the camera crosses; the camera position and viewport projection cause the visible motion.

**Important:** The exact numerical Z=6.2, 8s duration, portrait viewport, focal constant and six crossing times belong to the **diagnostic word demo**. They are **not** universal constants for 18–22s of complex Ramayana battle. Generalize the *curve and continuity principles* to a long-form global camera timeline and authored scene envelopes without cloning the literal portrait lens settings.

### Specific r5 full XY / alpha-clearance contract

The general word test uses `resolve_xy_gap_targets(layers, requested_xy, max_nudge_px=0, clearance_radius_px=6)`:
- Requests use normalized X/Y in [0,1]. Any valid image location can be a target; no fixed Y band, left/right only, or mandatory middle-of-image corridor.
- A 13×13 pixel neighborhood (rather than one alpha-zero pixel) must remain transparent enough to fit the diagnostic camera aperture. Opaque requests fail in strict mode.
- Optional bounded search near requested coordinates is allowed; it must never secretly reroute to a faraway hole. Original r5 test allowed no more than 80px auto-nudge and measured varied Y≈0.27..0.73.
- The validated waypoints feed the **same** r4 global camera spline. They **do not** change the positions or dimensions of the art.
- Generalizing from word PNGs to a volumetric battlefield requires **world-space clearance across moving/rotated individual props and the *whole camera path***, not simply copy/pasting the 13×13 2D letter-mask test. Use safe collision envelopes and projected silhouettes, considering object motion and camera width/near-plane, so the flight never intersects a shield, shaft or banner.

### Distinguish accepted principles from rejected shortcuts

**Accepted and required:** world-fixed props; transparent independent cutouts; genuine alpha openings; true near-to-far perspective; global uninterrupted Z; C1+ smooth XY; arbitrary validated XY steering; early reveal of farther subjects; naturally off-center composition; hashes and non-destructive assets; separate opaque end environment; Windows render and independent visual QA.

**Rejected:** moving foreground sheet sideways to fake a doorway, fading solid material away to see what's behind, applying per-sublayer smoothstep/stop/hold, making every newly reached major scene centered, jumping the camera between waypoints, placing six random objects with no clear reveal hierarchy, embedding background into single-arrow PNG, overwriting accepted examples.

## 3. Map the word flight directly to the Ramayana

**The user wants:** ONE→TWO→THREE → ... becomes **Major Scene 1 → Major Scene 2 → Major Scene 3 → ...**, with **each major scene significantly richer than a word card**. We fly *into* Major Scene 1; its sublayers fill and clear the frame through parallax. After meaningful discoveries inside that same scene, we see Major Scene 2 emerging through authentic spaces between its final props. Then the same continuous camera proceeds into Major Scene 2's internal detail. There is no global reset, no cut at a major-scene boundary and no artificial foreground fade.

### Ramayana: Major Layer 1 = Foreground Chaos (current production ONLY)

**Film target:** horizontal 16:9 long-form. Current suggested **18–22 seconds for traversing L1** is an *editorial starting range*, not a user-locked duration or an excuse to stop the camera. **Eight overlapping depth zones** (not eight video cuts), each hosting independently instanced sources:

| Sublayer | What's visible | Physical movement / scale | Reveal purpose |
|---|---|---|---|
| **01 Micro atmosphere** | Dry airborne dust, ash, embers and tiny broken wood | Tiny near-lens and far specks, varied focus and wind; background stays readable | Open already *inside* a physical battleground, tease massive arrows behind |
| **02 Giant near arrows** | One large aged iron arrowhead, wood grain and crimson fletching, then 2–4 other major individual arrows | A 35–70%-frame-width near miss amid tiny far arrows; camera rises/banks through valid space, no collision | Establish immediate danger and convincing close-pass speed |
| **03 Near arrow volley** | Several **separate** realistic arrow source instances and some vetted cluster cards as optional *far* dressing | Strong near/mid/far sizes; coherent directional trajectories, gaps intentionally authored | Arrow rain escalates from individual near-miss to immense coherent conflict |
| **04 Broken weapon debris** | Snapped arrows/spears, iron heads, wood splinters and feathers | Fragment tumbling with mass-specific motion; one big fragment sweeps by | Suggest an unseen hit/shockwave, make scene causally connected |
| **05 Torn flags and cloth** | Large worn crimson/saffron banners and shredded strips | Broad slow cloth motion + quick frayed-edge motion, real openings and cords | Visual breathing beat, frame the next depth without opaque wipes |
| **06 Deeper volley** | Smaller and hazier distant arrow groups with occasional isolated arrow | Reuse single-arrow PNGs with distinct Z/XY/scale/rotation; colors soften, **NOT solid alpha** | Communicate battlefield scale and direct gaze toward farther conflict |
| **07 Heavy wreckage** | Cracked metal/wood shields, chariot-wheel fragments, snapped spokes | Big peripheral passes, believable slower tumbles, genuine safe gaps | Material weight, consequence and last sense of danger |
| **08 Smoke/dust exit** | Interleaved soft translucent dust and charcoal smoke, golden directional lighting | Real **partial transparency only for actual atmosphere**; widening gap toward farther environment | Open a spatial doorway to Major Layer 2 **without generating it yet** |

Layers overlap visually and temporally. Tiny atmosphere particles can persist throughout; rear arrows may already be seen through near arrow openings; large cloth can still frame a distant shield. The camera must neither pause at the eight semantic boundaries nor apply a fixed eight-stage easing template.

### Suggested cinematic L1 progression (not a fixed timeline)

- **0–2s:** establish world/particles; foreground arrow enters as readable looming object, near-miss gives immediate speed.
- **2–5s:** push between deliberately staged arrow currents; glimpse distant volleys; clear one near group while the next composition develops.
- **5–8s:** debris cloud tumbles past; camera takes meaningful vertical or diagonal gap.
- **8–11s:** camera slips beside a large torn standard; slow-moving fabric contrasts fast projectiles.
- **11–15s:** long-view smaller volley; perspective and atmospheric contrast imply scale.
- **15–18s:** skim shield/chariot wreckage; near objects fill/crop image momentarily but never cross the virtual camera path.
- **18–22s:** dust/smoke begins to part into a broad spatial vista; far **Major Layer 2** (when created later) must be visible *before* the final L1 elements disappear.

This is a **single uninterrupted journey**. Do not replace it with seven separate 2D camera clips even if the storyboard uses time windows.

## 4. The existing arrow proof: what worked and what is rejected

**Technically proven on Windows:** `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.mp4` (1280×720 16:9, 24fps, 9s), 100 independent instances of 1 high-detail PNG across six interleaved depth bands; real worker SHA/checks/decoded frames [here](short-production-runs/2026-10-25-lanka-premium-single-arrow-windows-r1-terminal.md). So the prop *instancing mechanism* is validated.

**User's rejected artistic result:** the arrow storm looked translucent/ghostlike and much more sluggish/repetitive than the word flight. The constant cloud lacks recognizable story-level reveals and never reaches a clean end of the scene; the word shot feels staged and purposeful.

**Exact opacity fault in `media-worker/app/lanka_premium_arrow_volley.py`:**
- Every solid arrow was assigned random per-instance opacity **0.75–1.0**.
- The compositor multiplied it again by a depth-dependent haze `1-haze` with `haze ≤ 0.38`.
- Thus even a pixel that started fully opaque could be output with as little as **46.5% effective alpha**, letting background and other arrows visibly show through wood/metal.

**New category-wide material invariant:** **solid prop interiors are opaque**, even far from the camera. Keep true alpha outside silhouette and thin antialias feather boundaries. Do not reduce solid alpha to simulate distance. Instead change RGB saturation/contrast, blur/defocus, and insert *real smoke/dust sprite layers* as atmospherics. Use physically correct over compositing (one correct alpha application), with far-to-near occlusion. Fractional alpha is intentional only for genuinely translucent materials. Avoid thick neon halos from poor cutout masks.

**Arrow-scene staging fault:** source arrow `build_instances()` randomly scatters world Z from roughly 1.1 to 19 while the camera ends at 10.6, so it **never leaves the volume**; 100 small interchangeable arrows retain roughly similar overall composition across time. The linear-Z and generic sinusoidal XY track technically moves, but no authored major-scene narrative rhythm guides it. The next version must use **authored grouped depth envelopes** and camera waypoints through meaningful apertures; no obvious constant-density arrow wallpaper.

**What is not yet implemented:** a generic MajorLayerPlan/Sublayer/PropInstance director, scene-aware camera path/clearance planner that considers dynamic sprites, solid-material opacity fix, finished original 26-asset bank actually installed on Windows, coherent multi-major-scene film, finished Battle of Lanka visuals/music/audio or YouTube publication. Existing category/enum/JSON registration is NOT evidence these are complete. Do not start Major Layer 2 or override existing production presets.

## 5. Production contracts and acceptance tests for future isolated L1 r2

1. **Category identity and output:** `MULTILEVEL_MULTILAYER_VIDEO` stays independent of `SHORT`/`LONG_FORM`. The active Rama/Lanka film is horizontally framed **16:9 long-form**; sample render duration may be shorter.
2. **Asset registration:** inspect actual PNG alpha/dimensions/provenance; hash pin and semantically catalog each premium prop in `generated/images/props/ramayana/lanka-foreground-chaos/premium/<family>/`. Preserve immutable originals, keep packed cluster images only where intended.
3. **Scene graph:** define `Film → MajorLayer → Sublayer → PropInstance → SourceAsset` with real per-instance XYZ, scale, orientation, motion and material; eight overlapping L1 zones.
4. **Camera:** one globally monotone forward Z trajectory, C1+ XY curve with momentum preserved, valid openings anywhere in XY, no local per-layer ease/stop/recenter or hidden hard cuts. Test path geometry/clearance against all selected props.
5. **Pace/reveal:** deliberate distant establishment, accelerating apparent expansion of near objects, passage through a real opening, next meaningful composition already visible through the previous; progression should be visually evident in native-speed playback.
6. **Opacity/material:** foreground arrows, wood, shields and metal fully opaque inside their silhouette; retain only appropriate true alpha outside. Depth fog affects image RGB or actual atmospheric sprites, not solid alpha. Test by placing a contrasting checker/background behind each candidate and verifying no see-through central material.
7. **Parallax/density:** discernible big near, medium and tiny far elements at some frames. Avoid uniform scatter, repeated clones, 3+ seconds empty background, extreme full-frame occlusion or purposeless randomness.
8. **Exit/next-scene continuity:** before L1 is declared creatively complete, establish a legible real spatial opening; when L2 eventually exists, it should appear before L1 clears and inherit the same global camera coordinates.
9. **Visual quality:** original rich PNG material quality from user's arrow references—not code-drawn vector arrows. Maintain light direction, realistic depth softness, cinematic staging.
10. **Verification:** actual Windows media worker guarded deployment and real immutable MP4; FFprobe/dimensions/fps/duration/sha, source-asset hashes, decoded frames at introduction/middle/near passes/exit; **user review** determines subjective acceptance. No assumed future success from metadata alone.

### Immediate next planned work, only when explicitly instructed
Apply the accepted word r4/r5 camera logic to the **fully staged L1** geometry; remove all solid-arrow alpha fading; use a scene-envelope-aware camera/props plan and render **one** new isolated Windows r2 comparison. Do not make a generic all-format migration, push a YouTube upload, or create army/hero layers just because this category was registered.

## 6. Historical files and validated evidence

- [Complete geometric/word history and owner quotes](MULTIPLANE_DEPTH_TRAVEL_POC.md)
- [Word r5 source renderer and current camera implementation](../media-worker/app/word_multiplane.py)
- [r4 Windows validated sample](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7171)
- [r5 Windows validated sample](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7189)
- [Arrow r1 Windows sample](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7273)
- [Word versus arrow exact alpha/pacing analysis](short-production-runs/2026-10-25-lanka-word-r5-vs-arrow-r1-comparative-review.md)
- [Eight-sublayer asset/script storyboard](short-production-runs/2026-10-25-lanka-foreground-chaos-premium-rgba-asset-batch-plan.md)
- [Reusable premium asset catalog/readiness](ASSET_LIBRARY.md)
- [Transparent-prop category prototype history](MULTIPLANE_TRANSPARENT_PROP_SCENE_REVEAL_2026-10-25.md)

**Change boundary:** category taxonomy/creative documentation only; no new video render, no change to existing media job types/DB enums/UI/publishing or approved AMV/Fishing defaults in this task.
