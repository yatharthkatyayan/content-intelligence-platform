# Scene Composition and Sharp Cutout Policy — Multilayer Depth Video

**Status:** proposed V1 composition defaults requested for discussion on 2026-10-26; **not a hard creative cap or authorization to render**. Linked from canonical `docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md`. Applies to fixed-world 2.5D drone scenes with the accepted numbered-word r5 global camera grammar.

## Core correction: not everything should be a movable-in-perspective individual prop

Use a hierarchy of drawable assets and world-space placements rather than one isolated PNG for every bush/rock/cloud/tree:

| Material role | Typical first 10–12s scene | Physical treatment | Proximity |
| --- | --- | --- | --- |
| Distant environment plate / backdrop | 0–1 | One cohesive sourced illustration/neutral matte at effectively infinite depth; if no actual sky artwork exists, do **not** generate sun/clouds/sky as fake extra props | Never close-pass |
| Far landscape silhouettes | 1–2 grouped units | Original mountain/treeline image or carefully authored cluster with stable world transform; split only if distinct parallax matters | Distant |
| Midground scenery clusters | 2–4 grouped units | Trees/shrubs belonging together, precomposed or batched within a logical depth zone; the cluster remains fixed | Medium |
| Readable hero or target opening | 1–2 independent high-detail cutouts | Boy, doorway, rock arch, etc. Object is physically fixed with genuine alpha aperture where required | Near / camera interaction |
| Foreground framing/near-pass pieces | 3–5 independent high-quality units | Large trees, rock masses, hero bushes only where near-edge parallax or physical fly-around is important | Close |
| Controlled extra tight-gap feature | 0–2 independent units | Only an additional meaningful, legible portal/near miss; skip extraneous walls | Close |

**Practical starting budget:** about **8–14 individually authored interactive cutout instances**, **2–4 static grouped mid/far clusters**, **0–1 distant source plate/matte**; approximately **10–18 logical units** in a single 10–12-second major scene. Use **4–7 meaningful depth zones** (not necessarily equal Z spacing). Many illustrated details can be **baked into existing grouped artwork** rather than becoming extra independent sprites. Counts are optional creative defaults, not invariants; readability, silhouette balance, camera clearance and composition are more important than number. A complex environment can legitimately exceed these numbers, but additional instances must have a distinct parallax, occlusion, storytelling, or navigational role. **A cutout is not synonymous with a plane; several cutouts can share a world-depth band without sharing one large raster.**

## Proposed forest Layer 1 arrangement (composition before choreography)

Opening reference: uploaded `Pastoral Walk Through Rolling Hills(2).png`. The full screen must read like one illustration; objects have fixed XYZ chosen by backprojection from that original view. Stage **one coherent environment**, not a new copied grove:

- **Background: 1 unit** — existing source-backed mountain/hill art as composed distant landscape. Neutral matte only if sky artwork is absent; do not invent sky/cloud/sun or make grass/path that do not exist in the curated source library.
- **Mid-distance: 2–3 grouped units** — treeline silhouette and shrub/tree groupings, deliberately placed at a few different far Z values. Merge details that should visually read as one grove.
- **Midground: 2–3 units** — individually legible flanking tall pine and gold/olive tree, other grouped bushes if needed.
- **Hero: 1 unit** — high-quality white-haired walking-pose boy, with a genuinely open alpha gap between his legs and no pose animation during this camera-only diagnostic.
- **Foreground: 4 units** — cropped left hero tree, right edge pine/tree, left rock/shrub cluster, right rock/shrub cluster. Each fixed position; only these prominent props need generous close-pass texture detail.
- **One optional additional gate: 1–2 units** — trees/bushes whose real negative space is visible before the pass, not invisible camera-center alpha arithmetic.
- **Total:** typically **11–14 independently positioned units plus 2–3 grouped distant elements**, not 20+ equally prominent floating stickers. Do not add props solely to meet a numerical target.

The start camera should be designed first: placement, relative scale, silhouette overlap, planted contacts, palette, outlines and recognizable hero position. Then author depths that retain that exact view. Future camera paths may alter travel speed, XY and camera aim **but never change prop locations** to make a passage.

## Cutout sharpness: texture-resolution / LOD requirements

**The current r8 asset atlas is not a high-resolution near-camera source.** Actual bounded atlas crops declared in `media-worker/app/cartoon_forest_multilevel.py`:
- `walk_boy` **341×660**, `pine_tree` **388×750**, `olive_tree` **299×730**, `bush` **390×230**, `rocks` **380×227**, `hills` **700×397**. All are raster alpha PNG textures. Upscaling/overscan to 2560×2048 does **not** recover lost native image detail.
- `forest-walk-cartoon-source-props-v1.json` records larger ORIGINAL sourceCrop dimensions for the respective assets (e.g. walking boy source crop **698×1349**, bush **1309×772**, rocks **1128×673**, mountain **1329×754**), but the current GitHub worker asset folder contains ONLY the packed atlas PNG and JSON, **not those original full-resolution source PNGs**. Availability on the Windows asset library must be verified; don't invent paths or claim they are already available. If originals can be recovered lawfully and verified against provenance/hashes, prefer those native cutouts and publish distinct high-resolution asset IDs.
- Before layout acceptance, project each near-interactive asset at **every planned camera sample**; compute max visible asset width/height at its closest approach. **Preferred detail headroom:** native effective source resolution **≥2× the largest on-screen projected width AND height** at that distance; **1× minimum** without intentional upscaling, with 1–2× reviewed as potentially soft and below 1× flagged/rejected for prominent near-miss imagery. Illustration line art with thin outlines may need 3× or vector source. These are authoring targets, not evidence that an existing image is sharp.
- If a projected boy/rock/tree will magnify beyond available source resolution, **change stage depth, choose a different physical clearance or camera field of view, avoid extreme close-ups, or create/restore a genuinely high-resolution approved version**. Merely converting low-res PNG to SVG, bilinear scaling, AI upscale, sharpening filters, or pre-baking into a large transparent plane does not recreate real linework detail. Upscaling may be an optional clearly labelled experiment, not a substitute for true source detail.
- Prefer true original **vector** outlines (SVG if licensed/available) or exported large transparent lossless source for frequently approached planar objects. Rasterize at adequate resolution for maximum projected size; retain alpha/clean premultiplication, accurate silhouettes, no baked shadow/halo and a single high-quality geometric resampling into final image rather than repeatedly resizing an already downsampled composite. Anti-alias rather than applying deliberate photographic motion blur. Mipmaps/downsampling matter for distant assets, not restoring near-pass detail.
- At major edge-on rotations a flat planar prop still looks like cardboard regardless of texture size. Use cutouts only where the planned camera angle is compatible, or explicitly construct actual geometry / segmented artwork instead of faking depth.

## Hard creative acceptance for each shot: optical composition, not point-ray alpha alone

- **Opening:** independently inspect at 1280×720 and target delivery size (1080p/vertical later as appropriate) to verify a coherent full-frame illustration, recognizable grounded protagonist and balanced foreground/middle/far coverage. Do not fill missing sky with made-up artwork.
- **Camera corridor:** verify alpha clearance across a meaningful **2D viewport envelope** and multiple forward timesteps; do not merely certify a transparent 1–12-pixel center ray. Avoid letting a single opaque cutout cover most of the screen for long enough to read as a blurry blob or unmotivated cut. If a tight leg opening is too narrow for an identifiable framed approach, choose geometry/source that truly supports it rather than teleporting props.
- **Proximity budget:** for any hero near-pass, calculate **max raster magnification at entire projected camera motion** and sample visible effective pixel detail before encoding. Gate near-prop zoom if the source would need severe upsampling or its silhouette loses meaning. Do not treat 2× plane overscan resolution as 2× asset detail.
- **Landing:** ensure visually intentional non-empty landscape vista after mountain overflight (the technical blank-ending regression was fixed in r8), with enough recognizable source scenery to establish where the camera arrived.
- **Render policy:** user-requested MP4 is ALWAYS created on user's Windows local media worker via GitHub issue-backed control agent. This is a composition/documentation phase **only**; no render was requested by the owner in this message. Preserve r1–r8 and the numbered-word reference. If subsequent implementation requested, update source/feature tests and then render a NEW immutable revision. Never auto-switch to sandbox video.

## Latest baseline and why this matters

The last independently verified Windows video was r8 `generated/videos/cartoon-forest-reference-leg-gap-overflight-reframed-windows-r8.mp4`, and its [render/QA ledger](short-production-runs/2026-10-26-cartoon-forest-r8-reframed-run.md) records 10 fixed depth planes with approximately 20 staged prop instances. Its ending is not blank but 3–6 second samples contain oversized, uninformative near-cutouts. **Do not solve this by raising the sprite count or simply adding a background PNG.** Compose the whole environment with fewer purposeful subjects/groups and sufficient original close-pass resolution first.
