> **2026-10-29 initial scene assembled:** Actual 24-layer source-hash-pinned static camera-zero Windows PNG at `images/scene-renders/configurable-multiplane-v1/scene-night-city-camera-zero-v3/opening.png`. [Complete visual/depth/QA ledger](short-production-runs/2026-10-29-night-city-camera-zero-assembly.md). Original sources preserved. Full horizontal road geometry and world-transition masking still pending; do not claim a finished 2.5D video.

# Night City: verified one-cutout-at-a-time 2.5D generation and asset acceptance workflow

**Status:** Active owner-approved workflow; Windows READ-ONLY folder inspection COMPLETE on 2026-10-29 (33 images: 31 generated art, 2 original/reference copies). All 28 prompt roles have a visual candidate, but art is provisional until camera-zero composite and key openings/geometry are verified. See [actual file-by-file visual/alpha audit](short-production-runs/2026-10-29-night-city-existing-assets-visual-audit.md). Do not confuse a successful asset inventory with owner approval.

## Source of truth and storage

- Camera-zero original is `Neon Rain Alley with a Cat(8).png`, 1672×941 RGBA, SHA256 `97a9385f8349f7c8e1ee389aa6af3fd92264029e558ee0db232a5c788435584b` (identical source art to preceding uploads).
- Owner's art folder: `C:\contentplatform\contentplatform\generated\images\night city` or case/dash variants as discovered by bounded inspection. Never assume a filename identifies visual content.
- The 28 self-contained numbered job prompts, `01...`–`28...`, are the per-asset generation briefs. The earlier bundled master prompt **is not** a substitute for a one-subject image request.
- First scan **existing** images and map them by visual content to each role; review alpha, full silhouette, occluded completion and camera-zero projected placement. Preserve acceptable art even when its filename differs.
- Images and prompts provided in ChatGPT and images on Windows are distinct until paths and SHA-256 match. Never claim a remote file exists based only on ChatGPT generation.
- Artwork must be generated/edited/inpainted by the image generation model; Python/Pillow/FFmpeg can inspect, create diagnostic thumbnails, register, composite and render, **not** generate the artistic cutout or fill unseen illustration details.

## Mandatory generation loop — exactly one sublayer per call

1. Choose one visual role only (e.g. G3 right neon facade, not `all city assets`). Read its numbered standalone prompt + the approved original reference image. **No sheet/grid/collage or extra object.**
2. Target the actual original 2D subject's silhouette, palette, local perspective, unique signs/props, and reference canvas location; don't demand exact hidden scratch/window pixels.
3. Artistically complete occluded or off-frame geometry that camera movement could expose. A shop must have finished structural edges behind props; a character must have full body/tail/shoes; an industrial rail/gateway must have complete underside and actual alpha openings.
4. Specify transparent PNG (actual alpha outside physical silhouette, holes inside wheels/railings/arch) for cutouts. **Exception:** far sky G5 is full opaque backplate; wet road is separate ground-surface art with transparent outside and projected onto a horizontal world plane rather than used as an upright card.
5. State exactly what must be absent. Keep connected related parts as **one** asset when they are on the same scene plane and need no independent motion; otherwise split into separate source-complete cutouts.
6. Inspect result: Is it the one requested subject? Are texture/shape/alpha and original screen placement coherent? Compare under already accepted covering layers. **Small aesthetic redraws are acceptable** if recognizable and composite-compatible. Reject grids, opaque fake alpha, central gate fill, visible duplicates, missing crucial subject limbs/edges, and high-impact mismatched perspective.
7. Mark `PROVISIONAL_COMPOSITABLE` only after a single-image/alpha/silhouette check. Render camera-zero with actual depths and verify occlusion, scale and silhouette before upgrading to `COMPOSITE_VERIFIED`. Owner approves art separately.
8. Do not repeat an accepted distant or hidden-area generation for minute details. Reopen only an observed defect in the composed initial frame or representative camera views; at most one targeted revision before reassessing the planned overlap.

## Scene hierarchy and expected asset roles

**G5 distant sky:** far skyline, rain and cyan giant hologram, default opaque; one far-city plate. Distant vehicles may remain baked if not separately moving/duplicated.

**Terrain:** wet street reflections and puddles as a coherent road source projected on a horizontal ground plane. Not a second opaque skyline or upright fake plane.

**G4 structure:** elevated footbridge with railing/pedestrian silhouettes where appropriate; separately the golden illuminated underpass gateway, **physically empty alpha aperture** and full structural supports. Portal geometry is particularly high-priority.

**G3 major alley environment:** left orange ramen stall, right hot-pink `ネオン` facade, optional inner-left/inner-right walls, red cat flags+rope, nearby lanterns, small cyan-screen delivery drone, optional steam/plumes, cables and umbrellas/crowds as needed. Major facades keep original shape and camera-zero alignment.

**G2 hero:** central half-lidded dark-haired techwear boy with glowing magenta backpack/boots, and small yellow-eyed black cat with pink collar. A previously accepted combined figure+cat is allowed; separate sprites are replacements when animation requires them, **never duplicate** a combined source.

**G1 closest:** left front bicycle and heavy pole (actual holes through wheel spokes); right garbage bags, bins and near utilities. Near object alpha/silhouette and original crop need highest matching precision.

**Original 28 numbered target files (semantic matching, not compulsory 28 assets):**

01 skyline, 02 street, 03–05 far flying vehicles (optional), 06 footbridge, 07 gateway, 08 bridge crowd (optional), 09 underpass crowd (optional), 10 left ramen shop, 11 right neon shop, 12 left industrial wall (optional), 13 right inner wall (optional), 14 cat-logo banners, 15 overhead cables (optional), 16 large left lantern (optional independent replacement), 17 small right lantern (optional replacement), 18 courier drone, 19–20 steam plumes (optional), 21 boy, 22 cat, 23–24 umbrella walkers (optional), 25 bicycle, 26 left heavy pole, 27 right garbage/utilities, 28 giant blue hologram (optional independently movable replacement).

**Optional means** generate/retain it only if distinct independent depth/animation or composite gap warrants it. Do not recreate a lantern/sign/vehicle already baked in a satisfactory parent layer unless the old duplicate is removed/hidden.

## Depth and camera composition contracts

- Increasing Z is farther from the camera. Initial indicative G1 ~6–7, G2 ~10–11, G3 ~17–24, G4 ~34–37, G5 ~55–90. These values are planning anchors, not accepted calibrated positions.
- Solve actual `screenX, screenY, scaleX, scaleY`, world size and Z from each generated full-alpha silhouette against the original *camera-zero* reference, preserving exact edge overlaps and occlusion. Depth is physical: a nearer rock/bin can naturally mask an object behind it.
- Keep sky continuous behind banners/bridge/facades; paint in hidden far regions only as needed by the planned camera path. Do not reject a distant city solely for harmless extra cars/towers behind closer cards.
- Preserve a genuine traversable G4 gate aperture and a world-space camera-dependent portal stencil that suppresses G5/terrain ONLY on camera rays passing through the gate to World B; no fake checkerboard gateway and no identical static 2D holes in every source plate. **Cross-world stencil remains unimplemented; do not claim video-ready portal.**
- First camera-zero composite, then a few selected lateral/forward flight samples, only then full camera flight or new world transition. Existing generic per-layer motion/camera is reusable and must not be rewritten per object.

## Read-only QA of on-disk Night City image folder

- The old `media.multiplane-depth-travel.image-inventory` action scans `generated/images` and `multiplane-poc` only, so it cannot establish which files are in `generated/images/night city`.
- New bounded **`media.night-city.assets.page`** action (argument `{"page":0}`, permitted 0–19) scans ONLY the child directory matching `night city` case-insensitively, enumerates PNG/JPEG/WEBP (max 120), reports filename, dimensions, file SHA256, actual alpha proportions/extrema/bbox and renders **small diagnostic previews in memory**, six per page.
- Previews use a checker solely to *view* actual transparency; they are not generated art and never alter sources. No arbitrary paths, directory writes, renames, code segmentation or image uploads.
- Once the Windows agent returns all pages, map each visually observed file to semantic numbered target, mark `USABLE / PROVISIONAL / NEEDS_FIX / WRONG_SUBJECT / DUPLICATE / OPTIONAL_NOT_NEEDED`; record evidence by SHA+filename, not filename alone.
- Gate: check center aperture truly alpha 0. Near bicycle: wheel interior truly alpha. Road: surrounding alpha plus believable perspective, then horizontal-world projection before composite approval. Skyline: opaque is correct. Steam can contain many semitransparent pixels and may be accepted even if alpha metrics look unlike hard-edge sprites.
- Any audit that only has filenames and alpha metadata must be labeled **METADATA_ONLY**, not called a visual content review.

## Deliverable and quality gate

An inventory table in this repository identifies each source `relativePath`, `sha256`, **visually inferred actual subject**, image QA status, whether asset is required/optional, and any observable issue. No user manual renaming required. A scene-ready collection is not proven until no mandatory depth role is missing and a real camera-zero composite looks right. This workflow applies to future original-scene 2.5D cutouts too, with per-scene references and image families adjusted.
