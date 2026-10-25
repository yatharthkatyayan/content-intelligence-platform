> **2026-10-25 OWNER OVERRIDE OF CAMERA DIRECTION:** This documented Windows forest `r1` (sideways/parallax walk) remains a real verified historical deliverable, but is no longer the intended creative *format* for **multilayer depth videos**. Owner locked **forward Z flight into the scene and through its distant mountain gap to a new world already staged behind it**; see [canonical creative direction](../MULTILAYER_DEPTH_VIDEO_DIRECTION.md). The separate local-only `r2` prototype was 6s/12fps and **did not actually cross** the mountain gate before ending; see [honest r2 run audit](2026-10-25-cartoon-forest-depth-multilevel-z-r2-local.md). Do not claim either r1 or r2 demonstrates a complete accepted scene-to-scene reveal.

# Multilevel Cartoon Forest Walk — 2026-10-25 first real Windows render

## Scope and owner intent
User supplied visual reference `Pastoral Walk Through Rolling Hills(1).png` (1672×941, opaque full scene) and earlier separately generated transparent original props: a white-haired charcoal-hoodie boy (walking and standing), olive broadleaf tree, sage fir, bare tree, olive bushes, rock group and rolling-hills backplate. User **requests a new rendered video on the real Windows media worker** using those props, arranged as an actual **Multilevel / Multilayer Video**. The target is a cohesive flat pastel cartoon woodland like the uploaded scene: sharp clean black outlines, muted colors, clear subject; not the previous realistic arrow/Lanka palette.

### Rendering concept
- New *separate* cartoon multilevel experiment, independent of the ongoing Ramayana Battle of Lanka. **Horizontal 16:9** (1280×720, 24fps; prototype target 10s), no publishing or YouTube action.
- Original full screenshot is a **style/composition reference only**; **do not** place it behind cutouts because it already contains the boy, trees and rocks, causing duplicates.
- Main subject: walking boy from his independent RGBA source, moving across a flat illustrated meadow with modest procedural bob/rocking; do not imply independently articulated legs/true character rig until implemented.
- Background/scale: separate pale sky and clouds as simple distant matte, registered hills source at deep Z, two levels of differently scaled trees and shrubs, ground at constant horizon, near foreground large partial trees/rocks framing edges. All individual art sources retained as real alpha, sharpen their solid interiors rather than faded "ghost" pixels; preserve antialiased black outlines.
- Camera travels as **one continuous smooth XY/Z movement**, following the scene and allowing near props to sweep by in parallax while the midground remains readable. Camera needn't physically fly through the boy; no resets, hard scene cuts, per-sublayer stops or arbitrary prop relocation. Start with an inviting reveal between two trees; stay near boy as he walks; finish opening onto distant hill vista.
- All props indexed semantically; preserve original source SHA and derived atlas SHA, place each instance at independent world XY/Z with appropriate size/depth, avoid repeated obvious card effects, no mixed realism/SVG war assets.
- Real Windows media worker must be deployed/healthy, record terminal render receipt, independent FFprobe SHA and representative decoded frames. Do NOT claim the new Windows file exists until it does.
- Prior source prototype and r1-r5 word/video render examples are immutable. No expansion to another major scene automatically.

### Asset scope in this phase
1. `pensive_boy_walking_in_charcoal_hoodie.png`
2. `minimalist_white_haired_hoodie_character.png` (alternative idle)
3. `minimal_olive_canopy_cartoon_tree.png`
4. `minimalist_evergreen_tree_cartoon.png`
5. `minimalist_leafless_tree_asset.png`
6. `olive_cloud_shaped_cartoon_bush.png`
7. `minimalist_cartoon_rock_cluster.png`
8. `layered_pastel_mountain_landscape.png`

All eight available in the ChatGPT tool's local file runtime, and will be transferred to Windows **via versioned GitHub-controlled artifact, not assumed shared disk**. Keep a provenance manifest and separately index each prop into a new `generated/images/props/cartoon/forest-walk/v1/` family.

## Run state
**Plan staged; asset transfer and Windows render pending.** The real external Windows control agent remains accessible via GitHub issues. Update this ledger only with actual remote deploy/run and independent sample verification.

## Actual Windows render — COMPLETED and independent QA passed

- Source-backed lossless original RGBA atlas `media-worker/assets/cartoon/forest-walk-cartoon-source-props-v1.png`, SHA256 `5d9664954bee26421f11c69ac5346c84fa6672176a1bb9517665c759f51f9951`, with 8 individually named source crop rectangles and provenance in `media-worker/assets/cartoon/forest-walk-cartoon-source-props-v1.json`. Source originals were user-generated downloaded artwork; no new AI art was synthesized for this video. Full opaque pastoral image provided by user **remained a reference only**.
- Worker module `media-worker/app/cartoon_forest_multilevel.py` + unit tests `media-worker/tests/test_cartoon_forest_multilevel.py`; fixed zero-argument action `media.multiplane-depth-travel.cartoon-forest-walk-r1.render` and regression `control-agent/test_cartoon_forest_multilevel_control.py`. No changes to other renderer defaults or stored media r1-r5 samples.
- Local development verified an actual 24-frame H.264 encoder smoke test plus early/mid/late reference frames. The candidate compiled and passed the guarded Windows deployment [#7293](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7293). Worker status [#7299](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7299) confirmed healthy **deployed SHA `16b417111bd86dfc07753421be8c7d2c6e27aa68`** and 185 Spring tests with 0 failures.
- **REAL WINDOWS RENDER** [#7300](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7300) terminal HTTP **200**. Windows real media root `generated/videos/cartoon-forest-walk-multilevel-landscape-r1.mp4`. **1280×720 horizontal 16:9**, **24fps**, **240 frames**, **10.000 seconds**, H.264, **silent**, **1,129,767 bytes**, full SHA256 `6c366feb92a5084dd8c01f7047b5d8f1262e6637a15b0eea48de2dfa43fded21`. No YouTube upload.
- Worker created 8 **separate reusable RGBA PNG assets** in `generated/images/props/cartoon/forest-walk/v1/` plus searchable catalog `generated/images/_library/cartoon-forest-walk-v1.json`. Final scene manifest `generated/scene-plans/cartoon-forest-walk-multilevel-landscape-r1.json`. **23** deliberately composed original-prop instances across 7 visual groups, with independent near/middle/far world placement; walking character in midground, near trees/rocks larger, independent landscape depth.
- **Independent Windows metadata** [#7301](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7301) confirmed the same full SHA, size, resolution, 24/1 frame rate, 10 sec and no audio.
- Independently decoded real Windows stills [#7302](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7302) at 2.6sec and [#7303](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7303) at 7.5sec show a crisp black-outlined white-haired charcoal-hoodie character traveling over pastel grass with large warm-ochre trees, sage-green pines, shrubs, rocks and layered mountains, with natural near/far size variation. The background reference is not flat-replayed. Early vs late compositions change with parallax and continuous camera motion, no hard resets.
- **Editorial caveat (must not overclaim):** this is a 2.5D *still-pose character cutout* translating and lightly bobbing, not a true bone-rigged gait or moving foot articulation; the actual walking sprite depicts one mid-stride pose. The sky and path are separately illustrated by deterministic graphics, whereas main trees/hills/boy/rocks are extracted intact from user-provided transparency PNGs. There is no music/foley. Quality is an accepted **technical first proof** pending owner's aesthetic review, not a locked final cartoon motion preset.
- Any next refinements should preserve r1 and use r2 with real walk-cycle rig/pose alternatives, mild camera entrance foreground, optical parallax calibration, and perhaps ambience; never move next major film scenes or publish without owner request.
