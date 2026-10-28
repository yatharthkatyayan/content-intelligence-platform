# Ancient Runes v2 — giant chest gateway, reused foreground and background (2026-10-29)

## Latest owner-directed visual change

Owner supplied the new full-bleed **Sunset Guardian Among the Ruins** reference and requested:
1. **Keep the complete existing foreground** from the independently verified 12-plane Ancient Runes scene: left rune stele; right broken arch/banner; near left/right rock/foliage groups; recurring red-scarf boy and black cat, with exactly the existing accepted camera-zero poses and z-order.
2. **Replace the old middle scene** (left/right ruined arcades, floating rune tablet and small cyan doorway) with the **giant stone rune guardian** centered behind the boy and cat. Do not display old arcade/gateway midground as separate visible props. The user-supplied composition places the giant's large crescent silhouette above the center, glowing cyan chest circle in the lower central area.
3. **Keep original distant backdrop** `ancient runes/Crescent Ruins at Twilight.png` source SHA `ced6f58a123f5a4f9b2455c29cb906a9ac4880a46a1c4232fb7cf67a1f2ff891`, z100; do not inpaint or regenerate.
4. **Position ground immediately behind the giant** (not in front of/over the giant's torso), while maintaining plausible floor/foot contact for nearer boy/cat. Use existing `ancient runes/Stylized Sunset Ruins Ground Platform.png` source SHA `a4b1194db5021064e752fd95e9627b39e6e377dbf8a622178a5aaf63212ccec5` if it still fits.
5. **Make the circular inner cyan chest region an actual portal aperture**, and match that camera-visible aperture in the distant opaque backdrop directly behind the giant so the independently approved Pastoral Forest can eventually be seen through. This is **a physical-depth portal with camera-projected masking**, not an arbitrary independent painted circle or another whole-frame fade. Never destroy/mutate the original giant PNG or background PNG; do mask compositing in a reusable generic world renderer with explicit aperture geometry and source-proof. Keep glowing cyan rim and stone torso silhouette around its transparent center.
6. Owner explicitly asks whether this approach makes sense; **yes**, as a reusable giant-hosted frame/window into the next world. It may require scene-specific art review and a generic projected-portal masking implementation, not special case hardcoding giant PNG by filename. **Before any flight:** get accurate camera-zero static composition and verified aperture placement from actual source alpha and painterly geometry.

## Existing source evidence and lesson

Previous 12-layer camera-zero scene, pinned config: `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-camera-zero-12-layer-v1.json`. Windows render #8227, independent replay #8229. Original first two-world proof #8261 and verify #8268: the old cyan arch was only a planar card with painterly rocks inside its opening, so it used a 0.4-sec dip to black; this does NOT solve an in-scene portal and must not be described as doing so.

Real owner Windows [asset audit page 0 #8269](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8269), [page 1 #8270](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8270), [page 2 #8271](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8271) enumerate the giant assets:
- `ancient runes/Ancient Cyan-Core Stone Colossus.png`: **1410×1116**, true RGBA alpha-zero fraction ~44.24%, SHA `1c8f9524c36898b6bceac678d1b96cf860ab41a6a46ec2e646796228f822445e`.
- `ancient runes/Cyan-Core Stone Colossus.png`: **1409×1116**, true RGBA alpha-zero fraction ~43.63%, SHA `749b73caeee9543734c436ff6332f5b28df90e791494c93f663a3a5b17898712`.
- Full opaque owner reference `ancient runes/Sunset Guardian Among the Ruins.png`, 1672×941 SHA `2913dbae34667a3ffb0a5fed402a44199e1207db1b4a43e89a99388ff05bfe24`. Owner also supplied this full-reference image in chat.

Audit thumbnails show very similar intact cyan rings on both giant cutouts. Alpha-zero *globally* is not proof of chest-aperture transparency: inspect localized chest pixels on Windows, not guessed filenames or tiny preview. Do not assume painted cyan circle is already an open hole.

## Proposed z-depth grouping, subject to visual inspection

| Group | Scene source / keep | Depth note |
| --- | --- | --- |
| Far backdrop | Original opaque sunset/crescent ruins, unmodified | z100, plus camera-relative portal cut-out |
| Rear stone ground terrace | Existing sunset ruins ground; move behind giant | z ~45 (behind giant), only if feet/floor still visually plausible |
| Giant/cyan chest ring | Choose verified existing RGBA cutout from page0/page1 | z ~35, camera-zero silhouette sized to owner reference |
| Close recurring characters | Same boy/cat source, poses, z12/11 | unchanged |
| Foreground stele/arch | Same source, poses, z7/6 | unchanged |
| Edge rocks foliage | Same source, poses, z3/2 | unchanged |

**Depth convention:** larger +z = farther (camera travels +z). The giant at z35 must overlap the ground behind at z45 and background z100, with boy and cat naturally in front. Layer screenX/Y and scales must be calibrated from **actual live Windows preview**, not guessed from the reference. Avoid double crescent monuments in the background: front giant should visibly cover the existing backplate's central monument at camera zero.

## Execution and acceptance gates

1. Preserve original approved 12-layer manifest and first source films as immutable. New revision under `media-worker/assets/scene-packs/ancient-runes/metadata/`.
2. Verify both giant art assets' localized alpha, full silhouette, and cyan-core visual via the actual Windows worker. Select the stronger match by image content.
3. Make a static v2 **foreground + original backplate + rear ground + giant** composite, inspect whole 1672×941 frame against owner 1672×941 reference and tune only giant size/position and ground overlap. Do not add new invented side scenery. Artistically match silhouette/coverage first, not camera flight.
4. Determine portal inner outline in **giant-local source coordinates** based on actual visible ring, not a guessed pixel circle. If raw giant chest is filled, add renderer-owned transparent aperture and matching projected exclusion mask on the original backplate; preserve cyan ring's border; do not code crop any source artwork into asset cutouts.
5. Confirm at camera zero portal view shows coherent scenery (or real destination World B) through same aperture at both giant and backdrop depths; verify center and perimeter at multiple forward-flight checkpoints with no solid occluding layer in between.
6. After static acceptance, render Windows native camera flight toward/through the chest at verified clearance with Pastoral Forest staged behind. Existing old black-cover A1 remains preserved as historical proof and must not be reported as new chest transition.

**Status at creation:** owner instruction and Windows asset audit complete; visual-size/true chest-alpha match, static v2 render, portal mask and chest flight remain **NOT VERIFIED** until their own receipts.
