# Forest pine cutout placement — V8 next scene

Source: existing complete original Windows PNG `ChatGPT Image Oct 26, 2026, 02_48_17 PM.png`, SHA256 `80c468493e3a9e71d5f1e29466a9db451eec5dbb0ab7932663da24c4697c0502`, 1086x1448 RGBA, inventory verified #7940.

Owner's forest reference has two tall green pine trees. Reuse the same complete PNG at two separate depths through the already deployed generic scene JSON renderer. Initial proposed positions (native 1672x941 pixels): left pine x184, y222, scale 0.30 at Z8.5; right-edge pine x1353, y44, scale 0.429 at Z6.8. The right tree naturally extends beyond the frame. Both are behind boy Z5 and in front of meadow Z14. Preserve all six existing cutout objects and their precise positions and hashes, including foreground rocks at Z4.0 and Z1.4. The original pine silhouette is complete, even where it extends offscreen.

Scope: scene-data-only changes; render new Windows still with two additional pine instances, compare to supplied reference, revise JSON coordinates if needed, save exact world transforms and verify replay. No new renderer, code, dependency, deployment, other foreground trees, or camera motion. Artistic approval pending.

## Actual Windows eight-plane result — complete, awaiting owner visual approval

Existing generic JSON compositor rendered the versioned eight-layer scene **without any Python edits or deployment**. Actual owner-Windows render [#7941](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7941) HTTP200; actual 1000×564 JPEG inspected [#7942](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7942) HTTP200; independent source/pose/PNG replay [#7943](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7943) HTTP200 **GENERIC_MULTIPLANE_REPLAY_VERIFIED**. Opening frame visibly matches both original evergreen tree placements closely: left pine tip around x340/y240 with trunk near y640, right pine tip around x1590/y68 with crown intentionally clipped outside right image edge. Do not change accepted base six artwork/poses and do not infer owner artistic approval from technical checks.

Source JSON: `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-eight-plane-pines-v1.json`. Full 1672×941 Windows PNG: `C:\\contentplatform\\contentplatform\\generated\\images\\scene-renders\\configurable-multiplane-v1\\scene-pastoral-eight-pines-a1\\opening.png`, SHA256 **`e1bb29661f5d3ac15e0cfe2240c8c006a24964407324f9c1c7d5e5a0f7c6b39d`**. Adjacent `world-scene.json` persists all source identities, exact camera-zero world transforms and Z. Archive of actual Windows worker inspect thumbnail: `docs/short-production-runs/previews/forest-v8-eight-plane-two-pines-windows-a1.svg`.

Reused original pine image SHA `80c468493e3a9e71d5f1e29466a9db451eec5dbb0ab7932663da24c4697c0502` **twice**:
- Left pine `pine_left_midground`: world XYZ **[-2.5887313727407917, 0.1656661050230767, 8.5]**, physical width×height **[1.7244094893456348, 2.299212652460846]**, screen (184,222), scale .30×.30.
- Right pine `pine_right_edge`: world XYZ **[3.175483666804889, 0.4907696929481067, 6.8]**, physical width×height **[1.972724455811406, 2.6302992744152083]**, screen (1353,44), scale .429×.429.

Depth back-to-front: **sky Z1000; mountains Z38; meadow Z14; left pine Z8.5; right pine Z6.8; boy Z5; right rocks Z4; left rock Z1.4**. No video/camera movement; all original art unchanged. Further scenery cutouts must be appended as JSON data, not source code. **R8 eight-plane visual approval pending user inspection.**
