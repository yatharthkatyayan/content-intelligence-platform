> **2026-10-25 WINDOWS SOURCE/RENDER MILESTONE COMPLETE:** Contrary to earlier local-only asset handoff, one real original 2172×724 arrow source is now installed, catalogued and hash-verified on the Windows media-worker; owner-requested 100-instance multi-depth arrow prototype was actually rendered and independently FFprobe/SHA/frame-verified. **Output:** `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.mp4` (1280×720 H264, 24fps, 9s, SHA256 `074986e6c88cb12bf4ae4e62607290e9f9e34c8903a2643eeda9dbff3e873ab3`). [Full deploy, Windows render, independent QA, exact paths](2026-10-25-lanka-premium-single-arrow-windows-r1-terminal.md). **Only this one of the 16 local premium art files is verified installed on Windows**; preserve local-only markers for all others.

# Battle of Lanka L1 — premium transparent prop production plan (2026-10-25)

## Owner's exact direction
Replace poor-looking code-generated/SVG arrow art with **richly illustrated high-quality original PNG props** matching the owner-provided photographic/painterly reference **Hail of Arrows in Flight**. The owner specified working **step by step** through the Phase 1 batch, beginning with arrow-single variants. Do not silently fill production with crude vector shortcuts. Build real independent alpha cutouts (not black-keyed assets or precomposited scenery), semantically named for future reusable multiplane 16:9 long-form scenes. **Owner approves each step before advancing to subsequent props**. Major Layer 2 remains out of scope.

## Planned asset sequence — 26 unique original sources, not placement count
| Family | Count | Planned canonical category |
|---|---:|---|
| Detailed single arrows | 6 | `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/` |
| Arrow volleys/clusters | 4 | `.../premium/arrow-clusters/` |
| Broken arrows and spear pieces | 3 | `.../premium/broken-weapons/` |
| Torn flags and cloth | 3 | `.../premium/banners-cloth/` |
| Splinters and weapon debris | 3 | `.../premium/debris/` |
| Shields/heavy fragments | 2 | `.../premium/heavy-objects/` |
| Smoke/dust wisps | 3 | `.../premium/atmosphere/` |
| Ember/particle overlays | 2 | `.../premium/particles/` |
| **Total** | **26** | |

Each source can spawn distinct parallax instances at independent XY/Z, rotation, aspect-aware scale, motion and blur, while avoiding recognizably identical repeated silhouettes. Major Layer 1 still uses eight semantic depth bands, each with many independent positions: micro atmosphere, hero arrows, near volley, broken weapon debris, cloth/banner, mid volley, heavy objects, smoke exit veil. Depth band ≠ one opaque planar card. The path navigates true gaps and never resets/recenters props.

## Arrow family — work in order, visual review before continuing
1. `arrow-single-01-iron-bodkin-crimson-fletching.png` — **first** premium hero arrow: ancient South Asian battlefield-inspired design, worn dark hardwood shaft, bound tapered iron point, muted brick-crimson feather fletching, rough leather lashings, subtle realistic edge wear. Isolated complete single arrow, **transparent RGBA**, no shadow, no particles, no text and no background, full silhouette visible. Reference: owner's multi-arrow photographic/painterly collage, but create a distinct original single arrow.
2. `arrow-single-02-wide-blade-bronze-saffron-feathers.png` — broad blade, burnished bronze fittings, saffron fletching.
3. `arrow-single-03-slim-piercing-dark-iron-black-feathers.png` — narrow long point, dark iron and umber-black feathers.
4. `arrow-single-04-barbed-iron-rust-red-fletching.png` — carefully distinct barbed tip.
5. `arrow-single-05-recurve-broadhead-aged-copper-fletching.png` — short broadhead, aged copper and tawny feathers.
6. `arrow-single-06-long-shaft-ceremonial-gold-ochre-feathers.png` — longer shaft, subtle restrained gold bindings, ochre feathers (battle-used, not fantastical neon).

## Quality and operational gates
- Generate native detailed high-quality transparent image assets rather than programmatically drawing SVG arrows; original controlled illustrations and reusable alpha are the priority.
- Verify real transparency, single-subject silhouette with clean feather edges, distinct head+shaft+tail, adequate crop-safe padding, fine texture and material coherence at native resolution. Prefer one arrow per file; clusters are a **separate** family.
- Preserve the existing 25/95 low-fidelity procedural PNGs and r1/r2 outputs as immutable history; premium originals use **different** semantic paths. No re-render, remote GPU, publish or Layer 2 work is authorized in this asset-generation step.
- The image produced in ChatGPT does **not automatically exist on the Windows worker**. Copy/register/hash-check on the host only after the actual image is available there; never claim it is already in `generated/images` or indexed. Record current status truthfully.
- Add owner approval/actual asset origin, content SHA, alpha status and final host path when verified. First step: create and visually review arrow 01 only; then iterate arrow 02–06 and the remaining families.

## Step 1 completed locally: detailed arrow-single-01 extracted with source alpha

- **Asset:** `arrow-single-01-iron-bodkin-crimson-fletching.png`; locally verified `/mnt/data/arrow-single-01-iron-bodkin-crimson-fletching.png`; **1209×555 RGBA**, transparent background (82.21% alpha-zero pixels; all four corners transparent), **187,953 bytes**, SHA256 `8ab56952f52ae1d11f6f8b215508957423140a72f9006ccff4fa7761a7b7cdb1`.
- This step **precisely isolated a single detailed arrow from the owner's provided `Hail of Arrows in Flight.png` RGBA reference**, preserving its original feather/wood/metal pixels and feather-tail motion smear; additional overlapping arrows were masked out. The result is a standalone high-detail reusable prop with genuine transparency, not a repainted SVG or an entire volley collage.
- Two image-generation attempts produced labelled **contact sheets**, not isolated ready-to-render assets, so those are **not counted as approved individual props**. The reusable Arrow 01 is the manually isolated reference-based PNG described above, pending owner's visual acceptance.
- Candidate future Windows host path **(NOT physically copied yet)**: `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/arrow-single-01-iron-bodkin-crimson-fletching.png`. Do not mark catalog registration, Windows asset copy, r2 material use, or image-generation provenance incorrectly.
- **Next stage after review:** create Arrow 02 as a distinctive **broad bronze/saffron fletched** transparent asset. Work one source at a time; do not move to clusters or major Layer 2 while first six singles are unreviewed.

## 2026-10-25 proposed visual walkthrough: eight overlapping depth zones

**Design proposal only; no new render, code edits or user approval asserted.** The intended film remains long-form 16:9. Major Layer 1 should read as *one continuous cinematic camera pass through a physical volume*, not a sequence of full-frame image replacements. All counts below are approximate screen placements, not unique art files. Existing asset plan remains 26 distinct premium transparent sources. World-fixed depth anchors, continuous forward camera with meaningful XY turns and real gaps remain authoritative; selected moving arrow/cloth/particle animations can move relative to those anchors as separately timed effects.

1. **Micro atmosphere:** 80–140 small dust/ash/ember sprite instances sourced from the two reusable particle overlays. Some fine specks in focus, others near-camera bokeh; keep majority of view legible. Present throughout flight.
2. **Hero foreground arrows:** 3–5 very large, detailed single-arrow near misses with wrought iron tips, wooden shafts and frayed feather tails. A close arrow can take 35–70% of frame width, but never permanently obscure the flight corridor. Strong sound-led whoosh and parallax; fly around the arrow rather than hard cutting.
3. **Near irregular arrow volley:** 6–10 staggered cluster placements from four high-quality arrow cluster sources, layered with a few singles. Direction mostly coherent with asymmetrical holes; camera threads a real diagonal aperture between groups rather than a uniformly filled flat texture.
4. **Broken weapon and debris cloud:** 12–20 significant isolated pieces generated by placements from three broken-weapon and three debris sources: snapped shafts, spear fragments, splinters, and dull metal shards. Vary tumble rate and camera-relative blur. A large splinter passes the lens while smaller chips recede.
5. **Torn flags and cloth:** 3–6 placements from three premium cloth/banner sources, including one imposing frayed crimson pennant and saffron strips off the edges. Slower cloth ripple creates a visual breather between fast volleys. Keep holes between banners.
6. **Deeper second volley:** 8–12 smaller staggered cluster placements plus singles reusing the same arrow families. Recede into haze with softened contrast; camera steers upward and sideways through staggered trajectories rather than seeing repeating identical clusters.
7. **Heavy battle remnants:** 4–7 prominent shield/wheel/wood-spoke placements based on two heavy-object sources plus earlier debris sources. Very near rim or chariot piece passes outside the center; material weight and restrained rotation should suggest physical scale.
8. **Dust-and-smoke exit veil:** 6–10 low-opacity overlapping smoke/dust treatments sourced from three transparent atmosphere assets, with tiny embers continuing. They part to frame a warmer larger environment where **Major Layer 2 will eventually become visible**. Do not render armies or named characters yet.

**Proposed long-form rhythm:** roughly 18–22 seconds for this complete camera traversal as an initial creative target, unlike the older 10-second engineering demonstration. Suggested overlapping emphasis windows: 0–2s dust/giant arrow; 2–5s volley; 5–8s debris; 8–11s torn fabric; 11–15s distant volley; 15–18s heavy fragments; 18–22s atmospheric opening. Sublayers persist/overlap naturally, do not appear/disappear at these exact boundaries.

**Look:** rich iron/bronze and wood texture, battered brick-red and saffron cloth, golden dust, charcoal smoke, distant amber light; strong size variety, depth-related focus and uneven distribution, not a wallpaper of tiny arrows or a field of huge obstacles. Avoid 2D flat-card giveaways and near-opaque all-screen overlays. Keep scene objects independent with transparent alpha; only the ultimate distant landscape matte may be opaque. Do not accept the earlier low-fidelity SVG/procedural visuals as artistic reference.

**QA:** no extended empty skies; near/mid/far props simultaneously visible in some frames; meaningful XY deviation; continuous camera Z; no plane recenter; no physical collisions; at least one readable sightline toward the later battlefield. This is a proposed visual director storyboard, not completed or approved footage.

---

# FULL PRODUCTION STORYBOARD — MAJOR LAYER 1 / FOREGROUND CHAOS
**Added 2026-10-25, in response to owner's request to preserve the complete sublayer-by-sublayer artistic vision.** This is a *proposed detailed creative treatment*, not evidence that this quality has already rendered, and is separate from the earlier rejected primitive r1/r2 artwork.

## A. Film identity, geography and camera logic

**Format:** intended final work is a horizontal **16:9 long-form cinematic Battle of Lanka sequence**, not a 9:16 Short. Plan native 1920×1080 first, consider 4K source assets for hero close-ups. The foreground is the opening major layer of a larger continuous scene; its initial traversal target is **18–22 seconds** (flexible editorial target, not an exact stop-time invariant). The second major layer—actual Vanara/Rakshasa fighting—must not be generated or faked into first-layer deliverables before separate approval.

**Core visual illusion:** we're a small agile camera moving through a single coherent battle *volume*. Eight “sublayers” are SEMANTIC/DEPTH ZONES, **not eight stationary full-screen paintings and not eight consecutive cuts**. Every major prop is independently cut out on true RGBA and placed at an absolute world `x,y,z` anchor. Many distinct props within one zone occupy slightly different Z depths, overlap other zones' Z spans and have distinct scales and angle. Camera alone drives most parallax; selected arrows, wind-driven fabric, and fragments may have their own deliberate animations. Do not move all objects onto the camera or re-center a plane after crossing it.

**Visual objective:** rich believable aged wood, battered steel/iron/bronze, detailed crimson/ochre feathers and flags, burnt ochre dust, soot-black smoke, flecks of ember. The user-supplied “Hail of Arrows in Flight” reference sets the DETAIL standard. **Never replace this with low-fidelity SVG/programmatic flat arrow art or a repetitive arrow wallpaper.**

**Battle geography:** projectile flow should imply arrows crossing the battlefield rather than arbitrary 360° rain. Suggested screen-space axis: arrows generally streak from distant upper-left toward near lower-right, with some crossing from a competing direction. Keep arrowhead orientation synchronized to velocity; not all arrows have the same rotation. Disturbed debris spreads outward from a not-yet-visible shock/impact zone. Cloth trails in a coherent crosswind. Scale/blur/contrast vary with depth: not all assets crisp and not all similarly sized.

**Lighting/cinematography:** warm dust-filtered evening light from high-right; partial gold rim highlights on metal and feather edges; shadowed near-camera iron/wood with high texture; darker soot at left/bottom and bronze/amber break in the far atmosphere. Single world-consistent light direction, no glowy neon, no flat orange gradient, no empty monotonous sky. The opaque far environment plate is allowed ONLY as the final background, never baked into a reusable foreground prop.

**Camera continuity:** forward positive Z advances without per-band stops or hard cuts; cinematic smooth X/Y steering can go up, down, sideways, diagonal through actual open gaps anywhere in the plane. Favor a slow opening push, a purposeful mid-shot weaving acceleration, then a small deceleration toward the smoke reveal. Retain movement through bands: a nearby object can exit frame by parallax while distant objects were already visible. Plan path against alpha/geometry to avoid apparent physical collisions, teleporting occlusions, and abrupt Z-based sprite disappearance. Avoid huge side views of billboard-flat cutouts. Do not rotate objects solely to face the camera at every instant.

### A1. Spatial organization (designer-relative depth percentage, NOT hardcoded renderer Z)
| Zone | Physical Z band | Primary perception | Planned crossover |
|---|---:|---|---|
| 1 micro atmosphere | 0–15% plus sparse throughout | particles nearest lens | continues across all zones |
| 2 hero arrow flybys | 8–28% | extreme textured near misses | distant volley behind |
| 3 near volley | 20–42% | several independent arrow swarms | splinters glimpsed ahead |
| 4 broken weapon debris | 34–56% | impact fragments moving in air | torn banner visible behind |
| 5 crimson banners / cloth | 46–67% | large soft fabric framing | deeper arrows glimpsed between tears |
| 6 second deep volley | 57–78% | perspective streams into haze | massive fragments silhouetted |
| 7 heavy wreckage | 71–90% | shield/wheel/armor material weight | dust opening beyond |
| 8 smoke/dust threshold | 83–100% | translucent atmospheric passage | environment beyond, Layer 2 *not rendered* |

The bands overlap intentionally. An 18–22 second flight can emphasize each for different periods without making others vanish. Exact real XYZ and safety apertures are determined by scene composition, not these approximate percentages.

## B. Sublayer 01: micro atmosphere / near-lens debris
**On-screen impression:** the viewer opens inside dirty, smoky air. Tiny pale-grey ash specks, charred splinters and rust-orange embers drift past at different rates, with 1–2 occasional floating near-lens flecks becoming softly unfocused. A large arrow silhouette is already discoverable *behind* this dust—never a black/empty start. A few grains pass below the camera as if flying close to the ground.

**Sources and instance plan:** 2 unique alpha particle-overlay sources from the approved 26-asset bank, potentially expanded into about 80–140 tiny sprite instances or procedural emitters that reference those textures. This is instance count, NOT asset count. 75%+ of the frame should remain legible; avoid a persistent confetti field.

**Scale & depth:** micro particles 1–10 screen pixels in medium depth, a handful reaching larger softly blurred near-camera patches. Layered uneven clusters, not regular screen-space grid. Opacity is low except very few light-catching flecks.

**Motion & reveal:** dry wind moving laterally and upward, stronger near-camera relative sweep from parallax, occasional tiny velocity flutter. When the camera pushes through, the first great arrowhead in Zone 2 becomes prominent. A soft wind texture builds under the first arrow's eventual whoosh.

**Failure modes:** fake cosmic stars, uniform colored particles, opaque dust, equally sharp specks, unnecessary bright glows.

## C. Sublayer 02: giant detailed hero arrows / near misses
**On-screen impression:** a giant worn iron arrowhead approaches on the upper-right, its nicked blade and leather bindings crisp enough to read; its dark wood shaft recedes diagonally to large tattered crimson feather flights. It cuts *past*, partially outside the picture. Another arrow passes much lower, while smaller shafts remain far beyond. The camera banks up and left into a real opening rather than centering the next prop.

**Sources/placements:** all **6 unique detailed singles**, each one standalone PNG, 3–5 prominent placements in the opening flyby plus later reuses. Distinct heads: bodkin iron/red feather; broad bronze/saffron; slim dark iron/black; hooked/barbed iron/rust-red; copper broadhead/tawny; long battle-used shaft/gold-ochre. Arrowhead shape must be recognizably different at medium scale.

**Size:** a hero single may span roughly 35–70% of frame width during its close pass (and can be cropped at edge intentionally), other mid singles only 8–25%; never pack four 70%-width arrows into the middle at once. Preserve sharpest detail on a momentarily readable hero tip and tasteful direction-specific motion blur during high-speed passes.

**Movement:** the camera's XY+Z drift contributes parallax, but animated arrow trajectory contributes actual physical flight. Feather tails lag direction correctly; the front arrow is not a static sticker sliding across screen. Audio concept: 1–2 distinct rushing air/whistle passes, appropriately directional.

**Handoff:** as nearest arrow sweeps behind camera, a multi-depth swarm becomes clear at the back of the screen. No transition wipe and no abrupt change of lighting or background.

## D. Sublayer 03: near arrow hail / irregular volley
**On-screen impression:** a broad incoming rain of arrows like the owner's reference, with perhaps one loose outer stream at upper-left, an intense middle-right bunch and tiny scattered distant paths. Arrowheads point consistently toward the threat direction but possess slight natural spreads, different sizes, shadow tones and feather patterns. Negative-space lanes remain between swarm groups.

**Sources/placements:** 4 *different* RGBA arrow-cluster PNGs (loose/dense/divergent/crossing), approximately 6–10 separate overlapping group placements. Add occasional isolated singles to prevent repeated cluster silhouettes. A cluster may contain dozens of arrows; 8 cluster placements is not “8 arrows”.

**Perceptual depth:** near groups 25–45% frame scale, medium group 10–30%, far groups 3–12%; atmospheric haze reduces small remote arrow contrast. Avoid repeating a cluster at exactly the same opacity, rotation, or scale. Some arrows are barely visible through smoke.

**Camera/action:** camera flies forward while steering along an oblique actual gap between two groups, with arrow shafts rushing past both sides. A few distant metal/wood fragments become visible through the hole—leading visual anticipation into Zone 4.

**Failure modes:** single flat full-screen cluster; identical cloned arrow positions; projectiles pointed opposite velocity; arrowheads pop out as they cross Z.

## E. Sublayer 04: broken weapons / impact debris
**On-screen impression:** airflow becomes rougher. A splintered wooden spear shaft tumbles at left; a partially bent iron arrow tip spins behind it; tiny chipped bronze flecks and feathers scatter off to the right. One long wooden fragment sweeps close to lens while smaller pieces suggest a shockwave outside the field of view. There is no requirement to show people or gore in Layer 1.

**Sources/placements:** 3 distinct broken arrow/spear source cutouts and 3 distinct general debris groups; place 12–20 major fragments at varied XY/Z, plus a restrained sprinkling of tiny chips. Avoid mirroring full debris groups mechanically.

**Scale/motion:** main shard can briefly occupy 15–30% of frame width; smaller chips occupy 1–8%, staggered in depth. Angular velocity different per size; medium fragments rotate visibly but must not look like spinning playing cards. Heavy shafts accelerate slower than splinters.

**Sound:** wood crack/splinter plus subdued metallic rattles could support the moment, without making every chip its own exaggerated crash.

**Handoff:** beyond these fragments, the torn crimson upper-left banner begins to emerge. Camera moves below an upper debris swirl, not cuts to the banner.

## F. Sublayer 05: flags, torn cloth and pennants
**On-screen impression:** large ragged crimson cloth occupies the upper-left; backlight catches individual threads and dirt. One orange/saffron pennant crosses lower-right. A snapped standard edge and drooping rope appear in nearby depth. The wind shapes fabric organically: broad slow waves, little fast jitter at frayed tips.

**Sources/placements:** 3 independently alpha-masked fabric/banner sources, ~3–6 instances. One hero pennant 30–55% frame width, remaining flags 10–30% and placed at different Z. Each contains substantial genuine holes between pole, fabric, and frays. Don't create one unbroken red overlay.

**Pacing:** after hard straight projectile passes and violent debris, cloth takes a deliberate visual breath. The camera tracks beside the cloth and then steers around its back edge; secondary distant arrow volleys remain visible through tears and open gaps.

**Cultural design:** use grounded epic Indian battle symbolism carefully; don't assign speculative named deity/character iconography as canonical facts. Materials are war-worn, not clean festival flags.

**Failure modes:** transparent fabric with opaque rectangular background, frozen unchanging cloth, fake cloth sliding over screen at fixed size.

## G. Sublayer 06: distant recurring volleys / depth bridge
**On-screen impression:** beyond flags is a massive spatial field of repeated arrows but at very different distances. Fine arrow silhouettes stream toward the yet-unseen conflict. Warm haze softens far edges and gives clear distance. One larger isolated arrow skims the edge as a continuity anchor from Zone 2.

**Sources/placements:** reuse existing 4 clusters + 6 singles; approximately 8–12 *smaller* cluster placements across independent Z, with scattered singles. No extra source art necessarily required.

**Perspective:** make far cluster strokes less contrasted and sometimes softly blurred, not simply shrink 4K images uniformly. A broad arrow volley remains coherent in direction, progressively vanishing into gold-grey dust. Layers closer to lens occlude far clusters appropriately.

**Camera:** continue forward while rising and swerving sideways to the thinnest real route; new shield/chariot fragments grow slowly from far-side shapes. Never reset XY to center between volleys.

## H. Sublayer 07: substantial wreckage / material gravity
**On-screen impression:** a cracked ornamented shield rim fills part of lower-left, while the curved edge of a shattered chariot wheel crosses upper-right. Splintered spokes, a fallen standard fragment and occasional bent blade show the violence and age of the battlefield. These are distinct, weighty materials unlike fragile sparks.

**Sources/placements:** 2 original premium heavy-object PNGs (damaged Indian-style shield and fractured wheel/chariot element), supported by earlier broken weapon/debris cutouts. Roughly 4–7 prominent large placements. A hero object may occupy 25–60% of one EDGE but avoid blocking the central reveal throughout.

**Motion and physics:** slow controlled tumble, some inertia and gravity, minor motion blur. One piece flies through in foreground as camera makes a subtle opposite-direction pass; don't use a parade of identical hovering wheels that seems physically impossible.

**Camera/reveal:** steer around a near shield, potentially through genuine open space between splintered spokes (only when alpha clearance allows), and show a brighter smoke break beyond.

## I. Sublayer 08: translucent smoke/dust threshold
**On-screen impression:** chaos thins as the camera reaches brown rolling dust clouds with charcoal smoke curls and softly scattered warm light. A few embers still drift at the edges. This smoke frames a panoramic opening suggesting miles of activity but no literal character render yet. The feeling is an inhalation before the major battlefield reveal.

**Sources/placements:** 3 unique smoke/dust RGBA cutouts expanded to 6–10 distinct partially overlapping positioned/animated instances, plus previously used particle textures. Soft feather edges, true fractional alpha, spatially separated depth; NOT a single opaque smokey rectangle.

**Movement:** slower turbulence, layers cross one another in differential parallax, mild light scattering as camera advances. Open sightline moves from an angled gap to a widening exit aperture; avoid a midair black fade or cut.

**Exit contract:** finish with a naturally opening corridor that can be joined to a future separately authored Major Layer 2 without an obvious jump. Until that layer exists, depict only atmosphere/distant environment, not invented warriors or the Rama/Ravana showdown.

## J. Continuous time/choreography proposal

| Film time (illustrative) | Camera + primary emphasis | Already visible / following zone |
|---|---|---|
| 00–02s | slow push with floating ash; giant hero arrow begins near miss | back silhouette of first volley |
| 02–05s | accelerating forward weave and lateral/vertical steering through arrow streams | debris glints behind arrow groups |
| 05–08s | travel under tumbling broken shaft, through fragmented spear/metal field | first torn flag shape behind |
| 08–11s | slow graceful bank around flag and cloth strips; fabric breathes | more arrows through banner opening |
| 11–15s | regain speed through smaller far volley, rise/diagonal sweep | shield/wheel silhouettes become clearer |
| 15–18s | controlled close pass between heavy parts while retaining a safe aperture | soft smoky light opening |
| 18–22s | ease slightly as translucent smoke parts, continuous forward movement retained | future Layer 2 geographic threshold |

These time windows **overlap**; no full-screen hard cuts, per-zone stops, resets or forced sequential disappearance. Exact timing should be tuned after premium-asset compositing and real decoded frames. Camera may accelerate/decelerate globally without coming to rest at each band.

## K. Art assets, scene count and library rules

The owner-selected first asset tranche is **26 unique premium RGBA source images**: 6 single arrows, 4 arrow-cluster variants, 3 broken weapons, 3 flags/cloth, 3 debris, 2 heavy objects, 3 smoke/dust and 2 ember/particle overlays. These can produce **many more independent stage placements** (~40–65 conspicuous medium/large props PLUS distributed small/particle instances) in the authored world. Do not confuse source file count with object-count or infer that 26 assets mean 26 flat slides.

Each asset must be independent and semantically named, have alpha verified through edge sampling, unique readable silhouette, suitable bounding box and ample margins, provenance/origin, resolution, SHA-256, dimension and classification. Keep canonical files under `generated/images/props/ramayana/lanka-foreground-chaos/premium/<family>/`. Preserve all r1/r2 procedural files and original user input without destructive rename. Chat image output isn't automatically present on the Windows media worker: host copy/catalog and independent hash validation must precede host-render claims.

## L. Sound and finishing conception (not yet produced)

- Distant low battlefield rumble as a continuous environmental bed; NOT an orchestral over-score covering texture.
- Short localized arrow passes near Zone 2 and 3, low wood-splinter snaps/metal clinks for Zone 4, cloth flap for Zone 5, deeper distant rush for Zone 6, restrained heavy creak/crash for Zone 7, softened wind through exit smoke.
- Sound space changes with camera depth/distance; far sound should not be as loud/dry as near misses. Music can develop after sound-design test; no track is currently selected or licensed.
- The finished long-form scene should include credible motion on the illustrated sprites (not just moving cutouts), depth-related blur, warm coherent grade, mild dust/light diffusion; avoid neon, excessive flash cuts, camera clipping and randomly dropped sprites.

## M. Non-negotiable review checklist / acceptance gates

1. Native landscape frame with perceptually full composition: no multi-second mostly empty sky; at some frames near, middle AND far assets are visible simultaneously.
2. High-fidelity detailed painted/photorealistic-looking prop artwork resembling owner's quality reference; **rejected r1/r2 procedural arrows are not a visual baseline**.
3. True transparent alpha on all independent foreground objects, sensible feather/cloth edges and no unwanted opaque matting, halos or residue.
4. Large, medium, small distribution with asymmetric space and 3D-like occlusion; never uniform screen density, identical rotated clones or pile of flat billboard textures.
5. Continuous camera forward Z and smooth significant X/Y path, no momentary per-layer stop, no recenter. Valid apertures checked on candidate camera path; don't fly through a solid spear/shield.
6. Animations physically motivated: projectiles point along movement, cloth waves in one wind, splinters tumble naturally, dust remains lower-energy.
7. Subtle coherent atmosphere and one lighting direction across all eight depth zones; no flat orange gradient or fake “stars in space”.
8. Strong succession of reveal ideas: intimate danger → quantity of volley → aftermath → organic flags → depth/scale → material wreckage → smoke doorway.
9. Designed future join to Major Layer 2 without actually drawing the armies or character payoff in this asset/build phase.
10. Immutable versioned outputs; production claims require a *real* Windows worker return, FFprobe duration/resolution/FPS, SHA verification and decoded early/mid/late frames before owner approval.

**Immediate next work authorized by owner in this chat:** generate the six individual premium single-arrow assets only. Remaining 20 art assets, actual film render, deployment, sound and Major Layer 2 are future steps.

## 2026-10-25 single-arrow art tranche completed — six separate real-alpha PNGs

**User authorization:** complete all 6 single arrows now, in one batch. This explicitly supersedes the earlier one-at-a-time approval gate **for this arrow-single tranche only**, not for the other 20 props, full film render, or Layer 2.

**Production truth:** The image generator returned a polished six-row **high-detail contact sheet** despite requesting independent images. To obtain reusable individual props, six arrow silhouettes were cropped **one per row** from the generated art and the black matte was extracted into transparent RGBA with connected-component foreground isolation, feather-edge softening and safe transparent margins. A checkerboard review confirmed six distinct full arrows and no labels/insets/rectangular backgrounds within the isolated props. This is source-accurate extraction of freshly generated artwork, **not six independent native generator outputs**; fine hairline/feather-edge matte should be rechecked over the final graded battlefield.

**Canonical local deliverable:**
- Zip archive of six arrow files + JSON SHA manifest: `/mnt/data/lanka-foreground-six-transparent-arrows.zip` (1,003,266 bytes).
- Independent files under `/mnt/data/lanka_foreground_arrow_singles/`.
- Checkerboard visual-QA montage: `/mnt/data/lanka-arrow-singles-six-checker-review.jpg`.
- Intended future Windows worker library location (PENDING actual transfer and host hash registration): `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/`.
- Pre-existing earlier **owner-reference-derived** Arrow 01 is additionally preserved at `/mnt/data/arrow-single-01-iron-bodkin-crimson-fletching.png`, 1209×555, SHA `8ab56952f52ae1d11f6f8b215508957423140a72f9006ccff4fa7761a7b7cdb1`. This is separate from the new catalog-derived Arrow 01 and its filename in the isolated six-pack.

### Exact six new art sources (all alpha-cutouts)

| ID | Actual PNG filename | Resolution | Bytes | SHA256 |
|---|---|---|---:|---|
| 01 | `arrow-single-01-iron-bodkin-crimson-fletching.png` | 1105×165 | 144234 | `ebbff05f36198829a32b7ba911370c5c4ee58b54d3e6a45bf23618897f5a18c2` |
| 02 | `arrow-single-02-barbed-steel-saffron-fletching.png` | 1105×169 | 180064 | `004d5cc8784f48165157fcfffeee1bd365fe7b3ea978c9d63da017c5326acfb1` |
| 03 | `arrow-single-03-heavy-bodkin-black-cream-feathers.png` | 1105×164 | 178679 | `66265f26f19cf824eb034a9ca1922aa7a50a59e0335355f7bb36284c24b12ab4` |
| 04 | `arrow-single-04-razor-barbed-red-white-feathers.png` | 1105×165 | 159685 | `027ad723e515917da83bee1e9a1ea16eb50ed3717887bf55942a7e28a9deb0a4` |
| 05 | `arrow-single-05-ember-tipped-crimson-fletching.png` | 1105×167 | 167419 | `18940675c8a388a2faf86917cbedb5bedcd6047a485af34c5a6abc81ba190747` |
| 06 | `arrow-single-06-engraved-bronze-ivory-feathers.png` | 1105×178 | 175188 | `3cc8054bb2f676d936479e0d7ba128b5de02b033d68fdcd2c90a8c5bd79890df` |

**Observed alpha QA:** all six files are in RGBA mode; both alpha extrema 0 and 255 are present; four corners are transparent; ~72–77% of each transparent padded sprite canvas has alpha zero; visible arrow shafts/heads/fletching remain in the middle. Exact per-file metadata/hashes are recorded in the `manifest.json` included in the zip. These strips are ~1105px wide: adequate for many mid-depth placements, but for very close-up 1920px hero arrows consider the higher-vertical-resolution owner-reference-derived Arrow 01 or additional source-specific high-res generation; simple upscaling will not create genuine detail.

**Artwork editorial caveats:** Generated 05 visibly has ember/fire energy and is therefore not simply an aged-copper realistic arrow as originally envisioned. Generated 06 has ivory/cream feathers instead of the planned ochre. Names above are updated to reflect **actual pixels**, not aspirational original names. Owner may choose whether to allow the fantasy ember arrow or substitute a grounded copper-tawny alternative. No new lore claims about specific canonical Ramayana weapons.

**Completion boundary:** six PNG **source assets are locally created and QA-reviewed**, NOT copied to the owner's Windows worker, not independently registered in its reusable image catalog, not confirmed accessible to the existing media-worker renderer, and not incorporated into an on-host MP4. Do not mark those later integration steps done. Keep existing proof videos and 25/95 procedural props immutable. Next proposed tranche when asked: 4 alpha arrow-cluster sources; final integrated Layer 1 remains unrendered with premium art.

## 2026-10-25 OWNER CLARIFICATION — Blender-style source prop vs many instances

This supersedes any assumption that a generated multi-arrow collage is the correct fundamental unit of flight. **An individually alpha-isolated arrow PNG is a reusable source asset**, and each placed arrow is an **independent instance** referencing that image, much as a Blender object can share mesh/material data. Changing one placement's world X, Y, forward-Z depth, angular orientation, on-screen scale, opacity or optional trajectory/blur does **not** generate a new art file or change the source. Different depth bands reuse the very same image at different transform/size/angle settings. One uninterrupted forward-Z camera weaves through true projected/XY gaps; stable background world anchors are not re-centered on layer crossing.

Explicit latest priority: visually audit *all generated relevant arrow images*, deduplicate byte-identical aliases, register well-described sources under the categorised `generated/images/props/ramayana/lanka-foreground-chaos/premium/` structure with SHA, source provenance, tags, and searchable categories, then build a playable first **single-arrow-instancing-only volley** proof. Independent arrow instances are the main depth engine. Previously generated volley-cluster images should be catalogued as optional distant decorative cards ONLY, not fake individual 3D arrows. Preserve originals, the earlier accepted cinematic camera POCs, all published shorts and previous r1/r2 video files.

The current chat execution environment can construct a local registered asset pack and video. It is **distinct from the Windows worker's generated/images mount**; do not claim host installation until an authorized host transfer completes with SHA parity. User has not requested Layer 2 or a new full long-form master.

## 2026-10-25 actual arrow source-register + independent-depth instance motion proof

**Direct owner clarification:** use the single RGBA arrow exactly like a Blender prop: the source art is an immutable shared asset, while any number of scene records can set independent X/Y/Z, size, orientation, opacity, animation and sublayer. Do not substitute a flattened multi-arrow collage for independent near/mid/far projectile objects.

**Image audit completed:** inspected montage of 16 suitable high-detail PNG art sources and measured file modes / alpha. Unique semantic registry contains:
- 8 solo-arrow sources (6 earlier arrow PNGs + 2 new 2172×724 high-detail solo props);
- 4 multi-arrow compositions as optional *distant-background cards*, not individual spatial entities;
- 1 torn crimson banner, 1 battle-shield, 1 chariot wheel fragment and 1 smoke/dust source.

Aliases: older filenames `arrow-single-02-wide-blade-bronze-saffron-feathers.png` etc. are byte-identical to canonical generated six-pack names; old originals are retained, and no SHA-duplicate is counted twice. Semantic paths under `generated/images/props/ramayana/lanka-foreground-chaos/premium/{arrow-singles,arrow-clusters,banners-cloth,heavy-objects,atmosphere}/`. The new **16-entry searchable local catalog** is `generated/images/_library/lanka-foreground-chaos-premium.json`, with source filename, new canonical filename, ID, description, provenance, full SHA256, dimensions, alpha role/tags and usage. Idempotent script `tools/register_lanka_props.py` confirms exact source-destination SHA parity before non-destructively copying.

**Real local film proof r1:** 66 independent instances of a *single high-res arrow image*, 6 overlapping depth bands, 9 seconds at 1280×720 /24fps, continuous XY+Z camera and per-instance size/rotation. Render completed but QA saw late-stage sparsity: last sampled frame only 7 visible arrows; retained `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-r1.mp4` as intermediate artifact, not recommended composition.

**Improved local film proof r2 (current review variant):** 100 independently transformed instances of exactly **one** premium arrow source, `arrow-single-07-dark-iron-crimson-feathers-high-detail.png`, SHA256 `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`. Six interleaved volumetric depth bands, world coordinate and differing scale/rotation/flip/opacity per copy, smooth moving XY and continuous Z camera. Conservative oriented bounds checked at plane-crossing when scattering the objects; the scene records do not recenter props during flight. H264 movie **actually rendered locally**:
- `/mnt/data/lanka-prop-register/generated/videos/lanka-arrow-single-instanced-multidepth-16x9-r2.mp4`
- **1280×720 16:9, 24fps, 9.000s, 216 frames, silent**, 11,850,924 bytes, SHA256 `f45e527189c547b5f340959eb15df7ebcb7eb70b42dd12173b37709a37578ad2`.
- Independent FFprobe confirmed codec/dimensions/FPS/duration.
- Sampled visual counts r2: frame1 95, frame50 81, frame110 65, frame170 46, frame215 35 (vs r1 late7), so density persists later. Five decoded review frames saved to `/mnt/data/lanka-prop-register/volley-r2-frame-review.jpg`.
- Exact scene manifest `scene-plans/lanka-arrow-single-instanced-multidepth-16x9-r2.json`, SHA256 `8745251230c77ad852089bbfb779904bf203724b5af0a2a96353c2f212da8670`.
- Actual original art remains a 2D cutout; “rotation” means in-plane 2D angle/flip, **not** genuine 3D yaw with recovered side/back geometry. Detailed arrow-shaped mid/far billboards appear convincing in sampled frames; air motion/sound are not yet a cinematic final. Warm background is a preview matte, NOT an arrow source background.

**Durable artifacts produced:** complete original-byte 16-source + metadata/catalog + helper scripts + 100-instanced scene bundle `/mnt/data/lanka-foreground-prop-register-v1.zip` (15,532,208 bytes); lightweight 8 solo-asset + code+catalog+scene bundle `/mnt/data/lanka-arrow-single-props-and-scene-r2.zip` (2,391,661 bytes). Both bundles were also uploaded successfully to the user's persistent Library folder **Content Platform / Lanka Foreground Props** for future retrieval. Original input files unchanged.

**CRITICAL Windows separation:** these are **locally staged and locally rendered inside this conversation**, not on the owner's Windows media-worker. The Windows `generated/images` asset catalog and production worker have not received the new binaries and the 9s proof is not an on-host Windows MP4. Integrating this source-based sprite instancing logic into `media-worker/app/battle_foreground_multiplane.py`, transferring premium PNGs to the host with hash verification and rendering a new immutable Windows output remain future explicit follow-up tasks. No Layer 2, story character, final master or publication was created.

**Next high-value iteration:** after user reviews the r2 MP4, optionally add real arrow trajectory animation, richer spatial camera path, occasional close near-misses, independently animated shaft/feather treatment, genuine fog and war acoustics. Replace preview's procedural backplate only as part of dedicated image/scene planning; do not repeat the earlier tiny-primitive r1 visual mistake.

## Owner explicitly invoked Windows control-agent execution — 2026-10-25

The owner's correction is binding: the Windows/GitHub-backed control-agent **is accessible** and must be used; do not claim otherwise or ask for it again. Control [#7263](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7263) returned `LISTENING` from Windows. Action is to render the 100 independently XY/Z-instanced high-resolution arrow props on the **Windows host**, so the user can open the output in Windows Player. The prior local `/mnt/data` sample is not a substitute.

### Current integration implementation
- Byte-accurate source arrow `arrow-single-07-dark-iron-crimson-feathers-high-detail.png` originally from the 16-item local asset audit, 2172×724 true RGBA, SHA256 `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6` embedded in active GitHub feature branch under `media-worker/assets/lanka/` via Git blob SHA `602382324219e29a2cb87fca7d2b4a7a3d68278e`.
- New isolated Python module `media-worker/app/lanka_premium_arrow_volley.py`; fixed POST `/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r1/render`, application router and allowlisted `media.multiplane-depth-travel.lanka-premium-arrow-volley-r1.render` Windows control action. `media-worker/Dockerfile` now ships original `assets/` in the container.
- First render operation copies/SHAs source non-destructively to Windows `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/` and creates `generated/images/_library/lanka-foreground-arrow-instances-v1.json` (separate from existing original-image catalog). Never overwrite conflicting files.
- Standalone output `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.mp4`, scene JSON `generated/scene-plans/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.json`; 1280×720 16:9, 24fps, 9s silent, 100 independent instances, six overlapping depth bands, true original arrow source alpha, forward-Z and XY steering. Keep older Windows Lanka r1/r2 experimental MP4s untouched.
- Tests `media-worker/tests/test_lanka_premium_arrow_volley.py` and `control-agent/test_lanka_premium_arrow_volley_control.py` require real source hash/transparency, deterministic world transforms, non-destructive registration and allowlisted no-args action; deployment must run validated local gate.

### Strict completion checklist (not yet a result)
1. Obtain Windows guarded deployment terminal success for latest SHA and new action and healthy worker.
2. Submit the new fixed control render action once (avoid duplicate concurrent heavy jobs).
3. Record HTTP200 actual Windows MP4, exact bytes/sha/duration, source catalog fingerprint and 100-instance scene.
4. Independently read real on-host FFprobe metadata and sample frames to show near/mid/end composition; report failures honestly. No user-facing `sandbox:` link to a Windows-host MP4 unless separately copied.
