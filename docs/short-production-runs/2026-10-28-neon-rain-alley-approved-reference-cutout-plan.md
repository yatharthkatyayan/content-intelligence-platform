# Cyberpunk neon rain alley — selected master reference and AI-generated cutout reconstruction (2026-10-28)

## User approval and source truth

Owner selected the most recent **simplified 2D** rainy cyberpunk alley image, 16:9, showing **Concept 4D sleepy host + black cat directly over distant underpass/exit**. They explicitly request: **analyze the exact image; generate completed PNG cutouts and sublayers for the generic 2.5D depth renderer**. Do NOT substitute an alternative cyberpunk city or recreate studio-polished artwork. Do NOT extract incomplete visible fragments by masking/cropping in Python; missing portions behind props must be **image-generated/inpainted**. The original image remains the *pixel-level camera-zero registration reference*, with output not accepted until scene composition and original silhouettes match.

Uploaded master at assistant runtime `/mnt/data/Neon Rain Alley with a Cat(1).png` (user supplied). Intrinsic PNG **1672×941 RGBA**; SHA256 **`97a9385f8349f7c8e1ee389aa6af3fd92264029e558ee0db232a5c788435584b`**; **all alpha=255** (no transparent pixels at all). **Exit pale diamond/checkerboard region is baked-in opaque artwork**, NOT genuine alpha. Cannot pass camera physically through that as-is. These facts were established by reading the user's exact PNG with Pillow, not guessed from displayed image. Do not claim that the image is already on the owner's Windows media-worker; asset registration/copy and SHA must be independently checked there.

Composition: low-angle rain-slick night alley, warm orange ramen shop at left, pink/cyan sign tower at right, overhead electrical cables, cat-marked laundry flags and lanterns, multi-level bridge crossing center distance, dark street pedestrians, flying cars and a right-center delivery drone, foreground bicycle/props, small black cat and sleepy 4D original host in central lower area. Distant **narrow underpass window**, partially covered by host/cat, is intended exit. Visual style is relatively economical flat neon 2D with still too much micro-detail in some structures: preserve current selected art character/pose/silhouette as much as possible, not a different host. This alley is style-specific, but creator persona and recurring cat adapt costumes while preserving identities.

## Layer map — meaningful world Z separation, original image registration bounds

The reference itself is a single flattened RGBA image; the following are **planned generated full-source assets**, not fabricated existing cutouts. Nominal XY image coordinates relative to master 1672×941 given as visual estimates (subject to full PNG alpha-bound test and alignment).

| Group / target depth, increasing Z farther | Asset(s) to generate by IMAGE EDIT | Visible area / key overlap / what must be reconstructed |
| --- | --- | --- |
| 0. Master registration reference (not a placed layer) | Original `reference-master.png` SHA above | Exact 1672×941 first camera frame, preserved unchanged for overlay QA |
| 1. Far city/sky, Z≈56–80 | **Full skyline/sky plate** with all near objects, signs, bridge, host/cat, tunnel gate removed; extend/inpaint complete buildings, night sky and skyline behind obstructing facades and signs | 1672×941, full scene coverage, no baked checkerboard exit, visible beyond all nearer layers for lateral camera reveal |
| 2. Distant underpass/gate, Z≈38 | **Full gate frame + surrounding wall/street structure cutout** with central actual alpha aperture, no checkerboard; deep backplate or covered transition staged separately | Center lower distance, approximate projected x750–1165, y430–860; host/cat occlude portal from camera zero. Alpha *open* inside frame, complete undersides; don't leave black fill/baked check texture |
| 3. Mid bridge/station and distant pedestrian silhouettes, Z≈29–34 | Separate **transit overpass** full spanning piece (plus optional back figures) | Broad horizontal architecture x580–1360 y225–590, bridge behind hanging flags, front of skyline. Frame geometry must not cross real gate aperture improperly |
| 4. Left shop facade + ramen stall, Z≈17–25 | **Left alley architecture/stall plane** with complete neon lantern, signage, shop and side pipes behind bicycle, flags, host | Approx x0–730, y0–925; complete wall shape and hidden lower/inner parts to keep camera from exposing empty holes |
| 5. Right facade + large vertical pink sign, Z≈17–25 | **Right alley architecture/stall plane** full behind near right box/steam and smaller drone | Approx x1160–1672, y0–930; preserve large pink vertical sign, lamp and shop canopies; complete behind right near occluders |
| 6. Hanging flags/cables/lantern, Z≈12–21 | 1–3 **source-complete isolated hanging rig cutouts** (top canopy, cat-print flags, cords and/or orange lantern) | Midframe near-top crossing x360–1370 y85–460; real internal spaces/alpha transparency between cables, avoid a rectangular background |
| 7. Flying drone/traffic, Z≈14–31 | **Right hover courier-drone** with wings/underside completed, optionally independent flying car silhouettes farther behind | Right upper middle around x1100–1275, y400–520; distinct near-field flypast and independent pose/XY/Z motion possible with existing generic layer animations |
| 8. OC and cat, Z≈9–12 | **Two SEPARATE source-complete transparent character cards**: 4D sleepy slim host + black cat, including complete feet, backpack, hair/tail, interior silhouettes and hidden limbs | Host near x790–965 y470–855 and cat near x914–997 y745–860, silhouettes genuinely cover underpass from camera zero; no backdrop/hard-edged rectangle. Independent poses later |
| 9. Near-frame depth furniture, Z≈5–9 | **Near left bicycle/frame and near right box/pipes/foreground clutter** as independent complete transparent cutouts | Strong blur/dark frame at x0–450 and x1300–1672; reconstruct hidden bicycle rim/spokes/poles rather than clipping source at image boundaries. Keep manageable near-plane field coverage. |
| 10. Lower wet ground, staged as reference-aligned plane(s) | **Pavement/reflection scenic plate** completing street beneath removed occluders | Bottom region y700–941; design actual 2.5D ground representation (current renderer uses vertical cards only) and avoid fake horizontal depth. May form one lower collage scenic plane until renderer needs true floor support. |
| 11. Atmosphere/people as needed | Isolated steam, distant umbrellas/pedestrians, potentially rain | Source-complete small sprites, not essential to first sky/portal proof; restrict total props to meaningful depth/silhouette units, do not force one layer per tiny sign/pipe. |

### Overlap logic at camera zero

Near bicycle/right frame > near host/cat > near lantern/cables/flags, near props > side facades and drone (depending actual image pixel overlap) > multi-story bridge/gate > far skyline/sky. Actual depth order must be solved from selected source artwork overlap and occlusion edges; no invented arbitrary Z may contradict visible silhouettes. **Host/cat screen-overlap gate**, distinct world Z. Once camera moves laterally, the real opening behind host becomes visible; steer around objects toward a tighter gate. An actual open *portal geometry* is essential: PNG art with alpha<255 inside true frame throat; optional scene B visible behind aperture must be explicitly prepared.

### Generation order and QA

1. **Generate complete backplate first** using image editing/inpainting based on the user's exact uploaded illustration. Fill completely occluded space; avoid hallucinated large focal elements; preserve the local palette, perspective and skyline. It must be full-coverage and have no character, cat, giant near signage, foreground bicycle or checkerboard.
2. **Generate actual gate cutout** with complete supports/overhead frame and real alpha inside. Inspect pixel alpha and visual structure (do not assume checker pattern equals transparency).
3. **Generate separate 4D and cat cutouts** in matching style with transparent background and COMPLETE head/limbs/tail/backpack/feet; compare against exact user-approved silhouettes.
4. Generate **side facade cutouts**, **hanging rig** and **near foreground furniture** with missing details invented consistently by image generation. Include one complete near drone cutout separately. Each generated PNG needs actual transparent pixels, no scenic background, no accidental checkerboard texture. Store individual files independently and record exact SHA/dimensions.
5. Assign each cutout a reference image-space screenX/screenY/scaleX/scaleY; select close but meaningful world Z; run existing generic world compositor on OWNER WINDOWS only, compare first frame pixel/silhouette against exact source. Adjust asset art as needed; NEVER solve a mismatch with per-object renderer hacks.
6. After initial still accepted, test authored generic XYZ drone path with camera passing over/around host-cat and between central objects toward the tight gate. Any MP4 must encode on owner's **Windows media worker** via existing GitHub issue-backed control agent; no assistant sandbox MP4.

**Critical generation limitation:** ImageGen returns individual rendered images, not a guaranteed multi-layer aligned source scene, animation, true pixel-precise matting or verified machine-readable registration. Each generated PNG is a candidate asset requiring alpha, occlusion, underpainting and camera-zero QA. If image generation produces inaccurate assets, regenerate/refine instead of disguising artifacts with code crops.

## Status

- Original approved master verified / source SHA/dimensions/alpha confirmed.
- Layer plan and grouping recorded, along with desired full hidden art/portal alpha.
- ImageGen cutout generation: **in progress**, verify actual files/alpha before reporting results.
- No source asset Windows registration, scene JSON with real cutout SHA, camera-zero match, or Windows render claimed at the planning stage.
