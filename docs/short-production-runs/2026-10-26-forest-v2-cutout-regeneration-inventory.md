# Forest V2 — exact cutout regeneration / creation inventory

**Date:** 2026-10-26. **Scope:** owner request "check all the cutouts that needs to be changed and make a list of them to regenerate". **Decision:** **2 existing scenic plates need NEW completed versions, 1 additional full-coverage terrain underlay must be CREATED, and all other 7 original PNG files stay unchanged.** Do not interpret an unchanged decorative `ground_meadow.png` as a standalone complete ground. No new image or video generated in this audit.

## Verified source context and precedence

- Audited active latest branch `feature/engagement-bait-cross-episode-render` at starting HEAD `c3e7ec723eb5adcac47ae661b111d2629bdfc45d`; default `main` is stale. Read latest owner scenic coverage/6-DOF drone contract, `docs/FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md`, existing cutout QA, the exact nine PNG source manifest, seven vector metadata entries, 7 actual SVG source XML files, forest v1 layout and real film history. Originals are installed in owner Windows `generated/images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/`. Original full PNG binaries are **not** stored in GitHub; the owner previously supplied standalone mountain, ground, sky and complete-composition images for visual review. The seven SVG masters are real vector path artwork with no embedded raster image and no opaque full-canvas rectangle. For the **mid-forest** individual PNG, the intended scenic-role/lower-underpaint issue is supported by the project plan and transparent SVG source structure; inspect actual full-resolution PNG and its camera-pose alpha mask once immediately before authoring its replacement rather than pretending we re-inspected binary PNG pixels in GitHub.
- Existing proven independent far/mid/sky art **does** appear behind moving foreground trees in the first Windows video; do not mistakenly regenerate foreground cutouts or the sky because a generic one-image segmentation example has no background behind objects. The user's newer rule demands **coverage-complete plates over supported camera viewpoints**, so valid art from one trajectory is not sufficient proof for entire camera volume.
- Source visual references from owner: full composed illustration; standalone RGB blue sky with sun and clouds; isolated RGBA mountain band; isolated RGBA meadow/shrub/grass foreground. These confirm sky is filled and mountains/meadow have transparent black-display margins below their painted shapes. Black shown by an image viewer in those margins indicates transparency **unless independently proved opaque black**; do not paint a black backdrop.

## The exact list of nine original image files

| Original asset | Source image state | V2 instruction | New derived/new output |
| --- | --- | --- | --- |
| **`mountains_hills_far.png`** | RGBA, 1672x941, original SHA `ecf81351ff03f6bb9e70e551bd75831ea512d004a3dd9ae1b45fbcbd9b71e446`; owner image clearly shows scenic shape with unused transparent space below | **REGENERATE AS A DERIVED COMPLETE FAR SCENIC PLATE**. Keep exact mountain crest, palette and contour. Paint/reconstruct physically plausible illustrated lower mountain/valley/hill band behind it **through required lower extent**; fill supported width/sides/overscan, but keep sky-visible contour above | `mountains_far_complete_v2.png` |
| **`forest_treeline_midground.png`** | RGBA, 1672x941, original SHA `5b94102b3dfc2d6332d5839c51119f3600ff8f2f953a58640d9853ea19e5905e`; distinct midforest silhouette group, 16 standalone SVG color paths, no opaque full-frame rectangle | **REGENERATE AS A DERIVED COMPLETE MID SCENIC PLATE**. Keep tree/bush skyline and source details, reconstruct/match lower forest vegetation and land to required base; overscan for side shifts. Do not create arbitrary flat-green rectangle, accidentally duplicate front trees, or replace the mountain layer | `forest_mid_complete_v2.png` |
| **`ground_meadow.png`** | RGBA, 1672x941, original SHA `6c851bb21c00b5420b58b11ec66eaa37a373f51a13a471b79454689101ec06f2`; real decorative green meadow/path, **visible transparent outer/bottom edge** | **KEEP ORIGINAL DECAL**. It should not be the sole ground texture; pair it with new **opaque continuous source-style painted world-terrain** whose extents and UVs cover the supported drone volume. Optional merged proof still may demonstrate completed image, but preserve original as independently reusable foreground/detail overlay | **NEW** `terrain_underlay_complete_v2.png`, plus original unchanged |
| `sky_sun_clouds.png` | RGB, 1672x941, original SHA `240bc9d9653663705a46efe464788bb295df9fbb5e3a88775450fbae32644b1d`; visually complete at frame 0 | **KEEP**. No regeneration now. Validate angular extent/overscan only when drone-view sampling proves an uncovered area; optional later source-aligned extension | none now |
| `character_white_hair_walking.png` | RGBA 1086x1448 | **KEEP** complete discrete character cutout; add shoe contact anchors as metadata, no new art unless later side view requires it | none |
| `tree_olive_hero.png` | RGBA 1086x1448 | **KEEP** object cutout, reused in several fixed world instances; record actual roots/contact pivots without changing alpha art | none |
| `tree_pine_hero.png` | RGBA 1086x1448 | **KEEP** object cutout; same contact and supported-view checks | none |
| `rocks_leaves_left.png` | RGBA 1448x1086 | **KEEP** discrete rock/leaf/shrub group cutout; ground pivot metadata; no need for a full-frame painted slab | none |
| `rocks_shrubs_right.png` | RGBA 1448x1086 | **KEEP** discrete rock/bush group; ground pivot metadata | none |

**Count:** 9 original PNGs inspected via metadata/source roles/history; **2 new derived replacements** from original scenic assets + **1 genuinely new opaque ground underlay**, **7 original PNG files retained in full** (including original two far/mid as immutable sources). Do not conflate *seven kept as active unmodified V2 roles* with *seven immutable files*; all 9 originals remain on disk, but far/mid scenes are displayed through their new derived V2 versions.

## Regeneration prompts and asset-quality gates

**A. Far mountains full painting (`mountains_far_complete_v2.png`)**

Use the *actual* `mountains_hills_far.png` and frame-0 composition as conditioning/source. Preserve mountain summits, shapes, color gradients and ink outlines pixel-aligned in visible original region. Extend **below** each hill as coherent painted further land/foothills into the required lower image base, plus tested side/vertical overscan; realistic overlap with foreground forest. Upper area above ridge must stay transparent (to let the independent sky show). Record an alpha coverage mask and pixel source/reconstruction mask. Do not insert new mountains replacing the approved top silhouette.

**B. Mid forest underpainting (`forest_mid_complete_v2.png`)**

Condition on the actual `forest_treeline_midground.png` and full opening. Keep top tree shapes, nearby distant pines, palette, linework and original existing forest positions aligned. Author convincing vegetation/land **below the forest front line** so a foreground hero/tree can slide aside without showing empty transparent bottom. Keep intentional sky transparency above treetop skyline. Correct overlap with mountain layer behind and meadow/ground in front; use additional approved references if the lower original was not painted.

**C. Opaque horizontal ground (`terrain_underlay_complete_v2.png`)**

Use the *actual* `ground_meadow.png` illustrated grass/path textures as strong art-style reference but generate a distinct **seamless/extended continuous meadow ground surface** for fixed horizontal or gently meshed world geometry; enough ground detail/path continuity for camera looking down, traveling X/Y/Z and crossing the plane boundaries. It MUST be **fully opaque wherever rays intersect authored terrain** and must not be an enlarged screenshot/one-color fill. Keep original meadow as a separate transparent detail/decal overlay. Require actual source hashes/provenance and texture scale/UV calibration. The lower scenic plates are vertical/background underpainting; the new true terrain is what prevents sky below feet on downward views.

## Acceptance tests before declaring any image "done"

1. 1672x941 opening composite stays aligned with owner's full original. Every derived far/mid asset has deliberate sky-alpha ABOVE visible skyline and **full illustrated lower fill in its required coverage region**, no accidental rectangular outlines/halos/black/white margin.
2. Ground underlay is 100% opaque in tested world-ground UV footprint; grass overlay has no unintended sky gap when blended over the ground. Avoid synthetic solid green fill.
3. Hide foreground trees, rocks and boy and render backplates alone from opening and sideways/deeper positions: no missing painting revealed behind.
4. Source alpha/outline and reference silhouettes are unchanged in retained regions; original nine SHA256 untouched; every V2 derived asset new SHA and generation/restoration provenance.
5. Test bounded XYZ translations and yaw/pitch/roll at varied camera poses; if coverage is inadequate at extra angles, add explicit view-specific fixed art, not per-frame billboard motion. Do not mistake deliberate close-up enlargement for a defect.
6. Generate/inspect **real Windows worker** scene stills and reference mask comparisons; when adequate, implement film V2 then independently verify on-host MP4 metadata/frame decoded QA. No V2 code/art/video claimed yet.

## Repo paths and next step

Canonical V2 plan: [`docs/FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md`](../FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md). Scene manifests: `media-worker/assets/scene-packs/pastoral-forest/approach-b-png-v1/source-manifest.json`, `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/asset-manifest.json`, initial `opening-hybrid-layout.json`; renderer: `media-worker/app/forest_approach_b_camera_v1.py`. Future derived outputs should live under Windows `generated/images/scene-packs/pastoral-forest/approach-b-v2/derived/`; new metadata path `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/derived-assets-manifest.json`.

**This audit is a regeneration list only, not authorization to overwrite sources or a claim that three new assets were already generated.**
