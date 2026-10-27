# Configurable PNG/SVG Multiplane Scene V1

One reusable JSON-scene endpoint for scenery, characters, rocks, trees and other transparent or opaque PNG/SVG cutouts. It REUSES the established forest_approach_b_camera_v1 camera projection, `_vertical` and `_composite_quad`; no new mathematical renderer. No code changes or worker deployment to add, resize, reorder or reposition cutouts after this generic capability is deployed.

## Scene interface

POST /api/v1/media/multiplane-scene/render with the following JSON payload (example):
```json
{
  "revision": "scene-example-a1",
  "canvas": [
    1672,
    941
  ],
  "background": {
    "asset": "scene-packs/pastoral-forest/approach-b-v2/v8-complete-three-plane-r3/02-sky-mountains-meadow-opening.png",
    "sha256": "e99ede3c396d54cc2e2b19101ec1b31431658e8e3f142ebb002e66089613afa7"
  },
  "layers": [
    {
      "id": "walking_boy",
      "asset": "ChatGPT Image Oct 26, 2026, 02_48_25 PM.png",
      "sha256": "9377345afd8f5e30d671653446ee44ee36b1411b90818fd9297cdf428740182f",
      "z": 5,
      "pose": {
        "screenX": 475,
        "screenY": 260,
        "scaleX": 0.3,
        "scaleY": 0.385
      }
    }
  ]
}
```

Every source uses a relative path beneath the owner's Windows generated/images asset library and a mandatory exact SHA256. Absolute paths, traversal, symlinks, and remote SVG resources are forbidden. PNG keeps intrinsic original image pixels. SVG is rasterized from its original vector source, with a mandatory layer rasterSize:[width,height] specifying the intermediate transparent canvas. Self-contained vectors and embedded base64 PNG/JPEG sources are allowed; scripts, remote URLs, external CSS and entity declarations are prohibited.

Background is optional; if present it must be an opaque SHA-verified PNG at exactly canvas dimensions. With no background, sky, mountains, meadow and props can each be listed as independent world-XY layers. Every layer requires id, asset, sha256, z, pose; SVG additionally requires rasterSize. There are at most 48 layers, canvas width/height 64..4096. Inputs and original assets are never mutated.

Pose options: (1) screenX, screenY, scaleX, scaleY translate native asset image placement into world XYZ and physical width/height using the existing camera FOCAL_REF; or (2) absolute world pose x,y,width,height (world z remains at layer.z). Exactly one pose variant must be chosen. The scene is camera (0,0,0), facing down its fixed axis. Higher Z is farther; lower Z overlays higher Z by original alpha. Equal Z follows original JSON layer order. All geometry and source fingerprints are persisted.

## Render, inspect and verify via GitHub control agent

- media.multiplane-scene.render: args is the complete scene JSON above.
- media.multiplane-scene.inspect: args contains only revision, e.g. {"revision":"scene-example-a1"}. Returns SHA-verified Windows preview.
- media.multiplane-scene.verify: args contains only revision. Reprojects original sources and verifies output PNG SHA256.

Windows outputs: C:\contentplatform\contentplatform\generated\images\scene-renders\configurable-multiplane-v1\<revision>\opening.png and world-scene.json. Change poses or add cutouts by issuing a new JSON revision. No further Python code changes or Docker redeployment. Old approved R3/R4 outputs remain immutable.

## Exact original forest six-cutout example

Source JSON: media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-six-plane-opening-v1.json.

| Complete asset | Z |
|---|---:|
| Sky incl. existing sun/clouds | 1000 |
| Mountains/hills | 38 |
| Meadow/path | 14 |
| Walking white-haired boy | 5 |
| Right-side gray rock/bushes | 2.6 |
| Left-side dark-green boulder | 2.2 |

An installed vector SVG test candidate is scene-packs/pastoral-forest/approach-b-v1/svg/tree_pine_hero.svg, source hash 2d48174d470a8c86562824db896c00e2a6e4a57bae1c4b92641f0832b3446e13, rasterSize [788,1050]. SVG is another ordinary cutout, not a separate rendering workflow.

Reproducibility verification and HTTP200 are technical gates; artistic approval remains with the owner. No camera-flight/video work in this milestone.
## Phase 1 checkpoint — implementation committed, Windows SVG dependency build still unverified

The owner requested one general-purpose system before more object placement. Generic code, shared scene JSON, PNG/SVG validation, world/screen pose calculations, immutable artifact/replay flow and bounded control routes have been committed. Historical R3/R4 owner artifacts untouched. Control-agent tests passed; Spring API Maven suite passed **185 tests, zero failures** after the missing PLATFORM_CAPABILITIES action-index update. Source branch head for the tested deploy candidate: 5435e69cbaa7. The first update request #7892 failed specifically on that index test, fixed in docs/PLATFORM_CAPABILITIES.md and re-requested through #7897. At latest Windows updater status #7913: old deployed SHA 6461cb4b19c2, full media-worker dependency/image candidate build for 5435e69cbaa7 began at updater log 2026-10-27 22:12:11, **no terminal completion, no media-worker unit test receipt and no generic PNG/SVG scene render yet**. Never represent this as deployed or fully validated until real HTTP200 scene renders and replay verification. The first proof after deployment must render the six-source forest scene (`generic-six-plane-opening-v1.json`) and SVG-over-approved-PNG scene (`generic-svg-over-png-proof-v1.json`) on Windows, inspect both, and verify all SHA/Z/world placements; after that coordinate modifications must be data-only. If updater remains busy for an extended period, continue in a separately requested validation phase rather than promising asynchronous delivery.

## Windows phase 2 findings and corrective deployment (2026-10-27)

The one-time generic worker deployed at commit `5435e69cbaa78a6f4dcfa245de74108ec823f384`, confirmed by Windows control-agent update status #7915 with healthy local stack and 185/185 Spring tests. First native generic six-PNG render #7916 returned HTTP 200 and independent replay #7919 succeeded, BUT visual inspection #7918 showed a near-solid gray frame: the new pose adapter incorrectly passed **pixel width and height as world units** rather than multiplying by Z / camera focal length. Successful replay only proved reproducibility, not correct perspective. Corrected `media-worker/app/multiplane_scene_config.py` in commit `6c2c3bdef82370fe39e0a2d9492492b4304dcb19`: pixel-to-world scaling now applies equally to quad width, height, X and Y. Original camera projector remains unchanged. The existing first invalid gray PNG is retained as immutable failed experiment, not owner-facing approval.

First mixed PNG backdrop/SVG test control #7917 failed HTTP 400 before rendering because the example SVG's SHA was truncated; original verified vector asset manifest has exact SHA `2d48174d470a8c86562824db896c00e2a6e4a57bae1c4b92641f0832b3446e13` for `tree_pine_hero.svg`. Corrected the reusable SVG proof JSON and docs. Both issues were caught by real Windows rendering and will be retested, with new immutable six-layer revision and validated SVG. Do not claim generic camera-zero success until the corrected PNG is visually inspected, the SVG is rendered, and both pass independent replay.

## Phase 2: terminal Windows worker end-to-end validation (2026-10-27)

**GENERIC JSON CUTOUT ENGINE OPERATIONAL.** One-time corrected deployment is healthy on the owner's Windows media worker: deployed commit `481f23dcfad53c1e703542bd6986d59d4a7d680d` [status #7929](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7929). Spring tests 185/185 pass; media worker and SVG renderer health checks passed. Earlier first generic PNG candidate `scene-pastoral-six-a1` was WRONG/visually gray from pixel-as-world-size bug; preserve it only as failure evidence. Fixed width/height world conversion using existing Z/focal relationship and deployed. Initial SVG sample used an invalid/truncated hash; corrected against installed SVG asset manifest SHA before second test. These are both closed. No subsequent per-cutout implementation is needed.

**PNG proof:** corrected six full source PNG cards rendered with entirely config-supplied placement via [render #7930](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7930) HTTP200, [real Windows visual inspection #7932](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7932) HTTP200, and [independent source/pose SHA replay #7933](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7933) HTTP200 `GENERIC_MULTIPLANE_REPLAY_VERIFIED`. Corrected PNG SHA256 `cf8ebff6b1e70953f29d4842642d9a3f6778ce2630b3d5ef7d00f3b295f674fe`. Windows `C:\\contentplatform\\contentplatform\\generated\\images\\scene-renders\\configurable-multiplane-v1\\scene-pastoral-six-a2\\opening.png`; exact world coordinates and original input in same directory `world-scene.json`. Actual worker JPEG archived in `docs/short-production-runs/previews/generic-multiplane-six-png-forest-windows-a2.svg`. Screenshot visually contains complete correctly scaled sky, mountains, meadow, white-haired boy, left boulder/foliage and right rocks/shrubs. This is engineering success; owner artistic approval of the six-part scene remains pending.

**Mixed PNG/SVG proof:** owner-approved flattened R3 PNG background retained byte-identical by SHA; existing original vector `scene-packs/pastoral-forest/approach-b-v1/svg/tree_pine_hero.svg`, source SHA256 `2d48174d470a8c86562824db896c00e2a6e4a57bae1c4b92641f0832b3446e13`, rasterSize [788,1050], scene Z=3.5. [Render #7931](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7931), [actual Windows JPEG inspect #7934](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7934), [independent replay verify #7935](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7935) ALL HTTP200. PNG SHA256 `d09e4cf40ee0ffc1753be70cd29646df9e6d26c71b50fe8c27a06abfe4f8df1c`. Windows `C:\\contentplatform\\contentplatform\\generated\\images\\scene-renders\\configurable-multiplane-v1\\scene-svg-png-proof-a2\\opening.png` plus `world-scene.json`. Actual Windows mixed-format preview archived in `docs/short-production-runs/previews/generic-multiplane-png-svg-pine-windows-a2.svg`.

**Exact six layer Z values (larger = farther):** sky 1000.0; mountain 38.0; meadow 14.0; walking boy 5.0; right gray rocks/olive bushes 2.6; left dark-green boulder/leaves 2.2. The mixed SVG tree is Z=3.5. All original source SHA256 hashes and world XYZ/physical width/height are persisted in each `world-scene.json`.

**Operating rule now proven:** To add arbitrary existing PNG or self-contained SVG art, adjust world pose or pixel-space pose, resize, reorder or remove scenes, send a NEW immutable scene-revision JSON to the ALREADY DEPLOYED `media.multiplane-scene.render`, then inspect/verify. No source code changes, image generation, Docker rebuild or app deployment should be needed for ordinary placement. Original approved R3/R4 files remain in their separate versioned folders, and these two new scenes were written to distinct new directories. Do not reintroduce per-character/per-rock/per-tree API routes.

## 2026-10-27 Owner request: meaningful DIFFERENT foreground-rock depths, same initial composition

Owner wants two distinct foreground rocks at meaningfully different Z positions for later camera-forward parallax. Previous generic six-layer forest had left rock Z=2.2 and right rock Z=2.6 (only ~18% depth ratio), which would offer very little relative parallax. **Current corrected scene JSON**: `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-six-plane-rock-depth-spread-v1.json`, revision `scene-pastoral-six-depth-rocks-a1`. New left dark-foliage boulder (scene ID `rock_left_foreground`) Z=**1.4**, new right olive/gray rock group (`rock_right_foreground`) Z=**4.0**, a **2.86×** camera-depth separation. Both remain in front of walking boy Z=5.0 and meadow Z=14.0. Unchanged sky 1000, mountains 38, meadow 14, boy 5.

Crucial pixel-registration invariant: keep **screenX, screenY, scaleX, scaleY, original PNG SHA, image source, layer order, and camera (0,0,0) identical** to approved/latest `scene-pastoral-six-a2`. The deployed generic scene renderer automatically rescales each rock's world X,Y,width,height in proportion to new Z. Thus their *first-frame projected silhouettes* stay stationary, while true physical depths differ substantially for future camera travel. At +0.5 hypothetical forward camera displacement (NOT rendered now), apparent angular scale becomes 1.4/(1.4−0.5)=1.556× for left foreground rock and 4/(4−0.5)=1.143× for right, versus former roughly 1.294×/1.238×; a much clearer disparity. Do **not** change pixels just to improve motion, and do NOT create camera/video yet; owner only asked to establish the two rock depths. Render as a NEW immutable Windows still, inspect and replay-verify, record exact world pose and final SHA, no code changes or deployment.

### Terminal Windows result — rock depth spread, no deployment

**DONE, TECHNICALLY VERIFIED:** Data-only generic scene revision `scene-pastoral-six-depth-rocks-a1` from `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-six-plane-rock-depth-spread-v1.json`. Actual original-asset Windows render [#7937](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7937) HTTP200; Windows JPEG inspect [#7938](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7938) HTTP200 shows visually effectively unchanged camera-zero forest (including right and left rock silhouette positions); independent full scene original-hash/geometry/render replay verify [#7939](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7939) HTTP200 `GENERIC_MULTIPLANE_REPLAY_VERIFIED`. Native 1672×941 PNG SHA256 `edb722096f1cdfe78ebf58903c5372e4810611b9bfc8636764088907ed9f5dc7`. New actual Windows file `C:\\contentplatform\\contentplatform\\generated\\images\\scene-renders\\configurable-multiplane-v1\\scene-pastoral-six-depth-rocks-a1\\opening.png`; adjacent `world-scene.json` is the exact source-hash + pose manifest. GitHub archival preview of actual worker thumbnail `docs/short-production-runs/previews/generic-multiplane-rock-depth-separated-windows-a1.svg`. No image editing, new renderer code, worker rebuild or deployment; prior scene versions `scene-pastoral-six-a2`, R3 and R4 are unchanged.

**Persisted new world poses** (camera 0,0,0; world units): LEFT dark-green boulder `rock_left_foreground` Z=1.4, XYZ `[-0.5211399233824968, -0.28606902953825086, 1.4]`, width×height `[0.6942720558411184, 0.5207040418808387]`; RIGHT olive/gray rock cluster `rock_right_foreground` Z=4.0, XYZ `[1.410661984452091, -0.5436563163824384, 4]`, width×height `[1.4065771520936943, 1.0549328640702706]`. Unchanged other Z: boy5, meadow14, mountains38, sky1000. Both preserve exactly the prior opening screenX/screenY/scales and original image SHA256. Prior native PNG SHA differed after projection float recalculation, and JPEG inspection shows negligible/no visible difference; do not falsely claim byte-identical output. At hypothetical camera-forward +0.5, the left rock magnification relative to camera zero is ~1.56×, right rock ~1.14×: meaningful parallax is supported geometrically but **actual camera movement/video is NOT yet rendered or artist-approved**. This is only the requested rock depth placement milestone.
