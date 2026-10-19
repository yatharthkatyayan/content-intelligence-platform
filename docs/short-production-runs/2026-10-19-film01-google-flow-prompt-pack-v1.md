# Film01 — Google Flow director prompts and generation runbook
## One-page operational objective
Generate **original premium 9:16** animation of What If Your Reflection Wanted Your Life? using the locked 18-shot/120s screenplay. Favor story clarity, consistent character identity, believable hand/glass action and cinematic materials over high frame-to-frame activity. No user reference pixels inside new animation except allowed style guidance. No baked text, logo, watermark (except platform's compulsory mark), narration or music inside video-model generations; narration/foley/mastering in final local editor. Flow account now Google AI Pro by user's report, BUT no Flow UI tool/account access is exposed in this ChatGPT turn: these are READY-TO-PASTE prompts, not verified jobs.

**Official Flow constraints at authoring:** Veo 3.1 Lite/Fast supports 4/6/8-second generations in both ratios. Images, Ingredients-to-video and first/last-frame mode are supported; Ingredients on Veo Lite typically 8-second outputs, while First/Last allows shorter lengths. Gemini Omni Flash offers 10-second generations if this feature is available to user's account. Test configured options as product features can vary by locale. Google help: https://support.google.com/flow/answer/16352836 and https://support.google.com/flow/answer/16353334 . Check real per-generation credits in Settings: https://support.google.com/flow/answer/16526234.

## 0. Project and asset setup — critical before any video spend

Create ONE Flow project named MIRROR_THRILLER_FILM01. Use a shared 9:16 aspect setting for all frames and video outputs, and ONE preferred Veo tier for comparability. Set outputs to ONE per generation. Name new uploaded/generated project media exactly:
- HERO_ID = isolated hero reference from current conversation a_clean_studio_portrait_scene_with_a_single_styliz.png, ideally crop upper-body or retouch shoe-brand-like accents; no distinctive third-party marks in finished art.
- HERO_EXPR = canonical refined unbranded turnaround/expressions a_clean_character_reference_turnaround_style_compo.png. Use to develop character poses, NOT as a scene ingredient containing five extra on-screen people.
- ROOM = clean empty interior plate a_moody_cinematic_photoreal_cgi_stylized_interio.png.
- MIRROR_MASTER = two-actor composition plate a_cinematic_moody_highly_detailed_3d_cgi_illustr.png.
- CUP = create a simple clean ceramic cup plate in Flow: one ivory-white mug with slate-blue fine base ring, side and three-quarter angle on neutral dark surface, no letters.
- DOOR = image-edit ROOM into a matching hallway-door view; keep same wall paint, wood, lamp and floor. No additional humanoid.
- For hard anomaly shots, generate START and END frames separately from these ingredients, then set Flow VIDEO > Frames > start+end, animation prompt describes only physical change.
- SAVE each approved successful frame from video into Flow project for reuse. Single reference ingredient of isolated hero + separately empty room is safer than putting multiple random protagonists into Ingredients.

### Master look and identity clauses — prefix to each image-generation prompt
STYLE_LOCK:
'High-end original stylized CGI / premium 2.5D animated-thriller concept art, not flat vector and not photoreal human. Premium matte charcoal-black spherical stickman-inspired head with ivory eye shapes, expressive brows and subtle mouth curve. Dark plum-indigo substantial zip-front hoodie with natural heavy-fabric folds, rib cuffs, seam stitching, dark tee, charcoal-black fitted cargo joggers, matte black hand anatomy and plain unbranded dark plum high tops. Amber practical key light versus blue-cobalt glass rim; warm real bathroom at left, cold reflective space at right. Sculptural shadow, room bounce, brushed metal, porcelain, condensation, painterly depth, restrained 35mm grain, cinema-level illustration. No words, captions, logos, shoe brand symbols, lettering, extra persons, extra limbs, empty cartoon shapes or wax/plastic look.'

NEGATIVE_ALWAYS:
'No second different character design, no morphing costume, no altered head shape, no extra fingers, no brand marks, no text or subtitles, no camera teleports, no sudden set rearrangement, no singer/dialogue/lip syncing, no music, no generic floating shadow monster. Preserve natural camera perspective and coherent physical hand contact.'

For a shot with "mirror first" movement, EXTRA:
'The physically present hero OUTSIDE the mirror remains stationary until after the reflected DOUBLE has already completed its motion. Reflection is the SAME person in same garment, physically contained behind flat rectangular glass; motion is deliberately not synchronized. The reflection has an independent mischievous mind; the physical hero reacts LATER.'

## 1. Still-image development prompts in Flow — in exact creation order

### IMG-01 — Canonical neutral actor front / 3-quarter (single character ingredient)
Provide HERO_ID or HERO_EXPR as reference if uploaded. Image prompt:
'Full-body single original stylized humanoid, one figure only on dark seamless studio backdrop, slight three-quarter camera angle, relaxed planted feet and arms, matte graphite spherical head with ivory asymmetric eyes and small expressive brow/mouth, heavy zipped partially open plum-indigo hoodie, black shirt, dark joggers and plain unbranded plum-black trainers. Anatomy: visible slender neck, shoulders, elbow joints, wrists and five-finger palms. Real garment folds, collar, cuff ribbing, seams, fabric nap and physically coherent shadows. Soft amber/cobalt studio edges. Premium 2.5D cinematic feature-animation material detail. No props, text or multi-view panels.'
Save as HERO_MASTER_V3; demand no accidental shoes logo and one clean face. If existing isolated HERO_ID looks premium enough, skip this charge and reuse it.

### IMG-02 — Master bathroom environment with exact left/right geography
Use ROOM ingredient. Image prompt:
'Vertical 9:16 cinematic empty compact apartment bathroom at 2am, no characters. Matte rectangular 1m-tall black metal framed mirror occupies right two-thirds upper frame, reflecting a dark small hallway and apartment doorway. White wet porcelain rectangular sink at lower centre, brushed-black chrome taps, amber pendant lamp upper left, trailing green potted plant on left shelf, folded towel, plain art in thin frame, charcoal wooden vanity bottom. One ivory ceramic cup with blue-gray base ring on sturdy narrow wooden shelf LEFT of vanity, within arm reach of a person standing at the sink. Soap pump and marble toothbrush cup on right. Atmospheric amber left key and cobalt reflection right, realistic streaks/condensation on glass. Distinct depth planes, premium painted-CGI illustration. No people, no text.'
Save as ROOM_MASTER_V3. Must have singular mirror and logical door/shelf layout.

### IMG-03 — Canonical hero + mirror confrontation
Inputs HERO_MASTER_V3 + ROOM_MASTER_V3 (or HERO_ID and ROOM) and optional MIRROR_MASTER for mood. Generate:
'Premium vertical 9:16 over-shoulder close-wide of exact same charcoal-headed hero standing LEFT foreground with his right gloved palm planted firmly at front sink edge, facing a tall rectangular fogged bathroom mirror on RIGHT. Mirror contains SAME identically dressed character as reflected double, slightly colder blue-lit and already smiling with one fist under chin. Hero has anxious ivory eyes and a restrained frown. Huge sculpted graphite heads and rich draped purple hoodie sleeves, readable necks and hands, wet porcelain/chrome, orange lamp at left, cobalt mirror bounce, soft detailed condensation and reflected dark doorway; convincing atmosphere. Mirror clone must be physically behind glass; no extra figures or brands. No text.'
Save as COMPOSITION_MASTER_V3. Visual-quality gate: as close to uploaded target as possible, not V1/V2 flat vector. No video before approved.

### IMG-04 — Neutral beginning pose (two-sides same person)
Input COMPOSITION_MASTER_V3. Image-edit to hero and double looking neutrally at each other, no lifted hands, hero's right palm braced sink, left hand relaxed. Preserve all geometry, bathroom layout and outfit. Save as SHOT01_START. Generate SHOT01_END using this exact same still as reference: one REFLECTED ivory eyelid (right of mirror seam) closed while the real hero's ivory eye on left stays fully open, every object/camera/framing pixel otherwise unchanged. Save SHOT01_END. If image model cannot edit only the reflection eye, make the reflection-eye change a separate masked layer in editing instead of regenerating all geometry.

### IMG-05 — Mirror grasp before and after
Input COMPOSITION_MASTER_V3. Make two stills (different requests if needed): BEFORE = both left palms nearly touching rectangular glass, heroine outside; AFTER = reflected hand firmly grasping the physical hero's left wrist across dimpled blue glass, no extra fingers, camera same crop. Save as SHOT14_BEFORE and SHOT14_AFTER. Do NOT ask video model to infer hand anatomy and liquid crossing from only text.

### IMG-06 — Swap before and after
Input COMPOSITION_MASTER_V3. Two stills at same camera: BEFORE as above; AFTER copy stands OUTSIDE bathroom, trapped hero visibly BEHIND reflective glass with scared eyes/hand pressed on inner surface. Identical clothes and room positions, cold/warm roles swapped. Save SHOT15_BEFORE and SHOT15_AFTER.

### IMG-07 — Cup and fake shadow safety plates
From ROOM_MASTER_V3, one independent still with CUP upright (REAL), one with CUP falling/shattered only in mirror reflection (FAKE FUTURE); one with hallway door shut (REAL) and one with sinister featureless shadow visible ONLY behind glass (FALSE THREAT). Maintain fixed positions and colors. Save CUP_REAL, CUP_FUTURE, DOOR_REAL, DOOR_FALSE_SHADOW.

## 2. Video prompt engineering protocol
For each numbered shot: copy STYLE_LOCK/NEGATIVE_ALWAYS and specific prompt, choose relevant image input(s) shown. The shot durations are intended **editorial lengths**; request Flow-supported length nearest at or above the duration and trim after. If you need 9/11 seconds, split as directed below. Request no generated speech or backing track, since 5 final narration phrases and soundtrack are composed separately; usable discrete environment SFX can be retained after listening, otherwise mute and replace. Treat Frames and Ingredients as alternative modes when not combined in current model configuration; don't rely on simultaneous unsupported controls. Avoid 24fps/1080p claims for intermediate Veo outputs; final local conform handles 1080×1920 and 24fps.

### S01 00:00–00:03 3s | HERO_ID + SHOT01_START | Frames start/end | request 4s, trim last 1
PROMPT: 'Extreme macro two-eye composition bisected by wet black mirror frame; one ivory eye belongs to real hero left, same corresponding eye to mirror duplicate right. In the FIRST half-second ONLY the mirror-eye shuts and opens sharply, while physical eye remains unmistakably wide open; physical eye slowly darts in confusion a beat later. Absolute head and body identity. No full-body motion. Orange left eyelid vs cobalt right highlights, shallow focus with condensation, almost imperceptible 1cm camera creep. Independent reflected eyelid timing is the entire event. No new expressions or props. No dialogue, no music.'
If Veo synchronizes both eyes, render separate hero/reflect eyelid plates and composite as mirror surface; technical rejection otherwise.

### S02 00:03–00:08 5s | COMPOSITION_MASTER_V3 | Frames or Ingredients | request 6s
PROMPT: 'Same actor just outside fogged mirror and same look behind glass. He blinks twice experimentally; reflection opens its ivory eyes fractionally before hero does and anticipates his eyebrow raise. The real hero notices and lifts chin slightly with quiet fearful surprise. Close shot across the separating glass, slow 3% side dolly, otherwise firm realistic weight, folds subtly follow breathing. Reflection anticipates rather than copies, no random camera cuts. No speech, words, music or extra people.'

### S03 00:08–00:15 7s | HERO_MASTER_V3 + COMPOSITION_MASTER_V3 | Ingredients 8s or 2 Frames | request 8s
PROMPT: 'Medium over-sink two-panel view. Real dark plum-hoodie hero at left keeps right hand braced on porcelain and left hand down by waist. In the first three seconds the DOUBLE inside the cobalt rectangular mirror slowly raises corresponding left arm first and plants ivory-eyed, five-fingered left palm on the wet glass. Physical hero watches; only AFTER the double rests its palm does hero cautiously raise his matching left hand. Show full shoulders, elbows, fingers, contact and stable body anatomy. Cinematic painterly volumetric costume folds. Slow push in, absolutely no synchronized mirror hand lift. Foley only, no speech.'

### S04 00:15–00:21 6s | CUP_REAL + CUP_FUTURE | Frames | request 6s
PROMPT: 'Locked close insert featuring tall rectangular fogged mirror edge. The cup in REAL foreground remains upright and completely undisturbed on left wooden shelf; within mirror plane the visually identical ivory ceramic cup tips off shelf and falls, breaking into several fragments ONLY IN REFLECTION. The reflected pieces scatter, then mirror blue tint pulses. No real-room break, no hand enters, no generic particles outside reflection. Small slow dolly toward mirror with physically accurate perspective and condensation droplets. Surreal reflected event looks precognitive, not like split-screen overlays. No speech or music.'
If model cannot preserve two simultaneous object states, render mirror-cup video by itself with hidden real reference; composite fixed cup outside glass on local layer.

### S05 00:21–00:25 4s | HERO_MASTER_V3 + CUP_REAL | Frames | request 4s
PROMPT: 'Real ivory ceramic cup with fine slate base ring begins slipping from wooden shelf LEFT of wet sink. Original charcoal-headed protagonist in heavy plum jacket lunges naturally, grabs falling cup with RIGHT gloved hand just before ceramic strikes tile; fingers truly enclose mug, wrist/shoulder move as a chain, feet remain planted. He exhales relief, cup stays whole; he sets it back upright. Amber practical lamp sways a little, tense shallow-focus lens. No shattering in actual room and no extra arms; four clear seconds of motivated motion, no voice, no music.'

### S06 00:25–00:32 7s | COMPOSITION_MASTER_V3 | Ingredients or Frames | request 8s
PROMPT: 'Close over-shoulder actor at sink glances down at saved mug then lets tension dissolve into a tiny nervous smile; identical mirror double smiles a fraction BEFORE him and nods softly as if reassuring. A soft warm amber glow washes real folds but cyan remains around reflected silhouette. Slow 5cm push, careful matte graphite head volume, asymmetric cream eyes and mouth curve remain consistent. Not a broad happy grin; relief with subtle discomfort. No dialogue, text, background music.'

### S07 00:32–00:37 5s | COMPOSITION_MASTER_V3 + DOOR_REAL | Frames | request 6s
PROMPT: 'Medium reflection view. The previously sympathetic mirror double suddenly snaps from half-smile to alarmed, wide ivory eyes and stiffened neck, staring urgently toward dim hallway door BEHIND original hero, then points one finger beyond his shoulder. Real protagonist freezes, his shoulders tighten and head begins to turn. Keep bathroom lamp left and mirror right unchanged; reflected door darkens but no real intruder appears. Subtle lens push and sharp light falloff. No monstrous third figure, no spoken dialogue or captions.'

### S08 00:37–00:43 6s | DOOR_REAL + DOOR_FALSE_SHADOW | Frames | request 6s
PROMPT: 'Real hallway remains completely empty as black-headed hero looks over shoulder toward closed charcoal door; nobody is there. Recompose toward bathroom mirror: behind glass ONLY a long ambiguous dark shadow slides across the reflected floor and toward reflected door, although outside physical room remains still. Follow hero's eye line, calm anxious breathing, gradual 10cm dolly without scene teleport. Reflected shadow is fake visual bait from mirror, not a creature or additional character. No dialogue/music.'

### S09 00:43–00:50 7s | DOOR_REAL + ROOM_MASTER_V3 | Frames | request 8s
PROMPT: 'Close character gloved five-finger RIGHT hand turns real apartment door deadbolt firmly locked, the door does not open. Cut-style motivated reframing to damp black-framed mirror: the REFLECTED door's latch rattles by itself while physical door remains still. Protagonist's cream eyes flick between real door and glass, breath unsteady. Ambient blue grows colder, water trails move minutely. Two sensible camera positions, no unrelated ghost hand, no text, voice or music.'

### S10 00:50–00:59 9s | COMPOSITION_MASTER_V3, SHOT14_BEFORE composition only | Frames 8s + new 4s continuation cropped to 1s (or Omni 10s)
PROMPT: 'Two matching graphite-headed characters separated by bathroom mirror: reflected copy pretends to be terrified and gently pleads with its open left hand from inside glass, fingers slowly curling in a subtle beckon. Real hero stops, leans back and looks toward empty door, then slowly approaches the glass in a conflicted half-step. In one believable close shot show cautious eyes, weighted hoodie shoulders, delicate breath and fingers. Glass stays solid, no grab yet. Slow lateral dolly, blue dominates. No new characters, no subtitles, no spoken dialogue or music.'

### S11 00:59–01:06 7s | COMPOSITION_MASTER_V3 + DOOR_FALSE_SHADOW | Ingredients/Frames | request 8s
PROMPT: 'Close dramatic portrait of identical reflection trapped behind wet blue-lit rectangular glass. The mirror double lifts both hands and silently pounds glass twice as if urgently seeking rescue; on inside mirrored hallway wall an indistinct darker SHADOW moves near its shoulder, not a person. In foreground the hero recoils slightly and then looks sympathetic. Percussive muffled-glass movements, cinematic warm-orange versus blue-cobalt volumetric light and strong hand anatomy. No actual monster, gore, speech or captions.'

### S12 01:06–01:15 9s | COMPOSITION_MASTER_V3, reflection hand detail | 8s+4s trimmed to 1s or Omni10s
PROMPT: 'Macro of left black fingers touching misty mirror from inside blue side. For less than half a second reflected fingers curl into a greedy human wrist-closing grasp, exposing sinister intention; when original hero's cream-eyed face turns toward glass, hand instantly releases to a soft open plea. Distinct believable palm knuckles, exact five fingers, subtle damp glass streaks. Hero hesitates, real left hand backs away slightly. Slow suspenseful 1cm camera slide, no glass breach, no text or dialogue. The hidden claw movement must be present but very short.'

### S13 01:15–01:23 8s | COMPOSITION_MASTER_V3 + SHOT14_BEFORE | first/last Frames | request 8s
PROMPT: 'Medium left-foreground original figure steps back, then seeing his own mirror twin slump into visible despair, chooses compassion. His shoes remain grounded, real right palm braces wet sink; his LEFT shoulder rotates and arm lifts slowly with anatomical elbow-and-wrist chain, trembling fingers extending toward blue glass. Identical reflection watches perfectly still behind condensation. At end his left palm hovers just millimeters from mirror, NO CONTACT YET. Camera very slow push, warm amber dimming against cold cobalt. No other actions or words.'

### S14 01:23–01:27 4s | SHOT14_BEFORE + SHOT14_AFTER | first/last Frames | request 4s
PROMPT: 'EXTREME CLOSE on original humanoid left five-finger hand about to touch bathroom mirror. The physical palm contacts damp glass; surface dimples like clear thick water, never shatters. The mirrored double's IDENTICAL five-finger LEFT hand snaps onto real hero's LEFT wrist and closes securely; protagonist pulls backward but is pinned. Focus on single pair of articulated hands with coherent wrist grip and liquid ripples. Dramatic one cobalt pulse and sharply timed contact. Camera locked, high-detail premium cinematic CGI; no extra palms/fingers, no text or speech.'
Production rule: reject clip unless the grasp is anatomically plausible, otherwise composite pre-rendered wrist and reflection layers locally.

### S15 01:27–01:32 5s | SHOT15_BEFORE + SHOT15_AFTER | first/last Frames | request 6s
PROMPT: 'Medium-wide exact match to previous bathroom shot. The mirror double hauls the original charcoal-headed figure forward through viscous mirror plane. Both characters have SAME plum hoodie, jet-black faceless spherical head, ivory eyes and dark trousers; a brief controlled blue-white ripple hides the actual crossing. One clean cinematic cut on impact reveals reversed positions: smiling impostor OUTSIDE mirror in warm real room, terrified original INSIDE cool glass. Keep sink, door, lamp and mirror fixed; no extra limbs, no costume morph, no broken glass. Clear cause-and-effect physical displacement, no voice/music.'
Critical editorial fallback: two locked plates + local cut + short glass distortion is better than an incoherent AI morph.

### S16 01:32–01:41 9s | SHOT15_AFTER + COMPOSITION_MASTER_V3 | 8s + 4s continuation 1s (or Omni10s)
PROMPT: 'Now outside, calm impostor in IDENTICAL plum hoodie slowly flexes left fingers, watching his stolen hands. Through rectangular cobalt mirror behind him, the real trapped hero pounds interior glass twice with fearful large ivory eyes, sliding his palms downward. Camera slowly backs away; amber and blue rooms stay separated by flat wet glass. The outside double has relaxed breath while trapped original has desperate weighted arm impacts. No more transformation, no additional person, no voice, no text; excellent anatomical hand contact.'

### S17 01:41–01:52 11s | SHOT15_AFTER + HERO_MASTER_V3 | 8s+4s continuation trimmed 3s
PROMPT: 'Intimate medium-close original-identical impostor fully OUTSIDE damp mirror adjusts its plum hoodie collar and zipper with one black articulated hand, smooths heavy fold of fabric and checks the premium charcoal head reflection. It glances toward desperate hero knocking soundlessly inside blue glass and offers one cold, satisfied, tiny crooked smirk. In last moment it turns toward dark hallway. Rich orange-cyan material lighting, believable hoodie seam/cuff deformation, stable camera slow 8cm dolly. Mirror victim remains same person and visually trapped, no additional figures. Absolutely no generated dialogue or music; five fixed narrator lines added in local mix.'

### S18 01:52–02:00 8s | ROOM_MASTER_V3 + SHOT15_AFTER | Frames | request 8s
PROMPT: 'Wide final vertical 9:16 bathroom with rich dark mahogany vanity, wet porcelain, glass and amber pendant. The impostor (identical plum hoodie graphite head) walks LEFT out of bathroom into warmly lit apartment hall, leaving frame naturally with three measured grounded steps. Behind cobalt rectangular glass the terrified true hero remains trapped; his two hands press inside mirror, then one slowly drops, face exhausted and hollow. Camera gently pulls backward, revealing empty counter and cold lone trapped reflection, without moving the room fixtures. End on stillness then cut hard to black in editorial. No lettering, titles, captions, speech or music.'

## 3. Shot render inventory / cost discipline

At baseline 18 editorial shots, target 22 Veo requests using 4/6/8s for shots <=8 and 4 continuation requests for over-8 scenes 10/12/16/17. Veo 3.1 Lite for non-Ultra: 22 x 10 = approximately 220 credits before rerolls; Veo Fast 22 x 20 = ~440; Veo Quality (8s only) at 100 per generation is too costly for all 22 as a first attempt. With Google AI Pro's currently advertised 1,000 monthly Flow credits, do not exhaust monthly pool without measuring acceptance ratio. Official per-generation price table: https://support.google.com/flow/answer/16526234 . If using Omni 10s for 9s beats, provider/model mismatch may hurt identity consistency; benchmark before switching.

Suggested **PILOT FIRST**, 4 Veo Lite generations: S01 (mirror asynchronous blink), S03 (independent raised hand), S14 (liquid glass grasp), S15 (body-position swap). At ~40 credits for one output each, these catch the four most failure-prone physics/identity tasks. If S01/S03 fail, don't bulk render 18: switch to separate reflected and physical video planes or stronger tier. If S14/S15 fail, edit transition with paired first/last images + local deterministic mask/cut rather than endless rerolls. Once technical grammar passes, do S05 cup catch (another 10 credits), then batches of 4. Actual displayed price may vary and Flow can output multiple billable videos per request.

## 4. QA and deliverables
- Actor proportions/outfit/eyes: compare thumbnails to HERO_MASTER_V3 and COMPOSITION_MASTER_V3 every clip, no changed head color, pockets, drawstrings, zipper or shoes.
- No hallucinated monster/no extra reflections/no swapped geometry or mirror-clipped hand; real cup must NOT shatter. Direct both timing and causality manually on every short clip.
- Grade consistent orange/cobalt; at playback the outside world never changes location. Target varied dread pace; 18 meaningful editorial cuts, 120s; the source film-plan shot times are editor timeline targets, not absolute forced per-generation shot clocks.
- Save every accepted video to Flow with IDs like FILM01_S01_TAKE01_ACCEPTED and maintain model, credits, prompt, first/last frame names, accept/reject reason. Use Flow Scenebuilder for ordering and trimming (https://support.google.com/flow/answer/16935718), then export copies of accepted clips to local worker for independent audio mix, deterministic crop, insert and publication QA.
- Even if images show no watermark, Flow may apply its platform mark to exports for users in India unless eligible plan; do NOT attempt prohibited watermark removal. Inspect current official restrictions and actual outputs.
- Actual video asset generation and saving inside Google Flow must be performed from an authenticated Flow session; no Flow action/tool is currently connected in this chat. This source package creates no Flow projects or charged outputs.
