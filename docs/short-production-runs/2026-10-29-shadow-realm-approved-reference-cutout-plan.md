# Shadow Realm — approved source, exit-first MINIMAL cutout plan (2026-10-29)

> **LATEST OWNER DECISION: 8 PROPOSED assets, not the old 16.** The art itself is approved as the reference, **not** a completed cutout collection, finished static reconstruction, accepted exit destination or Windows-rendered film. The prior 16-artwork plan is superseded on 2026-10-29 and survives in Git history. This plan follows [exit-first minimum meaningful cutouts](../../MULTIPLANE_EXIT_FIRST_MINIMUM_MEANINGFUL_CUTOUTS_CONTRACT.md).

## Source art and exit identification — MUST COME FIRST

Original: uploaded `Moonlit Wizard’s Stand-Off(1).png` (the owner-selected Shadow Realm master illustration). Preserve its purple night palette, simple readable linework, left tree/rocks, boy with wand facing three cloaked opponents, flying owl, stepped stone bridge, giant rune-marked ruined gateway, right foreground stones/pillar, remote castle, mountains and moon.

**Proposed exit into the NEXT world:** the large purple-rune broken stone arch in the **right-center of the image**, behind/around the three cloaked figures and at the far end of the stone path. It is the only convincing navigable aperture. **The owner has not approved its exact exit throat, following-world identity or actual flight path.** Do not pretend Pastoral→Shadow Realm is already built; Shadow Realm's entrance is likewise to be linked only when approved. The gateway's physical opening must be real-alpha/occlusion-aware when used as a link, with current-world sky/path masked only on camera rays through the aperture so the next world can be seen directly.

**Behind this exit, current-world inert backdrop:** purple sky and moon, clouds, distant mountains, castle and its long stone viaduct, distant rock spires/cliffs. The camera has no established reason to interact with these separately. **Paint as ONE unified background cutout.** A second would be permitted only after a specific shot demonstrates an actual visual benefit; absolute maximum 2 behind-exit inert art assets.

**Before/at the exit:** rune gateway, stone stair/bridge approach, three cloaked characters, flying owl, boy, left tree/rocks and right stone pillar/rocks. Distinct cutout only where independent parallax, reveal/occlusion, movement or traversal warrants it. Names alone never justify separate PNGs.

## Lean baseline: exactly eight source-art assets, back to front

| # | Asset image to generate | Why independent / how grouped |
| --- | --- | --- |
| 01 | Complete distant moonlit landscape — sky, moon, clouds, castle, viaduct, all distant mountains/spires/hills | **ONE background**, opaque and compositable; all elements remain behind exit and noninteractive. No more distant art by default |
| 02 | Broken arch / glowing rune gateway **only** | Separate structural foreground-to-background exit and actual alpha-open throat; no opaque painted wall across passage |
| 03 | Complete stepped stone path / bridge / terrain | Traversable, overlaps figures and foreground; complete missing stone surfaces under feet; mapped onto proper terrain geometry, not an arbitrary upright full-frame backing |
| 04 | THREE cloaked opponents **together in one alpha cutout** | Same approximate interaction/depth group for initial shot; preserve all three complete masked bodies and purple wands. Split only if a selected action/close pass requires it |
| 05 | Flying owl | Independent movement/path through air relative to boy and scenery |
| 06 | Boy with scarf and lit wand | Hero sprite can move/stand at separate depth; keep scarf, wand and light in same artwork unless later animation needs a separately keyed part |
| 07 | Left twisted tree + lower-left rocks/ledges together | One useful left foreground occluder/depth plane; keep source occlusion baked within group; separate tree/rocks only for visible needed relative parallax |
| 08 | Tall right broken pillar + lower-right boulders together | One useful right foreground occluder/depth plane; split only if necessary for independently passing behind/through elements or reference fidelity |

**Baseline count: 1 noninteractive background + 7 near/structural groups = 8 artwork cutouts.** This is a considered starting recommendation, not a hard universal quota. A future 9th cutout must be justified with a concrete shot demonstrating why the extra independent object materially improves the experience. A 2nd backdrop is justified only if one unified backdrop demonstrably underperforms on the planned route, and there can never be 3 inert behind-exit cutouts.

## Production procedure / exit gates

1. Keep approved reference immutable; verify actual uploaded and owner Windows source pixel identity/dimensions/hashes separately. Uploaded art is not presumed synchronized to Windows.
2. Register an approximate opening geometry, occlusion hierarchy, single far backdrop, and a small set of planned drone positions. Mark proposed aperture, actor/path collision and which near layer hides which far layer.
3. Generate **one** complete source-locked image edit/inpainted asset at a time, back to front. Source-visible close characters/architecture must match; generate hidden parts only with image-generation/inpainting and genuine alpha, never programmatic masks/crops/SVG traces.
4. Composite on the **existing generic Windows media-worker scene system**; inspect the actual frame-zero output after each placed asset and compare it to this original. Preserve useful source candidates rather than endlessly regenerating inconsequential hidden details.
5. Accept only assets that improve the chosen shot; merge or omit no-benefit extras. Approve the full opening composition **before** any camera flight.
6. For connected world geometry: approved previous-world aperture = Shadow Realm local camera origin (0,0,0); preserve its own meaningful local Z for interacting/near groups. The previous world's backing is approximately 1–2 Z behind the previous opening, **not** a limit for the Shadow Realm internal scenic depth. Real next-world visibility is via the reusable projective portal mask, not fixed screen holes, iris, painted transition or background wall.
7. Do not falsely imply image generation, static preview, deploy or MP4 is done; no generated assets and no Shadow Realm render have been verified in this planning task.

## Precedent, superseded count, and canonical rules

- **Prior history (now SUPERSEDED):** the original 16-unit breakdown individually separated sky, mountains, castle, viaduct, rock spires, three opponents, left tree/rocks and right pillar/rocks. That broke the new minimum-effective rule by allocating cutouts to nouns rather than worthwhile depth/interaction. No such 16 images had been created, so nothing must be discarded.
- [Binding minimum-effective cutout contract](../../MULTIPLANE_EXIT_FIRST_MINIMUM_MEANINGFUL_CUTOUTS_CONTRACT.md)
- [Source-to-scene reconstruction](../../MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md)
- [True-alpha and generative layer/portal rules](../../MULTIPLANE_GENERATIVE_SUBLAYER_AND_PORTAL_RULES.md)
- [Portal-relative world transforms](../../MULTIPLANE_PORTAL_RELATIVE_CONNECTED_WORLDS_CONTRACT.md)
- Proven methodological references: 12-unit Ancient Runes prompt history, eight-plane Pastoral Forest, Night City S18 back-to-front scenery QA and P3 verified Windows connected-world demo. Their counts are NOT templates for future scenes.
