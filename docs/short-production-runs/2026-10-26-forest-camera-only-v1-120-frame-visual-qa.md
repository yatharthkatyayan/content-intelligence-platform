# First Approach B PNG camera-only forest — full 120-frame Disney multiplane quality audit

## 2026-10-26 OWNER CORRECTION — supersedes subjective camera/end-frame blockers in the old audit below

Owner confirms that **large natural apparent-scale growth when the virtual drone approaches/passes the boy is correct and explicitly ACCEPTED**. `CAMERA-01`, `CAMERA-02` and `END-01`, as originally framed ("avoid oversized boy" / "choose destination" / "must end on a scenic vista"), are **no longer hard or creative blockers**. Preserve numeric findings (3.25× boy scale, 1.10× mountains, starting left crop around frame85) only as factual measurements. The camera is **a free-flight drone** with XYZ movement and yaw/pitch/roll, not constrained to fixed XY or primarily monotonic Z, though all scene art stays fixed for the first test. Choosing destination, editing path, final angle and end-frame effect is **DEFERRED**; do not fix route to satisfy this audit.

The new **top priority** is the absence of scene BREAKS as the camera changes viewpoint: visible blue sky below the current cutout-only meadow (ground alpha island), insufficient ground extension and root/shoe contacts, occluded background missing after foreground reveals, physically impossible rectangle/card exposure, near-plane whole-plane dropout, compositing and actual depth conflicts, revealed blank sky at artwork boundaries. A realistic close-up with no gaps is a successful technical result even if it crops the boy. Fix broken fixed-painted-world representation, not camera proximity.

Disney's actual art was separate painted transparent **glass levels** with full background behind (not computer segmentation from one source image). For our initial 1672×941 artwork, creating **reusable source-backed painted cutouts and reconstructed hidden regions** is the missing scene-construction stage. Follow [the new source-to-scene construction contract](../DRONE_MULTIPLANE_CUTOUT_CONSTRUCTION_FROM_OPENING_FRAME_2026-10-26.md). Historical table, frame numbers, and source math below are retained as evidence, but the old PRIORITY P0 label for intentional zoom/crop has been superseded by this owner preference.



**Reviewed:** 2026-10-26. **Review-only:** no new MP4 render, worker deployment, scene-asset change, or creative approval.  
**Source:** owner-uploaded **original Windows MP4**, independently SHA-verified against the worker render receipt.

- On owner Windows: `C:\\contentplatform\\contentplatform\\generated\\videos\\forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`
- Exact video SHA256: `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`
- **120/120 frames**, H.264, **1280×720**, **20 frames/sec**, **6.000 seconds**; original Windows render [#7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492), independent metadata [#7493](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493) and decoded sample QA [#7494–#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7494).
- Exact implementing renderer: `media-worker/app/forest_approach_b_camera_v1.py` in deployed GitHub commit `a419620d55135bf334f5e2b7353af171667a63e0`. Current branch at audit start `feature/engagement-bait-cross-episode-render` HEAD `9433c2c85c084f70d638930221183999fba50d3a`.
- Frame methodology: decode and inspect all 120 actual owner-uploaded RGB frames; contact sheets at **every fifth frame** (0.25s); inspect original 1280×720 frame 0, 80 (4.0s), 119 (5.95s); compute consecutive-frame mean absolute RGB differences for **all 119 transitions**; independently calculate camera poses and projected sprite bounds from the current renderer and world manifest. Derived world-space positions are not physically measured quantities. No Disney film was uploaded alongside this clip; comparison is against **documented Disney multiplane mechanics** and professional shot design, not claims of direct pixel-by-pixel comparison with any copyrighted Disney shot. Authoritative reference: [Walt Disney Family Museum Multiplane Educator Guide](https://www.waltdisney.org/sites/default/files/030114_MultiplaneGuideFINAL.pdf), [Disney Family Museum Pinocchio multiplane article](https://www.waltdisney.org/blog/machine-imagination-walt-disneys-pinocchio-and-multiplane-camera).

## Executive conclusion

The film is **a genuine, working camera-only depth proof**, but **NOT creatively ready**. It reproduces a reasonable illustrated opening, demonstrates genuine camera-dependent relative scale and alpha occlusion, and retains a stationary mountain and sky. It also **starts with an incomplete floating-ground cutout**, **does not align physical ground with hero foot contacts**, exhibits a **very aggressive near-subject enlargement without a meaningful revealed destination**, and ends in a **large, partially cropped frozen walking pose**. The proper goal is *deliberate depth revelation and composed camera travel* rather than merely maximizing foreground magnification.

The nearly stationary mountains are **not by themselves a geometry error**. In Disney multiplane work, very distant mountains/moon are deliberately much slower than near foliage. The editorial failure is the lack of intermediate staged reveal and a final destination shot, not that distant terrain moves slowly. Keep sky/world artwork static for the first camera-only validation.

## Exact frame range audit — **entire 120-frame sequence considered**

| Inclusive frames / video time | Observed visual behavior | Creative/technical disposition |
| --- | --- | --- |
| **000–009 / 0.00–0.45s** | Reference-like full illustration, boy, trees, rocks, sun, mountain. Camera starts near stationary. **Ground meadow ends in an organic green silhouette and exposes conspicuous blue sky at the BOTTOM (especially screen-right)**, producing a floating-island edge. | **BLOCKER GROUND-01**. World floor lacks complete coverage; static opening not visually approved. |
| **010–019 / 0.50–0.95s** | Forward movement becomes noticeable; near edge leaves/rocks/trunks shift more than hills. The boy remains a frozen walking pose, allowed for this camera-only stage. | Correct early relative parallax; no independent object motion evidenced. |
| **020–029 / 1.00–1.45s** | Forest framing begins pulling apart, near trees enlarge; no additional meaningful environment revealed. | Depth effect present; scene staging not sufficient. |
| **030–039 / 1.50–1.95s** | Foreground left olive/trunk progressively fills and departs left/top; right foreground props begin to approach frame edge. Boy is still entirely visible. | Natural near-pass possible, but foreground dominates without a visual destination. |
| **040–049 / 2.00–2.45s** | Foreground rocks and trunk enlarge rapidly, become cropped; mid forest barely reveals new sublayers. | Near-pass magnification/sharpness and full-frame composition need constraints. |
| **050–059 / 2.50–2.95s** | Camera visually clears major foreground framing. Boy becomes dominant left-middle element; landscape behind is largely the **same** far treeline and mountain. | Missing intermediate depth beats and reveal geometry, not necessarily wrong FOV. |
| **060–069 / 3.00–3.45s** | Mid-frame boy visibly grows and slides left, distant hills remain nearly fixed. At 3.00s boy scale ~**1.53×**, treeline ~**1.12×**, mountain ~**1.05×** relative to frame 0. | Legitimate depth ratio, but shot begins to read as an enlarging frozen character rather than a journey through space. |
| **070–079 / 3.50–3.95s** | Boy approaches larger medium close-up; small rocks and trees leave frame. Foreground rock world plane at Z=2.6 will be crossed at ~3.981s. | Need projected viewpoint occupancy and actual gap/corridor safety, not merely positive Z. |
| **080–089 / 4.00–4.45s** | Boy approaches the left border; **frame 85 (~4.25s)** is first predicted frame with boy world-quad clipped by left frame boundary. At 4.0s scale is ~2.05×; mountains only ~1.07×. | **BLOCKER CAMERA-01**: uncontrolled asymmetric hero crop without replacing him with an intentional landscape target. |
| **090–099 / 4.50–4.95s** | Boy grows rapidly; only ~90% of projected width remains visible at t=4.5s. Frame-to-frame image change peaks at **frame 90, 4.50s** (mean absolute RGB difference **10.74 / 255**). | Motion continuous, not a hard-cut/slideshow; composition increasingly uncomfortable. |
| **100–109 / 5.00–5.45s** | Boy's projected width ~659px at 5.0s, ~73% visible; left olive world plane Z=3.4 passed ~5.308s. Camera decelerates while subject is already partially offscreen. | **BLOCKER CAMERA-02**: no clean pass-behind or meaningful new environment; near-plane clipping implementation is fragile. |
| **110–119 / 5.50–5.95s** | Boy reaches **~3.25×** his original projection by shot end, ~**768px projected width** against 1280px canvas; only **~58%** of width remains visible. Large cutout held at left while static sun/mountain remain behind. | **BLOCKER END-01**: end frame is not an intentional resolved landscape or successful exit through a portal. |

**Temporal analysis of all 119 frame pairs:** mean-absolute RGB changes vary from **0.41 to 10.74 (8.66 median)** in 8-bit pixel intensity units; no obvious single-frame hard-cut or sudden full-frame scene reset at the inspected depth gates. Change magnitude peaks near **4.5s** and subsides through the last 0.5s as smoothstep motion brakes. This is **not** proof that every edge is optically smooth or that near-plane crossings are safely implemented; it only establishes that the first film's major issue is **composition/shot staging**, not a slideshow-like discontinuity.

## Exact camera/projection measurements — source-code-derived

`camera_at(t)` uses the same easing for forward Z and slight rightward X; `u=t/6`, `q=3u²−2u³`, `cameraZ=3.53q`, `cameraX=0.14q`. Every object's `world` center/size is fixed. For a front-facing sprite: projected scale relative to its t=0 view is approximately `Z / (Z−cameraZ)`.

| Time | Camera Z | Boy (Z=5.1) | Treeline (Z=17) | Mountains (Z=38) |
| --- | ---: | ---: | ---: | ---: |
| 0.0s | 0.000 | 1.00× | 1.00× | 1.00× |
| 1.0s | 0.261 | 1.05× | 1.02× | 1.01× |
| 2.0s | 0.915 | 1.22× | 1.06× | 1.02× |
| 3.0s | 1.765 | 1.53× | 1.12× | 1.05× |
| 4.0s | 2.615 | 2.05× | 1.18× | 1.07× |
| 5.0s | 3.269 | 2.78× | 1.24× | 1.09× |
| 6.0s | 3.530 | **3.25×** | **1.26×** | **1.10×** |

**Camera behavior**: One continuous spline, no sprite transforms or separate per-layer speed. This correctly distinguishes true camera perspective from a global 2D image zoom, and is worth preserving. The departure from a Disney-quality tracking shot is *uncontrolled relative framing and insufficient spatially authored middle ground*.

**Physical grounding defect:** `_floor_quad()` puts all meadow surface at **world Y=-1.30**, while the authored **boy vertical card bottom** is `world.y−world.height/2≈−1.0813`: **~0.2187 world units above the authored plane** at the boy's Z=5.1 (approximately **53 output pixels** of opening-view contact mismatch if the lower silhouette corner is used as the shoe contact proxy). Other fixed cutout bottoms, e.g. left-foreground olive around **-0.499**, differ even more. A screenshot-driven 2D layout alone did not establish a coherent 3D walkable ground. Contact anchor/pivot and local terrain surface MUST be calibrated together, or the full world looks like floating cardboard even while frame-0 art feels plausible.

**Source image detail:** PNG walking boy alpha-native trimmed source width is ~974 pixels; final world-perspective projected width ~768 pixels → only **~1.27 source pixels per displayed pixel** near 6.0s, below the source-quality budget preference of `>=2` for crisp close-pass original art. Avoid overmagnification or author truly higher-detail assets; do not claim simply upscaling creates detail.

**Quad crossing / render ordering risks:** `_composite_quad` drops a **whole plane** whenever **any vertex** goes behind near-Z=0.06 instead of geometrically clipping it. The original rock planes are crossed around **3.98–4.11s** and left olive around **5.31s**. There is no obvious hard pop in this first video at the inspected timestamps because the cutouts are already largely offscreen, but that code can produce unnatural disappearance on a future route. Also `frame()` draws the horizontal ground once between mountain and all nearer vertical cards rather than testing **per-pixel world depth** against terrain; this cannot guarantee physically correct ground-trunk occlusion after camera travel. Both are future-path engineering bugs, not demonstrated visible pop in this MP4.

**Incomplete floor coverage:** `_floor_quad` cuts the original RGBA meadow only from reference Y ≈475 down, with naturally transparent outline at the lower edge. `frame()` shows the original sky behind all transparent regions. Actual frame 0 visibly has sky-blue exposed across the lower outer edges of the meadow, as though the forest sits on a floating island. The renderer needs a **source-derived, wide, continuous terrain surface** extending beyond the camera frustum/path, with its own authored art boundaries/texture UVs; do not simply paint an unsupported synthetic meadow, fill transparent pixels with arbitrary solid green, or permanently screen-stretch the ground cutout.

## Disney multiplane reference: exact comparison

The Walt Disney Family Museum describes **The Old Mill (1937)** opening as a forward tracking move into the environment: distinct near/middle/far painted levels create physical parallax without magnifying every element as a simple optical zoom would. Pinocchio's multiplane examples combine depth with rich, carefully composed overlapping scenery and purposeful focal destinations. **Our mountain's relative stillness is therefore CORRECT**; Disney-style quality requires *selective revealing foreground, an authored corridor of middle planes and a compelling final focal view*, not uniform zoom or adding unrelated effects. The first pilot's art style may remain modern flat-outline 2D instead of Disney paint: the reference is cinematography and depth logic, not copying any Disney frames/characters.

## Prioritized fixes before the next user-authorized render

| Priority | Defect | Specific owning implementation / acceptance gate |
| --- | --- | --- |
| **P0** | **GROUND-01**, exposed blue sky under/in front of ground; **GROUND-02**, physical foot/tree contact not aligned | In `media-worker/app/forest_approach_b_camera_v1.py`, fix `_floor_quad`, `_reference_floor`, `frame` and authored ground contact model; derive complete extended terrain **from approved source art**, calibrate world Y and signed ground-contact pivots together. No bottom blue holes; shoes/roots visually touch a valid ground Z/Y within measured tolerance across sampled camera views. |
| **P0** | **CAMERA-01/02 + END-01**, oversized frozen boy at left, no resolved destination | In a NEW immutable V2 renderer rather than overwriting V1: design 3D camera corridor and stopping depth **from end-frame composition backward**. When the camera passes a hero/foreground object, that object's exit must look deliberate and promptly reveal actual mid/far subject content, not linger half-visible for ~1.75s. Review timeline frames before MP4. |
| **P1** | **STAGE-01**, many objects but too few meaningfully distinct depth-reveal beats | Extend static world scene manifest with approved well-positioned grouped midground/back scenery, only where visually required. Depth groups should create a continuous visual corridor; avoid clone-like repeated trees or treating 20 tiny leaves as independent moving props. All scene art still source-backed, all transforms immutable. |
| **P1** | **NEARPLANE-01**, whole-quad skip when one vertex crosses near plane; **OCCLUSION-01**, ground drawn via fixed depth sort | Implement camera-space polygon clip before homography, appropriate projective/or visibility limits, dynamic scene-depth/terrain occlusion or constrained camera paths that avoid invalid intersections. Test a visible partial-card near-plane crossing and ground behind/in front of grounded objects. |
| **P1** | **LOD-01**, native-source detail loss at maximum screen size | Enforce max projected size/source sample-density over whole trajectory; prefer >=2 source pixels per displayed pixel for detailed PNG linework; SVG remains a valid separate vector comparison after PNG path works. |
| **P2** | **PACE-01**, end deceleration while composition is already awkward; 20fps technical review output | Keep smooth continuous motion but choreograph passing beat, clear visual target, stable final frame. Consider 24/30fps **after** fixing scene and camera; changing FPS alone cannot solve staging. |
| **HOLD** | Leaves, sky/cloud, grass, boy pose animation; phony multipliers; glows/transition effects; SVG MP4 variant | Explicitly **NOT** necessary in first camera-only quality repair. Keep objects frozen, assets original and provenance intact. |

## Required new V2 review gates

1. **Scene match at t=0:** source-only art, original opening reference match, NO exposed lower-screen sky holes except clearly intentional openings. Contact-anchored ground geometry; owner visual approval of still before flight.
2. **World integrity:** immutable asset/source SHA and world transforms for all 120+ frames, one camera projection for sky/vertical cutouts/terrain; no fake plane speeds, billboard rotating or per-frame cutout repositioning.
3. **Camera route:** sampled preflight at 0s / 0.5s increments and **dense frames around every near-pass**; maximum hero/prop occupancy, full viewport composition, real silhouette-free gap corridors and controlled motion without a hard pop. No sprite partially hanging at frame edge as the final focal object. Natural passing and reveal.
4. **Spatial depth:** foreground travels more perceptually than mid, background nearly fixed; mid/far scene richness is revealed as near props leave without repeating or flattening to painted panorama.
5. **Picture quality:** original lineart stays crisp under magnification; floor holds perspective without hole/stretch/sharp quad boundary; no major cardboard-side exposure or texture discontinuity.
6. **Real Windows verification:** stage code/tests, guarded deployment via GitHub control agent, brand-new immutable `-v2.mp4` on the owner's worker ONLY, SHA/FFprobe and actual representative and dense decoded frames; **owner creative approval is separate** from passing metadata.

**Current status after this audit:** reviewed and diagnosed; no source-code fix, worker deployment, or rerender requested/performed in this audit message. Preserve accepted v1 technical output and all original assets. Avoid calling the video Disney-quality just because projection math is valid.
