> **CREATIVE RESET — HISTORICAL DOCUMENT ONLY (2026-10-19):** This Film01-specific Google Flow plan and its NOX/3D styling are no longer the active production specification. User requested a **fresh Google Flow start** with the premium **flat 2D cutout/shape visual reference** as a future cross-film baseline. Prior images, shots, prompts and story are archived/optional, not auto-selected. Consult [clean-slate 2D Flow baseline](2026-10-19-google-flow-clean-slate-cinematic-2d-baseline.md) before generating any new image or video. The document below is retained for provenance and reusable technical workflow knowledge, not for verbatim current prompting.

> **CURRENT 2D STYLE CORRECTION (2026-10-19):** Google's product/UI steps below remain useful, but any character/image prompts describing sculpted 3D/CGI anatomical/hyperreal cloth are superseded. This user now requires polished **2D shape-based character motion with layered graphic environment lighting** matching general qualities of reuploaded high-IQ What-If video. Do NOT upload old photoreal-3D-looking character sheet as the final artistic identity; make new original 2D actor reference and room composition first. Treat every image/video prompt link to earlier pack as an action/timing scaffold requiring 2D style rewrite. See [new full-source 2D lock](2026-10-19-film01-2d-shape-reference-full-video-style-lock.md). Keep original 18 shots and no-screen-text rule.

# Film 01 — Exact desktop Google Flow click-by-click operator guide

**2026-10-19 / original psychological stickman mini-thriller.** Primary production pack:
- [18-shot 120s screenplay](2026-10-19-film01-google-flow-screenplay-v1.md)
- [premium visual-model bible](2026-10-19-film01-google-flow-visual-model-bible-v1.md)
- [every full image and video prompt, plus first/last-frame keyframes](2026-10-19-film01-google-flow-prompt-pack-v1.md)
- [machine-timed 18 shots, 22 generation slots and narration cues](../../stickman-renderer/films/mirror-took-my-life/flow-generation-plan-v1.json)

This guide translates the package into the **actual desktop Google Flow controls**, checked against Google's current official help on 2026-10-19. User says Google One/AI Pro is active; this chat has NO signed-in Flow computer/control tool. All buttons and generation work in this guide must be executed in the user's own Flow project. This guide is documentation, NOT a successful upload/render or evidence of credits consumed. Original reference art in this conversation is NOT already in Flow, not a built Blender mesh, and old SVG stills are NOT the desired look.

## PHASE A: One-time project setup (5–10 minutes)

1. In Chrome on a desktop, open https://flow.google/ (the Google Flow home).
2. Sign in with the Google Account holding **Google AI Pro**. Verify plan and remaining Flow credits in the profile/credits area; the in-prompt settings show charges for the selected model before every Generate.
3. Click **+ New project**, rename it (project pencil/edit option) to **MIRROR THRILLER — FILM 01**.
4. At the project upper-right, click **Settings** and turn **Return silent videos = ON**. This film has a *separate* five-line master narrator, sound effects and music. This setting prevents unpredictable generated dialogue/music/ambient tracks. Optionally turn ON **Show tile details** and **Clear prompt on submit** to track source prompt and avoid reusing wrong ingredients.
5. In the generation prompt box, leave **Agent OFF** while following this manually priced runbook; the standard generator allows a fixed Image/Video model, output count, duration and reference mode. Choose **ONE output per request**. Set **9:16 Portrait** consistently. Don't confuse "prompt box model" (defaults to Nano Banana Pro Image) with Video mode.
6. Remember that Google Flow Pro plan ≠ a guarantee of current model slots; verify actual model and costs inside Flow. Veo 3.1 Lite currently costs 10 credits for non-Ultra users (4s,6s,8s); Fast 20; 8s Quality 100. Credits are **per generated video**; 2 outputs could double charge. Google's current support https://support.google.com/flow/answer/16526234.

## PHASE B: Save the four ChatGPT reference images on your computer

Return to this ChatGPT conversation, scroll to the user-approved post-preproduction image outputs and use each image's **Download / Save image** option to save the actual generated PNG to a local directory such as \`Film01_References/\`. Rename for clarity. Do not use any unrelated internet search image or copy a miniature screen preview.

| Local nickname | Exact generated conversation file | Intended use |
|---|---|---|
| 01-HERO.png | \`a_clean_studio_portrait_scene_with_a_single_styliz.png\` | One isolated full-body graphite-head/plum hoodie identity; some shoe details resemble a trademark and must be cropped or edited before final use |
| 02-HERO-EXPRESSIONS.png | \`a_clean_character_reference_turnaround_style_compo.png\` | Designer's canonical unbranded proportions/expression sheet; contains MULTIPLE examples of same person, NOT use directly as a multi-character video ingredient |
| 03-MIRROR-COMPOSITION.png | \`a_cinematic_moody_highly_detailed_3d_cgi_illustr.png\` | Approved look and camera: hero foreground left, copy inside mirror right; visually splendid but do NOT treat as two unrelated people |
| 04-BATHROOM-EMPTY.png | \`a_moody_cinematic_photoreal_cgi_stylized_interio.png\` | Empty environment: pendant lamp, left plant, right rectangular mirror, white sink, walnut cabinet, fogged glass and cobalt-blue reflection |
| Historical character v1 | \`a_dramatic_cinematic_high_quality_character_desi.png\` | Optional discarded early sheet; don't upload as primary identity because footwear includes brand-like symbols |

If the downloaded images aren't conveniently visible in an earlier ChatGPT turn, ask for image reattachment or locate original chat attachment. Do not falsely imply they're physically uploaded into Flow/GitHub/Windows or invent a sandbox link.

## PHASE C: Upload reference assets; create a SINGLE reusable character

**Upload method:** In this new Flow project's regular generation prompt, click **Add** image/ingredient, choose **Upload** and select the three core PNGs: 01-HERO, 03-MIRROR-COMPOSITION, 04-BATHROOM-EMPTY. Upload 02-HERO-EXPRESSIONS as a fourth reference but don't attach the *whole multiple-person grid* to video generations. Alternatively drag media from computer into project and search/reuse images via \`@\` inside prompt.

**Character model (strongly recommended)**:
1. In project left navigation choose **Characters** → **New Character** (or Characters if none exists).
2. Describe: \`NOX — one original stylized adult slender faceless charcoal-black spherical-headed humanoid with cream eyes, subtle angled brows, dark plum indigo ZIP hoodie, ribbed cuffs, gray drawstrings, dark tapered joggers, unbranded plum-black high-top sneakers, five-fingered matte-black hands, warm-left amber/cold-right cobalt soft cinematic light. Real draped cloth volume, not flat SVG.\`
3. Upload **01-HERO.png** as primary identity. If two reference slots are available, use a CROPPED **single figure** from 02-HERO-EXPRESSIONS.png as secondary, NOT a full sheet containing 3 turnarounds + 3 heads.
4. Click **Generate** and name the saved character **NOX**; assign a consistent voice only if this flow requires selecting one (our actual scenes are silent). Finish with **Done**. Check the saved full-body preview does NOT mutate to human hair, pale round head, visible sneaker brand or new clothing.
5. When supported inside image/video prompts type **@NOX** to resolve that SAME registered actor. The sinister reflection is **another performance instance of @NOX**, not a separately dressed monster or newly created actor.
Official reference: https://support.google.com/flow/answer/16935308 (Characters can store 1–2 visual refs, saved names, and voice), and https://support.google.com/flow/answer/16353334 (use \`@character\` in prompt).

## PHASE D: Make the 3 premium master STILL images in Flow BEFORE any video

Change standard prompt model: click currently selected model (often Nano Banana Pro) → **Image** → select highest-quality model offered on your Pro plan that gives cinematic original images (Nano Banana Pro or 2 where available), **9:16**, **one output**. Zero-credit image availability/rate limits vary; check settings display. To reuse existing input project images, hover tile → **More → Add to Prompt**, or \`@\`-select; editing a chosen image preserves its stack/history.

1. **HERO_MASTER_V3:** Reuse isolated 01-HERO.png if already excellent; otherwise input \`@NOX\` or 01-HERO and enter:
   > One single original premium 2.5D/feature-animation character full body on dark seamless studio background. Matte charcoal spherical head with expressive ivory eyes, slender humanlike five-finger hands, realistically heavy draped plum-indigo ZIP hoodie with gray drawstrings and rib cuffs, dark joggers, unbranded graphite high-tops. Neutral pose with both feet planted, warm amber key left, cobalt-blue rim right, realistic stitched fabric texture and neck/under-hood shadows. No other person, no captions, text, branded shoes, panels, duplicated heads.
   Save accepted file named \`HERO_MASTER_V3\`. If generated image has shoes brand symbols, use Flow image Edit to remove them.
2. **ROOM_MASTER_V3:** Input 04-BATHROOM-EMPTY.png, preserve location; image prompt:
   > Preserve this exact compact amber/cobalt apartment bathroom and its camera geography. No people. Tall rectangular fogged black-framed mirror on RIGHT, amber pendant/wood shelf/plants on LEFT, white wet porcelain sink center-bottom, chrome taps, dark walnut vanity. Add ONE small ivory ceramic mug with a blue-gray base ring onto a stable LEFT side shelf reachable from sink. The reflected dim doorway remains right-back. Premium painterly CGI, convincing condensation/glass depth, volumetric bounced light, no letters or logos.
   Save \`ROOM_MASTER_V3\`; confirm one cup and fixed prop geometry.
3. **COMPOSITION_MASTER_V3:** Input both \`HERO_MASTER_V3\` and \`ROOM_MASTER_V3\`, with 03-MIRROR-COMPOSITION as a separate ART/COMPOSITION inspiration if the selected image model permits. Prompt:
   > Premium stylized CGI vertical 9:16 2 a.m. bathroom over-the-shoulder close wide. SAME @NOX protagonist large in LEFT foreground, matte graphite sphere head, cream worried eyes, thick heavy indigo plum hoodie; right hand braced on white wet sink. In tall rectangle mirror on RIGHT is SAME @NOX reflection but independent, cold cobalt-lit, ivory eyes narrowed and sinister sideways micro-smile, one fist under chin. Preserve exact room master bathroom left/right positions, mug shelf, wall plant, amber lamp, soap and faucet. Sophisticated folds, wet mirror speckles, atmospheric realistic key/rim fill, cinema-grade illustrated dimensional art, NOT flat vector. No text, brand, extra person or inconsistent costume.
   Save \`COMPOSITION_MASTER_V3\`. Reject if the two heads become different species or bodies, light is flat, or anatomy collapses.

**Important:** Do not generate every video as fresh text-to-video. Using a stable image reference/look first is the key to consistency.

## PHASE E: Generate the essential START/END STILL pairs

Still in Flow **Image** mode, click an accepted image, **More → Add to Prompt**, type edit instructions; save best from History/stack into project. When editing one image, demand EXACT composition and do not unnecessarily change room/camera/character outfit.

**Pilot-required images** (six images plus already approved master):
- \`SHOT01_START\`: from COMPOSITION_MASTER_V3, tight crop of two corresponding ivory eyes on either side of vertical wet mirror border, both OPEN, hero physical eye left, reflection eye right; geometry identical, warm left blue right.
- \`SHOT01_END\`: edit SHOT01_START, ONLY reflected right eye closed/just re-opening while hero physical eye stays WIDE OPEN; all else pixel-consistent. If two frames cannot preserve geography, create a separate mirror-only overlay plate for eventual compositing.
- \`SHOT14_BEFORE\`: from COMPOSITION_MASTER_V3, hands extreme-close both matching LEFT palms about 3cm apart separated by normal intact clear mirror, hero physically outside, same 5 fingers and sleeve color.
- \`SHOT14_AFTER\`: image-edit BEFORE with mirror becoming viscous/transparent and INSIDE reflected copy's LEFT hand firmly gripping real hero's LEFT wrist (five fingers, one wrist, no extras), same camera, no broken glass.
- \`SHOT15_BEFORE\`: from mirror master / SHOT14_AFTER in MEDIUM WIDE, physical hero being pulled toward gel-like glass, duplicate still inside, same costume and set.
- \`SHOT15_AFTER\`: image-edit SAME camera/geometry to show copy standing OUTSIDE in real warm-lit bathroom, original hero trapped BEHIND blue mirror, frightened, exactly same clothing; preserve mirror, sink and lamp. Neither changes outfit.

Other image plates required before shots 04/05/07/08/09:
- \`CUP_REAL\`: intact ivory drinking cup with thin blue-gray base ring on stable left wooden shelf in ROOM_MASTER_V3. Normal real view.
- \`CUP_FUTURE\`: same cup in visually reflected room mid-shattering into 3–5 chunks, real foreground cup intact, same camera plane.
- \`DOOR_REAL\`: empty apartment hall with shut charcoal door seen from bathroom corridor camera matching ROOM_MASTER_V3, never a monster.
- \`DOOR_FALSE_SHADOW\`: same door view but a diffuse shadow creeps ONLY INSIDE reflected glass, real door and hallway are completely empty.

Additional optional stills for coherence: shot 03 reflected-hand-ahead end pose, shot 05 catch pose, shot 16 trapped hero pose, shot 18 leave-room wide. Don't buy/generate them unless the model struggles to understand those actions from the master. Keep these as project image assets with EXACT names.

## PHASE F: EXACT video-creation clicks (repeat per clip)

**Choose one of the two modes per shot, not both unless your Flow configuration explicitly permits both.**

### MODE 1: Frames to Video — use for abnormal mirror events, and first/last locked contact/swap
1. In the project's normal prompt box click the current model name → **Video** → **Frames**.
2. Drag a saved project still into **+ Add start frame**. For high-risk clips drag a second into **+ Add end frame**.
3. Choose **Veo 3.1 Lite**, **9:16**, **one output**, 4 / 6 / 8 sec per manifest, then use the shot's corresponding FULL video PROMPT from [Film01 Flow prompts](2026-10-19-film01-google-flow-prompt-pack-v1.md).
4. The motion prompt must describe exclusively what changes between the supplied frames. Do not add contradictory identity/camera descriptions to a strongly constrained pair.
5. Generate once; inspect eyes/fingers/joints, spatial mirror separation, actual motion. Accept with an internal name \`S01_A_ACCEPTED\`; otherwise mark reject \`S01_T1_REJECT_MIRROR_SYNC\` and refine with image/keyframe revision instead of 10 blind rerolls.

### MODE 2: Ingredients to Video — use for ordinary acting/camera shots
1. Click current model name → **Video** → **Ingredients**.
2. Attach \`HERO_MASTER_V3\` and/or \`ROOM_MASTER_V3\` as clean individual images; use \`@NOX\` where supported, and reference COMPOSITION_MASTER_V3 only when the shot truly includes hero+mirror twin. Do NOT supply entire expression grid as an ingredient; it may generate 6 characters.
3. Use the corresponding shot's **FULL prompt** from Flow prompt pack. **Veo 3.1 Lite Ingredients currently supports 8-second generation only**. For a required 5/6/7-second shot, render 8 and trim later; OR use Frames mode with start-only to request 4/6/8s for exact budget/timing.
4. Set 9:16, one output, model, duration, and inspect displayed charge; click Generate. Preserve accepted take and its final frame.

**Mode discipline:** Avoid assuming Flow itself understands "shot 14 of a 2-minute story" or our file names; it uses only currently attached references and text. Preserve image asset IDs and create stills in same project. If a still is needed from an existing successful video, open clip, pause at desired time, hover frame → **Save frame**, then reuse as the next shot's start frame. Official video guides: https://support.google.com/flow/answer/16353334; https://support.google.com/flow/answer/16935718.

## PHASE G: DO THE FOUR-CREDIT-RISK PILOTS FIRST

1. **S01 independent blink (3s editorial)**: MODE Frames SHOT01_START → SHOT01_END, Veo Lite **4 sec**. Paste prompt **S01** from full pack. MUST show duplicate blinking first but physical eye remaining open; trim 4→3s.
2. **S03 mirror left arm moves first (7s)**: MODE Ingredients using HERO_MASTER_V3 + COMPOSITION_MASTER_V3, Veo Lite **8 sec**; hero RIGHT palm stays on sink while mirror twin LEFT arm lifts first, and hero follows later. Trim 8→7s.
3. **S14 liquid-glass wrist trap (4s)**: MODE Frames SHOT14_BEFORE → SHOT14_AFTER, Veo Lite **4 sec**; physical LEFT wrist captured firmly by mirror LEFT hand with five fingers; inspect 3 sampled timestamps, must be coherent.
4. **S15 body swap (5s)**: MODE Frames SHOT15_BEFORE → SHOT15_AFTER, Veo Lite **6 sec**, trim 6→5. Reject any morphing to distinct clothing/humans; fallback to two clean image/video plates and a short local ripple/hard cut instead of repeated incoherent morphs.

Target estimate **4 generations × 10 = 40 credits**, excluding rerolls and separate image-model consumption. Do not launch all 18 shots until these four tests pass the art+semantic QA gate. Main risks: copy/hero synchronize eyes, extra fingers, swapping source/sink, a third person appears, plain flat vector art.

## PHASE H: Rest of 18 shots — exact editorial runtimes and generation requests

Full detailed text prompts for every S01–S18 are *already written verbatim* in the [Flow prompt pack](2026-10-19-film01-google-flow-prompt-pack-v1.md). Use that URL for COPY/PASTE, not a newly invented prompt for each video.

| Shot | Editorial timeline | Exact event | Prefer Flow mode | Generate | Edit result |
|---|---|---|---|---|---|
| S01 | 00:00–00:03 | mirror blinks early | Frames START/END | 4s | keep 3s |
| S02 | 00:03–00:08 | hero tests blinking | Frames start-only / Ingredients | 6s Frames or 8s Ingredients | keep 5s |
| S03 | 00:08–00:15 | mirror palm anticipates | Ingredients | 8s | keep 7s |
| S04 | 00:15–00:21 | cup shatters ONLY inside reflection | Frames CUP_REAL/FUTURE | 6s | keep 6s |
| S05 | 00:21–00:25 | physical cup caught whole | Frames with HERO and CUP | 4s | keep 4s |
| S06 | 00:25–00:32 | hero learns to trust | Ingredients | 8s | keep 7s |
| S07 | 00:32–00:37 | reflection points at door | Frames / Ingredients | 6s Frames | keep 5s |
| S08 | 00:37–00:43 | real hallway empty, mirror false shadow | Frames DOOR_REAL/FALSE | 6s | keep 6s |
| S09 | 00:43–00:50 | locked real door, mirror latch rattles | Frames / Ingredients | 8s | keep 7s |
| S10 | 00:50–00:59 | desperate copy beckons hero | Frames / Ingredients | 8s + 4s | keep 8s + 1s |
| S11 | 00:59–01:06 | copy pounds inside glass | Ingredients | 8s | keep 7s |
| S12 | 01:06–01:15 | fingers briefly betray intent | Frames / Ingredients | 8s + 4s | keep 8s + 1s |
| S13 | 01:15–01:23 | hero raises hand in compassion | Frames BEFORE/COMPOSITION | 8s | keep 8s |
| S14 | 01:23–01:27 | water-like glass, wrist grasp | Frames BEFORE/AFTER | 4s | keep 4s |
| S15 | 01:27–01:32 | bodies exchange places | Frames BEFORE/AFTER | 6s | keep 5s |
| S16 | 01:32–01:41 | victim trapped, imposter admires hands | Frames / Ingredients | 8s + 4s | keep 8s + 1s |
| S17 | 01:41–01:52 | stolen hoodie and smile | Frames / Ingredients | 8s + 4s | keep 8s + 3s |
| S18 | 01:52–02:00 | imposter exits, victim stays | Frames / Ingredients | 8s | keep 8s |

**Important nuance:** In Lite, Ingredients supports 8s **only**, so table 4/6s lengths are applicable when using **Frames mode**; for Ingredients longer output trim to editorial duration. If switching to Gemini Omni 10s for 9-second shots, price/model/style can differ. Veo extends only Veo 3.1 8s originals under currently documented constraints; for 9/11 editorial seconds, easiest reliable workflow is short continuation + trim. One accepted video per generation; 18 editorial shots, **22 baseline Veo video generations**, 120s after trim. Veo Lite ~220 credits; Fast ~440; Quality 8s 100 each is not economically appropriate for all shots on first pass.

### When Flow distorts reflection timing
Use **two separately generated video planes**, each matching same frame/camera: layer A external original hero facing mirror, layer B evil reflection in mirror-only mask. Assemble via compositing at straight rectangular mirror boundary in editor or local media worker. A plain mirror divided by black rectangular frame makes this feasible. The stronger, deterministic cut/mask approach is particularly useful for S01, S03, S04 and S14. Do not trust a plausible-looking clip that accidentally shows real cup shattering / third character.

## PHASE I: Assemble 120sec movie in Flow Scenebuilder

1. Hover over each ACCEPTED clip in the project's asset grid → **More → Add to Scene**.
2. Open **Scenebuilder**. Drag the clips to order S01, S02, ... S18; for 9/11s shots add the two accepted Sxx_A and Sxx_B parts consecutively. (Total ~22 clip objects.)
3. Use trim handles to keep precisely the target duration of each: e.g. S01 3s of 4, S03 7s of 8, S15 5s of 6, S17 8+3. Where 1-second fragments look jumpy, regenerate a continuous 8s take for that scene or choose Omni 10s, rather than frozen-frame extension.
4. Preview **whole** sequence for identity/costume drift, frame gaps, timing, camera discontinuity, mirrored/real location, and missing physical actions. Flow Scenebuilder is documented to order, trim, preview and download assembled scene.
5. Click **Download scene** once approved, or individually **More → Download** accepted clips to maintain original working files. Preserve filenames \`film01-s01-accepted.mp4\` etc and original Flow metadata.
6. If only lower resolution is generated, Pro's published **1080p upscaling is 0 credits**; confirm selected resolution and source detail quality before downloading.
7. Do **NOT** use Google Flow's direct YouTube publication; Google states direct Upload-to-YouTube currently supports individual video clips, not entire Scenebuilder assembly. User owns final YouTube Studio publication after final mastering.

Official docs: https://support.google.com/flow/answer/16935718 and https://support.google.com/flow/answer/16935308.

## PHASE J: Voiceover, cinematic sound, post-processing and final QA

Google Flow exports primarily visual-only clips by project setting. Add the five LOCKED lines from screenplay at actual timeline cues with one consistent voice, ideally via user's existing local Kokoro TTS/voice processing path. Do not record different speaking voices for each generated short.

| Timeline start | Exact line |
|---|---|
| 00:00.83 | My reflection blinked before I did. |
| 00:20.00 | Then it showed me what would happen next. |
| 00:37.08 | I thought it was trying to warn me. |
| 01:45.00 | It wasn't scared of something behind me. |
| 01:50.42 | It was waiting for me to come closer. |

Foley cues: 00:00 blink pulse; 00:08 glass fingertip; 00:16 reflected filtered ceramic shatter; 00:23 real ceramic catch; 00:33 fake door-click; 00:43 real bolt/ghost latch rattle; 01:00 muffled glass pounding; 01:23 thick-glass suction + heartbeat stop; 01:28 body-swap subbass impact; 01:32 muted real hero knocks inside glass; 01:50 imposter's footsteps; 02:00 hard audio/picture cut. One licensed/original restrained low suspense score, not viral borrowed music.

Locally conform final edit to **1080x1920 @24fps** without blind center crops, 120sec aim. Leave all in-video **text/captions/title cards/logo absent**. Master audio ~-16 to -14 integrated LUFS, below -1dBTP true peak. Save the fully rendered final MP4 and its immutable SHA independently after import into local worker; don't claim local output exists merely because Scenebuilder was made.

**Quality checklist:**
- Character's head/eyes/zip/hood/shoes/hands same from first through final shot; only expression/light changes.
- Independent early reflection blinks/lifts hand first; fake prediction cup DOES NOT break physically; real door has nobody behind it.
- Only hero and his clone exist (no third person).
- Grip and swap must be clear on first viewing; victim in glass, copy in real world from S16 forward.
- No random logos, letters, visible generation prompts, title cards or subtitles.
- Watch entire 120 sec with audio, not only still screenshots; no absent dialogue/music and no abrupt blank 1s segments.
- In India, Google's Flow service may automatically add a visible watermark for non-Ultra 20x accounts under its current policy. Prompting "no watermark" does NOT remove this platform requirement; check real downloaded clip and decide release strategy within rules. https://support.google.com/flow/answer/16353333 .

## PHASE K: What to report back to ChatGPT between phases

After Phase C: return **'Project created, images uploaded, @NOX registered'**; if any part of UI differs, screenshot the UI or quote labels.
After Phase D/E: return the three approved master images and four/six critical reference stills (share as attached images, not an inaccessible Google account link); ChatGPT can compare image quality and check for continuity.
After pilot Phase G: upload 4 accepted or candidate mp4s; ChatGPT can analyze independent blink/hand and swap and advise repairs.
After all S01–S18: upload assembled source edit or grant recognized local-worker asset path; then do sound/finishing.

**Current truthful state:** detailed click-by-click runbook source only; user has reported Google AI Pro; Flow workspace and assets/video output not yet controlled/read by ChatGPT.
