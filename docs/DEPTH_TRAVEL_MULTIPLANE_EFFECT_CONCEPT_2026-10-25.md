# Multiplane depth-travel camera effect — concept captured 2026-10-25

Status: **Concept discussion only**. The owner asked whether a seven-layer frame can be treated as separate image planes and explored by a camera that pushes forward, passes the first layer, enters the second, then continues through all seven. **No implementation, render, production preset, or final visual style was approved or requested** in this discussion.

## Intended visual effect

- Begin with a coherent, single composed shot made from approximately **seven overlapping visual/depth layers**.
- Each layer represents a distinct apparent depth (near foreground to far background), typically cut out with transparency or occlusion masks.
- Animate a **virtual camera forward along Z**, possibly with controlled horizontal/vertical movement. Foreground planes expand and slide by faster than distant ones (depth-dependent perspective and parallax).
- As the camera approaches a layer, pass its visible elements using a physically legible opening, silhouette/transparent region, or designed reveal; show the next depth stage rather than merely scaling one flattened image.
- Continue forward through layer 2, layer 3, etc., until layer 7; ensure the motion feels continuous and intentional rather than seven unrelated jump zooms.
- Depth, occlusion, and camera/layer geometry govern visibility. If a layer is an opaque full-frame sheet with no cutout/opening, simply moving the camera through it **cannot** reveal the next scene convincingly; plan masks, windows/portals, transitions, or layered images to enable travel.
- Fill or reconstruct areas hidden behind cutout foreground objects (inpainting/clean plates) so they do not expose holes or duplicated textures on camera movement.
- Optional controlled rotation / shallow lateral sway / depth-of-field, without overdoing motion.

## Practical implementation options (not yet selected)

1. **2.5D multiplane scene**, using texture planes on a virtual camera track in Blender or another perspective-capable compositor. This best supports genuine Z travel, pass-through, layer-specific parallax and occlusion.
2. **Depth-map / point or mesh projection** when layers need nonplanar detail; more complex and may expose missing geometry.
3. **2D compositing with scaling and masking** can simulate a shallower version but may look like a stack of zoom cuts and needs precise layer visibility rules.

For a 9:16 Short, prep assets at adequate resolution and with extra bleed beyond frame edges. Avoid rapid camera movement that makes foreground edges or inpainted regions obvious.

## Open decision

Determine whether the owner means (a) one continuous scene explored in depth or (b) seven different nested environments/portals revealed in order, and choose creative sequence accordingly. Next step, **only if explicitly requested**: build a tiny controlled 7-layer shot test, review passage between planes, then decide renderer integration.

## Repository/context

This concept is additive and is **not** an amendment to approved Fishing, AMV V2, creative-plan, or existing renderer defaults. No prior videos should be changed.
