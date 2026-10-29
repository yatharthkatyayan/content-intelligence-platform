# Shadow Realm — approved image and 16-cutout 2.5D plan (2026-10-29)

## Owner decision and current state

Owner selected uploaded original `Moonlit Wizard’s Stand-Off(1).png` as the master reference artwork for Shadow Realm, the world after Pastoral Forest. The original shows a large left twisted tree and nearby rocks; a boy with crimson scarf and lit wand facing three cloaked masked figures; a flying owl; a stepped rocky stone bridge/path; a purple-rune ruined arch; near right ruined pillar and rocks; distant magical castle/viaduct, stone spires, mountains, purple moon, and clouds. Preserve the clean illustrated, economical cartoon style and exact recognizable camera-zero composition. No cutout images, Windows scene preview, or video have been generated or accepted through this planning document. The uploaded image is NOT asserted to exist on the Windows worker. Confirm dimensions/SHA and Windows source path via actual readback before registering cutouts.

## Exact proposed inventory: 16 independent art assets, back to front

Use a distinct numbered **single-target image editing/inpainting prompt** for each asset with the same physical original image attached. These are **cutout artwork assets**, not 16 opaque rectangles. The depth groups can have multiple assets without inventing new objects. The actual local Z and projected XY/scale are **to be calibrated**, not borrowed from Pastoral P2 hardcodes.

| # | Independent art asset | Physical layering / inclusion |
| --- | --- | --- |
| 01 | Moonlit violet sky + purple moon + far cloud shapes | One complete **opaque** distant backplate, remove/reconstruct all near objects; no duplicated near castle/gateway |
| 02 | Full distant mountain horizon and haze | Complete broad scenery silhouette/underpainting, proper alpha above mountains |
| 03 | Distant multi-tower magical castle on hill | Independent castle/hill silhouette, small lit windows; restore lower hill behind closer rock/portal |
| 04 | Castle viaduct / long stone aqueduct bridge | Independent complete arched bridge linking castle/right distance, coherent below-span alpha |
| 05 | Intermediate dark rock spires, mesas, valley cliffs | One low/mid-depth landscape grouping, remove duplicate gateway figures, paint hidden continuations |
| 06 | Rune-illuminated ruined stone gate/arch | One physically complete gateway frame, both jambs/top arch and purple carved strokes; **true alpha through throat**, no painted dark block or fake checkerboard |
| 07 | Continuous stepped stone approach / bridge deck and support | Reconstruct uninterrupted traversable stairs/deck beneath boy and masked figures; plan actual perspective/ground geometry, not a pasted upright floor card used as final 3D terrain |
| 08 | Left masked cloaked figure | Standalone full body and purple wand effect, complete hidden shoes/cloak |
| 09 | Center/front masked cloaked figure | Standalone full body, mask, cloak and wand effects |
| 10 | Right masked cloaked figure | Standalone full body and purple wand effect |
| 11 | Flying owl | Whole independent wing/feather/eye silhouette, source-faithful pose |
| 12 | Boy with crimson scarf and glowing wand | Whole standalone character/scarf/wand; original boy face, pose, footwear and gold glow; restore obscured body |
| 13 | Giant twisted left foreground tree | Full connected trunk and branched canopy with real alpha between branches; complete off-canvas/occluded base only as necessary |
| 14 | Left foreground boulder/stone ledge group | Independent lower-left stones, visually cover natural tree/base and path where original requires |
| 15 | Right foreground rock cluster | Independent lower-right and bottom-right stones, underpaint hidden facets |
| 16 | Huge broken right-edge foreground stone pillar | Independent towering near-right dark slab/pillar, cropped naturally by frame, maintain distinct depth from right boulders |

**Counting rule:** 1 opaque background + 15 independently alpha-tested layered asset images = **16** total artwork units. Do not split tiny glyphs, the boy's wand glow, or separate feathers into new art files; associate them with their parent asset unless future animation needs real independent motion. If visual QA proves e.g. distant viaduct and castle were inseparable without duplicate paint, a combined asset is acceptable as a documented count revision—not a redesign. Conversely do not merge three figures if independent positioning/movement matters.

## Back-to-front reconstruction and checks

1. Before generating: lock image identity, original source color/scale/screen coordinates, coarse Z families, prospective camera-zero occlusion graph, and intended Shadow Realm rune arch aperture for a **potential next-world exit** (exit destination not yet selected). Decide which near cutouts hide provisional far imagery to avoid needless retries.
2. Generate one standalone cutout image at a time, in numerical back-to-front order, preserving visible near-source silhouettes and filling unseen areas **only via image generation/inpainting**. No programmatic crop, alpha manufacture, SVG trace or segmentation to create art.
3. A valid non-background PNG must have genuine RGBA transparency outside its complete physical silhouette and within natural empty openings. The single far-sky plate may be opaque. Individually inspect rendered image content and alpha, not just name.
4. Place one newly accepted asset into the generic manifest and run Windows preview after each meaningful addition. Compare the full **opening view** with the supplied original. Fix important visible registration/occlusion defects before adding the next layer; do not fly a camera or render a video before the owner approves the opening. No new specialized tree, owl, or figure renderer.
5. Compact, meaningful locally relative Z/parallax; use the previous world's exit as Shadow Realm local camera origin `(0,0,0)`, rigidly transformed into the global continuous path. The **preceding world's own aperture and immediately trailing backing** are ~1–2 positive Z units apart, not the entire depth span of Shadow Realm. Preserve this world's distinct Z distribution and full-resolution source art. Avoid low-res enlarged cutouts.
6. The rune gateway's actual alpha must be open; when designated as an exit, the reusable camera-projected portal stencil excludes Shadow Realm opaque sky/ground on valid rays so the following world appears **directly through** it while foreground characters/arch retain natural occlusion. Do not punch the same fixed XY hole through every card. No portal has been connected or rendered for Shadow Realm yet.

## Related authoritative repo instructions and precedent

- `AGENTS.md` and `docs/AGENT_BOOTSTRAP.md` on the active `feature/engagement-bait-cross-episode-render` branch.
- `docs/MULTIPLANE_GENERATIVE_SUBLAYER_AND_PORTAL_RULES.md` and `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md` (one generated complete cutout at a time; depth-sensitive precision and composite-first reuse).
- `docs/MULTIPLANE_PORTAL_RELATIVE_CONNECTED_WORLDS_CONTRACT.md` and `docs/short-production-runs/2026-10-29-p3-portal-relative-implementation.md` (aperture-local origin; meaningful destination depth).
- Closest prior cutout organization: `docs/short-production-runs/2026-10-29-ancient-runes-strict-source-cutout-prompt-index.md` (12 individually specified Ancient Runes assets) and `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-camera-zero-12-layer-v1.json`. Forest 8-plane and Night City sequential scenery-only S18 are useful depth and visual-QA precedents; neither justifies adding needless micro-assets.
