# Hallway thriller G3 — Google Flow one-blink animation script (first video POC)

**2026-10-19.** User explicitly requested "give the script to animate these images" after six image-generation outputs were made in this ChatGPT conversation. This is the **first short video POC** of provisional "Every Time He Blinked, Another Door Appeared"; no full film script has been user-approved. Source of truth for 2D style remains [the cross-film 2D baseline](2026-10-19-google-flow-clean-slate-cinematic-2d-baseline.md) and actual user-approved middle Flow still with **exactly two small ivory eyes, no eyebrows/mouth**, plus last assistant's six new 2D images. **No Veo clip has been generated or paid for in this conversation.**

## Actual generated image index (ChatGPT conversation)
Six new original 9:16 2D assets from preceding assistant image-generation tool result, **not yet verified uploaded into Google Flow**:

| ID | Conversation asset filename | Role |
|---|---|---|
| IMG-1 | \`rim_lit_hoodie_character.png\` | Isolated NO-BROW/NO-MOUTH coral hoodie character identity reference |
| IMG-2 | \`cinematic_midnight_hotel_corridor.png\` | Normal empty apartment/hotel hall geometry, no anomaly |
| IMG-3 | \`mysterious_cyan_doorway_at_hall_s_end.png\` | Same empty corridor with cyan extra door |
| IMG-4 | \`cautious_figure_in_a_moody_hallway.png\` | **First frame**: hero inside corridor, ivory eyes OPEN, no cyan end door |
| IMG-5 | \`blinking_in_the_midnight_corridor.png\` | **Middle blink reference**: hero eye marks CLOSED, no cyan end door; the Flow two-frame mode does NOT accept this as a third/middle input |
| IMG-6 | \`cyan_doorway_at_corridor_s_end.png\` | **Last frame**: hero eyes OPEN, same corridor, cyan end door now present |

Use IMG-4 and IMG-6 as uploaded **start+end** frames in Google Flow. IMG-5 is for manual visual comparison or fallback edit only. The isolated actor and empty corridor remain longer-term cast/set references but should not be stacked as extra ingredients onto a first/last frame generation without a supported combination.

## Google Flow setup (official docs checked same day)
- Flow project from user's Google AI Pro account; **Video > Frames**, set FIRST \`cautious_figure_in_a_moody_hallway.png\` / LAST \`cyan_doorway_at_corridor_s_end.png\`. Aspect **9:16 portrait**. **ONE output**, **Veo 3.1 Lite**, **6 seconds**, return silent if user has that project setting. The official support page confirms Lite first-and-last-frame 4/6/8s. Help: https://support.google.com/flow/answer/16353334 and https://support.google.com/flow/answer/16352836 .
- Estimated baseline **10 Flow credits per generated video** for non-Ultra, independent of length; confirm in prompt Settings first: https://support.google.com/flow/answer/16526234 . Account plan, charged credits, model options and video success must be confirmed by user; this document is NOT a real generation result.
- Do not try to supply IMG-5 as a third keyframe slot; Google Flow Frames mode documents **start and last**, not start + middle + last. Mid-blink is a motion instruction. If separate clips are needed, reuse IMG-5 as an ending/starting frame between two generations and join at the closed-eyes moment.

## One 6-second beat sheet
- **00:00–00:01.8**: fixed camera, stationary cautious hero on LEFT, normal corridor with no cyan door; faint breath and head inclination only.
- **00:01.8–00:02.1**: exactly ONE fast blink, tiny ivory ovals close to two thin eye marks, no brow or mouth, body still.
- **00:02.1–00:02.3**: while eyes are CLOSED, a single normal rectangular door with cool cyan edge appears instantly at the far hallway wall. Do not morph/animate it growing, sliding, rotation, portal opening, magical particles or existing door transformation.
- **00:02.3–00:04.2**: eyes reopen, realize the new end door exists; very small leaning movement, hold visual surprise.
- **00:04.2–00:06.0**: cautious slight one-hand lift, gaze stays fixed on cyan door, door CLOSED; end matches LAST image faithfully.

## Copy/paste **Veo 3.1 Lite Frames** prompt

Create a 6-second vertical cinematic psychological-thriller animation using the supplied FIRST and LAST reference frames.

CRITICAL VISUAL STYLE: Preserve the exact premium FLAT 2D cutout animation style of the reference images throughout the entire clip. The character has simple clean 2D shapes: circular charcoal-black head, exactly two small ivory oval eyes, NO eyebrows, NO mouth, muted coral-orange hoodie with dark-plum hood lining, slim charcoal trousers, thin articulated limbs and small simple black hands. The apartment hallway is formed by purple-indigo geometric architecture, warm amber wall lamps, dark-blue tiled floor, angular cast shadows and subtle cyan atmospheric lights. Keep illustrated clean shape edges, not 3D models, textured CGI, photoreal objects or realistic fabric.

CAMERA: ONE continuous LOCKED-OFF shot, no camera movement or angle changes, no reframing, no cuts or zoom. Preserve exact landscape perspective inside the vertical 9:16 image, actor proportions, door positions, lamp placement, tile patterns, wall colors, floor shadows, and overall scene geometry.

ACTION 0–1.8s: The original character stands LEFT foreground and stares cautiously toward the EMPTY far end of the ordinary hallway. Both small ivory eyes are OPEN. One quiet breath and tiny head tilt; arms/hands almost motionless. The special cyan door is completely ABSENT.

ACTION 1.8–2.1s: The character blinks once, quickly and naturally. BOTH tiny ivory oval eyes CLOSE simultaneously into two minimal little eye-line shapes, with no eyebrows, mouth or extra facial features. Head, body and camera remain stable.

ACTION 2.1–2.3s: During the split-second closed-eye interval, exactly ONE extra simple rectangular apartment door appears INSTANTLY at the far end, matching the supplied LAST frame. The door itself does NOT fly in, open, slide, grow or transform from an existing door. A restrained cyan-blue outline appears and a tiny amount of cyan light falls on nearby floor tiles. Other doors and lights stay perfectly fixed.

ACTION 2.3–4.2s: Both ivory eyes reopen to see the impossible extra door. Character FREEZES for an instant in disbelief, then tilts head very slightly and leans a few centimeters forward. No eyebrows or mouth needed; curiosity/fear are conveyed by eye direction and pose. The cyan door remains CLOSED.

ACTION 4.2–6.0s: The character cautiously raises ONE hand a small amount while staring at the newly appeared door. Hold this eerie pose. Warm amber lamps remain stable. Cyan halo is soft and restrained, not a fantasy portal. The LAST frame must match the supplied last reference composition.

MOTION: Clean professional 2D cutout puppet animation: tiny eye-shape substitution, restrained independent head/arm hinge movement, intentional held poses and very limited composited graphic glow; no 3D deformation, no camera flight, no morphing actors, no environment collapse.

STRICT: NO eyebrows, NO mouth, NO text/subtitles/title/logo/brand, NO additional people, NO extra limbs or new outfit, NO fake monsters, NO glowing eyes, NO doorway opening, NO magic particles, NO cinematic camera movements or cuts, NO generated speech/music. The cyan door appears ONLY after the eyes close; not visible during the initial shot.

## QA pass/fail
PASS only when first ~1.8 seconds have normal hall, blink is clearly visible, anomalous door appears when closed, actor face remains **two eye ovals only**, left foreground hero and all corridor vanishing lines remain coherent, cyan end door still closed in last frame, and 2D character does not become a CGI model. FAIL if door pre-exists in first second, other doors turn into cyan, eye acts become cartoon brows/mouth, face/limbs morph, or image pans to mask the effect. At full-size review inspect exact moment of appearing and one frame before/after.

## Failure recovery (do not waste batch credits)
If Flow causes a gradual door morph or cannot reliably time blink, split into:
1. **Take A** \`cautious_figure_in_a_moody_hallway.png\` → \`blinking_in_the_midnight_corridor.png\` (Frames 4 seconds): subtle unease, end with eyes closed, hall remains normal. Trim to ~2s.
2. **Take B** \`blinking_in_the_midnight_corridor.png\` → \`cyan_doorway_at_corridor_s_end.png\` (Frames 4 seconds): cyan end door is already present as eyes reopen, hold and tiny hand lift. Use a frame-accurate hard cut from A to B on eye closure, optional very short luminance flash at black eye-shape moment. This explicitly **composites** the impossible door event as a cut instead of prompting Veo to morph physical hallway geometry.
The fallback may use **two Lite generations ~20 credits** before rerolls. Don't produce both unless the first ONE-clip test fails.

**Next checkpoint:** user downloads/shares the actual 6s Flow clip; assistant reviews entire clip for retained premium 2D shapes, blink timing, frame identity and door effect. Only after successful POC create rest of film screenplay/cast/scene keyframes. Google Flow India platform watermarks and terms can apply independently from no-generated-text prompt; do not promise suppression/removal.
