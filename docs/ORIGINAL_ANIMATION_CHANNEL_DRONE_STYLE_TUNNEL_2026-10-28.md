> **2026-10-28 LATEST OWNER CORRECTION — CENTER-FRAME WORLD INTERACTIONS, AND FOUND PREVIOUS WORKING DRONE:** Prefer meaningful **middle-of-image** near-field depth interactions, not mainly skimming edge rocks, arch edges or trees. Example: original hand-drawn maple leaves drift/fall through the central foreground/midground and the virtual camera flies PAST/BETWEEN them; use deliberate screen-centered moving sprites, cross-depth occlusion and gentle XY/Z camera path. Different worlds can use particles or discrete artwork (fantasy embers, minimal doodle swirls, noir shadow flecks, retro pixel particles, dreamy painted petals) but should not all look like one generic particle effect. Keep a real framed opening where creatively useful, but do not FORCE narrow edge gates or visual edge-cropping as every world's interaction. Timing still quality-first; mascot continuity, intro hard cut and ending unchanged.

**Crucial code-history correction to the previous 'no drone shot' assumption:** The already user-liked **ONE→SEVEN words r4** and Windows-verified **full XY r5** are genuine existing multi-waypoint drone demonstrations in `media-worker/app/word_multiplane.py`. R4 output `generated/videos/multiplane-words-continuous-drone-r4.mp4` Windows render #7171, independent #7172, user explicitly said **"r4 looks good"**. R5 output `generated/videos/multiplane-words-full-xy-drone-r5.mp4` Windows render #7189, independent #7190 and inspected frames #7199–#7206; r5 is technically accepted but no explicit owner artistic sign-off is recorded. These DO implement a shared-internal C1-continuous Hermite XY camera path, global monotone eased Z with no crossing stop, and actual per-layer arbitrary XY transparent-gap checking (`_r4_hermite_camera_xy`, `_r4_path`, `resolve_xy_gap_targets`, `frame_at_continuous_drone`). The methods were used against **seven hardcoded ONE–SEVEN PNGs at fixed XY centers and depths 1..7, pinned safe no-args HTTP routes**; they were **not extracted into the arbitrary PNG/SVG scene service**. The generic multiplane scene code in `media-worker/app/multiplane_scene_config.py` still uses only one smoothstep start→end camera vector with explicit forest mountain Z38 and bounded XY. So **the drone-trajectory solution ALREADY EXISTS but is not yet fully integrated/generalized into the generic 16:9 six-world scene renderer**. Do not re-invent the spline or claim an arbitrary scene drone API exists. Need adapter/refactor preserving full-width framing and sources; also leaves require dynamic per-object tracks not proven in that camera-only words example. Explicit proven history: [r1–r5 engineering and Windows receipts](MULTIPLANE_DEPTH_TRAVEL_POC.md), code `media-worker/app/word_multiplane.py`, tests `media-worker/tests/test_word_continuous_drone.py`, `media-worker/tests/test_word_full_xy.py`.

### Updated middle-of-scene motion design (art and camera quality first)

- **Forest centerpiece**: In opening-center, add a few maple leaves at distinct world depths (some near/at/behind the character plane), with hand-drawn silhouettes and real per-leaf gravity/drift pose tracks once generic dynamic-object timing exists. The camera approaches a leaf cluster, curves gently through the space between leaves, and passes them so their perspective expands before flowing beyond the field of view. The viewer sees background forest exposed naturally after the foreground leaves clear. This is an actual near-camera interaction, **not the camera veering to the frame edge**. Optional static leaves for geometry test; dynamic fall is a second independent animation acceptance gate.
- **Funny minimalist**: Central thick doodle swirls or a wobbling paper cutout passing close to lens; camera glides between central foreground and next sketch plane.
- **Fantasy**: Floating embers/sparks or a hand-drawn dragon-fire ribbon in center depth; camera weaves by these while ruined castle provides scale. A real castle arch is optional, not mandatory every time.
- **Noir**: Central light/dark slit and close animated shadow wisps / falling black paper fragments; camera threads the illuminated region, preserving dark-world visibility.
- **Retro/adventure**: Central pixel-shaped floating fragments and angular props; camera threads their genuinely alpha-open arrangement; pixel style should retain purposeful crisp scaling.
- **Dreamy painted**: Light watercolor petals, floating stars or small translucent cloud wisps in center; close pass/slow reveal transitions naturally to the plain white introduction.
- **Common camera principle**: keep a compelling landmark/character centered or otherwise compositionally intentional while a few *near-middle* elements pass close and diverge in perspective. Use measured XYZ spline with meaningful path steering, real layer depths/alpha, shot-long momentum and no per-layer recenter. **The drone camera does not need to collide with a physical opening** to give depth; it just needs credible visible near-field passage. Where an opaque card/arch must actually be crossed, validate a genuine alpha hole and projected camera footprint; avoid fake disappearing layers.
- **Quality gate**: evaluate incoming foreground center composition, near-lens scale/perspective, smooth clear passage, recovered background painting, absence of alpha/paint gaps, and visual ability to distinguish all six styles. Test the R4 path math on generic registered 16:9 layers while retaining the current registered-world projector, **without disturbing existing R4/R5 masters or accepted forest scenes**. No user-facing MP4 generated by this documentation edit.

---

# New-channel opening: cinematic drone flight through six illustrated worlds (owner direction, 2026-10-28)

## Current owner-approved creative direction

This document **supersedes the earlier intro's 0:00–0:07 flat opening, 0:00–0:15 rapid 1.5–3s/world montage, hard duration quotas and first-world-door setup**. The first frame of video #1 MUST instead immediately show a **continuous-feeling, visually impressive 2.5D camera flight through multiple distinct worlds with different illustrated styles**. The main character's plain-background 2D introduction comes **after** this cinematic opening. Keep the second controlled 2D-character + 2.5D scene showcase **subject to real animation feasibility/QA**, and keep the final "Wait. I didn't animate that" gag.

**Worlds agreed:** (1) Funny Minimalist, (2) Fantasy Castle/Dragon, (3) Forest Depth, (4) Shadow/Noir, (5) Retro/Adventure, (6) Dreamy Painted. All six are preliminary anchors and individually editable, not license to arbitrarily drop worlds. Visually distinct looks are desirable. The **same recurring main character** appears across them as a consistent *identity/silhouette* (small cameo, pose or movement), with the local world's art treatment applied to the character. Do not assume its final design or name is already locked.

**Timing is subordinate to shot quality**: ~15–20s is an exploratory opening target ONLY. No mandatory 1.5–3s per world, and no fixed 15/20-second upper ceiling. The flight may be shorter or longer as needed for convincing navigation, visual appreciation and high quality first impression. Keep intended total film around 1–2min if feasible, but duration can be reconsidered after camera/storyboard timing is approved rather than forcing a rushed flight. This is a **miniature coherent aerial journey**, not six arbitrary clips joined by cuts.

## Camera grammar: actual drone movement inside a 2.5D scene

The camera can move in **world X, Y and forward Z**, choosing an editorially motivated path:
- Move laterally around a rock/tree/castle spire to align with a real transparent or framed opening;
- rise or descend to avoid occluders or thread a narrow arch/window/gap;
- slow down to reveal and study a new style/world or approach a tricky gate; accelerate moderately across open clear space;
- continue forward through the actual gap, with near-field planes showing accurate perspective/parallax and alpha occlusion, and a prepared next illustrated world visible beyond;
- after passing the gate, gently re-center toward an establishing landmark rather than performing abrupt resets.

Use smooth deterministic multi-keyframe **XYZ** paths with per-segment easings, optional yaw/pitch/look-at and focal length only if physically coherent and explicitly implemented. **Do not confuse a camera moving XY while looking straight forward with full drone orientation/rotation; yaw/pitch are not currently proven capabilities.** At every time step project all cards and check gap clearance with the actual *field-of-view/frustum*, not just the camera-center coordinates. Avoid intersection with opaque cards, near-plane disappearance, flying through flat painted silhouettes, sudden scale explosions, revealing unpainted backsides or missing scenery, and clip-plane popping. A gap is passable through alpha silhouettes/portal geometry and the next world must genuinely be staged behind it. Flattened paintings contain no volumetric tunnel surfaces unless separately authored (entry/exit/edge cards).

A world transition may take place behind an intentional full-frame occluding piece (e.g. rock edge, dark doorway, thick cloud); use a motivated hidden cut if required by 2.5D limits, but **do not falsely claim one unbroken physical flight** across a jump. Art must be whole/reconstructed beyond currently visible areas. Camera opening shot needs a complete, matched first view and continuous inspected middle frames, not just attractive end-frame screenshots.

## Six-world directional storyboard and potential passes (proposal, not a rigid selected path)

| Sequence | Distinct art direction | Character anchor | Candidate X/Y/Z maneuver and **opening gap** | Editorial sensation |
| --- | --- | --- | --- | --- |
| 1. Funny Minimalist | Hand-drawn messy shapes, broad colors, thick wobbly outlines, sparse rocks, exaggeratedly derpy humor | Main character waves or freezes by the boulders | Start with some depth already apparent; slide sideways between **two large rocks** whose alpha silhouettes leave an actual opening, descend slightly and drift through | Surprise that a silly flat drawing has depth |
| 2. Fantasy | Fairytale/inked castle, distinct palette, red dragon silhouette and restrained magic glow | Same character tiny and terrified next to ruined castle | Rise toward **a broken arched castle window or gap between ruined towers**; bank-like curved translation only when camera-orientation implementation supports it | Scale, mystery, adventure |
| 3. Forest | Soft illustrated hills, trees, foliage and multiple depth cards | Character peeks from behind a tree/rock, partly occluded | Follow a curved **S-path between tree trunks**, dip under a high branch with genuine tree-over-ground overlap, then approach a gap past hills | Most convincing close-range parallax and 2D/2.5D blend |
| 4. Shadow / Noir | Near-black silhouettes, charcoal greys, isolated white/glowing eyes | Character recognizable in silhouette | Thread a **narrow lit doorway / corridor between shadow masses** by adjusting XY slowly, almost silent | Tension and curiosity |
| 5. Retro / Adventure | Pixel-inspired blocky flat colors, geometric platforms/ruins; can use pixels stylistically without assuming 3D geometry | Simplified recognizable pixel-like host pose | Side-step a column and rise through **a broken stone arch/ruined gateway**, with strong angular near-field parallax | Game-like wonder |
| 6. Dreamy Painted | Watercolor-like soft moonlit cloud layers, gentle colors, surreal sky | Character floating or sitting on moon-shaped layer | Float through **a ring/opening in clouds or crescent-moon framing**, then transition via light/white-paper reveal into the plain 2D host stage | Quiet, beautiful contrast before comedic cut |

These are **candidate environments/gaps**, not approved exact geometries. We must first author actual silhouette/gap positions and entrance/exit frames; if a proposed hole is a solid card or too tight for the view frustum, revise scene art or the path rather than fake passage. No rapid style cycling purely to hit a clip count. Ensure the foreground/outgoing world remains visible long enough for viewer to recognize style before the next one.

**Transition rule:** no disconnected background teleporting by default. Maintain camera motion continuity and subject/eye-line where feasible; intentionally motivated hidden cut acceptable when registered geometry makes pure continuity impossible. Track each transition's gap boundary, camera keyframes, art layers, occlusion, and reveal into prepared next world.

## Rest of the intro: updated video structure (not a fixed clock)

1. **OPENING FIRST**: Six-world multi-axis drone-style style tunnel, uninterrupted-feeling where geometry allows, music and controlled SFX; no initial flat character hello. First impression quality takes precedence over a target 15–20s; likely no exposition during the aerial hook.
2. **HARD COMEDIC CONTRAST**: Smash cut to **plain, almost empty 2D background**, main host character faces camera, awkward wave and a short self-aware "this is my first video" introduction. Dialogue and pose timing reauthored to follow (not precede) the spectacle.
3. **CHANNEL PROMISE**: Friendly, concise personality intro; simple deliberate low-frame 2D body/eye/mouth animation. Focus on the kind of funny original stories and worlds to come without becoming a technical tutorial.
4. **CONTROLLED SECOND SHOWCASE**: Optional character enters/interacts with one multiplane environment (e.g. rock hides legs, walks behind tree, waves from farther Z) with actual integrated character motion. Evaluate how good it looks before committing to detailed choreography. If insufficient, simplify the action; **do not report integrated animation already solved**.
5. **ENDING**: Keep the agreed final welcome and background-being-alive gag: something behind the main character moves/blinks unprompted; host turns and says **"Wait. I didn't animate that."** Snap cut. Preserve the story bank for uploads after the intro.

Old draft lines such as "Okay. This is my first animation. And I think my background is moving" may be reused or rewritten **after** the new flight; they are no longer spoken at 0:00. Do not manufacture a complete timed voiceover until the opening flight is blocked and timed with real visual quality.

## Implementation reality check: reuse before new code

**Already evidenced**:
- Current active feature branch has the reusable scene composer `media-worker/app/multiplane_scene_config.py`, with complete PNG/SVG cards, fixed world XYZ sizing, real alpha occlusion and reproducible saved scene configurations.
- The Windows forest V8 camera-only 12s 15fps/960×540 +Z proof was actually rendered and SHA/frames verified; it does NOT prove six connected worlds, smooth curved multi-keyframe navigation, tight-gap passage, yaw/pitch or an animated subject.
- The current `_camera_flight_at` linearly interpolates **one start-to-end XYZ vector with smoothstep**, not an arbitrary series of waypoints. The camera endpoint validator forces start [0,0,0], an end past `mountains` Z38, bounded XY and max 288 frames/preview at 8–24fps and <=720p. The fixed facing direction is inherited from the current camera/projector; there is no verified free orientation. A one-time **general** extension is needed for multiple keyed XYZ waypoints, authored transition gates, variable timing/speed, arbitrary story scenes and eventually 1080p/longer output. Do not add per-world camera routes.
- Previous original SVG articulated-acting demonstrations exist separately, but **generic multiplane moving character + camera timeline is not currently proven**. The derpy wizard/dragon 13-card source still had art-isolation defects in the recorded a1–a4 iterations; reused art must pass source transparency and background completion QA before near-field flythrough.

## Quality-driven execution milestones (when implementation is authorized)

**A — Lock world art and gaps:** choose/review six complete 16:9 opening/exit scenic compositions and one consistent mascot design/pose per style, keeping illustrations sparse and intentional. Each scene gets source SHA, full reconstructed concealed art, world pose/size/depth, front and back occlusion order and deliberate *physical* visual aperture. Owner reviews full still and gap framing, especially camera zero, before any multi-world motion.

**B — Solve actual drone trajectory:** per-world start/exit camera XYZ, multiple control points, tangent continuity, easing, FOV, optional orientation with capability test, projected gap margins and story focus. Produce a camera path overlay or manifest and actual keyframe images on the **Windows worker**.

**C — One realistic flight proof:** render a **single short connected 2-world or 1-world/multiple-gap path** on owner's Windows worker (not assistant sandbox) that physically passes a narrow opening at a deliberate speed with near-plane parallax, no clipping/disappearing planes. Validate decoded consecutive frames, real original source hashes, exact sample intervals and visual user review.

**D — Build six-world hero sequence:** do not choose per-world duration until inspecting actual flight footage. Reuse the shared generic camera/timeline and complete artworks; test the transitions between worlds, no overlong dull drift or rushed style jump. Independently verify full Windows artifact and approved visuals.

**E — Flat 2D host + later controlled proof + ending:** return to minimalist 2D animation and writing, test simple acting in a real world only where quality is good, finish audio/music and edit final ~1–2min intro; inspect full rendered film. All MP4 encoding and user delivery on Windows media worker only, with immutable `generated/videos` path, independent hashes/FFprobe/sample QA. No new-channel creation, upload or publishing authorized.

**Status at doc write:** Creative direction agreed; exact assets, mascot, gate geometries, camera path, final intro duration and integrated render are **NOT** complete or user-approved. No new video rendered in this documentation task.

## Precedents / source-of-truth

- `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, `docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md`
- `docs/ORIGINAL_ANIMATION_CHANNEL_FIRST_VIDEO_INTRO_2026-10-28.md` (old timing and intro-first structure superseded here)
- `docs/ORIGINAL_MULTIPLANE_ANIMATED_STORY_IDEAS_AND_HYBRID_MOTION_2026-10-28.md` (eight future stories preserved)
- `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md`, `docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md`
- `media-worker/app/multiplane_scene_config.py`
- `docs/short-production-runs/2026-10-28-forest-v8-compact-depth-slower-flight.md`
- `docs/short-production-runs/2026-10-28-derpy-wizard-dragon-reference-multiplane.md`
