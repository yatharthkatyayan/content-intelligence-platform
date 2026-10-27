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
