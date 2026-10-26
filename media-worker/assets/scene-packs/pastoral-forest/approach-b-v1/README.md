# Forest Approach B — true vector asset kit / scene composition v1

**Status:** first static composition candidate for review. No video was rendered, no Windows-worker file was overwritten, no camera flight has been accepted.

## Contents

- `svg/*.svg`: **seven genuine vector cutouts** built from SVG `<path>` elements and fills, with transparent background. No embedded PNG or external image reference.
- `source-png/*.png`: original transparent AI-generated cutouts, retained for provenance, re-vectorization, and comparison. They are raster source artwork, **not** originally native SVGs.
- `reference/pastoral-forest-reference.png`: user's supplied flattened illustration reference.
- `preview/opening-reference-view.svg`: self-contained path-based static forest layout at initial camera pose. `preview/opening-reference-view.png`: raster inspection only.
- `preview/parallax-*.svg` and PNGs: *static* perspective checks from slightly different camera positions; **not video**.
- `preview/vector-cutout-contact-sheet.png`: all seven assets against a checkerboard transparency preview.
- `metadata/asset-manifest.json`: source mappings, hashes, dimensions, path/contour counts, and production status.
- `metadata/opening-hybrid-layout.json`: fixed world positions and dimensions, initial camera model, grouping and reference bounds.
- `metadata/validation.json`: vector geometry/alpha proof.
- `tools/vectorize.py`: reproducible vector-path quantization/tracing of PNG cutouts. (Vectorizations are artistically approximate, not identical to original paths.)
- `tools/compose_scene.py`, `tools/preview.py`: deterministic first-frame and contact-sheet generation.

## What is approved vs provisional

The user approved *Approach B hybrid composition* as a **general scene system**, not this exact new image layout. The preview combines 10 independent placed world cutouts reusing seven source asset masters, plus authored background and terrain plates. Depths are deliberate initial estimates, not deducible uniquely from the flat source image. The initial camera is 55° HFOV, fronto-parallel. Camera-only translation changes projection; objects remain at fixed world XYZ.

**Critical:** The preview sky is reconstructed from the supplied illustration's visual language as one noninteractive environmental plate; its sun and clouds are NOT independent props. The rolling ground is currently a **static illustration placeholder**, not yet physically correct 3D horizontal terrain. For a moving-camera video it needs true terrain geometry and contact tests. The first frame only approximates the reference; artwork was redrawn/auto-traced and isn't a pixel-perfect segmentation of the uploaded reference. Real between-legs drone clearance and whole-viewport clipping must be validated when camera choreography is designed.

## Windows asset placement / next integration step

Do not paste temporary ChatGPT paths into the Windows codebase. Extract the kit to a durable workspace on your Windows machine, for example:

`generated/images/scene-packs/pastoral-forest/approach-b-v1/`

Keep the archive internal structure unchanged. This is a suggested *new* destination, **not a verified existing Windows path**. Before the media worker can consume it, connect/import the manifest via a new opt-in scene-pack loader and ensure SVG render support is configured. Avoid automatically replacing the existing forest atlas or earlier video artifacts. **Only the Windows media worker may create videos.**

## Re-run static conversion (no video)

Install the Python dependencies (`Pillow`, `numpy`, `opencv-python`, `cairosvg`) and run:

`python tools/vectorize.py`

`python tools/compose_scene.py`

`python tools/preview.py`

The current SVG tracing is contour-based color-region vectorization. It is mathematically resolution-independent, but not a guarantee that fine details are production-quality hand-drawn vectors. For important extremely close passes, refine SVG paths/artwork and test real rendered detail at the maximum planned projected size.