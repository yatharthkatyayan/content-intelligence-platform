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
