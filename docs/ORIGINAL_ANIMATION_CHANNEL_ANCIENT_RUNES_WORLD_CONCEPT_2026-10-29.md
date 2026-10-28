# Intro World B candidate — The Ruins That Remember
**Date:** 2026-10-29  
**Status:** CONCEPT / SCENERY PLAN ONLY — no approved scene still, generated cutouts, registered coordinates, Windows image, flight MP4, or functional inter-world portal.  
**Candidate:** Ancient Runes (second listed of seven approved intro world concepts). **The order of the seven worlds is NOT locked.**  
**Source-of-truth branch:** `feature/engagement-bait-cross-episode-render`.

## Why this world, and how it connects
The owner's seven approved intro worlds are Neon City, Ancient Runes, Shadow Realm, Space, Floating Island, original monumental Desert, and Snowy Forest. Ancient Runes is the next **working world-building candidate after Night City**, not a new approval of the running order. The city underpass provides a visually motivated covered darkness/stone-arch handoff to this ruin world; the ruin's own vault may then hand off to Shadow Realm if that ordering is eventually approved. Never claim the real 3D-visible World A→B portal is implemented: the current renderer does not yet support camera-dependent projected gate masking.

**World signature: "The Ruins That Remember."** This is not generic Roman columns, an empty desert temple, a recognizable franchise set, or a magic portal full of identical floating rings. A long-forgotten illustrated civilization carved memories into huge irregular monoliths. Their broad turquoise runes detach from the stone as a few *physical floating ink-stone ribbons/tablets* and drift in silence. This gives one coherent camera-readable fantasy physics idea, with far less line-work than polished concept art.

## Camera-zero illustration — scenery ONLY
Create **one 16:9 landscape original reference still** before attempting cutouts; use a 1672×941 design canvas if consistent with existing Night City artwork, with a native 1920×1080 production target. This is an *illustration proposal*, not permission to change the Night City composite. Do not add the 4D host, black cat, people, crowds, animals or other humanoid characters to this first scenery approval image; introduce the world-adapted recurring host/cat only after the **scenery-only** layout is judged satisfactory.

**View:** twilight from within a collapsed high-altitude stone sanctuary. Camera looks slightly upward and forward across asymmetrical, stepped ruined masonry. At screen left, a broken rune stele leans close to camera and creates a strong silhouette/occlusion. At right, a near cracked pillar and loose arch stones frame the space. Across middle distance, a large **split stone astrolabe/sundial** (not a glowing ring) leans behind terraced ruins. Sparse huge runic carvings glow soft mineral turquoise; thin cracks and stone-edge highlights only. One complete suspended rune tablet slightly obscures the exit below the astrolabe, creating a real-looking yet initially concealed route. The exit is a **narrow physical stair-vault under a broken lintel**, not an empty road, flat black doorway, or portal graphic. Stacked ruins recede into dramatic deep-blue cliff and ochre-haze silhouettes. Make the illustration feel authored by one inventive animator: thick slightly imperfect dark outlines, deliberate large filled shapes, flat mineral color masses, economical highlight edges.

**Palette:** dusty umber/sandstone and warm ochre masonry, blue-black/indigo ambient shadow, constrained luminous jade/turquoise glyph edges, one subtle coral/rust accent. Avoid busy glyph text, thin decorative scratchwork, photorealistic material texture, high-gloss 3D renders, recognizable copyrighted designs, excessively dense props, and broad empty straight sightlines.

**Opening composition landmarks (percentages are provisional 2D screen-layout targets, not registered world positions):**
- Near occluders: left carved stele occupies portions of x≈0–27%; right broken column/arch x≈79–100%.
- Middle: independent suspended rune tablet around x≈43–58%, with another small floating stone off-axis so flight can pass between the two.
- Distinctive far landmark: split astrolabe/stele composition centered around x≈49–56%, upper/middle region.
- Exit: framed dark stair-vault around x≈48–56%, lower-mid under landmark; top/side rim is partially readable at start but its entire throat is NOT exposed as a wide empty corridor.
- Terrain: stepped physical ruin floor and platforms occupy lower section and must ultimately have an actual supported horizontal-world ground/coverage implementation rather than a vertical road-photo card.
- Keep usable positive/negative spaces for 2D camera flypast and enough off-frame illustrated continuation for later yaw/pitch.

## Four/five-family 2.5D scene plan (farther to nearer)
| Family | Complete illustration cards / logical source assets | Occlusion and camera use |
| --- | --- | --- |
| G5 far | Twilight sky and cliffs as one coherent distant plate, distant lost-city silhouettes/haze as 1 optional separate group | Source plate may contain irrelevant extra far structure if hidden/coherent; eventually must be suppressed only along projected **true** gate-view rays when revealing World B/C |
| G4 far monument and destination | Split astrolabe with its complete unseen backside continuation; true-alpha broken **stair-vault/lintel gateway** with open aperture; far ruin terrace | Huge recognizable silhouettes; gate has fully transparent physical opening rather than painted checkerboard/dark fill |
| G3 mid | Broken-left temple wall, right ruined facade, detached suspended rune tablet, 1–2 independent floating glyph-stones/ribbon pieces | Split foreground from gate; tablet covers part of gate at camera zero but shifts clear under sideward parallax |
| G2 approach | Tall carved leaning left stele, another irregular carved slab/partial arch, a small suspended or fractured stair/stone fragment | Camera passes beside/under *these* large mid-center objects; not simply edge-scrolling background |
| G1 close | Right foreground cracked pillar/arch flank, one near-left rubble/column cluster, sparse loose stone fragments | Fast readable parallax and real occlusion; never seal the camera-clear route |
| GROUND | Illustrated stone terrace/sanctuary floor with geometry appropriate to true ground coverage, plus any decorative edge/card artwork | No upright flat road pretending to be horizontal terrain in flight |

Approximately 11–15 *logical* reusable art pieces are a starting plan, not a target to manufacture by splitting every distant decorative rune. Keep grouped static structure where separation adds no visible parallax. Do not make special-case renderer code per pillar, glyph or facade.

## Overlap/coverage relationships to protect
1. **G1 left rubble / G2 leaning stele** hides imperfections in G3 temple base and part of G4 far terrace at camera zero.
2. **G1 right column** masks right mid building edges and provides a strong actual near-field flypast; its base needs complete hidden continuation.
3. **G3 floating rune tablet** is designed to *temporarily* cover the physical G4 gateway opening in the starting projection, then reveal it as the camera shifts laterally.
4. **G4 split astrolabe** frames, rather than seals, the destination; it must not intersect the full flight frustum through the gate.
5. **G5 backdrop** supports atmospheric distance and scene-edge coverage; if later connecting another actual world, a moving projected gate mask must show World C through the valid aperture (never a constant identical 2D hole painted in every Z card).
6. **Actual exit wall/gate** is never removed just to fake camera passage; plane depth and alpha aperture must permit it.

## Conceptual camera route (NOT verified coordinates)
1. **Arrival from city:** a covered underpass darkness/cut opens into a large illuminated ruin view; slow forward momentum persists, no hard reset to center each time.
2. **First near-field:** drift right from behind the near-left stele (with moderate ascent) as it expands and slips past the lens; keep the large carved astrolabe recognizable.
3. **Interior detail:** ease slightly left/up to pass between the suspended glyph tablet and the broken right pillar. One or two glyph pieces may drift by their own independent layer-animation tracks (the shared layer-motion system already exists).
4. **Discovery:** sideways clearance reveals the stair-vault previously hidden by the floating tablet; the opening increases naturally from perspective, not a manually enlarged 2D overlay.
5. **Exit:** steer through the physical framed gap or use a deliberately covered shadow/lintel cut if live two-world stencil/ground support is not ready. **Do not claim a seamless, direct cross-world flythrough before actual worker proof.**

Do not assign fabricated XYZ coordinates before the visual is approved; afterward use actual alpha bounds, camera-zero screen placement, chosen Z, SHA, and the reusable shared projection + flight keyframes. No world-object screen recentering after scene acceptance.

## Recurring host + companion — LATER, not in first still
If the owner later includes the recurring Concept 4D host and cat, preserve the boy's tall noodle silhouette, messy hair, sleepy half-lidded eyes and awkward demeanor, and the recognizable black cat ears/tail/face. Their world adaptation can be a single rough oversized explorer wrap/robe with one red/coral accent and simple rune charm for the host, with a tiny broken-stone amulet/charm for the cat. Do not impose cream sweater/red scarf unchanged. Keep both separate alpha-complete cards and depth correct; no character assets or poses are approved yet for this world.

## Repeatable production sequence and gates
1. **ONE concept still, scenery-only** with credible hand-drawn style, intended center-of-image interaction, legible split monument, and a physically plausible but partly concealed gateway. Stop for actual visual review before cutout generation.
2. Freeze accepted reference dimensions + actual SHA + composition. Inventory source assets first under the owner's Windows `C:\contentplatform\contentplatform\generated\images` (e.g. a future named `ancient-runes` folder), not Downloads. Reuse preexisting complete art if visually suitable.
3. Plan/harden screen overlaps and depth family sizes before expensive generation; generate **one source-complete layer at a time**, BACK→FRONT, via actual ImageGen/edit/inpainting with genuine transparent pixels where objects are absent. **No Python/Pillow automatic crop/mask/segmentation/SVG tracing as cutout generation.** Audit alpha and visually inspect each.
4. Compose one Windows media-worker still after each accepted layer; compare actual camera-zero against frozen source. Accept distant variation when covered/coherent, but require gate and close/middle silhouettes/placement to match. Save immutable pose JSON, source SHA, asset lineage, and preview receipts.
5. Only then test representative static camera views/clearance, build true horizontal terrain coverage, verify gateway/scene switch or covered-cut strategy, and render a worker-only camera test. Independently verify preview and MP4 on Windows.
6. Only after scenery is approved, add host/cat variants and any motion pieces as independent layers. Do not add people to this opening as a shortcut to world approval.

## Previous proven precedent and remaining technical difference
- Actual shared Windows camera XYZ/yaw/pitch/roll and independent whole-layer animation were proven in forest flights; **reuse**, don't rewrite.
- 2026-10-29 Night City assembled source-SHA-pinned still and then stepped S00→S07 one added scenery item per Windows render/inspect issue; reuse the **one-item-per-step** process. Night City scene road is still a vertical visual preview and a projected true cross-world gate is unimplemented, so neither is evidence of production-quality Ancient Runes flight.
- Current Ancient Runes output: **this concept plan only**, not a generated image, approved art, placed cutout, or video.

## References / governing decisions
- [Selected seven worlds and 4D host](ORIGINAL_ANIMATION_CHANNEL_HOST_4D_AND_WORLD_SELECTION_2026-10-28.md)
- [Cyberpunk variants and physical exit grammar](ORIGINAL_ANIMATION_CHANNEL_CYBERPUNK_PORTAL_VARIANTS_2026-10-28.md)
- [Intro latest sequence override](ORIGINAL_ANIMATION_CHANNEL_FIRST_VIDEO_INTRO_2026-10-28.md)
- [Drone camera and multi-world plan](ORIGINAL_ANIMATION_CHANNEL_DRONE_STYLE_TUNNEL_2026-10-28.md)
- [Complete cutouts + composited portal rules](MULTIPLANE_GENERATIVE_SUBLAYER_AND_PORTAL_RULES.md)
- [Reference-to-scene workflow](MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md)
- [Night City Windows camera-zero assembly precedent](short-production-runs/2026-10-29-night-city-camera-zero-assembly.md)

## Camera-zero image-generation master prompt — 2D hand-drawn Ancient Runes (2026-10-29)

**Status:** Prompt only, for generating a single scenery-only camera-zero reference still; no art accepted by this doc update.

Create **one single, complete 16:9 widescreen illustration** of an original ancient-runes civilization called **“The Ruins That Remember.”** This is the **opening camera view of a 2D animated world that will later be rebuilt as a 2.5D multiplane environment**. The output must be **one full-bleed environment image**, NOT a concept-art sheet, collage, grid, comparison, infographic, storyboard, labeled diagram, character sheet, or set of thumbnails. Show absolutely **no people, human silhouettes, cats, animals, robots, or characters** at this stage. Do not put the title or any explanatory text on the image.

**ART STYLE — THE MOST IMPORTANT REQUIREMENT:** A charming, atmospheric illustration that looks hand-drawn by **one talented but time-limited independent 2D animator** for a short animated film. Use thick, slightly uneven dark outlines, strong readable shapes, deliberately simplified cartoon geometry, flat painted color regions, and only one or two simple cel-shaded shadow shapes per major object. Allow modest sketchy imperfections and asymmetrical stone contours. Large areas of each wall, pillar, step and cliff should be flat solid colors, not filled with realistic textures. The quality should come from **composition, silhouettes, color contrast and scale**, not intricate rendering. Use an attractive handmade 2D cartoon background aesthetic—**not** realistic fantasy matte painting, photorealism, polished anime-studio scenery, airbrushed digital concept art, 3D game environment, CGI, highly textured architecture, or line-heavy comic-book crosshatching. Even tiny details should remain visually simple.

**SETTING AND CAMERA:** Twilight at the entrance to an enormous ruined mountaintop sanctuary belonging to a forgotten civilization. The camera is positioned at approximately human eye level inside the outer ruins, facing forward and slightly upward through broken architecture toward a distant ancient monument. The view is immersive, as if a small flying camera could move **forward, upward and sideways between separate physical pieces of scenery**. The landscape is enclosed and mysterious without feeling claustrophobic. Avoid an empty straight road or perfectly symmetrical corridor. The central destination must feel hidden and discoverable.

**COMPOSITION — distinct near, middle and far silhouettes:**

In the **left foreground**, a gigantic cracked stone **rune stele** leans diagonally inward from the lower-left edge. It occupies roughly the left fifth to quarter of the frame, is partly cropped by the upper edge, and has a striking jagged outside silhouette. Engrave only **three or four oversized, invented angular symbols**, each with a faint turquoise mineral glow. Place a few large simple rubble shapes around its base. This is a real visual foreground obstacle, not a flat decorative wall.

In the **right foreground**, a different-looking **broken pillar and partial stone arch** rise along the outer right edge. Their thick silhouettes irregularly frame the view, with a real visible gap between individual stone masses. Make the right side visually distinct from the left: heavy cracked slabs, a partly collapsed beam, and two or three big rocks instead of repeated identical columns. Keep the center of the frame open enough for visual reading but not as an obviously clear highway.

In the **middle ground**, create a large irregular set of ancient terraced ruins: a low shattered shrine wall on the left, a partly standing wall on the right, and broad broken stone platforms stepping down toward the central destination. Include **one hovering, complete, roughly rectangular stone tablet** engraved with a single large glowing angular rune, slightly left of center or centered at upper-middle height. The tablet should have a clear independent silhouette, visibly floating only a short distance above the masonry. Add **at most two much smaller floating carved stone fragments**, separated in depth and screen position. This is the world's distinctive supernatural feature: the ruins' engraved memories are quietly lifting away from stone, becoming a few physical suspended slabs. **Do not turn this into hundreds of magic particles, sci-fi holograms, swirling neon ribbons, or a giant circular energy portal.**

In the **far middle distance**, a striking monumental **split stone astrolabe / broken sundial** stands on an elevated ruined terrace. It is constructed of **two or three disconnected, heavy chipped stone arcs and an off-center vertical central slab**, *not* a perfect full circle. Only a few broad carvings emit turquoise light. Its silhouette should instantly communicate “ancient impossible machinery” from a small thumbnail. Behind it, faded flat silhouettes of additional ruined shrines and large angular mountain cliffs recede into the distance.

**THE EXIT:** Beneath and slightly behind the broken sundial, design a **small, narrow, physically believable descending stair-vault beneath a fractured stone lintel**. This is the intended future exit for a drone-camera journey. Place it around the lower-middle of the composition, approximately 50–55% across the frame. At this first viewing angle the hovering tablet and some near masonry should partly hide the opening, so the viewer sees portions of the dark arch, top rim and turquoise edge marks but **not a huge unobstructed tunnel**. Its opening is an architectural empty passage, **not an illustrated bright disc, a magical ring, a flat black rectangle, a portal overlay, or a checkerboard transparency pattern**. Preserve the feeling that moving sideways past the tablet would reveal more of the entrance. No need to actually cut alpha in this flattened concept image.

**BACKGROUND:** A simple illustrated dusk sky in broad bands of muted indigo, dusty violet, and pale rust light near the horizon. Distant jagged cliff silhouettes and a sparse suggestion of a lost ancient city, using only large shapes and atmospheric color separation. There should be no floating islands, hovering futuristic cities, huge waterfalls, shining skyscrapers, elaborate sky bridges, laser beams, futuristic technology, or giant glowing halos. The Ancient Runes world must feel different from our separate Floating Islands, Space and Cyberpunk worlds.

**COLOR SCRIPT:** The dominant materials are muted sandstone, dusty ochre, desaturated terracotta and dark earthy brown. Shadows use deep blue-violet and slate-indigo. Magical carving accents are **limited pale turquoise / aged jade**, appearing only on select runes and within the vault rim. A tiny hint of rusty red can appear in stone chips or an old hanging cloth remnant, but avoid bright rainbow coloration. Keep lighting simple: gentle twilight contrast and a few hand-painted warm edge highlights, not volumetric rays or elaborate ambient occlusion. The glowing runes should be small visual accents—not the only thing visible.

**2.5D COMPOSITION DESIGN:** Make it visually obvious that the opening frame could be reconstructed using **five broad depth families**: distant sky/cliffs; far sundial and gateway; middle shrine walls and suspended rune tablet; near leaning stele and ruins; and very-near right pillar and rubble. Let nearer solid shapes hide some parts of farther shapes naturally. Do not cut objects into separated parts or show a behind-the-scenes layer diagram—this must still read as **one beautiful, seamless, finished illustrated opening frame**. Keep major physical forms large and clearly separable for later independently generated complete transparent cutouts. Give central moving-camera objects breathing room. There should be an intriguing but not immediately obvious route toward the partially concealed vault.

**QUALITY TARGET:** Distinctive, slightly eerie, quietly magical, ancient, monumental and adventurous; beautiful because of restrained art direction and bold silhouette staging. The still should look like an individual frame from a **small handmade 2D animation**, something feasible to redraw consistently across multiple shots, **not a lavish AAA fantasy splash screen**.

**STRICTLY AVOID:** presentation-board labels, text, typography, logos, insets, panels, multiple versions, miniature reference studies, people, mascot, cat, character silhouettes, photographic lighting, excessive stone micro-detail, hyperreal moss, hundreds of cracks or engravings, overly ornate temples, generic Roman columns, floating islands, crystal castles, large waterfalls, heroic travelers, neon sci-fi rings, perfect symmetry, polished 3D rendering, and heavily airbrushed fantasy landscapes.

**FINAL OUTPUT:** Exactly **one landscape 16:9 scenery-only image**, ideally at 1672×941 or another true 16:9 resolution. No border and no additional images.
