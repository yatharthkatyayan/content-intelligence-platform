# V8 compact Z spacing + slower mountain flight (28 Oct 2026)

## Owner request and immutable constraints
User reviewed original 8-second V8 Windows camera flight and identified Z-axis gaps between planes as too large. They requested **reduce gaps for every fixed cutout, including scenery**, keep the **exact same opening view**, then repeat the **Windows-worker MP4 camera flight slightly slower**. Do not add art, change PNG/SVG pixels, make a new per-object renderer, or deploy. Read root AGENTS.md and 2026-10-27 proven run ledger. Continue with the deployed generic scene JSON and camera-flight actions only; copy original scene revision `scene-pastoral-eight-pines-occluded-a2` rather than change that or existing MP4.

Existing generic camera-flight API currently validates `mountains.z == 38`, and final camera Z >=38.1. Preserve mountain Z38 to avoid any code change; compress the surrounding planes substantially:
| Layer | Old Z | New Z |
|---|---:|---:|
| Left foreground rock | 1.4 | **8** |
| Right rock | 4 | **11** |
| Walking boy | 5 | **14** |
| Meadow/shrubs | 14 | **18** |
| Right pine | 17 | **21** |
| Left pine | 20 | **24** |
| Mountains | 38 | **38** (existing generic API invariant) |
| Sky/sun/clouds | 1000 | **80** |

All initial-view `screenX/screenY/scaleX/scaleY`, original SHA256s and whole cutout images stay byte-for-byte identical. Existing deployed `_layer_world` recomputes world x/y/width/height from Z, guaranteeing the original first-frame projection while actual camera parallax changes. Occlusion order remains unchanged (trees behind meadow, boy and rocks in front). This is the closest spacing possible under the existing locked mountain-38 generic flight API without changing renderer code. Between near rock and mountain, seven scene layers fit inside Z8..38 instead of Z1.4..38; sky is brought from Z1000 to Z80 (farther than mountain).

Flight: `12s`, `15fps`, `960×540`, `180 frames`, smoothstep camera-only from `[0,0,0]` to `[0,0,40.5]`, same destination beyond mountain. The original 8-second flight is preserved. Make a new immutable still revision then new immutable flight id. First inspect and replay-check the Windows still to verify camera-zero silhouettes; then render MP4 solely on user's Windows worker using `media.multiplane-scene.camera-flight.render`, inspect its six samples and independently verify H264 metadata and original SHA. Observe near-plane disappearances honestly; no next-world art exists after mountain.

_Status: planned; replace this note with actual immutable Windows render receipts and sampled images when complete._

## Windows results — COMPLETE and independently verified

All eight original cutout paths, SHA256 fingerprints, transparency, screen X/Y, pixel scales, painter/occlusion order and first-frame composition were preserved. Both branches of the GENERIC ALREADY DEPLOYED renderer ran with **JSON config only**, no changes to Python/Java, rebuild, dependency or deployment.

1. **New compact-depth still** `scene-pastoral-eight-compact-z-a1`: original forest art with adjusted Z numbers, source `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-eight-plane-compact-depth-v1.json`. Windows worker render [#7969](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7969) HTTP200, screenshot/visual check [#7970](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7970) HTTP200, deterministic independent reconstruction [#7971](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7971) HTTP200 `GENERIC_MULTIPLANE_REPLAY_VERIFIED`. Output native PNG `C:\\contentplatform\\contentplatform\\generated\\images\\scene-renders\\configurable-multiplane-v1\\scene-pastoral-eight-compact-z-a1\\opening.png`, SHA256 **`e0ee92e06f3a96785cfc9bfa38c634ae0b9f67797bf207d5d53d597b9361aa4b`**, with `world-scene.json` world coordinates adjacent. Visually matches the original opening forest composition.

2. **Slower 12-second fixed-world forward-camera flight** `flight-forest-compact-z-slower-a1` from JSON `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/forest-v8-compact-z-slower-flight-v1.json`. Windows H264 MP4 at `C:\\contentplatform\\contentplatform\\generated\\videos\\configurable-multiplane-v1\\flight-forest-compact-z-slower-a1\\camera-flight.mp4`. Real Windows render [#7972](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7972) HTTP200, **12s / 15fps / 960×540 / 180 frames**, SHA256 **`7dab7a85d3821eb1602ef695f0f7148a747e68636af66a3f3ee4748c369ec7ef`**. Actual six Windows sample inspections [#7973](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7973) to [#7978](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7978), all HTTP200; **independent MP4 FFprobe, MP4 SHA, original scene world/source/preview SHA verification [#7979](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7979) HTTP200** status `WINDOWS_CAMERA_FLIGHT_VERIFIED`, six samples verified. Genuine Windows sampled preview collage saved `docs/short-production-runs/previews/forest-v8-compact-z-slower-flight-windows-6-frames.svg`. The camera remains fixed in XY (0,0), smoothstep forward along +Z to 40.5 past mountain Z38; every plane stays fixed.

Observed six sample progress (elapsed s -> Z): 0.0 -> 0; 2.4 -> 4.2555 (boy/pines/rocks still visible); 4.8 -> 14.3864 (boy passed, forest and mountain remain); 7.2 -> 26.4392 (near large mountain); 9.6 -> 36.4603 (mountain edge enormous); 11.9333 -> 40.5 (past the mountain; only closer zoomed existing sky remains, because second landscape not authored). Compared to the prior 8s run, the foreground objects stay in frame longer; slower movement permits more visible interplay. At Z~38 the mountain plane still disappears abruptly because it has no back surface; geometric 2.5D limitation, not a coding bug. Sky at Z80 now visibly grows during flight (sun/clouds move out of view) unlike old Z1000. User artistic approval of new Z pacing is pending.

**No changes to prior Windows MP4** `flight-forest-beyond-mountain-a1` or previous eight-plane approved first-frame `scene-pastoral-eight-pines-occluded-a2`. New iteration modifies scene JSON and camera settings only, and is repeatable on Windows worker from the saved source manifests.
