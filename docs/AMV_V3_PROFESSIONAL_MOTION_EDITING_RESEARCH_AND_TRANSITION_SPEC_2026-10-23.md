# AMV V3 professional motion editing — online research and reaction-shot animation contract (2026-10-23)

**Owner request:** Research real community AMV editing practices and enumerate the animations, estimated parameter ranges and prevalence for a tasteful professional, non-flashy AMV. Reaction shots must **not simply appear as hard overlaid cuts**. V3 must animate camera movement **within** shots AND coordinated incoming/outgoing transitions **between** shots. Owner still wants VIDEO-ONLY experiment first, captions excluded. This is a **research/specification checkpoint**, not yet code or a new Windows render; preserve approved AMV V2, already generated V3 r1/r2/r3 MP4s.

## Project state / history-first contract

- Owning repo `yatharthkatyayan/content-intelligence-platform`; active branch `feature/engagement-bait-cross-episode-render` (default `main` may be stale). Consulted current AGENTS and bootstrap, current `docs/AMV_V3_CREATIVE_STYLE_AND_SOURCE88_H01_PILOT_PLAN.md`, `docs/AMV_CINEMATIC_CAMERA_AND_MONTAGE_RENDERER_V2.md`, `docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md`, source `media-worker/app/amv_v3_camera.py`, `media-worker/app/main.py`, previous real Windows r3 test.
- Previous owner-provided Yuta and Ozawa references were both decoded end-to-end and their visual-change counts plus specific candidate effects were recorded in `docs/reference-video-reviews/2026-10-23-yuta-vs-amvv3-source88-h01-frame-by-frame-gap-audit.md` and `docs/reference-video-reviews/2026-10-23-ozawa-reference-video-motion-only-second-by-second.md`. These user references have **NO AUDIO**. A detector count includes source/native motion and effects; not proof of editor-added transitions or audience retention.
- Actual r3 camera-only Windows output completed under #6725, independently inspected #6726–#6729: `generated/videos/source88-jjk-s02e03-highlight-01-amvv3-camera-only-eased-motion-r3-experiment.mp4`, 1080x1080, 43.167s, 24000/1001fps, complete SHA256 `00bda87688ea62be11689d0d88464d8c28faa6f858becd0cb41bf9370b7e49c8`, 2,015 AAC packets with zero gaps/overlaps. The owner still considers the *edit style* lacking.
- Exact code defect: `main.py::_source_reaction_video_graph()` and `main.py::_source_v3_multiple_reaction_graph()` use an instantly enabled `overlay=...:enable='between(t,start,end)'` for VIDEO reaction substitutes. At start/end, the entire incoming image changes instantaneously. No linked transition handles, dual-shot movement/blur/alpha or outgoing → incoming velocity. The existing `amv_v3_camera.py` has static-to-static C1-eased pan/zoom within ONE source shot (2–8 keyframes, >0.45s segment, up to 1.09×), not a professional AMV reaction transition. **Do not conflate gentle scene push-ins with animation across scene changes**.
- Other existing source features to reuse: `scene.visual.source` per-video provenance/cache; `sourceDialogueWordsBySource`; immutable original actor dub from audio input zero in PLAY_SOURCE and reactions (1x); root `PREMIUM_SDR_BOLD` grade; already tested square `COVER_CROP`; optional original-source visual-only cutaways. Preserve signed source identity and bounds, no invented camera tracking.

## External evidence actually consulted, and limitations

These are *online described tutorial curricula, community observations, vendor references and FFmpeg filter documentation*. They demonstrate motion techniques but **have not been decoded frame-by-frame as a representative independent set of complete online AMV masters**. Precise timing/intensity ranges and frequency budgets BELOW are **author-proposed initial V3 clean-style experimental defaults**, not empirical population statistics or measured claims about any particular editor.

1. Wizzy Tutorials, [How to Make Better AMVs (2026): The Ultimate Editing Guide](https://www.youtube.com/watch?v=N_Dwe1hqnAE), published 2026-07-03, chapters 01:58 clip selection/time remapping, **03:55 graphs/transitions**, **07:16 shakes/turbs**, **10:25 effects/animation**, **12:34 compositing/lighting**, **16:26 color.** Web evidence: `https://zolotube.com/watch?v=N_Dwe1hqnAE`.
2. Noelle Tutorials, [Say Goodbye to Stiff Edits on Alight Motion](https://www.youtube.com/watch?v=BFy1SvNIr24), 2025-11-26, keyframes, eased IN/OUT, linked null layer, smooth transitions across clips: `https://zolotube.com/watch?v=BFy1SvNIr24`.
3. Reggie Tutorials, [How to Make Smooth Shakes & Transitions](https://www.youtube.com/watch?v=0_-aoGmd7Ec), 2026-08-20. Creator emphasizes next transition's flow depends on preceding shot/shake: `https://zolotube.com/watch?v=0_-aoGmd7Ec`.
4. Noelle creator's publicly indexed `MASTER SMOOTH TRANSITIONS`, `SMOOTH FAKE ZOOM`, `EYE TRANSITION`, `POSITION SHAKES` lessons (`https://zolotube.com/channel?id=UCxXFH5nJmB9LhIHEZ0b_U_g`) confirm broad vocabulary.
5. [Alight Motion Help: Motion Blur](https://support.alightmotion.com/hc/en-us/articles/10537118778129-Motion-Blur): native keyframed transform-based blur; **Tune default 1.0**, scale/position/angle driven; easing reduces abrupt blurred motion, not a filter to blindly apply to anime's intrinsic movements.
6. [Adobe After Effects: ease speed/keyframes](https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/speed-between-keyframes/speed.html): Easy Ease keyframe speed=0, influence 33.33%, manually editable speed graph; V3 renderer needs coordinated outgoing/incoming motion curves, not separately easing to 0 at a hard cut where motion should continue.
7. [Adobe After Effects: motion blur](https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/assorted-animation-tools/assorted-animation-tools.html): animated layers look stroboscopic without shutter blur; shutter angle affects integration time, 90° corresponds to 1/96s at 24fps; original in-layer motion is not automatically blurred with keyframe-layer blur.
8. [EditFixer anime motion-cut tutorial](https://editfixer.com/2026/07/23/how-to-make-anime-style-motion-cut-transitions-in-capcut/), 2026-07-23: outgoing zoom/slide, blur, incoming zoom recovery, flashes/shake/mask wipe, often illustrated with **150–200% zoom over ~0.5s**. **That is an aggressive tutorial effect, NOT our restrained AML default**; we should deliberately start around 1.04–1.12× and only deviate when necessary.
9. [FFmpeg xfade implementation](https://www.ffmpeg.org/doxygen/trunk/vf__xfade_8c.html) supports `slideleft`, `slideright`, `wipe`, `smoothleft`, `dissolve`, `hblur`, `zoomin`, `cover`, `reveal`, and custom expressions. This establishes *available building blocks*, not complete professional optical-flow motion matching.
10. [Reddit AMV After Effects tutorial series](https://www.reddit.com/r/amv/comments/etq2ag): smooth scale/zoom-out, diagonal rotation, smoke, bumpy camera, skew, 3D, smooth slides, corridor zoom, etc. [Reddit 2026 Animeedits beginner feedback](https://www.reddit.com/r/Animeedits/comments/1vsz9re/started_editing_any_advice/) recommends motion graphs, edge shakes, motion blur, and matching beats. [Reddit VideoEditing transitions](https://www.reddit.com/r/VideoEditing/comments/quiq6x) documents object-obscured cuts, camera whip, masking and smooth zoom. These are individual comments, not survey data.

## 1. Full professional anime video motion vocabulary, with PROPOSED AML V3 settings

All ranges are *proposal values* for new caption-free tests at ~24fps (4 frames=167ms; 6 frames=250ms; 8 frames=333ms); ranges are contextual, not global limits or measurements from uploaded Yuta/Ozawa videos. "Rate" column is **suggested use per normal ~45s short** with action/dialogue differences.

| Feature | Mechanism and editor motivation | Proposed visual parameters at 1080 square / 24fps | Suggested 45s usage |
| --- | --- | --- | --- |
| **NATIVE HOLD** | Let face, lips, gesture or attack animate naturally; hold eyeline | 0.5–2.5s usual, longer if emotional | Many; deliberate source-animated holds |
| **SLOW PUSH-IN** | Camera approaches face/reaction; attentive expression | scale 1.00→1.03–1.08 over 0.55–2.0s; eased | 3–6 instances |
| **SLOW PULL-BACK** | Camera reveals environment/reaction context | 1.05–1.09→1.00–1.02 over 0.55–1.8s | 2–4 |
| **HORIZONTAL/DIAGONAL PAN** | Follow subject position / eye line; not swipe | 2–8% composition width over 0.45–1.5s, gently eased | 2–5 |
| **VERTICAL PAN / TILT** | Reveal scale, weapon, eyes, full actor body | 2–7% height over 0.5–1.5s | 0–3 |
| **FOCUS-PRESERVING MATCH CUT** | Align same subject eyes/scale between real shots; coordinated outgoing+incoming keyframes | matched face centers within ~4% of frame, scale difference <~8%, optional 2–4f blend | 2–5 |
| **ZOOM BRIDGE / CRASH ZOOM** | Outgoing push accelerates into incoming shot which starts zoomed and eases outward | 1.00→1.06–1.13→1.00 over total 0.25–0.50s, overlap/cut 4–8f | 2–4 |
| **DIRECTIONAL SLIDE / CAMERA SWIPE** | A exits to left as B enters from right on SAME directional path, no abrupt overlay | image displacement 15–70% frame; 5–10 frames ~0.21–0.42s, accel/decel + blur, overscan/no black sides | 1–3 |
| **WHIP PAN** | Lens-like fast lateral motion, image smears, incoming continues same direction | ~60–100% frame travel over 4–7f, 0.17–0.29s; blur near maximum only in middle | 0–2, expressive/action |
| **MASK / FOREGROUND OBJECT WIPE** | Sword/person/pillar hair or body silhouette hides transition | 5–12 frames ~0.21–0.50s, feather/rotoscope mask; matte follows actual object edge | 0–2, source-supported only |
| **PARALLAX / 2.5D SEPARATION** | Cut out person from background; move layers with slight depth difference | front/bg displacement difference ~1–4% width; ~0.6–1.6s; modest 1.02–1.05× | 0–2, expensive/approval |
| **MICRO ROTATION / CAM TILT** | Angle shifts slightly during reaction zoom/slide | ±0.25–0.9° over ~0.25–0.65s, stabilizes before next normal actor line | 0–2 |
| **SUBJECT TRACKING** | Keep eyes/body/weapon in safe crop while camera moves | camera anchor interpolated shot-by-shot, max displacement chosen by visual review; never indiscriminate follow jitter | when faces move |
| **DEPTH/FOCUS BLUR** | Brief soft focus defocus/refocus / attention shift between faces | 3–7 frames ~0.13–0.29s, modest blur then sharp on incoming | 0–2 |
| **SOFT DISSOLVE / GHOST** | Emotional timeline switch, memory, strong character relationship | 5–10 frames ~0.21–0.42s; brief outgoing afterimage alpha ~10–25% for 2–4f | 0–2 |
| **LUMA/DARK WASH TRANSITION** | Dark/pale matching backgrounds hide transition and control luminance | 4–8 frames ~0.17–0.33s; preserve legibility of face and normal exposure | 0–2 |
| **LIGHT FLASH HIT** | Emphasize attack/technique, not dialogue switch | 1–2 frames ~0.04–0.08s only if safe, controlled opacity/exposure; **avoid rapid strobing** | 0–2 |
| **IMPACT MICRO SHAKE** | Sells actual weapon hit/landed attack, not random dialogue emphasis | ~2–7px at 1080 and ±0.3–0.8° with smooth decay over 3–6f ~0.13–0.25s, no sustained jitter | 0–3 impacts |
| **SHORT ECHO / AFTERIMAGE** | Fading trail behind rapid character move/transition | last 2–5 frames at ~8–18% opacity, no constant echo duplicate faces | 0–2 |
| **MOTION BLUR (TRANSFORM-BASED)** | Make camera translation/zoom look continuous instead of discrete jumps | shutter equivalent ~90–180° in normal moves; ~180–270° briefly for a whip; render 6–12 temporal samples if needed. No blanket blur across already animated anime | on fast artificial transforms |
| **SMALL OVERSHOOT / SETTLE** | Natural momentum at landing instead of abrupt halt | ~1–2% position/scale overshoot after fast bridge, settles within 2–4f; C1/C2 ease | only some fast links |
| **SUBTLE DISTORTION / CHROMATIC SEPARATION** | Added velocity cue at stronger impacts | ~1–3 pixel channel separation over 2–4f; weak/tasteful, never constant | 0–2 |
| **SPEED RAMP / OPTICAL FLOW** | Temporarily stretches source action to hit impact / beat | currently **defer for original-dub PLAY_SOURCE**; would desync native audio and create morphing at anime cuts; safe only visual-only non-speaking source beats | zero in current pilot |
| **CIRCULAR / DIAGONAL WIPES, SKEW, 3D CUBE, CORRIDOR ZOOM** | Specialty music-visualizer/flashy AMV transition styles | technically possible but too stylized for current dialogue/engagement default; special rare trials only | zero by default |
| **LOCALIZED VFX / GLOW / LIGHT LEAK** | Accent original cursed-energy power, emotion; not blanket anime grade | local transient highlight, mild bloom only near existing bright technique; enforce shadow/skin preservation | 0–2 |

The catalog deliberately includes advanced or rare AMV effects without recommending all of them for one edit. Strong default library = **HOLD, PUSH/PULL, PAN, MATCH/MOTION CUT, ZOOM BRIDGE, SLIDE, MASK WIPE, SUBTLE BLUR, RARE IMPACT SHAKE/FLASH**.

## 2. The MISSING reaction transition contract — exact sample time curve

**Current broken pattern**: Gojo has native moving video and speech → instant full-frame overlay of another Toji/reaction clip at time T, with hard visual discontinuity → instant removal of overlay at T+duration. Both corners are hard edges despite any smooth center camera zoom; that feels "pasted" not "edited."

**Clean reaction entrance/exit prototype at 24fps:** total camera *transition envelope* ~0.42s (10 frames) around one reaction, original actor/audio spine NEVER split.

| Relative event clock | outgoing camera A | incoming reaction B | compositing |
| --- | --- | --- | --- |
| **−0.17…−0.08s** | push 1.00→1.045×, move lens ~4–7% toward eye/action; accelerate smoothly | preload B with matched face position/scale, not yet visible | A only |
| **−0.08…+0.13s** | shift/slide out along SAME direction toward crop edge, increase motion blur | B starts ~1.07–1.10× and enters from matching direction, masked/blended during 5 frames | 4–7f spatial/blur overlap, NEVER hard-enable a flat full-frame rectangle |
| **+0.13…+0.25s** | hidden | B decelerates to 1.02–1.04× (or 1× if source acting), motion blur drops quickly | B only |
| **reaction hold 0.5–1.3s** | main actor audio continues unchanged in background | B shows expression naturally; minimal internal movement | B |
| **reaction exit 0.16–0.35s** | A is restored from its continuous underlying timeline using a complementary inverse camera move | B pulls back or swipes away along coherent matched direction | explicit OUT + IN, not sudden overlay removal |

**Core engineering contract:** reaction insert becomes a TWO-SHOT `ReactionTransition` data object with `entry` and `exit` (preset / source handles / duration frames / motion direction / zoom, linked easing curve / subject anchor / blur / optional foreground mask / original audio owner). Parent-camera coordinate system must be shared across outgoing/incoming source images; stop/start boundary velocity and subject center should be matched within tolerances, **not forced to 0 at the hard boundary**. Source trim handles must include outgoing and incoming **video-only** frames to cover the overlap; audio is always the unmodified original episode dialog source at time T.

**Compositing must use both images at overlapping presentation timestamps**, pre-trimmed and normalized to same canvas/FPS/SAR/color space/timebase. Candidate strategies: FFmpeg `xfade` with standard `slideleft/smoothleft/hblur/zoomin/dissolve` where source clips allow valid handles, or custom FFmpeg overlay/matte alpha with two animation paths for precise source-audio preservation and masks. `xfade` alone is not sufficient for subject-aware push/pull and stable face anchors. Reaction exit must also be animated back to source audio-spine video. Keep watermark/source grade once on combined result.

## 3. Proposed 45s reaction editing budget — NON-empirical defaults

A 45-second human-paced dialogue/action Short **should not** be filled with an effect every second just to claim "professional." As a first controlled reference-style A/B, use **~8–14 purposeful reaction/camera transitions** only where story/source supports (the exact count is NOT an online measured average). Illustrative set of 12 meaningful boundaries:
- 4 **subject/eye-matched soft motion cuts** (some may still use an invisible brief cut, not an unmotivated harsh jump).
- 3 **zoom bridges** linking close/reaction details.
- 2 **lateral slides/whip-like but restrained linked movements**.
- 1 **source-object/mask reveal** only if a natural foreground occluder exists.
- 1 **emotionally justified dissolve** or subtle dark-light wipe.
- 1 **hard cut retained** for an actual impact/narrative punch — not every hard cut is inferior or must be disguised.

Across all scene *screen time*: roughly **40–60%** can remain native-source shot holds/acting with no added camera interpolation; **20–35%** slow push/pull/pan on otherwise passive source, **10–25%** transition envelopes plus short reaction inserts. These fractions are overlapping classifications, not formal style survey measurements.

For action-specific dialogue clips, use original source attack choreography, avoid animated slide that moves the audience away from sword strike, preserve damage/destruction and the reaction after the event. For comedy/drama like Ozawa, use reaction closeups, match-cut eyelines, soft zoom and a motivated comic beat, not shakes.

## 4. First motion-focused A/B storyboard (not rendered in this research checkpoint)

Use same **sourceContentId 88 E03 H01** source and preserved r3 original native audio spine; keep all captions hidden (`AMV_V3_CAMERA_ONLY`), no music, source original 1x, small AML top-right brand. Select TWO clear reaction boundaries from known scene3: actual resulting output at ~20.9–21.64s eye insert and ~25.18–25.93s wide reaction insert (approximate; confirm true source local/display clocks). Proposed A/B 3 variants within 8–12s *source-true* context:
- **A current baseline**: r3 hard overlay of Gojo-eye and wide reaction.
- **B `SOFT_ZOOM_BRIDGE`**: A 1×→1.07× over 4f, B enters 1.09×→1.01× over 6f, 4–6f directional motion-blurred overlap, no external music/flash and intact audio.
- **C `DIRECTIONAL_SLIDE`**: A moves left over 6–8f, B enters from right and eases over 6–8f, blur only during fast travel, face centers matched to source geometry, 0.27–0.36s total; exit similarly smooth.
- **D optional `MASK_REVEAL`** if there is a real sword/shoulder/torii occluder in the source; don't fake character cutouts blindly.
- At 24fps test 4/6/8/10f transition durations and blur shutter 0/90/180 to visibly compare. Choose the smallest clean case without face teleport, black edges, ghost double faces or dialogue disturbance. Emit **three 10–12s Windows review MP4s** with distinct filenames only after implementation and explicit continued user instruction. Do not overwrite r3.
- Then the Creative Director must choose `ReactionTransition` type from source shot direction/subject, not randomly rotate through presets. Java/render worker validates effect+frame bounds, source provenance, exact duration and AV synchronization.

## 5. Acceptance and measurement QA to avoid CHOPPY amateur transitions

Compute at source/resolution/frame-level, not subjective label-only:
- All output frames full 1080×1080, correct 1:1 SAR, expected CFR **24000/1001 or exact configured original match**, no artificial FPS changes. No black exposed borders, no repeated unintended frame at transition.
- Check outgoing+incoming person/eye focal-center **jump <=3–5% frame width (~32–54 pixels at 1080)** on meaningful match cuts; slides intentionally cross scene, so use direction and continuity rather than this literal jump bound.
- Typical mild camera per-frame scale delta <=~**1–1.5 percentage points** under 24fps; bigger allowed for designed >4f transition with motion blur. End-of-transition camera velocity approaches zero smoothly or matches entering shot velocity; no one-frame `overlay enable` full-image swap with no blur.
- Motion blur only during artificially moving camera, with equivalent **90–180° shutter normal** and occasional **180–270° for fast whip**, ~6–12 temporal subframe samples (initial quality experiment; tune worker performance). Ensure not blurring native dialogue/punch animation needlessly.
- **Native video SFX/dialogue A/V 1×**, zero AAC packet gaps/overlaps. When visuals are sourced from a different episode or shot, original audio authority stays with the scene's selected native source; forbid speech cuts and wrong displayed actor context.
- Visual QA side-by-side every **frame** around transition entrance, midpoint, exit; watch normal-speed and 0.25× inspection to catch pop, snap, hanging mid-frames, ghosting, blurry face, background jump, cropping hair/eyes.
- Avoid 1–3frame stroboscopic flashes or fast hue oscillation repeated in clusters, especially accessibility/photosensitivity concerns. Clean professional style uses flash sparingly.
- Separate native-anime motion from rendered effect delta by inspecting exact source spans, when available. V3's benchmark two user references have no audio; no measured online retention outcomes are claimed.
- No universal effect-duration rule: 24fps = 41.7ms per frame; 30fps = 33.3ms per frame. Always author effect lengths as integer frame counts first, derive seconds from output rational FPS.

## Decision
**V3 direction formally corrected:** The main missing professional motion vocabulary is **TWO-SIDED CONTINUOUS REACTION TRANSITIONS** with optional masking, motion blur, graph/easing and subject focus, not merely additional single-shot pan/zoom. Fully animated transitions should be moderate and story-led; preserving original native animation, dialogue, reaction expression and payoff remains highest priority. Captions OFF until owner reauthorizes them. Existing V2 and r3 outputs remain immutable; no new render generated by this research turn.
