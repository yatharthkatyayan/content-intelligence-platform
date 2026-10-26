# How the forest opening frame is assembled and how each depth is chosen

**Date:** 2026-10-26. **Purpose:** User requested an explanation, with diagrams, of how the initial image is generated and how the depth for each forest cutout is decided. **Scope:** explanatory docs only; **no art regeneration, worker deployment, or MP4/still render**.

## Two different "initial images" — do not conflate

1. **Original concept/reference illustration:** The owner-provided composition `Pastoral Walk Through Rolling Hills(2)/(3).png` (boy, trees, meadow, mountains, clouds) was the image/art direction to reproduce. The source artwork was produced/approved separately from our renderer (the supplied concept is illustrated or AI-generated artwork); the renderer **does not currently create that original source composition from a text prompt**. We are not claiming an automated generative "initial scene planning" model or AI-derived true depth exists today.
2. **Rendered frame at camera t=0:** Code **recomposes already approved separate image assets**: one RGB sky, one RGBA decorative meadow, seven RGBA source masters instantiated into 10 fixed world-space cards. The static PNG-versus-SVG comparator creates a 1672×941 source-layout composite, and `forest_approach_b_camera_v1.py` constructs a shared pinhole camera (55° horizontal FOV, position [0,0,0]) to project those cards into 1280×720 video; V2 `forest_v2_scene_preview.py` adds original-silhouette-preserving completed scenic underpaint plus an opaque horizontal ground texture for four Windows preview poses. V2 is **not an automatic new image generator** and no V2 MP4 has been rendered.

## Geometry in the actual opening layout

Source of truth: `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json`.

**Camera**: Reference pixel size **W=1672,H=941**, principal center **(836,470.5)**, horizontal field of view **55°**, shared focal length **f≈1605.941 px**. First camera at x=y=z=0; yaw=pitch=roll=0. Positive Z is farther from the camera.

| Opening-card instance | Source image master | Authored world depth Z | Visual role |
| --- | --- | ---: | --- |
| rock_cluster_left | rocks_leaves_left | **2.6** | foreground near |
| rock_cluster_right | rocks_shrubs_right | **2.7** | foreground near |
| olive_left_frame | tree_olive_hero | **3.4** | framing tree near |
| pine_right_frame | tree_pine_hero | **3.75** | framing tree near |
| walking_boy | character_white_hair_walking | **5.1** | character reference scale anchor |
| pine_left_mid | tree_pine_hero | **8.8** | midground tree |
| olive_right_mid | tree_olive_hero | **10.5** | midground tree |
| olive_left_mid | tree_olive_hero | **11.0** | midground tree |
| mid_forest_group | forest_treeline_midground | **17.0** | background forest plate |
| mountain_group | mountains_hills_far | **38.0** | far scenic plate |

The same 7 SVG/PNG master names can be *reused* as multiple fixed world instances; thus there are **10 quads**, not 10 different original sprite files. **Sky** is a special distant card at nominal **Z=1000**; it's not a fly-by object, and in V1/V2 a source sky image is used as fallback. **Ground** is a different kind of surface, mapped horizontally at **Y=-1.30** from source pixels; it is **not** a vertical card with one depth Z. The V2 terrain underlay is RGB opaque texture behind the original RGBA grass/path overlay, projected onto the same floor surface.

**Critical limit:** the assigned Z figures are an **illustrated-unit scale for relative depth, not surveyed meters or a true AI depth map**. The boy was approximately anchored by assuming its projected height (~537 px) corresponds to a stylized world height of about 1.7 units; using `Z≈f*1.7/537≈5.08` suggests 5.1. Then other scenes were assigned nearer or farther to reproduce visible overlap and desired moving-camera parallax. Mountain Z=38 and sky Z=1000 are creative choices, not distances learned from the pixels. The existing renderer does not optimize every Z value automatically, and the current floor Y=-1.30 still has known imperfect physical foot/tree contacts. A single painting cannot determine physically correct 3D depth uniquely.

## 2026-10-27 clarification — far assets are physically scaled larger

**Owner asked:** "don't we need to create different size cutouts? for example if the mountain is far away, we should make it larger and then put it far away". **Answer: YES. The current engine ALREADY makes each *world-space quad* larger as its chosen Z increases.** We do **not** need to regenerate a different raster file for each distance, since there is a difference between the texture's native PNG/SVG resolution and the physical world size of the card showing the texture. Use the same original artwork and choose world `width = screenVisibleWidthPx * Z / fx`, `height = screenVisibleHeightPx * Z / fy` to preserve its designed opening-frame projection.

**Actual audited source values** from `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json` with 55° HFOV and `fx≈1605.941`:

| Element | Z distance | Target box in 1672x941 opening | World-space quad dimensions |
| --- | ---: | --- | --- |
| Boy `walking_boy` | **5.1** | **309×537 px** | **0.9813 × 1.7054 world units** |
| Mid forest `mid_forest_group` | **17** | **1642×287 px** | **17.3817 × 3.0381 world units** |
| Mountains `mountain_group` | **38** | **1672×410 px** | **39.5631 × 9.7015 world units** |
| Close olive `olive_left_frame` | **3.4** | **700×759 px** | **1.4820 × 1.6069 world units** |

These are not realistic metric sizes — the original is stylized and authored depths are relative. Mountain is ~40.3× wider **in world space** than the boy, and further away; the current starting camera therefore still sees it as a visually appropriate full-width background. If the same **309 px** projected object were moved from Z=5.1 to Z=38, its world width would need to change from ~0.981 to **7.31 world units**, a 38/5.1≈**7.45×** increase, or else it would appear smaller in the opening frame. When the camera moves later, natural depth-specific scaling and parallax follows.

**Image resolution policy:** A 1672×941 PNG is a texture file, not a declaration that its world quad is 1672 world units wide. It can be rendered on a 39.56-unit-wide mountain card without re-generating that file. Regenerate higher-resolution artwork or retain vector SVG only **if** magnification makes the texture blurry/pixelated at target viewing distance. The authored world dimensions must be separated from native asset resolution in manifest and validation; do not accidentally rescale PNG bytes or warp the opening silhouettes to "fix perspective". V2 scenic extension changes the *coverage art* and adjusts geometry to keep the original skyline fixed — it does not invalidate inverse-projected world sizes.

**Follow-up engineering note:** Any future auto-depth solver must always recompute world X/Y/quad dimensions as a coupled transform when Z is edited (and ensure ground contact / silhouette alignment), not change only `world.z`. Camera movement stays single shared world projection, all objects fixed. This clarification is docs-only: no Windows render, no sprite generation, no runtime code change.

## How source placement becomes a world object

A source RGBA silhouette is alpha-cropped/registered to a target `visualBoxPx` in the reference illustration. The authored `depth` Z for that object is chosen first. Its center/size are then **back-projected** using the same opening camera for every object:

```text
f = (W/2) / tan(horizontalFOV/2)
cx = W/2 = 836; cy=H/2=470.5
imageBox = [left,top,w,h]; center=(u,v)=(left+w/2,top+h/2)
worldX = (u-cx)*Z/f
worldY = -(v-cy)*Z/f
worldWidth = w*Z/f
worldHeight = h*Z/f
```

**Actual boy example**: `visualBoxPx=[494,274,309,537]`, center `(648.5,542.5)`, Z=5.1 → world X≈−0.595, Y≈−0.229, width≈0.981 and height≈1.705. These values agree with `walking_boy.world` in the actual layout JSON. The frame-0 pixel appearance remains the same if **all of X,Y,Z,width,height are doubled**; however **its parallax under camera movement is different**. This is why the illustration constrains the screen projection but does **not** uniquely reveal Z.

Example first-shot camera `camera_at(t)` in V1 is a 6s eased +Z push `cameraZ=3.53*(3u²−2u³)`, `cameraX=0.14*(3u²−2u³)`, y=0, no rotation. Sprites stay fixed. With pure forward motion, projected apparent-size factor at camera depth c is **Z/(Z−c)**. Thus when c=3.53 at the end, boy Z=5.1 is ~3.25× its initial projected size but mountain Z=38 only ~1.10×; huge near-pass scale is **owner-accepted true perspective**. Real V2 preview currently reuses **these same V1 positions**; it has NOT yet implemented fully tested yaw/pitch/roll 6DOF volume coverage or depth-buffer/per-pixel terrain occlusion.

## What decides depth in this project, in priority order

1. **Semantic/overlap evidence**: rock framing must be in front of the boy, trees partly ahead/behind, forest behind actors, mountain behind forest and sky furthest away.
2. **Scale anchor (optional/stylized)**: boy at roughly 1.7 units gives a candidate Z≈5.1 from its 537px picture height. Does not mean every tree must satisfy true-world meters.
3. **Visible box alignment (deterministic)**: given chosen Z, calculate world X,Y,width,height from the same 55° camera. Ensure original compositing relationships match source opening.
4. **Ground contact**: meaningful shoe/root/rock anchors and a coherent horizontal terrain model are constraints to implement/refine, NOT accurately solved in current V1/V2 code.
5. **Parallax under camera testing**: foreground should naturally grow/shift more than mountain; closeup growth permitted. Test real camera movement, overlap, disocclusion coverage, card edges, near plane.
6. **Art completeness for supported flight volume**: original sky and silhouette sources plus V2 completed far/mid scenic underpainting and opaque ground are now staged. Need expanded multi-pose and depth-aware QA before unrestricted drone claims.
7. **Review and adjustment**: if a chosen Z produces physical crossings, mismatch or empty coverage, adjust the authored world depth/geometry and regenerate reference-aligned transforms (without independently moving sprites during a shot). No fabricated "AI depth was measured from illustration" claims.

## Honest geometry/renderer caveats

- Sky is currently nominal Z=1000 and source-backed; lateral/rotational background extension needs further work.
- Ground's fixed Y=-1.30 was backprojected from source floor illustration and may not meet the boy's exact foot anchor; no physically correct per-pixel z-buffer/terrain contact solver yet.
- `forest_approach_b_camera_v1.py::_composite_quad` drops a whole card when any corner crosses near-plane Z=0.06; proper clipping still needed.
- V2 `forest_v2_scene_builder.py` completes two scenic plates **without shifting existing original opaque pixels**; its lower fill does not create true 3D depth by itself.
- A forest screenshot can look good initially while proving nothing about views from behind flat cards; author additional source views if the drone moves beyond supported view coverage.
- The existing V2 successfully produced four owner-Windows **static** frames (#7528), not a V2 animated MP4; owner art approval remains pending.

## User-facing visual diagrams (conceptual representations of the actual scene)

- **Front-view compositing:** sky all across background, full lower mountain plate, middle forest plate, world horizontal ground/decal, foreground rock/trees/character. The initial frame is one 2D projection of separate immovable scene elements.
- **Side view:** virtual camera origin Z=0 followed by near rocks Z=2.6/2.7, foreground olive/pine Z=3.4/3.75, boy Z=5.1, mid trees Z=8.8–11, forest Z=17, mountains Z=38, sky Z=1000; exact spacing not to scale. A near card naturally shifts more under moving perspective.
- **Inverse projection:** choose Z and source box → calculate X,Y,width,height; do NOT reverse that arrow into "measure true Z from flat artwork."

## Links

- [Initial camera/depth calibration contract](REFERENCE_CAMERA_AND_DEPTH_CALIBRATION.md)
- [Approved forest layout JSON](../media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json)
- [V1 real camera renderer](../media-worker/app/forest_approach_b_camera_v1.py)
- [V2 completed scenic scene preview](../media-worker/app/forest_v2_scene_preview.py)
- [V2 source underpaint](../media-worker/app/forest_v2_scene_builder.py)
- [Actual first 120-frame video audit](short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md)
- [Actual four Windows V2 stills](short-production-runs/2026-10-26-forest-approach-b-v2-scenic-plates-run.md)

## 2026-10-27 follow-up clarification — world-space sizing is not new work

Owner asked whether sizing distant cutouts larger in world space had already been implemented. **YES, it was already present before this conversation.** Historical source commit [`cc18d02a8383b51f0c715a4ff0ec85f6f529986b`](https://github.com/yatharthkatyayan/content-intelligence-platform/commit/cc18d02a8383b51f0c715a4ff0ec85f6f529986b) added the existing `opening-hybrid-layout.json` on **2026-10-26** with `world.width/height` and `depth` assigned per instance. Current `media-worker/app/forest_approach_b_camera_v1.py` loads those values and `_vertical(p)` uses physical world width/height to form each plane. This **is not a proposed future feature**: e.g., boy `Z=5.1,width≈0.981`, mid forest `Z=17,width≈17.382`, mountain `Z=38,width≈39.563`. This deliberate large distant mountain card is already a core behavior of both V1 and V2 previews.

**Do not conflate** "we already have correctly sized world quads" with "we automatically infer true depth or optimize scaling when editing any arbitrary Z value." The first is complete in the existing fixed scene manifest/render; the latter is not yet an automated general-purpose depth authoring solver. The user's question arose because prior explanations about cutout completeness and multi-plane scenery did not explicitly show this existing sizing; avoid listing world-size scaling as new code work in V2 planning or asking the user to regenerate every PNG at a different native pixel size. PNG resolution / art sharpness at extreme proximity is separate from world quad dimensions.

