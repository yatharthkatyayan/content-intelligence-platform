# Shadow Realm — source RGB-locked 8-cutout prompt deliverable (2026-10-29)

## Owner request, baseline and strict precedence

Owner requests **detailed individual cutout-generation prompts** for all eight current minimal Shadow Realm assets, with source-visible **artwork and actual RGB pixel values preserved exactly**, **not** a text-to-image interpretation, paint-over, visual approximation, recolored version or merely similar image.

The original physically uploaded in this conversation was inspected read-only:
- filename: `Moonlit Wizard’s Stand-Off(1).png`
- size: **1672 × 941** pixels
- mode: **RGBA** (original flattened scene is visually opaque)
- **source file SHA256: `9945f5dbd51a41fac84045f575d95cbaf2956328d02327cf101b8cb43055670f`**.

This Shadow Realm **source-visible exact pixel fidelity** request is STRICTER than the earlier generic allowance to creatively redraw far backdrops. For this world, the one distant background must also preserve all original **exposed** sky/moon/castle/mountain pixels, in the **original exact coordinates** and RGB. Only originally occluded pixels are eligible for plausible image-generated reconstruction. If an image editor alters even source-visible art it cannot be approved as source-exact, even if visually attractive.

The purple rune arch near x≈925–1330,y≈90–720 is the **proposed, not yet independently owner-confirmed** physical exit to the following world. It must be isolated with real alpha through the opening; the *separate* one-piece distant background remains opaque and is omitted along valid camera-projected portal rays by the reusable connected-world compositor. Never cut one fixed XY window into the opaque backdrop or paint the next world into the image.

## Exactly eight individually generated single-target assets, back to front

| # | Standalone text filename | Art and alpha | Original-registered location (approximate) |
| --- | --- | --- | --- |
| 01 | `01_COMPLETE_DISTANT_WORLD_BACKGROUND_PROMPT.txt` | **ONE opaque** sky+moon+clouds+castle+viaduct+mountains+far mesas; no extra inactive backgrounds | 1672×941 full frame |
| 02 | `02_GLOWING_RUNE_GATEWAY_CUTOUT_PROMPT.txt` | True RGBA, only arch stone frame and original violet glyphs, **open alpha throat** | x925–1330 y90–720 |
| 03 | `03_STEPPED_STONE_PATH_AND_BRIDGE_PROMPT.txt` | True RGBA continuous traversable stone approach/steps; complete hidden stone behind feet and rocks | x480–1380 y650–940 |
| 04 | `04_THREE_CLOAKED_FIGURES_GROUP_PROMPT.txt` | True RGBA group of **three** original masked figures with source wands and purple light, transparent between them | x807–1268 y445–720 |
| 05 | `05_FLYING_OWL_CUTOUT_PROMPT.txt` | True RGBA original airborne owl including feathers/head/talons | x270–512 y290–477 |
| 06 | `06_BOY_WITH_RED_SCARF_AND_WAND_CUTOUT_PROMPT.txt` | True RGBA original boy, shoes, scarf, glowing wand **together** | x331–797 y413–862 |
| 07 | `07_LEFT_TWISTED_TREE_AND_ROCK_GROUP_CUTOUT_PROMPT.txt` | True RGBA source tree branches/trunk + nearby foreground left boulders | left edge, reaches x805 top |
| 08 | `08_RIGHT_BROKEN_PILLAR_AND_BOULDERS_GROUP_PROMPT.txt` | True RGBA original massive right edge pillar and nearby lower-right boulders; NOT rune gateway | x1260–1671, y0–940 |

**Grouping decision:** No separate moon, cloud, castle, bridge-viaduct, dark mesa, rune glyph, scarf, wand glow, owl wing, each cloaked character, tree root or rock cutouts unless a specific planned real shot makes that separation meaningful. Maintain minimal eight; additional assets require explicit documented interaction/occlusion/parallax justification.

## Verified real source RGB checkpoints

Source sample coordinates are ORIGINAL 1672×941 absolute X,Y (not approximate generated palette choices). All source-visible target pixels, **not only this subset**, must retain their original per-pixel R/G/B exactly.

| Source region | Original pixel point | Exact source RGB / hex |
| --- | --- | --- |
| Sky | (850,70) | (35,41,102), `#232966` |
| Purple moon | (700,172) | (139,88,164), `#8B58A4` |
| Distant castle | (590,310) | (30,33,64), `#1E2140` |
| Mountain | (1375,370) | (40,47,104), `#282F68` |
| Gate dark stone | (1100,140) | (23,22,44), `#17162C` |
| Gate rune highlight | (967,519) | (167,74,237), `#A74AED` |
| Warm stone step | (890,767) | (171,99,82), `#AB6352` |
| Center robe | (1000,610) | (15,13,26), `#0F0D1A` |
| Owl feather | (330,380) | (112,82,106), `#70526A` |
| Muted crimson scarf | (402,615) | (93,29,41), `#5D1D29` |
| Boy shoe | (516,826) | (113,53,55), `#713537` |
| Wand tip | (778,640) | (252,212,142), `#FCD48E` |
| Left trunk | (146,509) | (63,31,31), `#3F1F1F` |
| Right foreground stone | (1480,271) | (28,25,56), `#1C1938` |

The 8 standalone prompts each contain **7–8 additional exact original pixel RGB coordinate samples** and source-visible pixel transfer instructions. Source RGB readings are objective samples from this very uploaded PNG and MUST not be used as fill/repaint permission.

## Exact standalone image-edit prompt requirements

For EACH of the eight prompts:
1. The **unchanged original PNG is physically attached** in IMAGE EDIT/INPAINT mode; it cannot be just an inspiration image or style reference.
2. Output exactly **one full 1672×941 registered PNG**, preserving the target at the original coordinates, without crop/scale/recenter/rotation/blur/contrast/grade/detail reconstruction on visible target painting.
3. Reproduce **all original exposed target pixels exactly**; create or extend ONLY target portions that were previously concealed by different objects. Hidden art must be inpainted using image generation, never programmatic segmentation/cropping/mask extraction, traced fake transparency or code-generated artwork.
4. Non-background assets must have **true alpha=0** elsewhere and in natural empty gaps, including the gateway’s throat, between figures, between feathers, around wand and between tree branches. Only original source-style antialiased fringes/glows may be semi-transparent.
5. Isolate one numbered subject only; reject contacts sheets, multi-subject redesigns, duplicate foreground/background, false checkerboard backgrounds, and any extra person/animal/symbol.
6. Inspect each actual new image for target, alpha, source RGB fidelity and silhouette; add far-to-near incrementally to current generic Windows 2.5D scene, comparing **frame zero** to the approved source before drone camera tests.
7. A single 2D path cutout does not itself solve physical horizontal ground. Define correct traversal geometry in generic scene registration; do not claim camera-ready flight from static source art alone.
8. Exact RGB equality is an **acceptance condition**, not something an image-generation prompt can guarantee by itself. Require objective output comparison of visible target pixels, and reject/request smaller targeted image edit if results differ.

## Prompt package actual artifact verification (ChatGPT conversation side only)

Locally created **eight individually numbered, fully self-contained** UTF-8 prompt files, each approximately 1,310–1,431 words; also `00_README_AND_ORDER.md`, `00_MANIFEST.json`, `00_ALL_EIGHT_PROMPTS_COMBINED.md`, and **unaltered original** at `REFERENCE/Moonlit Wizard’s Stand-Off(1).png`.

Conversation artifact package basename: `SHADOW_REALM_8_SOURCE_LOCKED_CUTOUT_PROMPTS_V1.zip`, approx 2,571,908 bytes; SHA256 `1e791a00f1ff2be92851e226683a8c80385b539b5de4d54f4f133947de4a95b5`. ZIP integrity tested; all 8 prompt files were read and each embedded RGB coordinate value independently verified against original.

**No cutout art has been generated or checked; no owner Windows worker upload, source registration, static compositing, render or video took place in this prompt-authoring task.** Archive is a ChatGPT user attachment, not a claim the exact bytes exist at a repository path or on the Windows media worker.

## Rules and historical precedent

Read:
- `AGENTS.md` on verified active `feature/engagement-bait-cross-episode-render`
- `docs/AGENT_BOOTSTRAP.md` and `docs/PHASE_RULES/INDEX.md`
- `docs/MULTIPLANE_EXIT_FIRST_MINIMUM_MEANINGFUL_CUTOUTS_CONTRACT.md`
- `docs/MULTIPLANE_GENERATIVE_SUBLAYER_AND_PORTAL_RULES.md`
- `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md`
- `docs/short-production-runs/2026-10-29-shadow-realm-approved-reference-cutout-plan.md`.

Successful relevant precedents: Ancient Runes 12 source-locked prompt file plan; Night City incremental scenery-only real Windows opening preview; Pastoral Forest compact Z and P3 separately verified portal-relative transition. Do not treat historical asset count as target count.
