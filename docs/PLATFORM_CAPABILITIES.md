> **2026-10-31 EP003 REMOTION FIRST30 V3 — ACTUALLY RENDERED, AUDIO AND FRAMES INDEPENDENTLY QA VERIFIED:** Dedicated fixed control action `media.ep03.remotion-preview30-v3.render` to `POST /api/v1/ep03/remotion-preview30-v3/render` (empty arguments only). The 12 owner-authored existing Batch 1 PNGs I001–I012 were SHA-pinned to v2 and copied byte-identically for Remotion, with no new art generation. 900-frame/30fps/1920×1080 scene-specific animated chat, warning/reaction/escalation and 1931/1937 graphic treatments, original deterministic 11-file SFX library and AAC mux; **no narration/music**. Actual Windows output `generated/videos/ep03-europe-group-chat-remotion-first30-v3.mp4`, 16,325,291 bytes, SHA256 `56a90e5dd9278a4ea8eeb54efe13ee542d57211220a1f65485eb71f768f09d00`, 30.000 seconds video stream; 30.059 seconds container because AAC stream tail; deployed SHA `f8353a6a90150564e46ca6c127f585b96b8e92c5`. Render [#8696](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8696); independent full-file SHA/media metadata [#8697](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8697); SFX loudness readback [#8698](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8698) = integrated −36.23 LUFS, true peak −17.95 dBTP (sparse, restrained effects intended to sit below future narration); decoded image/frame previews #8699 (intro), #8700 (warning), #8701 (1937). Source: `stickman-renderer/src/ep03-preview/v3.tsx`, `stickman-renderer/ep03-sfx-v3.mjs`, `stickman-renderer/ep03-remotion-v3.mjs`. Docker now verifies TSX syntax before deployment and deterministic generated WAV format/energy. Previous v2 and original 120 images are preserved. User playback/creative sign-off and full five-minute voiceover remain pending.

> **2026-10-31 — EP003 REMOTION FIRST30 V2 VERIFIED:** Fixed action media.ep03.remotion-preview30.render rendered twelve existing exact owner Batch 1 PNGs using Remotion 4.0.448 with new-headless Chromium, hard cuts and --muted. Windows output generated/videos/ep03-europe-group-chat-remotion-first30-v2.mp4 is exactly 30.000 seconds, 1920×1080, 30fps, 15,090,128 bytes, NO audio stream, SHA256 5768d36e63510cc32ded467199f2f98763dfeed87481cc6f721d423c55062cf7. Actual render https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8667; independent FFprobe and whole-file SHA https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8668; decoded boundary source image https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8669; later frame https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8670. Earlier 30.059-second v1 had black fades and a silent AAC track and remains immutable but superseded. Deployed SHA 7bd8ceb9accd872cad25f8fe2a8dc366badd8e3c; all original PNG sources unchanged. This is only a silent preview; owner signoff and full 5-minute narration remain pending.

> **2026-10-31 EP003 REMOTION FIRST-30-SECOND PREVIEW (NEW STAGED CAPABILITY):** Fixed control action `media.ep03.remotion-preview30.render` calls the Node sidecar at `POST /api/v1/ep03/remotion-preview30/render` (no arguments, no arbitrary paths or commands). Node stages only the first 12 existing canonical Episode 03 Windows Batch 1 PNGs with SHA256 byte verification from the owner-mounted `generated/derpy-meme-images/timeline changing events/episode 03 - europe group chat/batch 1/` folder; renders 900 frames at 1920x1080 30 FPS using the pinned genuine Remotion CLI; silent H.264 MP4 to immutable `generated/videos/ep03-europe-group-chat-remotion-first30-v1.mp4`; validates 30-second FFprobe duration; writes a provenance manifest. No image regeneration, user voice, YouTube upload, or other episode modification. Deployment and full MP4/frame QA must be independently verified before claiming completion. This action is intentionally routed directly to the internal stickman-renderer sidecar, not a new media-worker endpoint. Owner's local/sandbox-rendering permission is documented in the latest AGENTS.md and supersedes older Windows-only restrictions.

> **2026-10-30 EP003 BATCH 2 CORRECTED IMAGE PROMOTION (OWNER WINDOWS ONLY):** `media.derpy-episode03.batches.promote-approved` uses `POST /api/v1/media/derpy-episode03/batches/2/promote-approved` with `args:{"files":[{"from":"reviewed-new.png","to":"EP003-WW2-I018-STILL-v02.png","expectedNewSha256":"<exact new hash>","expectedOldSha256":"<exact current target hash>"}]}`. The action is limited to Batch 2's existing I018–I025, requires both current SHA256s, rejects symlinks/occupied backups/duplicates/any unapproved destination, retains original content byte-identically as `EP003-WW2-I018-STILL-v02-SUPERSEDED-<old SHA prefix>.png` in the same Batch 2 folder, promotes the reviewed image to the canonical filename, and checks SHA after all renames. It is a same-directory non-destructive swap with rollback for exceptions, not image generation, an overwrite, or approval of any other episode. Never call without checking real image content and the deployed revision. 

> **2026-10-30 EP003 BATCH 1..8 WINDOWS IMAGE QA + SAFE RENAME:** Separate from the existing 20 top-level reference image APIs, the worker now has bounded direct-child Batch 1 through Batch 8 operations within `generated/derpy-meme-images/timeline changing events/episode 03 - europe group chat/`: `media.derpy-episode03.batches.summary` (no args), `media.derpy-episode03.batches.page` (`{"batch":1,"page":0}`, up to four images and metadata/thumb per page), `media.derpy-episode03.batches.detail` (`{"batch":1,"index":0}`, larger one-image preview), `media.derpy-episode03.batches.rename` (`{"batch":1,"files":[{"from":"actual.png","to":"EP003-WW2-I001-STILL-v02.png","expectedSha256":"<observed exact SHA256>"}]}`). The worker discovers existing direct Batch 1..8 folders (case/space/dash tolerant), but never traverses arbitrary directories. Renames preserve bytes, reject missing/stale/duplicate/symlink/occupied targets, verify SHA after rename; do not rename from filenames alone—review image content against scene JSON in `AI-and-Big-tech-drama/episodes/003-europes-worst-group-chat/IMAGE_GENERATION/scenes/`. Scoped owner Windows only; requires deployed worker + actual inspected preview and post-rename readback. New code alone does not prove any local image inspected/renamed.
Exact audited media worker routes: `GET /api/v1/media/derpy-episode03/batches/summary`, `GET /api/v1/media/derpy-episode03/batches/{batch}/page/{page_index}`, `GET /api/v1/media/derpy-episode03/batches/{batch}/detail/{image_index}`, `POST /api/v1/media/derpy-episode03/batches/{batch}/rename`. No other filesystem path is available through these endpoints.

> **2026-10-30 EPISODE 003 DERPY MEME COUNTRY REFERENCE PNG INVENTORY AND SAFE RENAME (LOCAL WINDOWS ONLY):** `media.derpy-episode03.references.page` with `args:{"page":0}` calls `GET /api/v1/media/derpy-episode03/references/page/{page_index}` to read a maximum of four PNG/JPG/WEBP thumbnails, names, dimensions and full SHA256 per page from exactly `generated/derpy-meme-images/timeline changing events/episode 03 - europe group chat/` inside the user-owned mounted `MEDIA_ROOT`. It is read-only and requires inspection of actual image appearance before choosing names. `media.derpy-episode03.references.rename` calls `POST /api/v1/media/derpy-episode03/references/rename` with one or more mappings `{"files":[{"from":"actual-source.png","to":"EP003-REF-COUNTRY_FRANCE_1930S-v02.png","expectedSha256":"<exact hash>"}]}`; target names are restricted to the 20 canonical Episode 003 IDs. Reject symlinks, wrong paths, non-PNG rename originals, stale hashes, duplicate targets or occupied targets. Never overwrite unrelated art or fabricate content mappings. User generates images in Flow; this route does not generate images, videos or archive files. Deploy + inspect + SHA-readback proof required before reporting any Windows image renamed. The canonical expected filenames are in `yatharthkatyayan/AI-and-Big-tech-drama/episodes/003-europes-worst-group-chat/FLOW_JSON_V2/01_CHARACTER_REFERENCE_PROMPTS.json`.

> **2026-10-29 GENERIC WORLD CUTOUT INSPECTION — NEW READ-ONLY CONTROL ACTION:** `media.world-assets.page` with `args:{"world":"shadow-realm","page":0}` forwards to `GET /api/v1/media/world-assets/{world}/page/{page}` (media worker `media-worker/app/night_city_asset_audit.py::inspect_world_page`). The `world` argument is a restricted lowercase slug naming **one direct child** of `generated/images` (spaces, hyphens, underscores normalize for matching), not an arbitrary path. Page 0..19, six images per response, at most 120 sources, same source-immutable hashes/alpha/visual contact sheet as proven Night City and Ancient Runes audits. This action works for Shadow Realm and future worlds; no artwork is generated/modified, no portal transition is created. Require actual Windows deployment and real issued readback before calling any folder inspected. Source of truth: [Shadow Realm opening-only run ledger](short-production-runs/2026-10-29-shadow-realm-windows-existing-cutouts-assembly.md).

> **2026-10-29 GENERIC PORTAL-RELATIVE CONNECTED WORLD RENDERER — CODE STAGED, NOT YET DEPLOYED/RENDERED:** A new independent `media-worker/app/multiplane_connected_worlds.py` routes `/api/v1/media/multiplane-connected-worlds/render`, `/inspect/{flight_id}/{which}`, and `/verify/{flight_id}`. An author supplies bounded `flightId`, `worlds:[{id,scene}]` with original full-size SHA-locked PNG/SVG scene configuration, `connections:[{fromWorld,toWorld,openingHostLayerId,sourceEllipse,behindOpeningLayerIds,behindOpeningGapZ,rearClearanceSlope,entryOrientationDegrees,entryScale}]`, and `flight:{durationSeconds,fps,outputSize,keyframes:[{timeSeconds,worldId,cameraXYZ,yawDegrees?,pitchDownDegrees?,rollDegrees?}]}`. The shared projector is reused, and each current A aperture becomes B's true local camera origin, with its own naturally distributed +Z planes; A backings are reprojected 1–2Z behind host, source originals never edited. Handles up to eight connected worlds, arbitrary entry position and entry rotations, per-plane projected transparent depth corridor, original full-res cutouts, one global C1 drone timeline, immutable H264 CRF17 and Windows SHA/six-sample independent readback. Control actions: `media.multiplane.connected-worlds.render` (POST); `media.multiplane.connected-worlds.inspect` (GET, flightId,which 0..5); `media.multiplane.connected-worlds.verify` (GET, flightId). Source-pinned test configuration `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-pastoral-origin-relative-p3.json` uses the original P2 source hashes, backing Z35+1.5, no P2 forest squeeze, original B-local sky/rocks/trees/meadow/hills. Both legacy source `media-worker/app/multiplane_physical_corridor.py` and immutable P2 MP4 remain unchanged. Until actual guarded worker compile/test/deploy + Windows new P3 render and independent SHA-verified art inspection, **DO NOT CLAIM RUNTIME SUCCESS**. See [binding generic contract](MULTIPLANE_PORTAL_RELATIVE_CONNECTED_WORLDS_CONTRACT.md), [P2 history](short-production-runs/2026-10-29-ancient-runes-pastoral-p2-axes.md) and `media-worker/tests/test_multiplane_connected_worlds.py`. No YouTube publication.\n\n> **2026-10-29 PERSISTENT INTER-WORLD DEPTH CORRIDOR (OWNER SUPERSEDES A1–A3 IRIS):** The user wants the giant chest, the Ancient Runes midground ground plane and far opaque backdrop transparent along a physically aligned passage all the way to the pre-existing Pastoral Forest, **without animating/morphing either world or opening**. New general `media-worker/app/multiplane_physical_corridor.py` registers exact source-pinned World A and World B PNG planes in one world-Z system, carves source-size chest alpha only **at render time** and geometry-derived transparent holes in A's later ground/backplate planes; World B is drawn natively behind them. The old chest aperture is the limiting sightline while camera is in front; once camera crosses giant plane, the wider pre-existing rear cutouts allow depth-based visibility. No animated iris, scale interpolation, scene crossfade or upscaled tiny preview. Only the global 3D pinhole camera changes. Control action **`media.multiplane.physical-corridor.render`**, POST `/api/v1/media/multiplane-physical-corridor/render`, takes `flightId`, `portalScene` (existing source-locked S02), `destinationFull` (same native originals), and bounded `flight` with `durationSeconds,fps,outputSize,endZ,pastoralBaseZ,pastoralDepthSpread,rearClearanceSlope`. Read-only actions **`media.multiplane.physical-corridor.inspect`** with `flightId,which(0–5)` GET `/api/v1/media/multiplane-physical-corridor/inspect/{flight_id}/{which}`, and **`media.multiplane.physical-corridor.verify`** with `flightId` GET `/api/v1/media/multiplane-physical-corridor/verify/{flight_id}`. Native Windows-only H264 CRF17 1920×1080, immutable video in `generated/videos/configurable-multiplane-v1/physical-corridors/{flightId}/camera-flight.mp4`, SHA-locked sources and six decoded frame previews, separate verification. New tests in `media-worker/tests/test_multiplane_physical_corridor.py`. Requested P1 manifest `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-pastoral-static-depth-corridor-p1.json`: 9s 15fps, World B fixed at z≈140–141, World A original 9 planes (host z35, ground z45, far backdrop z100), path 0→z131 along original host center ray. **This is a 2.5D fixed-plane passage, not reconstructed 3D rock thickness or reverse-side illustration**. Deployment/render/independent Windows QA must complete before claiming result. [Run history](short-production-runs/2026-10-29-giant-chest-pastoral-hd-drone-flight.md).

> **2026-10-29 NEW SOURCE-NATIVE HD GIANT-CHEST DRONE FLIGHT (GUARDED DEPLOY + REAL WINDOWS MP4 PENDING):** New generic `media.multiplane.portal-flight.render` posts bounded `{"flightId":"flight-...","portalScene":{...},"destinationFull":{...},"flight":{"durationSeconds":6.4,"fps":15,"outputSize":[1920,1080],"approachEndXYZ":[2.2,-2.5,13.0],"portalExpandStartSeconds":3.5,"portalExpandEndSeconds":5.4,"destinationEndXYZ":[0,0,1.8]}}` to media worker `POST /api/v1/media/multiplane-portal-flight/render`. Read-only `media.multiplane.portal-flight.inspect` with `{"flightId":"flight-...","which":0..5}` routes to `GET /api/v1/media/multiplane-portal-flight/inspect/{flight_id}/{which}`; `media.multiplane.portal-flight.verify` routes to `GET /api/v1/media/multiplane-portal-flight/verify/{flight_id}`. New `media-worker/app/multiplane_portal_flight.py` reuses original SHA-verified PNGs at their source resolution each frame (no 540p video scaling or upscaling a static tiny portal JPEG). A safely bounded camera starts at accepted giant/chest camera-zero, moves forward through the original cutout planes to z ≤ 43% of host z (limiting giant magnification), opens an **editorial expanding chest-shaped iris**, and interpolates the destination's source-space prop registrations from the verified miniaturized portal view to the original wide forest opening. This is an **editorial 2.5D reveal, not a proven literal 3D collision-clear traversal**. Actual output on owner Windows under `generated/videos/configurable-multiplane-v1/projected-portals/{flightId}/camera-flight.mp4`, native 1920×1080 H264 CRF17 (other bounded sizes allowed), 12–24fps, ≤240 frames, 5–12s. Six **decoded frames from encoded MP4**, FFprobe, source SHA and immutable receipt validated using read-only inspection actions. New tests `media-worker/tests/test_multiplane_portal_flight.py`. [Production flight ledger](short-production-runs/2026-10-29-giant-chest-pastoral-hd-drone-flight.md). **Rendering and deployment are not successful until guarded update + real Windows video + independent verification receipts.** Never claim new detail can be invented from 1410px giant PNG via encoding; camera range is bounded to avoid severe magnification.

> **2026-10-29 SOURCE-PRESERVING PROJECTED TWO-WORLD PORTAL V1 (STATIC FIRST):** The generic portal compositor in `media-worker/app/multiplane_portal_scene.py` masks a user-defined **source-local ellipse** on an existing SHA-pinned RGBA host cutout and cuts the **identical camera-projected screen contour** through every more distant World A layer, including the opaque original backdrop and ground behind the host. World B is independently loaded from real SHA-pinned source assets and composited through; no source PNG is programmatically cropped or altered. This solves the giant's painted cyan chest ring and backdrop stencil *at camera zero*; multi-angle flight and actual collision-clear portal traversal **not yet verified**. Mutable allowlisted control action `media.multiplane.portal-scene.render` accepts `{"revision":"scene-...","scene":{...},"destination":{...},"portal":{"hostLayerId":"...","sourceEllipse":{"centerX":748,"centerY":740,"radiusX":59,"radiusY":59}}}` and POSTs **`/api/v1/media/multiplane-portal-scene/render`**. Read-only `media.multiplane.portal-scene.inspect` takes `{"revision":"scene-..."}` and GETs **`/api/v1/media/multiplane-portal-scene/inspect/{revision}`**; read-only `media.multiplane.portal-scene.verify` GETs **`/api/v1/media/multiplane-portal-scene/verify/{revision}`** with the same args, replay checking PNG SHA and all authoritative original image sources. All static PNG outputs immutable under Windows `generated/images/scene-renders/configurable-multiplane-v1/{revision}/opening.png`. Additional tests in `media-worker/tests/test_multiplane_portal_scene.py`; scene-specific request in `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-giant-v2-chest-portal-s01.json`. [Owner giant-chest world contract](short-production-runs/2026-10-29-ancient-runes-giant-chest-portal-v2.md). **Guarded deploy originally caught missing capability action/route documentation and correctly blocked deployment; subsequent fix/retry and actual render require their own receipts.**

> **2026-10-29 GENERIC MULTIPLANE TWO-WORLD EDIT (GUARDED DEPLOY PENDING):** The Windows media worker can stitch 2–6 *already rendered, independently verified* source-SHA-pinned camera flights into one immutable silent H264 preview with bounded `fadeFrames` black-covered scene handoffs. Control action `media.multiplane.world-transition.render` accepts only `{"filmId":"film-...","clips":[{"flightId":"flight-...","startFrame":0,"frameCount":119},...],"fadeFrames":6}` and POSTs `/api/v1/media/multiplane-world-transition/render`. Read-only `media.multiplane.world-transition.inspect` routes to GET `/api/v1/media/multiplane-world-transition/inspect/{film_id}/{which}` and `media.multiplane.world-transition.verify` to GET `/api/v1/media/multiplane-world-transition/verify/{film_id}`. The new generic edit is an **honest covered cut, NOT camera-projected transparent inter-world portal**. It preserves original source movies and images, checks their source SHA/FFprobe, bounds film size, saves six visual frame previews and outputs under Windows `generated/videos/configurable-multiplane-v1/world-transitions/`. New code and tests are staged pending protected Windows deployment; no actual joined film assumed until its own render+verify issue receipts. [Ancient Runes → Pastoral Forest owner request](short-production-runs/2026-10-29-ancient-runes-to-pastoral-forest-flight.md).

> **2026-10-29 ANCIENT RUNES READ-ONLY CUTOUT AUDIT:** `media.ancient-runes.assets.page` with `args:{"page":0}` (0..19) routes to `GET /api/v1/media/ancient-runes/assets/page/{page}`. This bounded fixed-folder read-only audit checks only a direct child named `ancient rune` or `ancient runes` (case/underscore/dash tolerant) of Windows `generated/images`, returns source hashes, alpha bounds, sizes and 6-image preview JPEG per page. Reuses the already proven Night City inspection helper. No arbitrary paths; no source mutation. **Repo staged, Windows deployment/actual folder results not yet verified.** [Ancient Runes phase plan](short-production-runs/2026-10-29-ancient-runes-12-unit-midground-exit-plan.md).

> **2026-10-29 NIGHT CITY READ-ONLY IMAGE AUDIT:** New control-agent action `media.night-city.assets.page` with `args:{"page":0}` (0..19) forwards a GET to the worker `/api/v1/media/night-city/assets/page/{page}`. It is confined to an immediate child named Night City of `generated/images` (case/dash/underscore tolerant), reads at most 120 PNG/JPEG/WEBP images and returns 6 source-hash/actual-alpha metadata records plus one in-memory labelled JPEG diagnostic overview per page as base64. No source modifications; no arbitrary path. Code is staged until Windows deployment verified. See [Night City workflow and QA contract](NIGHT_CITY_2_5D_CUTOUT_GENERATION_AND_ASSET_QA.md).

> **2026-10-28 LIVE VERIFIED: GENERIC INDEPENDENT 2D CUTOUT ANIMATION + FREE-DRONE CAMERA:** Supersedes STAGED disclaimer below. Guarded Windows deployment SHA b56ad4c2fe33f37945125753869cae8adc45cb89 healthy #8083. First actual camera+animated-world-plane MP4 #8084, H264 8s 15fps 960x540 120 frames, SHA256 63604ed4662c33831b9fc2beb949c9752b3a430fda511f4a3032f34e6d0de32b, `generated/videos/configurable-multiplane-v1/flight-generic-forest-pine-sway-b1/camera-flight.mp4`. Independent SHA/FFprobe/source receipt PASS #8085. Six actual Windows sample previews #8086–#8091 inspected; opening and ending frame JPEG SHA equal camera-only A2, four interior SHA differ exactly where pineregistered independent rotation runs at 6 poses/sec. `flight.layerAnimations` is a real deployed generic capability, but it does NOT mean maple leaf artwork/leaf visual was produced; actual proof used preserved source pine. Generic other cutout assets can reuse this mechanism after proper approved SHA-pinned registration. See [Phase 2 detailed code and QA](short-production-runs/2026-10-28-independent-object-motion-phase2.md). 2.5D source-view coverage and near-plane limits unchanged.

> **2026-10-28 GENERIC WORLD-LAYER ANIMATION PHASE 2 — REPOSITORY CODE STAGED, WINDOWS GATE NOT YET RUN:** Existing source-pinned `media.multiplane-scene.camera-flight.render` action gains optional `flight.layerAnimations` only alongside `flight.keyframes`. Each track is `{"layerId":"pine_left_midground","poseFps":6,"pivot":"BOTTOM_CENTER","keyframes":[{"timeSeconds":0,"offsetXYZ":[0,0,0],"rotationDegrees":0,"scale":1},...,{"timeSeconds":duration,"offsetXYZ":[0,0,0],"rotationDegrees":0,"scale":1}]}`. Generic motion supports up to 32 independent source-registered layer IDs, validated identity opening, C1 Hermite offset XYZ / in-plane rotation / scale, selectable CENTER or BOTTOM_CENTER anchored pivot and independent stepped pose clock (2..24Hz). Camera still follows independent generic 6-axis path; compositing uses original world cards and source alpha with dynamic depth draw order. Missing IDs, duplicate tracks, invalid/out-of-bounds timing/parameters rejected. New animated receipt schema `CONFIGURABLE_MULTIPLANE_CAMERA_AND_LAYERS_MP4_V2` is accepted by existing inspect/verify endpoints; old camera-only receipt schema and accepted immutable videos unaffected. Source implementation `media-worker/app/multiplane_layer_motion.py`, integration `media-worker/app/multiplane_scene_config.py`, tests `media-worker/tests/test_multiplane_layer_motion.py`. First Windows proof JSON source-pinned `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/forest-generic-independent-pine-sway-b1.json`, which animates **one existing forest pine** over the exact previously verified A2 camera path. This proves motion independently before any new generated maple leaf cutouts are added; it is not itself an animated-leaf render. Until newly guarded deployed SHA / Windows MP4 SHA / frame-inspection evidence is obtained, mark capability STAGED, not verified. Ledger [Phase 2 independent-layer animation](short-production-runs/2026-10-28-independent-object-motion-phase2.md).

> **2026-10-28 GENERIC ANY-DIRECTION DRONE CAMERA — NEW PHASE 1 IMPLEMENTATION (DEPLOY/MP4 STATUS MUST BE CHECKED):** The EXISTING SHA-pinned scene action `media.multiplane-scene.camera-flight.render` now accepts a second flight JSON mode: `{"durationSeconds":10,"fps":15,"outputSize":[960,540],"keyframes":[{"timeSeconds":0,"cameraXYZ":[0,0,0]},{"timeSeconds":3,"cameraXYZ":[0.5,0.2,1.5],"yawDegrees":7,"pitchDownDegrees":-5,"rollDegrees":3},{"timeSeconds":6,"cameraXYZ":[-0.5,-0.2,2.5],"yawDegrees":-8,"pitchDownDegrees":6,"rollDegrees":-4},{"timeSeconds":10,"cameraXYZ":[0.2,0.1,1.5]}]}`. Scene `revision`, `canvas`, SHA-pinned `layers` and optional `background` are unchanged. **Any-layer** route has 2..24 timed poses, C1 continuous Hermite XYZ plus camera yaw/pitch/roll, may steer laterally/up/down, change view, fly backwards, no mandatory forest `mountains` Z38, no per-waypoint full stop or recenter. Original legacy `startCameraXYZ/endCameraXYZ` mode retains existing Z38 invariant and output behavior. Projection yaw/pitch already existed; roll added to the shared projector with zero default. Files `media-worker/app/multiplane_free_flight.py`, `media-worker/app/multiplane_scene_config.py`, `media-worker/app/forest_approach_b_camera_v1.py`, tests `media-worker/tests/test_multiplane_free_flight.py` plus existing old tests. Preview bounds still 2–18 seconds, 8–24fps, at most 288 frames and <=720p. **This provides arbitrary position/heading control, not automatically complete 3D terrain, back-facing geometry, guaranteed portal clearance, or independent falling-leaf motion.** No new control action required. Use existing inspect/verify actions on the immutable Windows output, but until a Windows deploy+render+SHA receipt exists treat this as *repository code staged*, not physically verified. Active phase ledger [generic drone phase 1](short-production-runs/2026-10-28-generic-free-flight-camera-phase1.md).

## 2026-10-27 Generic multiplane camera-only Windows MP4 from ANY saved scene JSON

The existing PNG/SVG multiplane still scene system now has ONE reusable forward-camera movie operation. It uses the exact same source-hash verified cutouts, `_spec` world XYZ and prior `forest_approach_b_camera_v1._composite_quad` camera projection. Every object remains physically fixed; only the camera (x,y,z) advances. No per-forest video renderer or new art. This is an additive **one-time media-worker capability**; future trajectory/duration/frame size changes are JSON only.

- `media.multiplane-scene.camera-flight.render`: POST `/api/v1/media/multiplane-scene/camera-flight/render`; args `{"flightId":"flight-forest-mountain-a1","scene":<full source pinned original scene JSON>,"flight":{"durationSeconds":8,"fps":15,"outputSize":[960,540],"startCameraXYZ":[0,0,0],"endCameraXYZ":[0,0,40.5]}}`. Validated camera smoothstep, physics only, H264/FFmpeg with samples, original sources rechecked, immutable Windows MP4.
- `media.multiplane-scene.camera-flight.inspect`: GET `/api/v1/media/multiplane-scene/camera-flight/inspect/{flightId}/{which}`; `args:{"flightId":"flight-forest-mountain-a1","which":0}` (up to 6 saved sample previews from 0..5, JPEG base64).
- `media.multiplane-scene.camera-flight.verify`: GET `/api/v1/media/multiplane-scene/camera-flight/verify/{flightId}`; `args:{"flightId":"flight-forest-mountain-a1"}` independently verifies Windows H264 FFprobe duration/dimensions, video SHA and source cutout fingerprints/saved sample frames.

Output under `C:\\contentplatform\\contentplatform\\generated\\videos\\configurable-multiplane-v1\\{flightId}\\camera-flight.mp4` plus `flight-manifest.json`. Preview frames under `generated/images/scene-renders/configurable-multiplane-v1/camera-previews/{flightId}/`. End Z must cross the known mountain plane Z=38; nothing beyond mountains other than existing sky has yet been authored, so the end becomes sky naturally (not a new invented scene). Full owner-specific plan `docs/short-production-runs/2026-10-27-forest-v8-camera-beyond-mountain.md`. Status is implementation, **not deployed/validated until actual Windows receipts**.

## 2026-10-27 One generic SHA-pinned PNG/SVG cutout multiplane scene system

**Only supported future-facing cutout placement interface.** Reuses the existing forest pinhole XY quad compositor, not separate per-rock/per-boy code. Scene JSON contains revision, canvas, optional SHA-verified opaque background and arbitrary list of PNG/SVG image cutouts identified by safe relative paths beneath owner-Windows `generated/images` plus source SHA256. Each object specifies world z and *either* original-frame `screenX/screenY/scaleX/scaleY` or world `x/y/width/height`; SVGs specify rasterSize and are rasterized through the one-time CairoSVG dependency. Deepest Z drawn first, same-Z JSON order; original cutout bytes remain immutable. World XYZ/physical sizes and all SHAs are recorded to permit deterministic replay. No camera motion/video or regenerated art.

- `media.multiplane-scene.prepare-from-reference`: `POST /api/v1/media/multiplane-scene/prepare-from-reference` with a SHA-verified existing Windows reference PNG, immutable `packId`, and 2–32 reusable JSON-configured layer masks (polygons, palette thresholds, opt-in morphology). Writes complete full-canvas individual RGBA assets under `generated/images/scene-packs/reference-derived/{packId}/`, each with independent SHA256 and specified Z, and immediately uses the existing generic renderer to create the immutable camera-zero scene and manifest. Source pixels stay unchanged; concealed lower-card regions are inpainted. This is the one reusable *art-preparation* capability, not a replacement renderer or proof of artistic quality. Reject unsafe paths, too-large masks, inconsistent SHA and changed immutable assets.
- `media.multiplane-scene.render`: `POST /api/v1/media/multiplane-scene/render` with the full scene JSON data; outputs immutable Windows `generated/images/scene-renders/configurable-multiplane-v1/{revision}/opening.png` plus `world-scene.json`.
- `media.multiplane-scene.inspect`: `GET /api/v1/media/multiplane-scene/inspect/{revision}` with only `args:{"revision":"scene-example-a1"}`; returns a checked actual Windows JPEG thumbnail and full-resolution PNG SHA.
- `media.multiplane-scene.verify`: `GET /api/v1/media/multiplane-scene/verify/{revision}` with same bounded revision; independently reconstructs and compares all layer source hashes, world poses and final PNG SHA.

**Never add another renderer for an individual cutout.** For new assets or coordinate changes, change the JSON and revision ONLY, no new code, image generation, dependency build or redeployment. Forest end-to-end six PNG example: `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generic-six-plane-opening-v1.json`. Full contract and original SHA/asset safety details: `docs/short-production-runs/2026-10-27-configurable-png-svg-multiplane-v1.md`. This is an implementation capability record, not proof of deployment until Windows updater/render issues succeed.

## 2026-10-27 V8 R4 approved-background + two-rock data-driven pose render

The owner-approved V8 R3 sky/mountain/meadow image is SHA-locked (`e99ede3c396d54cc2e2b19101ec1b31431658e8e3f142ebb002e66089613afa7`) and never recomputed, overwritten, or edited by rock placement. The existing camera-aligned `forest_approach_b_camera_v1._composite_quad` renders exactly two preexisting verified Windows rock PNG cutouts in front of the meadow at depth Z=2.6 left / Z=2.7 right by default. The new, reusable input is merely pose data: `{"revision":"r4-rocks-a1","rocks":[{"id":"rocks_left","screenX":70,"screenY":520,"scale":0.42,"z":2.6},{"id":"rocks_right","screenX":1170,"screenY":565,"scale":0.33,"z":2.7}]}`. The worker converts pixel placement to world XYZ/physical width/height via existing focal math, persists exact world transforms and hashes, and writes an additive versioned still under Windows `generated/images/scene-packs/pastoral-forest/approach-b-v2/v8-foreground-poses/{revision}/`. Follow-up pose changes require only a new payload revision; **no code changes or redeployment**.

- `media.forest-v8.rock-poses.render`: POST `/api/v1/media/forest-approach-b-v2/v8-rock-poses/render`, args exactly `{"revision":...,"rocks":[...]}`, filename and hash allowlisted, source art immutable
- `media.forest-v8.rock-poses.inspect`: GET `/api/v1/media/forest-approach-b-v2/v8-rock-poses/inspect/{revision}` with `args:{"revision":"r4-rocks-a1"}`, returns actual Windows preview
- `media.forest-v8.rock-poses.verify`: GET `/api/v1/media/forest-approach-b-v2/v8-rock-poses/verify/{revision}` with same revision, independently reprojects two original assets and checks output SHA

The two immutable original source assets are `ChatGPT Image Oct 26, 2026, 02_48_42 PM.png` (left rock/shrubs) and `ChatGPT Image Oct 26, 2026, 02_48_34 PM.png` (right rock/shrubs). This is first-frame-only calibration, not scene animation, other props, a video or an approved visual result. Source details and owner directions: `docs/short-production-runs/2026-10-27-forest-v8-three-complete-scenery-r3.md`.

## 2026-10-27 active scope: ONLY five forest scenery cutouts at initial frame

The owner requires the **scenery-only composite to be shown and approved before foreground placement**. New additive module `media-worker/app/forest_v2_scenery_frame_zero.py` implements this specific work, without changing any previous world instances, video or camera. It reads the exact original 1672x941 owner reference by pinned pixel SHA `63289a75e07b232627ebb2f85ca2185caa70228365c32cb9751c7f6df7cda908`, uses the existing, installed scenic art as underpainting **only where the original is hidden by large foreground subject silhouettes**, and copies the original exposed scenery pixels back into exactly five **upright camera-facing XY** plane PNGs in far-to-near order: sky Z1000, mountains Z38 (existing observed -85X/+15Y px correction), forest Z17, ground underlay Z14, meadow/path Z13.99. A conservative **documented foreground exclusion mask** prevents accidentally embedding boy, isolated trees or rock props into the scenery. Save versioned, immutable native 1672x941 cutout PNGs, cumulative stills, final `scenery-only-opening.png`, `scenery-vs-original.png`, exclusion mask, original source hashes and 5 world XY/Z/physical dimensions in the user Windows worker `generated/images/scene-packs/pastoral-forest/approach-b-v2/scenery-only-reference-v1/`. This is a source-guided artistic candidate pending direct visual review; it does not magically reconstruct scenery hidden behind foreground objects, and **must not be called artist-approved without inspecting actual output**.

Guarded GitHub issue actions/routes, exact tokens (important for Spring capabilities documentation test):
- `media.forest-v2-reference.scenery-only-render` — `POST /api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-render` with `args:{}`, creates only five static scenery planes and comparison files.
- `media.forest-v2-reference.scenery-only-inspect` — `GET /api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-inspect/{view}`, with `args:{"view":"comparison"}` or `opening` or `source-mask`, returns bounded user-Windows JPEG evidence with source PNG SHA.
- `media.forest-v2-reference.scenery-only-verify` — `GET /api/v1/media/forest-approach-b-v2/scenery-only-frame-zero-verify`, `args:{}`, independently recreates and verifies saved output hash.
  
Tests: `media-worker/tests/test_forest_v2_scenery_frame_zero.py` and `control-agent/test_forest_v2_scenery_frame_zero_control.py`. **No foreground props, no animation, no camera travel, no RGB MAE approval goal.** The owner's requested acceptance is that all five scenic background cards look close to the original illustration in a **scenery-only initial still**. Current commit is implementation staging only; owner-Windows deploy and source comparison must be confirmed separately.

## 2026-10-27 Forest initial-frame original-pixel large left olive tree extraction

Visual source/target comparison [#7680](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7680) conclusively shows the provisional `tree-wide` transformed original `tree_olive_hero.png` is the WRONG SHAPE for the huge original left foreground trunk/branches. Scaling it does not correct the image. New additive `media-worker/app/forest_v2_reference_hero_tree.py` uses only the pixel-hash-pinned user full-reference PNG, bounded x=0..680,y=0..740 color/connected-component separation of the visible front tree, and stores a new transparent RGBA source-derived `large_left_olive_tree_exact_visible_v1.png` plus an original/cutout comparison and exact source SHA metadata. This does **not** pretend to generate unseen backside art. The proper initial-frame `olive_left_frame` replacement is backprojected from its real source crop at the **existing Z=3.4**, without touching nine original PNGs, older output/poses or changing camera. It is in **unapproved extraction validation state**, not a proven visual pass until Windows inspect proves the actual silhouette.

Exact guarded control actions: `media.forest-v2-reference.frame-zero-extract-left-tree` is `POST /api/v1/media/forest-approach-b-v2/frame-zero-extract-original-left-tree`, no user args; `media.forest-v2-reference.frame-zero-inspect-left-tree` is `GET /api/v1/media/forest-approach-b-v2/frame-zero-original-left-tree-inspect`, no user args. New image-only stage file version path `generated/images/scene-packs/pastoral-forest/approach-b-v2/frame-zero-layer-lock-v3/` uses exactly that new PNG at step10 after actual original-vs-source cutout acceptance. Control and media-worker unit tests `test_forest_v2_reference_hero_tree_control.py`, `test_forest_v2_reference_hero_tree.py`. **No animation, camera QA or video.**

### 2026-10-27 corrected first-frame mountain candidate

Original-vs-mountain comparison on Windows issue #7648 shows a visible X displacement; the original frame-zero-layer-lock-v1 stage is diagnostic only and the artist has **not approved** it. The same initial-view-only route is versioned additively to `frame-zero-layer-lock-v2`, with mountain source `mountain_group` held at Z=38 but reprojected -85 reference pixels in X and +15 reference pixels in Y, pending immediate side-by-side visual check. All scene cutouts remain independent image planes, meadow + ground XY camera-facing. No camera travel testing.

## 2026-10-27 Forest V2 original-reference FRAME ZERO ONLY incremental placement

**Owner's final scope:** reproduce only the initial 1672x941 reference composition; **when it visually matches, stop**, with no camera flight/animation/occlusion-under-motion discussion or changes. Ground and meadow both render as camera-facing upright XY image planes, not as a laid-flat world-horizontal floor. All source images remain immutable; original reference SHA `63289a75e07b232627ebb2f85ca2185caa70228365c32cb9751c7f6df7cda908`. New `media-worker/app/forest_v2_frame_zero_lock.py` constructs the initial image via one cutout placement at a time in strict far-to-near order, persisting each intermediate PNG, selected source image hash, XY/Z/physical dimensions, original-reference comparison, and the previous-step SHA. Each step MUST be viewed against the original and adjusted if noticeably wrong **before** the next; no RGB MAE approval thresholds and no "all good" based on successful hash replay.

Exact permitted GitHub issue control actions with no arbitrary camera/coordinate/source path overrides:
- `media.forest-v2-reference.frame-zero-next` — `POST /api/v1/media/forest-approach-b-v2/frame-zero-next-layer` — completes only the next missing step among thirteen: sky, mountains, forest, underlay XY, meadow/path XY, gold left/right, pine left, boy, front right pine, large left olive, right rocks, left rocks.
- `media.forest-v2-reference.frame-zero-inspect` — `GET /api/v1/media/forest-approach-b-v2/frame-zero-inspect/{step}/{mode}` — args exactly `{"step":0,"mode":"full"}` (step 0..12 and mode `full` or `crop`). Returns a compact actual original-versus-current-stage image.
- `media.forest-v2-reference.frame-zero-replay-verify` — `GET /api/v1/media/forest-approach-b-v2/frame-zero-replay-verify` — verifies incremental stage PNG SHAs and source projection, not artistic approval.

Tests `media-worker/tests/test_forest_v2_frame_zero_lock.py` and `control-agent/test_forest_v2_frame_zero_lock_control.py`. Outputs only on real owner-Windows worker, under `generated/images/scene-packs/pastoral-forest/approach-b-v2/frame-zero-layer-lock-v1/`. This is **static-only**, no V2 MP4. The first ground underpaint matte is a hypothesis until the stage is visually checked, NOT assumed correct.

## 2026-10-27 Forest V2 static camera-travel preflight for selected tree-wide setup

After three native Windows art candidates were produced and SHA-replayed [#7613](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7613) [#7614](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7614), the original/variant side-by-side showed `tree-wide` as a **provisional visually closest** foreground tree setup. The selected ten-world-prop scene is pinned in `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/reference-visual-fit-tree-wide-candidate-v1.json`; owner approval and full 6DOF camera coverage still pending.

New additive media-worker module `forest_v2_visual_flight_preflight.py` safely rebuilds the original gold SHA-locked scene, verifies all three original static variant PNGs against their saved XYZ/world sizes, selects *exact* `tree-wide`, and renders **four new immutable 1280×720 static stills** using the existing fixed-world forward-flight camera at t=0.0, 2.0, 4.0, 5.75 seconds. It records all ten unchanged Z values and XYZ sizes, each camera X/Y/Z/yaw/pitch and PNG SHA; images live on user Windows under `generated/images/scene-packs/pastoral-forest/approach-b-v2/visual-fit-candidates/camera-qa/`, never a ChatGPT-local video. Requires independent real Windows deployment and four-image review before claiming scenery/occlusion/near-plane correctness.

Guarded no-argument issue actions:
- `media.forest-v2-reference.visual-fit-camera-qa`: POST `/api/v1/media/forest-approach-b-v2/visual-fit-camera-qa` — four static stills, no arbitrary pose/file options, no MP4.
- `media.forest-v2-reference.visual-fit-camera-replay-verify`: GET `/api/v1/media/forest-approach-b-v2/visual-fit-camera-replay-verify` — independent SHA/XYZ/camera reproduction of all four.
- `media.forest-v2-reference.inspect-visual-fit-camera`: GET `/api/v1/media/forest-approach-b-v2/visual-fit-camera-inspect/{label}` with **exact** `{"label":"opening"}`, `near`, `middle`, or `late`, returning bounded JPEG plus verified source PNG SHA.

Tests `media-worker/tests/test_forest_v2_visual_flight_preflight.py` and `control-agent/test_forest_v2_visual_flight_preflight_control.py`. These four samples explore **one existing diagnostic camera path**, not all possible XYZ/yaw/pitch/roll camera volume and not yet a V2 MP4; retain those caveats in the acceptance report.

## 2026-10-27 Forest V2 qualitative visual-fit experiments (no RGB optimization)

The owner replaced pixel-perfect RGB/silhouette goals with **recognizable, close-enough original-like visual composition**. New `media-worker/app/forest_v2_visual_fit.py` strictly **replays** the Windows gold-tree parent from SHA-pinned `gold-reference-candidate-depth-world-v1.json` before creating any new candidates. It does not move the active scene or overwrite old cuts/videos. Three *fixed* experimental, bounded world-coordinate variants are now available: `tree-gentle` (left hero tree screen dx -35px, dy -4px, 1.12x width, 1.03x height), `tree-wide` (dx -45px, dy -6px, 1.22x width, 1.04x height), and `tree-rock` (gentle tree plus left rock cluster dx +20px). These are hypothesis previews **not validated improvements** until the user/assistant visually inspects real Windows stills. All 10 object Z depths and original source bytes are preserved, including both narrow gold trees, boy and front-right pine. No automatic owner approval, final selection, or MP4.

GitHub issue-backed control actions:
- `media.forest-v2-reference.visual-fit-propose`: POST `/api/v1/media/forest-approach-b-v2/visual-fit-propose`, creates three immutable named native opening PNGs, original/variant side-by-side PNGs, and complete 10 XYZ/Z/width/height candidate manifest with checksums, no caller args.
- `media.forest-v2-reference.inspect-visual-fit`: GET `/api/v1/media/forest-approach-b-v2/visual-fit-inspect/{variant}`, requires `{"variant":"tree-gentle"}` or `tree-wide` or `tree-rock`, returns checksum-pinned compressed real Windows comparison preview.
- `media.forest-v2-reference.visual-fit-replay-verify`: GET `/api/v1/media/forest-approach-b-v2/visual-fit-replay-verify`, validates all three candidate images and 10 fixed-depth stored poses; no caller args.

Run `media-worker/tests/test_forest_v2_visual_fit.py` and `control-agent/test_forest_v2_visual_fit_control.py` and existing tests before guarded control-agent Windows deploy. **Code staged is not the same as Windows render success**; require deploy SHA, issue receipts and preview readback to promote this development milestone. This is for static visual QA; owner-only approved video renders are through Windows media-worker afterward. Historical RGB 34.678/32.094 is nonbinding.

## 2026-10-27 gold candidate depth replay without recalibration

Exact source gold candidate proof: `media.forest-v2-reference.gold-replay-verify` (read-only GET `/api/v1/media/forest-approach-b-v2/gold-reference-replay-verify`) validates parent reference/depth and fit snapshots, source-world fingerprint, two new exact-source gold PNG SHA256 values, all **10 saved candidate XYZ/Z/quad dimensions**, and verifies that independently rebuilding the 1672×941 opening frame reproduces the stored `gold-reference-candidate.png` PNG SHA256 **bit-for-bit**. It does not rerun segmentation, alter cutouts, modify a scene, or claim art approval. This establishes true repeatability for the owner-approved future depth-lock workflow; candidate remains `silhouetteApproved=false`. Unit tests `media-worker/tests/test_forest_v2_source_faithful_gold.py` and `control-agent/test_forest_v2_gold_reference_control.py` protect missing reference and unauthorized parameters.

[Current exact Windows snapshot](../media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/reference-gold-candidate-world-v1.json) (10 cutout positions) and [QA run history](short-production-runs/2026-10-27-forest-reference-silhouette-and-depth-lock.md).

## 2026-10-27 source-exact golden slim tree assets from original forest pixels

After actual original-vs-current reference crops proved that two source positions should be **narrow gold trees rather than the repeatedly used broad olive canopy**, a controlled new experiment `media-worker/app/forest_v2_source_faithful_gold.py` uses the PINNED exact original 1672×941 PNG to isolate both visible gold crowns by cartoon-ink bounded connected components and the brown branches by color-component segmentation. It copies original color pixels verbatim, creates two **new immutable derived reference-sourced RGBA cutout assets** under `generated/images/scene-packs/pastoral-forest/approach-b-v2/reference-faithful-candidates/`: `gold_tree_left_ref_cutout_v1.png`, `gold_tree_right_ref_cutout_v1.png`. The candidate keeps **olive_left_mid Z=11.0 and olive_right_mid Z=10.5** and back-projects their original reference source bounding boxes into world size and XYZ, stores all ten transforms, plus the previous valid two-person/pine pixel corrections as independent original-silhouette candidate, without replacing any original nine PNG or seven SVG masters. The exact visible source outlines are authentic; source-invisible/backside continuation is NOT validated. Always `silhouetteApproved=false`, `usableForFinalVideo=false`.

No-arg safeguarded mutating action `media.forest-v2-reference.gold-candidate`: POST `/api/v1/media/forest-approach-b-v2/gold-reference-candidate`. Read-only bounded preview actions `media.forest-v2-reference.inspect-gold-candidate`, `media.forest-v2-reference.inspect-gold-half-blend`: GET `/api/v1/media/forest-approach-b-v2/gold-reference-inspect/{label}`. No caller paths, shifts, source URLs or flags. Tests `media-worker/tests/test_forest_v2_source_faithful_gold.py`, `control-agent/test_forest_v2_gold_reference_control.py`.

## 2026-10-27 individual cutout source-reference review

Per-object actual original-vs-source at the same native pixel region is now available through read-only control action `media.forest-v2-reference.inspect-object` with exactly `{"objectId":"walking_boy"}` or one of the **ten** `opening-hybrid-layout.json` instance IDs. Restrictive allowlist rejects path traversal, unknown IDs, arbitrary paths and approval/shift inputs. Fixed GET `/api/v1/media/forest-approach-b-v2/reference-object-inspect/{object_id}` crops a native reference region to a compact 720×310 JPEG with **REFERENCE | CURRENT | FIT CANDIDATE** panels, all in the exact same crop, and reports original alpha silhouette bounding box and edge scores. Candidate is purely diagnostic and never silently changes the active V2 world. Critical for detecting cutout **artwork outline mismatch** vs correctable placement error; don't mistake partial global MAE improvement for perfect foreground silhouettes. Tests include ID validation and unknown IDs.

## 2026-10-27 optional unapproved silhouette registration candidate

Following exact source-vs-projected diagnostics, controlled `media.forest-v2-reference.fit-candidate` calls `POST /api/v1/media/forest-approach-b-v2/reference-fit-candidate`. It constructs a **new immutable candidate only** for discrete foreground objects whose true-alpha contour aligns reliably with the reference after a bounded pixel translation (candidate outline agreement >=0.65 and improvement >=0.15; no invented segmentation IoU). Original nine PNGs, seven SVG masters, existing V2 fixed source transforms/approved video unchanged. Outputs saved image `fit-candidate.png`, 50%-reference blended image `fit-half-blend.png`, immutable `reference-geometric-fit-candidate-v1.json` with all 10 **candidate** XYZ/depth/quad sizes and before/after global MAE. Exact read-only control actions `media.forest-v2-reference.inspect-fit-candidate` and `media.forest-v2-reference.inspect-fit-half-blend` call `GET /api/v1/media/forest-approach-b-v2/reference-fit-inspect/{name}`. These small corrections must not be mistaken for perfect source silhouette fidelity where independently illustrated source cutouts have different shapes; those require source-faithful art/masks. Always `silhouetteApproved=false`, `usableForFinalVideo=false`; user review required.

## 2026-10-27 native forest reference silhouette match and frozen XYZ replay

Owner-required missing first-frame QA: The exact **original complete** `Pastoral Walk Through Rolling Hills(4).png` (1672×941, RGBA pixel SHA256 `63289a75e07b232627ebb2f85ca2185caa70228365c32cb9751c7f6df7cda908`) must be verified and available in existing Windows `generated/images` or Downloads. Do NOT use the nearby exported mountain PNG or a generated substitute as reference. New module `media-worker/app/forest_v2_reference_alignment.py` produces native 1672×941 original-vs-reconstruction image, 50% blend, difference heatmap, and projected per-cutout alpha-visible silhouette vs original high-contrast contour agreement (edge metric is a **proxy**, not per-object ground-truth IoU). Stores exact immutable ten-object world coordinates/depth/world-size, camera calibration, all asset/layout fingerprints and opening PNG SHA for deterministic replay. All placement suggestions remain human-review only; **no automatic approval or cutout moves**. GitHub candidate world manifest under `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/replayable-depth-world-candidate-v1.json`, user approval false.

**No-argument control-agent actions:** `media.forest-v2-reference.discover` GET `/api/v1/media/forest-approach-b-v2/reference-discover`; `media.forest-v2-reference.calibrate` POST `/api/v1/media/forest-approach-b-v2/reference-calibrate` (guarded mutating); `media.forest-v2-reference.status` GET `/api/v1/media/forest-approach-b-v2/reference-status`; `media.forest-v2-reference.replay-verify` GET `/api/v1/media/forest-approach-b-v2/reference-replay-verify`; `media.forest-v2-reference.inspect-reference`, `media.forest-v2-reference.inspect-projected`, `media.forest-v2-reference.inspect-reference-vs-projected`, `media.forest-v2-reference.inspect-half-blend`, `media.forest-v2-reference.inspect-difference-3x`: bounded GET `/api/v1/media/forest-approach-b-v2/reference-inspect/{name}`. All reject caller-provided file paths/coordinates/approval. Calibration fails if source illustration missing. Tests `media-worker/tests/test_forest_v2_reference_alignment.py` and `control-agent/test_forest_v2_reference_alignment_control.py`. History and gate: [Forest reference silhouette and depth lock](short-production-runs/2026-10-27-forest-reference-silhouette-and-depth-lock.md).

## 2026-10-26 Forest V2 scenic underpaint and static camera-view QA

After successful 3/3 SHA-pinned generated image registration on Windows [#7506](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7506) and immutable installation [#7508](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7508), new `media-worker/app/forest_v2_scene_builder.py` combines the OWNER'S generated candidate **ONLY UNDERNEATH** each matching original mountain/midforest painted silhouette; original fully opaque pixels and outline stay unchanged. It generates new derived images/manifest under `generated/images/scene-packs/pastoral-forest/approach-b-v2/derived/`. `media-worker/app/forest_v2_scene_preview.py` reuses original nine PNGs and 10 fixed XYZ prop placements, inserts complete far/mid underpaint and separate horizontal opaque terrain texture below unchanged RGBA meadow details, and creates four immutable 1280x720 static Windows frames at 0,2,4,5.75s under `generated/images/scene-packs/pastoral-forest/approach-b-v2/preview/`; V1 MP4 and cutouts untouched. New no-arg control action `media.forest-v2-scene.preview` calls `POST /api/v1/media/forest-approach-b-v2/scenic-preview-render`, plus `media.forest-v2-scene.inspect-opening`, `media.forest-v2-scene.inspect-near`, `media.forest-v2-scene.inspect-middle`, `media.forest-v2-scene.inspect-late` for bounded read-only `GET /api/v1/media/forest-approach-b-v2/scenic-preview-inspect/{label}`; no paths or masks accepted. Tests: `media-worker/tests/test_forest_v2_scene_preview.py`, `control-agent/test_forest_v2_scene_preview_control.py`. **This is a preflight static check, not a full 6DOF depth-buffer renderer or actual MP4.** Artist review of real Windows frames is required before video and further full-volume claim.

## 2026-10-26 V2 forest scenic source registration — owner-downloaded originals

**Source-only Stage A** for [V2 scenic plate implementation](FOREST_V2_SCENIC_PLATES_IMPLEMENTATION_PLAN_2026-10-26.md): owner downloaded **three** exact model-generated 1672×941 images. Original nine PNG masters + original SVG pack stay unchanged. Versioned pixel-identity manifest `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/generated-image-input-manifest.json` pins SHA256 of decoded pixels so metadata-only PNG re-encodes are allowed. New `media-worker/app/forest_v2_scenic_assets.py` searches the existing Windows mounted `generated/images` root FIRST and then mounted Downloads, without arbitrary path input; records exact source SHA and blocks wrong source. Copies only verified matches immutably under `generated/images/scene-packs/pastoral-forest/approach-b-v2/source-generated/`, never overwrites old masters.

**Bounded actions/worker endpoints:** `media.forest-v2-source.discover` = `GET /api/v1/media/forest-approach-b-v2/source-discover`, `media.forest-v2-source.status` = `GET /api/v1/media/forest-approach-b-v2/source-status`; `media.forest-v2-source.install` = mutating `POST /api/v1/media/forest-approach-b-v2/source-install`. All no-argument, file-path-allowlisted and test protected by `media-worker/tests/test_forest_v2_scenic_assets.py` and `control-agent/test_forest_v2_source_control.py`.

**Acceptance:** require 3/3 image pixel matches and immutable installed files before scenic-world compositor integration. Do not state a V2 rendered video exists until actual Windows MP4 and independent readback. The three generated art candidates are **not automatically artistically approved or source-contour-aligned** just because pixels match.

> **2026-10-26 runtime verification update:** Camera-only first PNG film renderer is DEPLOYED (Windows SHA `a419620d55135bf334f5e2b7353af171667a63e0`, [#7491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7491)), and actual no-args action `media.multiplane-depth-travel.forest-approach-b-camera-v1.render` returned HTTP200 [#7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492). Stored exact new immutable Windows `generated/videos/forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`, duration 6s, 1280×720, 20fps, SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`. Independently rehashed/probed [#7493](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493) and decoded frames [#7494](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7494)/[#7495](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7495)/[#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7496). Tech baseline ONLY, owner creative approval false: oversized/cropped boy near ending. No SVG moving counterpart yet. Treat old "runtime pending" sentence in this section as historical pre-deployment checkpoint.

## 2026-10-26 Approach B camera-only physical forest MP4 — first controlled flight

**Fixed no-argument control action:** `media.multiplane-depth-travel.forest-approach-b-camera-v1.render` (mutating, idempotency-key recommended). It forwards `POST /api/v1/media/multiplane-depth-travel/forest-approach-b-camera-v1/render` to Windows `media-worker/app/forest_approach_b_camera_v1.py` through `control-agent/app.py`; the router is registered in `media-worker/app/application.py`. No caller-specified path/asset/codec/duration is accepted. Never invoke on ChatGPT-local media storage.

**Dependencies:** the original 9 author-approved PNGs are already independently installed/verified under Windows `generated/images/scene-packs/pastoral-forest/approach-b-png-v1/source-png/`; original source root `C:\\contentplatform\\contentplatform\\generated\\images`. The ten true immutable world transforms and 55° lens are taken from `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/metadata/opening-hybrid-layout.json`; the V2 alpha/silhouette fix is reused (native PNG alpha bbox anchored to reference visualBoxPx) rather than a new source-asset conversion. The approved `ground_meadow.png` is a **stationary horizontal Y=-1.30 terrain texture**, inverse-warped from its t=0 camera rays (not a screen-space overlaid plate); `sky_sun_clouds.png` is a fixed distant plate. Vertical cutout artwork remains physically stationary. Full 3D yaw/pitch support is available in a single shared camera world-to-view transform, while this first diagnostic holds yaw/pitch at 0 to avoid cardboard-side reveals.

**New immutable Windows outputs on successful render:** `generated/videos/forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`, same-basename JSON receipt containing source SHA/fixed-world hashes and camera poses, and five PNG frame previews under `generated/images/scene-packs/pastoral-forest/approach-b-camera-v1/preview/`. Intended H.264 1280×720, 20fps, 6s, silent, forward Z 0→3.53 with gentle positive X 0→0.14, fixed objects, `artisticApproved=false`. Legacy word r5 and forest r1–r8 outputs and PNG/SVG V1/V2 stills are preserved, not overwritten. This first experiment does **not** claim boy-leg clearance, mountain overflight or a second scene. **Runtime status:** source/tests/control staged, Windows deploy/render/independent QA required before calling completed; check the latest run ledger for actual result receipts.

**Verification:** `media-worker/tests/test_forest_approach_b_camera_v1.py`, `control-agent/test_forest_approach_b_camera_v1_control.py`, repository capability-index test, Windows deployment SHA, actual Windows-worker HTTP200 render receipt, independent `review.metadata` and decoded `review.frames`, with owner creative review. [Full reference](DISNEY_MULTIPLANE_CAMERA_ONLY_FOREST_REFERENCE_2026-10-26.md).

- **Canonical owner scene image location, verified 2026-10-26:** `C:\\contentplatform\\contentplatform\\generated\\images` is **already host-mounted** as `/app/generated/images` via `${CONTENT_PLATFORM_GENERATED_HOST_PATH:-./generated}` in `docker-compose.yml`. This is the **first location** to search for downloaded scene cutouts for ALL new scene compositions, before Windows Downloads; read-only `media.multiplane-depth-travel.image-inventory` confirmed 32 root PNGs and all nine true-original forest cutouts [#7455](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7455). New importer reads the canonical mounted images root and copies exact hash-verified cutouts to a stable scene-pack subfolder; no redundant Windows mounts or artist re-generation.

- **Read-only raster source inventory for forest PNG comparison:** `media.forest-png-source.inventory` queries fixed `GET /api/v1/media/forest-approach-b-png-v1/inventory` using the Windows mounted Downloads directory, bounded to 6000 entries. Returns recent raster dimensions, formats and sizes, and filenames only where matching known forest/image keywords. It does not transfer, alter, or accept arbitrary paths. Created because original 9 approved image sources are not found by exact bytes or pixel hashes despite Windows Downloads existing. No render until true originals sourced.

**Explicit exact capability identifiers (documentation-integrity test):** `media.forest-png-source.discover`, `media.forest-png-source.install`, `media.forest-png-source.status`, `media.forest-png-compare.render`, `media.forest-png-compare.inspect-png`, `media.forest-png-compare.inspect-svg`. Static worker routes: `GET /api/v1/media/forest-approach-b-png-v1/discover`, `POST /api/v1/media/forest-approach-b-png-v1/install`, `GET /api/v1/media/forest-approach-b-png-v1/status`, `POST /api/v1/media/forest-png-svg-compare-v1/render`, `GET /api/v1/media/forest-png-svg-compare-v1/inspect/png`, `GET /api/v1/media/forest-png-svg-compare-v1/inspect/svg`. Each discovery and inspection action is read-only; fixed install and static render are no-argument and SHA-verified. Source PNG scan only reads the read-only Windows Downloads mount.
- **Forest PNG-vs-SVG all-cutout Approach B Windows static comparison (2026-10-26):** nine exact original PNGs (7 illustrated transparent sources, sky RGB plate and ground RGBA cutout) have content-SHA pinned manifest at `media-worker/assets/scene-packs/pastoral-forest/approach-b-png-v1/source-manifest.json`; bounded SHA-matching Windows Downloads importer `media-worker/app/forest_png_scene_assets.py` exposes read-only `discover`/`status` and no-args install. Windows Downloads read-only mount only. Shared immutable ten-prop scene and 55° initial camera for both comparison stills; `stickman-renderer/forest-png-svg-compare-v1.mjs` composes identical sky/ground PNGs and either source PNG or true-SVG seven props, **no procedural sky or ground**. `media-worker/app/forest_png_scene_preview.py` executes local renderer and reads/hashes two 1672×941 original full-resolution Windows preview PNGs separately with bounded inspection JPEG. Actions `media.forest-png-source.discover/install/status`, `media.forest-png-compare.render/inspect-png/inspect-svg` are fixed no-args and GitHub issue-backed. Original SVG kit, prior still and all videos are immutable. Ground image is currently an artwork plane, not yet world-terrain geometry; do not claim physical moving-camera validation from stills. [Ledger](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md).
- **Forest Approach B calibrated STATIC Windows opening SVG + PNG (2026-10-26):** Reuse seven true SVG masters installed in Windows `generated/images/scene-packs/pastoral-forest/approach-b-v1/svg/` with ten immutable 2.5D placements and one 55° initial camera from `metadata/opening-hybrid-layout.json`. New `stickman-renderer/forest-static-scene-v1.mjs` composes original vector paths in measured world-depth draw order, validates camera backprojection and master SHA pins, reuses deployed resvg to output one self-contained 1672×941 vector composition SVG and matching crisp PNG; draft background/terrain are explicitly nonmoving, nonflight placeholders. Fixed `media-worker/app/forest_static_scene.py` uses existing local stickman renderer through new `stickman-renderer/server.mjs` fixed routes; `control-agent/app.py` allowlists no-args `media.forest-static-scene.render` and read-only `media.forest-static-scene.inspect`. Immutable Windows output folder `generated/images/scene-packs/pastoral-forest/approach-b-v1/preview/` with `forest-approach-b-fixed-depth-opening-windows-v1.svg`, `.png`, `.json`; no MP4 and no camera flight. Unit tests in `stickman-renderer/test/forest-static-scene-v1.test.mjs`, `media-worker/tests/test_forest_static_scene.py`, `control-agent/test_forest_static_scene_control.py`. User-approved vector assets but static full-scene composition pending visual review. [Execution ledger](short-production-runs/2026-10-26-forest-approach-b-windows-static-opening-v1.md).
- **Forest Approach B TRUE SVG asset kit direct Windows installation (2026-10-26):** Seven exact, self-contained path-based SVG master cutouts, SHA-pinned and checked into `media-worker/assets/scene-packs/pastoral-forest/approach-b-v1/svg/`, with `metadata/asset-manifest.json`, `opening-hybrid-layout.json`, validation JSON and README. The opt-in fixed allowlisted control action `media.forest-svg-kit.install` (no caller args) POST `/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/install` from isolated `media-worker/app/forest_svg_scene_pack.py` registered in `media-worker/app/application.py`. Copies immutable SHA-verified original XML bytes DIRECTLY into owner Windows-mounted `generated/images/scene-packs/pastoral-forest/approach-b-v1/svg/`, with layout/manifest/validation and `generated/images/_library/scene-pack-pastoral-forest-approach-b-v1.json` index. Separate read-only action `media.forest-svg-kit.status` GET `/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/status` independently confirms hashes. Refuses any conflicting existing asset, malicious SVG content, source/metadata mismatch, arbitrary caller paths, and video rendering; preserves existing library and all r1–r8 videos. No manual browser download or ChatGPT-local video. See [first SVG kit ledger](short-production-runs/2026-10-26-forest-approach-b-true-vector-static-v1.md).
- **Forest r8 corrected reference first layer:** allowlisted no-args Windows control action `media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r8.render` POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r8/render`; isolated `media-worker/app/cartoon_forest_depth_r8.py` registered in `media-worker/app/application.py`. New immutable output `generated/videos/cartoon-forest-reference-leg-gap-overflight-reframed-windows-r8.mp4`. Derived from r7, which encoded successfully but decoded visual QA revealed opaque near-pass blockage and fully empty last frames. Corrective changes: trim native transparent bbox when laying out original image sprites; preserve authored initial-screen positions across staggered immutable world planes; route Hermite C1 camera through verified alpha openings at EVERY crossed depth, not just three headline gates; global camera lens look-down following over-mountain ascent to retain actual source-asset mountains in final view, moving no props; maintain no invented sky objects, 10-plane SHA and actual leg gap validation. Render via Windows issue-backed control only; verify terminal worker receipt, independent Windows SHA metadata and decoded initial/leg/corridor/mountain/end QA before calling it usable. All earlier video revisions preserved. See [r8 record](short-production-runs/2026-10-26-cartoon-forest-r8-reframed-run.md).
- **R7 reference-composed forest Layer 1 — Windows media-worker:** Control action `media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r7.render` accepts no args, POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r7/render` served by `media-worker/app/cartoon_forest_depth_r7.py` (registered via `media-worker/app/application.py`). One new immutable Windows MP4: `generated/videos/cartoon-forest-reference-leg-gap-mountain-overflight-windows-r7.mp4` with separate scene/receipt. ONLY 8 source-backed original cartoony PNG props from SHA-pinned atlas; independently staged at different fixed depths but initial view backprojects to uploaded pastoral-walk image. Approved word-r5 Hermite camera and affine projection; actual alpha-verified leg aperture, second gap and over-mountain camera ascent/stop; no invented sky/sun/cloud/ground assets or independent object movement. Fail closed if a pass is not genuinely transparent. Host deploy via GitHub issue-backed control, terminal render HTTP200 and independent Windows metadata/decoded frames required. All older files preserved. [r7 run](short-production-runs/2026-10-26-cartoon-forest-composed-leg-gap-mountain-r7.md).
- Fixed Windows-only control action `media.multiplane-depth-travel.cartoon-forest-word-camera-r6.render` (strictly no args) calls POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-word-camera-r6/render` in `media-worker/app/cartoon_forest_depth_r6.py` registered via `media-worker/app/application.py`. Output **immutable** `generated/videos/cartoon-forest-word-camera-static-props-windows-r6.mp4` plus scene and hash receipts. Based DIRECTLY on approved numbered-video code `media-worker/app/word_multiplane.py::_r4_hermite_camera_xy` and inverse-affine `_r3_warp` math: bake static RGBA props/mountains into eight fixed depth planes ONCE; one global Z+ and XY camera, no per-frame prop resize/placement, no Y bob or frame-local sprite movement, and validate original plane fingerprints unchanged. Forest r5 is visually rejected for prop bounce/jitter; original assets, older videos and word r5 are immutable. GitHub-issue control-agent deployment, real Windows render and independent artifact QA required.\n- Fixed allowlisted control action `media.multiplane-depth-travel.cartoon-forest-coherent-world-r5.render` (no caller arguments), POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-coherent-world-r5/render` served by isolated `media-worker/app/cartoon_forest_depth_r5.py` registered via `media-worker/app/application.py`; renders immutable Windows-only `generated/videos/cartoon-forest-forward-z-coherent-world-windows-r5.mp4`. Uses SHA-pinned existing forest atlas, immutable stage props, shared camera projection for ground/path/trees/characters/ridge silhouettes, true mountain valley opening and continuous +Z with gentle XY steering; no sprite drift, bob, recenter, alpha-fade, forced objects or overwrite r4. New tests and actual Windows receipt/QA required before claiming video complete.\n## 2026-10-26 Windows-local forward-Z cartoon forest depth r4 — user-requested

- Fixed allowlisted control-agent action `media.multiplane-depth-travel.cartoon-forest-forward-z-r4.render` (no user args), POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-forward-z-r4/render` on Windows worker, with isolated module `media-worker/app/cartoon_forest_depth_r4.py` / router `media-worker/app/application.py`. All video encoding happens on **owner Windows local media-worker ONLY**, not ChatGPT sandbox; source art reuses the SHA-pinned eight-asset original cartoon atlas from previously verified forest r1.
- Target Windows MP4 is immutable `generated/videos/cartoon-forest-forward-z-multilevel-depth-windows-r4.mp4`, **1280×720 H.264 24fps 10 seconds**, no audio, independent scene manifest under `generated/scene-plans/`. 28 distinct foreground/mid/background props, Scene 1 with walking boy and foreground trees, two-part mountain opening at Z≈9.6, Scene 2 behind it with distinct trees/valley and idle boy. Single global monotonic +Z camera curve and tiny XY adjustment, verified pass through gate and meaningful Scene 2 presence near end, no fading solid cutouts or scene recenter.
- The earlier assistant-local r3b render was 4s/10fps with empty last frame; this is a **fresh Windows worker implementation**, not copying a finished local MP4. Document real remote deploy, FFprobe, frames and hash in [r4 production ledger](short-production-runs/2026-10-26-cartoon-forest-forward-z-windows-r4.md). Existing Windows r1 and older local attempts remain untouched.

## 2026-10-25 new multilevel cartoon forest walking prototype (Windows, user-requested)

- Opt-in isolated `MULTILEVEL_MULTILAYER_VIDEO` scene using the user's **actual transparent pastel cartoon props** to approximate their attached reference of white-haired person walking between flat-color trees and green hills. Preserve separate `SHORT`/`LONG_FORM` production choices; no AMV/Fishing/Ramayana presets changed. This is a *distinct test scene*, not a completed movie series.
- Source `media-worker/assets/cartoon/forest-walk-cartoon-source-props-v1.png` is a source-backed lossless **RGBA texture atlas** of **eight independently named/hashed original user prop art files**; atlas SHA256 `5d9664954bee26421f11c69ac5346c84fa6672176a1bb9517665c759f51f9951`. Accompanying `media-worker/assets/cartoon/forest-walk-cartoon-source-props-v1.json` records origins/crops/rectangles. Renderer registers **eight separate reusable PNG cutouts** under `generated/images/props/cartoon/forest-walk/v1/` and catalog `generated/images/_library/cartoon-forest-walk-v1.json`; original opaque combined reference image is NOT used as a source layer.
- Source code/route: `media-worker/app/cartoon_forest_multilevel.py`, POST `/api/v1/media/multiplane-depth-travel/cartoon-forest-walk-r1/render`, registered `media-worker/app/application.py`, guarded no-args action `media.multiplane-depth-travel.cartoon-forest-walk-r1.render` in `control-agent/app.py`.
- Intended immutable Windows output: `generated/videos/cartoon-forest-walk-multilevel-landscape-r1.mp4`, 1280×720 horizontal 16:9/24fps/10.0s H264 silent, 23 intentionally staged independent foreground/middle/distant world-prop instances across 7 depth groups, single global tracking camera XY/Z, one walking-position character cutout with subtle bob (NOT yet a full articulated gait), pastel distant matte and separate hills. No upload/publish. [Progress/host receipts](short-production-runs/2026-10-25-cartoon-forest-walk-multilevel-r1.md). Do not claim verified Windows render until endpoint returned success and `review.metadata` / decoded native frames checked.

## 2026-10-25 LANKA R3 IMMUTABLE ARROW EXTENDED SCENE COVERAGE

- Fixed allowlisted control action `media.multiplane-depth-travel.lanka-premium-arrow-volley-r3.render`, no caller arguments, POST `/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r3/render` registered in `media-worker/app/application.py`; module `media-worker/app/lanka_premium_arrow_volley_r3.py`. Does not override arrow r1/r2.
- Exact SHA-pinned detailed arrow image as r2, solid interiors FULLY opaque, edge AA preserved, staged world XY/Z, global C1 Hermite camera. r2 was independently rendered but suffered an EMPTY final ~3 seconds; r3 extends farther trailing arrow prop staging and adds a deliberately thinner but nonempty far visual bridge. Output immutable `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r3.mp4`, scene manifest, 106 independent instances, horizontal 1280×720/24fps/9secs H264 silent. This is still an arrow sublayer preview, not full eight-zone Layer 1 or Layer 2.
- See [r2 actual QA](short-production-runs/2026-10-25-lanka-arrow-premium-opaque-flight-r2.md); independent r3 on-host rendered-file and frame QA remains required before claiming success.

## 2026-10-25 IMMUTABLE ARROW R2 — word-r5 camera and solid-opaque PNGs

- Fixed allowlisted `media.multiplane-depth-travel.lanka-premium-arrow-volley-r2.render` action; POST `/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r2/render`, strictly **no user-supplied arguments**; implemented `media-worker/app/lanka_premium_arrow_volley_r2.py` and registered in `media-worker/app/application.py`. Original r1 module and action remain intact.
- R2 restores opaque solid iron/wood/feather interiors (`alpha>=225→255` after source-preserving image preparation; real transparent exterior/AA edges retained), **never** reduces solid opacity for distance; RGB-only atmospheric color changes. Source original SHA remains `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`.
- Render targets immutable `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r2.mp4` with sidecar and separate `generated/scene-plans/lanka-arrow-single-instanced-multidepth-16x9-windows-r2.json` (1280×720/24fps/9s H.264), 78 independent detailed-arrow instances in authored hero/near/mid/trailing groupings, one global Z ease-out and C1 Hermite XY with real safe clearances, no recenter/pause. Wider Lanka Major Layer 1 and all further major scenes are still future phases; no video publication.
- Current execution status until verified: **implementation staged for guarded deployment**. [Production and actual render validation ledger](short-production-runs/2026-10-25-lanka-arrow-premium-opaque-flight-r2.md).

## 2026-10-25 REGISTERED CREATIVE VIDEO CATEGORY — Multilevel / Multilayer Video

- Canonical creative category ID `MULTILEVEL_MULTILAYER_VIDEO`, slug `multilevel-multilayer-video`. Taxonomy declaration at `src/main/java/com/yatharth/contentplatform/content/video/category/VideoCreativeCategory.java`; versioned registry `docs/video-categories/multilevel-multilayer-video.v1.json`; full historical owner decision and engine-spec contract `docs/MULTILEVEL_MULTILAYER_VIDEO_CATEGORY.md`. This is a **creative format** independent of `ContentType.SHORT/LONG_FORM` and `MediaProcessingJobType`.
- Core: continuous scene-to-scene camera through **major volumetric layers**, each with multiple independent transparent RGBA prop instances across interleaved sublayers, actual XY-clear path, constant world coordinates, no per-layer stop/recentering. Owner-approved Word r4 global C1 Hermite/no-stop camera and r5 unrestricted clear XY; inherit literal rules, **not** hardcoded portrait demo timings/coordinates.
- Initial title: horizontal 16:9 LONG_FORM Ramayana Battle of Lanka, Major Layer 1 FOREGROUND_CHAOS with eight overlapping sublayers. Current premium-arrow Windows r1 is a TECHNICAL POC ONLY and rejected for artistic opacity/pacing (no new render). The category is **registered as a code taxonomy and editorial contract**; no UI selection, DB migration, generic authoring route, scheduler or automatic producer integration has been implemented or deployed.

## 2026-10-25 Windows premium RGBA arrow-as-prop layered volley (user-authorized)

- New fixed control action `media.multiplane-depth-travel.lanka-premium-arrow-volley-r1.render`, no request parameters, POST `/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r1/render`; source `media-worker/app/lanka_premium_arrow_volley.py`, `media-worker/assets/lanka/arrow-single-07-dark-iron-crimson-feathers-high-detail.png` shipped in Docker image via `COPY assets ./assets`.
- SHA-pinned unchanged RGBA PNG (2172×724), SHA256 `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`; registered non-destructively to Windows `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/` with a separate searchable catalog `generated/images/_library/lanka-foreground-arrow-instances-v1.json`.
- Fixed immutable Windows MP4 `generated/videos/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.mp4` 1280×720, 24fps, 9s; 100 distinct sprite instance records, six overlapping depth bands, one source PNG, global XY+Z camera, per-instance scale/rotation/direction/opacity/world position. Scene JSON `generated/scene-plans/lanka-arrow-single-instanced-multidepth-16x9-windows-r1.json`. No precomposed arrow cards and no Layer 2; previous experimental videos remain untouched. Verify actual Windows host output/frames before calling it complete.

## 2026-10-25 Lanka dense r2 horizontal foreground visual-QA correction

- Fixed control action `media.multiplane-depth-travel.lanka-foreground-r2.render` (POST, strictly no args, must have new idempotency key).
- Media-worker route `POST /api/v1/media/multiplane-depth-travel/lanka-foreground-r2/render`, module `media-worker/app/battle_foreground_multiplane.py`. No change to `app.application` router inclusion; same router now serves r1 and r2.
- Expected immutable `generated/videos/lanka-foreground-chaos-layer01-landscape-dense-r2.mp4`, native **1920×1080 at 24fps for 10s**, no audio. Approximately **95** total reuse-compatible original RGBA props under `generated/images/props/ramayana/lanka-foreground-chaos-v1/` at independent randomized depths and sizes, better hazy distant backplate and continuous camera. This is visual QA for first major layer only and does **not** render Layer 2, replace r1, or imply photorealistic AI artwork. [L1 run](short-production-runs/2026-10-25-lanka-foreground-chaos-landscape-l1.md).

## 2026-10-25 Owner-approved Battle of Lanka long-form Layer 1 foreground renderer

- Fixed allowlisted control action: `media.multiplane-depth-travel.lanka-foreground-r1.render` (POST with **no caller arguments**, new idempotency key per attempt).
- Media-worker route: `POST /api/v1/media/multiplane-depth-travel/lanka-foreground-r1/render` provided by `media-worker/app/battle_foreground_multiplane.py` and registered in `media-worker/app/application.py`.
- Full horizontal **1920×1080, 24fps, 10s** Layer 1 motion proof only; isolated `generated/videos/lanka-foreground-chaos-layer01-landscape-r1.mp4` and JSON receipt; 25 procedurally original small/large RGBA battle props cached under `generated/images/props/ramayana/lanka-foreground-chaos-v1/` with immutable hashes and description.
- One continuous global XY+Z camera through cleared props; earlier word r4/r5, Gothic, anime and publishing remain unchanged. No paid GPU or user publication. Original first-run QA/gates and independent verification: `docs/short-production-runs/2026-10-25-lanka-foreground-chaos-landscape-l1.md`.

> **2026-10-24 FISHING GRADED PILOT R4 QUALITY CORRECTION (LATEST; R3 ACTUALLY RENDERED, R4 PENDING):** The first fully graded r3 MP4 **was rendered** by the Windows media worker: `generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-graded-hd-pilot-r3.mp4`, HTTP200 [#6970](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6970), review.metadata [#6992](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6992) confirms **1080×1920, 30fps, 31.328s, H264/AAC with audio, SHA256 `5bf8480c9a3fbf41e13fd537dc1c5d77ba7248408f11eb5a91c3c4fa7f03ed5b`**. Audio source packet QA [#6996](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6996) shows no gaps/overlaps and full 31.296s decoded audio; loudness [#6995](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6995) measured **−14.42 LUFS, +0.48 dBTP**, slightly over ideal 0 dBTP. Visual frames [#6993/#6994](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6993) showed anime slash and Toji/Geto payoff genuinely rendered and colored, but **two defects PREVENT r3 creative approval**: (1) the r3 hook cut **5.750s is after its real first cleaver strike/contact around 5.40s** (original hook source inspected [#6997](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6997) t4.1/4.5/4.9/5.1/5.4/5.7), contrary to the owner-required ~0.25s pre-impact rule; and (2) original hook has visible hard black bars baked into vertical video, carried over into the final r3. **Corrected r4 manifest** [`2026-10-24-fishing-cleaver-toji-geto-fullbleed-early-impact-hd-r4.json`](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-fullbleed-early-impact-hd-r4.json) cuts hook at **5.150s** (~0.25s ahead of real contact), keeps anime source89 in at **463.088s** (~0.25s before source sampled visual slash at 463.338s), and uses newly added `FISHING_HOOK_HD_FULLBLEED` grade: **center 80% source-height crop** removes preexisting top/bottom black bars, followed by restrained denoise/film curves/color/edge enhancement and global native portrait CAS0.12 finish. Source-timing total before encode = 29.662s, nominal result ~30s. The captured original hook is only ~720p—these filters *improve presentation*, not create true 1080p capture detail. **Do not claim r4 is produced before guarded deploy, host HTTP200, readback metadata/SHA, frame/audio QA.** Old r3 MP4 is preserved for side-by-side comparison; no source, previous 65 Fishing bank clips or published videos changed; do not upload. Current owner task is an r4 finished corrected first Fishing Short.

> **2026-10-24 FISHING r4 COMPLETED FULL-BLEED GRADED HD + AUDIO-SAFE WINDOWS MASTER (LATEST):** Render control [#6985](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6985) returned terminal HTTP200 for **`generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-fullbleed-graded-hd-pilot-r4.mp4`**. Independent metadata [#6986](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6986) confirms true **1080×1920 9:16 30fps, 31.328s, source audio present, 32,001,479 bytes, SHA256 `e3c73280b33accd2239ce88c26e63593b32922775af3f544531a7f5def538a39`**. Real decoded [#6987](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6987) shows full-bleed cleaver/fake hand/actor on mobile hook at t4.733 (original letterbox bars eliminated) and anime blade attack t6.417/7.183. **Tight cut [#6990](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6990) t5.583 visually shows real cleaver RAISED before contact; [#6991](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6991) t6.007 shows anime slash/flash in progress.** This verifies the pre-contact handoff more convincingly than a filename-based assumption; precise physical sound peak still remains an editorial timing call. Final [#6988](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6988) shows Toji dialogue and Geto down at t30.237. Independent [#6989](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6989) loudness **−14.43 LUFS and safe −1.72 dBTP**, improving on r3 +0.48 dBTP. **r4 is the current first Fishing polished HD review master**; r3 is preserved (separate file), not overwritten. Hook grade is source-specific; anime remains SDR BOLD. Original hook, original episode, all 65 Fishing pickup bank clips and prior accepted videos unchanged; **no YouTube upload**. [Complete Windows r4 proof and QA ledger](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-graded-hd-r4-terminal-delivery.md). User visual/creative acceptance and broader Fishing virality remain to be tested; do not treat the first render as a measured retention win.

> **2026-10-24 FISHING R3 REAL WINDOWS RENDER / QUALITY FOLLOW-UP TO R4:** Owner-requested vertical HD and hook grading **r3 successfully rendered** under `generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-graded-hd-pilot-r3.mp4` by terminal control [#6970](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6970) HTTP200. Independent `review.metadata` [#6971](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6971): **1080×1920, 30fps, 31.328 seconds**, audio included, 30,527,612 bytes, **SHA256 `5bf8480c9a3fbf41e13fd537dc1c5d77ba7248408f11eb5a91c3c4fa7f03ed5b`**. Actual decoded mobile frames [#6972](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6972) confirm anime pre-impact/hit imagery and natural clean anime grade, and late [#6973](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6973) confirms Toji talking/face and Geto fallen on the ground. HOWEVER frame t5.333s shows **baked-in horizontal black letterbox bars inside the original user's portrait hook** despite correct 9:16 output, and independent audio `review.loudness` [#6974](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6974) measured integrated **−14.42 LUFS, true peak +0.48 dBTP** (AAC transient overshoot; not ideal). Therefore the further approved polishing **r4** is staged as [new immutable source render request](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-30s-mobile-fullbleed-safe-r4.json): **FISHING_CLEAVER_FULLBLEED_HD** removes black inert bars by trimming ~12.5% top and ~15.5% bottom from this *specific* known 720×1280 source before a native **FULL-BLEED 9:16 COVER_CROP** (carefully verify the hook's cleaver, fake hand and actor remain visible), retains mild denoise and subtle filmic hook grade, keeps anime PREMIUM_SDR_BOLD and 0.25s early impact edit, and uses distinct **FISHING_VERTICAL_1080_HD_SAFE** profile with gentle CAS0.12 + post-loudnorm `alimiter=limit=0.84:attack=5:release=75:level=0` to protect AAC transient peaks without globally altering other formats. **r3 stays unmodified**; do NOT say r4 delivered until separate terminal Windows HTTP200 + full SHA/metadata + visual checks (including hook subject cropping) + loudness below 0 dBTP. Neither source nor Fishing 65 pickup assets changed, no publication. This new finish is specific to the inspected cleaver hook, not a global crop prescription for other hooks.

> **2026-10-24 OWNER REQUEST — RE-RENDER FIRST FISHING SHORT WITH POLISHED HD HOOK:** The owner explicitly requested another render of the existing **cleaver → Toji slashes Geto** Fishing pilot, with **color grading and HD-quality visual polish applied to the REAL-WORLD HOOK too**, not just anime. Latest approved rendering direction remains **9:16 portrait 1080×1920** and **impact-early cut** at provisional 5.750s in hook, original anime source89 463.088s (first sampled strike accent 463.338s); full finished 30.262s target and further anime continuation. Added narrowly scoped per-scene `FISHING_HOOK_HD` grade (**restrained mild temporal/spatial denoise, highlight-preserving filmic curves, modest 1.12x color saturation/contrast and very gentle edge clarity**) in `media-worker/app/main.py`, never applied to the anime; anime keeps prior `PREMIUM_SDR_BOLD`. New native **1080×1920** renderer profile `FISHING_VERTICAL_1080_HD` uses a **CAS 0.12 final upscale/clarity finish applied before captions**, without pretending the original ~720×1280 hook is genuine captured 1080p or inventing detail. This avoids square presets, crushed blacks, exaggerated saturation and excessive sharpness. [r3 exact 30.262s manifest](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-30s-mobile-graded-hd-r3.json), unique host MP4 `generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-graded-hd-pilot-r3.mp4`. This r3 supersedes prior ungraded r2 for the owner's current rerender request. No output/quality approval is claimed until guarded updater success, terminal Windows render HTTP200, SHA/readback plus 1080×1920 FFprobe, hook→anime 5.75s contact/frame timing, dialogue/audio, mobile faces/crops and final payoff QA. The original viral hook, anime MKV, original 65 Fishing bank clips and older outputs must remain unchanged. No YouTube publishing.

> **2026-10-24 FISHING RENDER PROFILE/TIMING POLICY (DOCUMENTED, NOT A NEW ENDPOINT):** Owner locks `renderProfile: "STANDARD_1080"` (worker profile already outputs **1080×1920, true 9:16 portrait**) for Fishing final Shorts; old AMV `NATIVE_SQUARE_1080_CAS018` is **not compatible** with current Fishing acceptance. Use subject-aware `visual.framing: "COVER_CROP"` with reviewed `focusX/focusY` or an actor-preserving fallback; preserve original hook and anime footage source safety. An action hook→anime cut is scheduled at `estimatedImpactSeconds - 0.25`, roughly **7–8 frames at 30 fps before contact**, followed by the anime pre-impact portion, never only after impact. The currently committed [30.262s Fishing portrait r2 render manifest](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-30s-vertical-early-impact-r2.json) supersedes the square r1. **Existing renderer and control** `media.render-repo-file`/`POST /api/v1/media/render-creative` can execute it after timing/frame/audio QA. No Fishing finished output has yet been verified. This policy is editorial: exact 0.25s impact detection is not auto-calculated by current renderer; don't claim otherwise.

> **2026-10-24 EXISTING CREATIVE RENDERER FISHING HOOK SOURCE ADAPTER:** `render_creative` accepts a per-scene VIDEO `visual.source` token beginning `generated-hooks:///` only when the remainder matches an exact file previously found by the immutable read-only `fishing_hooks._candidate_files(MEDIA_ROOT,LOCAL_MEDIA_ROOT)` inventory inside host `generated/Hooks/` (or equivalent allowed casing/folder). This is an additive source-resolution adapter for the existing `POST /api/v1/media/render-creative` endpoint and exact-control `media.render-repo-file`; it **does not expose arbitrary generated paths, change external URL policy, mutate source hooks, upload videos or bypass publication**. It enables one local viral-hook PLAY_SOURCE followed by E04 episode original moving/actor-audio source shots in a real ~30 second Fishing preview. [Source-grounded first pilot](short-production-runs/2026-10-24-fishing-first-local-hook-to-anime-pilot.md) and [specific 30.2s request](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-30s-native-source-render-r1.json). No completion claimed without actual host render SHA/QA.

> **2026-10-24 METHOD+ROUTE CAPABILITY TEST INDEX:** Fishing local hook inventory is exposed by `GET /api/v1/media/fishing/hooks` and frame preview by `POST /api/v1/media/fishing/hooks/preview`. Both operations are read-only and restricted to existing, inventoried files in host-mounted folders named hooks/viral hooks; available control actions are `media.fishing-hooks.list` and `media.fishing-hooks.preview`.

> **2026-10-24 FISHING OWNER-SUPPLIED HOOK VIDEO DISCOVERY (READ-ONLY):** New control actions `media.fishing-hooks.list` (GET `/api/v1/media/fishing/hooks`, no arguments) and `media.fishing-hooks.preview` (POST `/api/v1/media/fishing/hooks/preview`, exact inventoried 20-hex hookId plus 1–6 bounded numeric timestamps). The Windows worker enumerates **only folders called `hooks`, `viral hooks` or `viral-hooks`** within its mounted `generated` and `local-media` roots; no arbitrary path traversal, no uploads or downloads, no source writes. It ffprobes user video/attached audio metadata and returns a small bounded JPEG contact frame preview from each selected original video. Other source folders and already-verified Fishing bank untouched. Code `media-worker/app/fishing_hooks.py` / `main.py`, guard `control-agent/app.py`, tests `test_fishing_hooks.py`. This enables the owner-authorized first local hook → meaningful transition → anime pickup → original episode continuation and emotional payoff Short (~30s), not a mere hook+clip splice. No render claimed yet. [First pilot ledger](short-production-runs/2026-10-24-fishing-first-local-hook-to-anime-pilot.md).

> **2026-10-23 FISHING V2 ACTION BANK — ACTUAL WINDOWS DELIVERY + INTEGRITY VERIFIED:** After owner identified Riko's shot/fall and Toji slashing Geto missing as isolated transitions, **24 NEW short attack/damage/fall/reaction pickup MP4s** were generated in the existing Windows `generated/after transition hook/` Episode 1–4 folders (3/4/7/10). Each new file was independently SHA-verified, and all **41 V1 clips across E01–E05** were independently rehashed against their original frozen hashes unchanged. **Current bank = 65 clips**, not just the old 41; Episode 5 retains its existing nine and no new unverified violence was invented. Local stack SHA `1fb6d889d1d73716a93d0f7b23843e75c7fff101` deployed with guarded tests; action pickup receipts #6911–#6914, rechecks #6915–#6918; original preservation #6919–#6923. Exact [all-65 delivery ledger and 24 new hashes](short-production-runs/2026-10-23-fishing-impact-v2-delivery-all-65-verified.md). **Material ≠ final Fishing clip:** physical contact/audio frame and emotional fit still require owner/editorial QA. Continue anime story/attack/impact/reaction after pickup into earned ending; no music/YouTube/publication changes.

> **2026-10-23 FISHING V2 SHORT ACTION PICKUP EXPORT — NEW OPTIONAL MUTATING CONTROL:** `media.fishing-action-pickups.export` accepts only the exact committed `docs/short-production-runs/2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json` and `episode` 1–4, through `POST /api/v1/media/fishing/action-pickups` on the Windows-bound media worker. That worker uses five pinned existing JJK Season 2 English-dub MKVs but exports **only 24 new action-specific pickup MP4s** (3/4/7/10 across E01–E04), requiring 2–25s valid windows and original source 1× audiovisual; per-clip sidecars and a separate `fishing-action-impact-index-v2.json` are SHA-verifiable. **V1's 41 existing files and its episode index remain byte-preserved**, no caller path/URL or arbitrary commands, no music/additional creative editing, no automatic hook or finished Short, no YouTube publication. First source-frame evidence: Riko standing/shot-ground E03 1265.389–1276.338, Geto's blade impact E04 468.176 and fallen wounded E04 501.375. Priorities are exploratory, not final shot/lexical QA. Code: `media-worker/app/fishing_action_pickups.py` and `media-worker/app/main.py`, scoped `control-agent/app.py`, tests `media-worker/app/test_fishing_action_pickups.py`. [Append-only source catalog](short-production-runs/2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json), [execution ledger](short-production-runs/2026-10-23-fishing-impact-pickup-audit-and-windows-export.md). **Never claim Windows files until actual deployed worker SHA, terminal HTTP200 and local readback.**


> **2026-10-23 FISHING AFTER-HOOK SCENE BANK — SOURCE PREVIEW ASSET EXPORT:** The owner asked for a searchable local Fishing collection of emotionally compelling anime payoff excerpts from JJK Season 2 Episodes 01–05. New mutating `media.fishing-scene-bank.export` GitHub control action accepts only the exact committed 41-candidate JSON manifest `docs/short-production-runs/2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json` and `episode` in 1..5, and maps to `POST /api/v1/media/fishing/scene-bank`. The worker's `media-worker/app/fishing_scene_bank.py` enforces five pinned local source filenames/sourceContentIds, bounded 7–30 second source windows and no arbitrary paths/URLs/shell; re-encodes each excerpt with 1x original English-dub audio/video, **no music, captions, narration, extra grading, watermark or edits**, to the Windows-bound `generated/after transition hook/JJK - Season 02 - Episode 0N/` collection. Each scene has its own hash/duration/provenance sidecar; each episode has a manifest. Windows clips are *not* confirmed until guarded updater test success, correct deployed commit SHA and a terminal local export HTTP200 with actual hashes/readback. Candidate boundaries remain exploratory, not speech-safe final Fishing edits. Export does not change existing finished Shorts, episode originals, publication or copyright rights. [Owner decision](FISHING_VIRAL_HOOK_ANIME_PAYOFF_2026-10-23.md), [scene catalog](short-production-runs/2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json), [operational contract](short-production-runs/2026-10-23-fishing-jjk-s02e01-e05-scene-bank-export-contract.md).


> **2026-10-23 V3.3 CONNECTED READ-ONLY FOCUS REVIEW CONTROL:** `media.amv-v3-subject-focus-preview` is an allowlisted GitHub control action that POSTs exclusively to `POST /api/v1/media/amv-v3/subject-focus-preview`. Validated args: contained LOCAL_MEDIA_ROOT `relativePath`, **1–5 numeric** `timestampsSeconds` in 0–14400 seconds, optional confidence 0.50–0.98 and square crop center 0–1. No URLs, Windows drive paths, traversal, arbitrary commands, source mutations or publication. Returns **unverified** anime-face detector focus candidate coordinates only. Implementation in `control-agent/app.py`, tests in `control-agent/test_amv_v3_subject_preview_control.py`; local endpoint in `media-worker/app/main.py`. Source frames still require creative/human verification before matched-motion use.


> **2026-10-23 AMV V3.3 SOURCE-FOCUS PREVIEW — NEW MEDIA-WORKER ROUTE (READ-ONLY):** `POST /api/v1/media/amv-v3/subject-focus-preview` accepts an existing, containment-checked `relativePath` under `LOCAL_MEDIA_ROOT`, 1–5 `timestampsSeconds`, optional `minimumConfidence` and `squareCropFocusX`. It reuses the model already preloaded in the Windows media worker to suggest anime face bounding boxes and raw/source-square normalized focus coordinates; every suggestion is `MODEL_PREDICTED_NOT_VERIFIED` and `approved=false`. It does not infer actor identity, persist a CreativePlan, render new footage, mutate files, fetch URLs, or publish anything. A human/source-frame verifier must confirm both outgoing/incoming focal points before `AUTO` V3 matched-motion decisions use them. The route is V3-only; no existing V2 caption/audio defaults are altered. Original actor audio and cached episode analysis remain authoritative. **Canonical implementation:** `media-worker/app/main.py` + `media-worker/app/amv_v3_subjects.py`; source-aware motion/mask context in `docs/AMV_V3_PHASE3_SOURCE_AWARE_MASK_MOTION_2026-10-23.md`.

> **2026-10-23 OWNER-REQUESTED H05 ORIGINAL r2 FULLY SILENT MP4 (ZERO AUDIO STREAMS):** The new zero-argument mutating control action `media.highlight-h05-original-r2-fully-silent-review` calls `POST /api/v1/media/highlight/h05-original-r2-fully-silent-review` on the Windows-bound media worker. `media-worker/app/highlight_h05_full_silence.py` strictly SHA-verifies immutable owner-approved original H05 AMV V2 r2 `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-larger-captions-pilot-r2.mp4`, source SHA256 `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`, and validates 64.523s 1080-square H264+AAC input. FFmpeg `-map 0:v:0 -c:v copy -an -sn -dn` preserves the full video stream byte-for-byte while writing an output with **one H264 VIDEO and ZERO other/audio streams**. Unique immutable review output `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-r2-fully-silent-video-only-review-r1.mp4` and JSON provenance, full hash readback and no overwrite. Original video plus conservative native-score, dialogue-only and ROOMLOST reviews all retained; no audio, dialogue, music, SFX, narration, uploads or schedule. This is an **opt-in single-video review** and DOES NOT modify AMV V2 default sound. Control action is strict zero-input; tests `media-worker/app/test_highlight_h05_full_silence.py` and `control-agent/test_highlight_h05_full_silence_control.py`. Deployment/render/QA receipts are tracked in `docs/short-production-runs/2026-10-22-source87-episode2-highlight05-amvv2-neon-brush-single-pilot-run.md` (code staged until guarded Windows proof).

> **2026-10-23 H05 ORIGINAL r2 strict speech-only audio TEST (NO PHONK):** Owner reported that previous conservative 3-interval native-score muting left music audible in many no-dub parts. Dedicated **zero-argument mutating** `media.highlight-h05-original-r2-dialogue-only-review` maps to `POST /api/v1/media/highlight/h05-original-r2-dialogue-only-review`, only in `media-worker/app/highlight_h05_dialogue_only_review.py` and `control-agent/app.py`. Owner-approved original H05 r2 is SHA-guarded `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`, output isolated `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-r2-dialogue-only-audio-review-r1.mp4` + sidecar. Pinned original plan 7 PLAY_SOURCE scenes / 83 source-aligned English-dub words projects 13 safe dialogue islands with 0.24s pre- and 0.44s post-roll (for ~0.21s concat drift) and 0.10s smooth ramps; other ~24.68s of output becomes silent, **including any fight effects** when nobody speaks. This is not music stem separation, does not add a song, does not modify original r2, previous conservative cleanup r1, ROOMLOST phonk mixes, or global V2 settings. Worker physically decodes AAC samples at 29.2s/38.2s (must be silent) and near 1.1s voice (must be present) before output, plus final original+output SHA checks. Tests `media-worker/app/test_highlight_h05_dialogue_only_review.py` and `control-agent/test_highlight_h05_dialogue_only_control.py`. Safe experimental review only pending guarded worker deployment, Windows render+P06 QA and owner listening; no YouTube actions.

> **2026-10-23 H05 ORIGINAL r2 native score quiet-pause cleanup (NO PHONK):** Owner explicitly requests removing the mixed original anime background song **only where neither dub nor fight/impact sounds occur** on the **original approved AMV V2 r2**—NOT on any later ROOMLOST phonk-mixed file. The owner-scoped zero-args mutating `media.highlight-h05-original-r2-native-score-quiet-gap-cleanup` sends `POST /api/v1/media/highlight/h05-original-r2-native-score-quiet-gap-cleanup` on the Windows media worker. Source module `media-worker/app/highlight_h05_native_score_cleanup.py`; production input fixed to `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-larger-captions-pilot-r2.mp4`, required full SHA256 `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`; exact small CC-verified windows `[20.70,21.44]`, `[57.00,58.72]`, `[61.64,62.28]` with 0.16s linear crossfades in source-audio gain; preserve Blue impact/action regions and other audio unaltered. Output distinct `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-r2-native-score-quiet-gaps-muted-review-r1.mp4` + provenance sidecar, H264 stream-copy; AAC re-encoded; **no external phonk, no source stem separation, no YouTube actions**, prior approved masters and phonk review untouched. Tests: `media-worker/app/test_highlight_h05_native_score_cleanup.py`, `control-agent/test_highlight_h05_native_score_cleanup_control.py`. Requires guarded update, actual terminal render, audio+metadata QA and owner listening before quality acceptance.


> **2026-10-23 H05 PHONK-VIDEO AUDIO PILOT:** Two *strictly scoped* GitHub [CONTROL] actions are added for owner-requested JJK S02E02 Highlight 05 ROOMLOST review. `media.highlight-phonk-video-list` takes **no arguments**, `GET /api/v1/media/highlight/phonk-videos` on the Windows-bound media worker; it inspects only video media in `generated/audio/phonk`, returns source filename, audio presence, duration and full SHA256; does not download or publish. `media.highlight-phonk-preview` accepts only `args:{"repoFile":"docs/short-production-runs/<hash-pinned-pilot>.json","ref":"feature/engagement-bait-cross-episode-render"}`, `POST /api/v1/media/highlight/phonk-preview`. The manifest must have exactly `formatType:"H05_PHONK_VIDEO_AUDIO_REVIEW_V1"`, `audioVideoFileName`, `audioVideoSha256`, `startSeconds`. The worker verifies immutable original H05 AMV V2 r2 SHA256 `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`, restricts the second input to a flat local phonk video, hashes the file, extracts its first audio track, mixes conservatively via speech/effects-responsive sidechain against native English dub, copies H264 1080x1080 video bytes, writes new independent `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-r2-roomlost-phonk-review-r1.mp4` and `.phonk-review.json` provenance. Existing r2 and episode collections are not modified. Tracks are **RIGHTS_UNVERIFIED** and output is review-only; never publish automatically. Source modules `media-worker/app/highlight_phonk_preview.py`, `media-worker/app/main.py`, `control-agent/app.py`; tests `media-worker/app/test_highlight_phonk_preview.py` and `control-agent/test_highlight_phonk_control.py`. **Staged source only until guarded Windows updater deployed SHA and terminal host inventory/render+P06 receipts prove reality.**

> **2026-10-22 E02 H05 owner-original Glitch Shift production gate (no render before original asset):** `local-media.aml-production-logo-inspect` is a zero-args **read-only** control action that checks the configured Windows-bound `generated/images/branding/anime_moment_lab_neon_brush_original.png` for **SHA256 `c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658`**, exact `2172×724` PNG dimensions and a bounded size. It returns only approval status and metadata, **never any image content**. Do not substitute the 280×93 preview. For single pilot, the current `POST /api/v1/media/render-creative` endpoint now supports `watermarkStyle: "AML_NEON_BRUSH_GLITCH"` with `amvStyle: "AMV_V2"`, `channelBrand:false`, `renderProfile:"NATIVE_SQUARE_1080_CAS018"`. The worker repeats original-image SHA/alpha/geometry verification **before** expensive scenes and refuses preexisting immutable output; only then it composites a sharp 560px one-pass Lanczos image with 5–9s entrance/exit glitch via `media-worker/app/aml_neon_brush_production.py`, followed by a distinct completed MP4. Original image may be staged by an explicitly authorized Windows file placement; **a Library search pointer is not image bytes**. Owner has authorized ONLY ONE Episode 2 Highlight 05 pilot, without generated narration, awaiting post-render review; do not render Episode 3 or other E02 Highlights, or archive or publish. All earlier selected masters remain intact. Tests `media-worker/app/test_aml_neon_brush_production.py` check asset fail-closed, geometry, middle-frame sharpness and frame track. First guarded deploy #6398 **failed before deployment with documentation coverage test** because this action had not been indexed; adding this line fixes that specific test invariant and a fresh guarded update plus Windows logo readback remain required.

> **2026-10-22 OWNER RULE: WINDOWS-HOST VIDEO ARTIFACTS ARE REQUIRED:** For all Content Platform preview/sample/final video render tasks, produce actual playable MP4s through the **Windows-bound local media worker** under the configured `generated` mount. A ChatGPT `/mnt/data` file is not delivered on Windows, and may be created only as a development diagnostic; do not claim delivery until an actual terminal Windows worker success plus persisted path/file hash or independent local readback is verified. Specifically for the owner-selected Neon Brush watermark, `media.aml-neon-brush-previews.render` (no arguments) → `POST /api/v1/media/aml-neon-brush-previews/render` renders the four **10s** preview variants, with watermark shown from **5–9s**, under `generated/videos/aml-watermark-neon-brush-4s/`. Immutable separate outputs/manifest preserve older circular-logo previews. Bundled SHA-pinned original-derived visual asset: `media-worker/app/assets/anime_moment_lab_neon_brush_preview.png`; code/tests: `media-worker/app/aml_neon_brush_preview.py`, `media-worker/app/test_aml_neon_brush_preview.py`, `control-agent/app.py`, `control-agent/test_app.py`. **Code staged only until guarded local updater and actual Windows render HTTP200 + SHA verification.** No YouTube or existing Shorts changes.

> **2026-10-22 AML FOUR-STYLE WINDOWS-HOST WATERMARK PREVIEWS (CODE STAGED, DEPLOYMENT/RENDER TO VERIFY):** Explicit owner direction: use the actual Windows local media worker, **not the temporary ChatGPT container**, for four independently playable 10-second preview MP4s of the selected circular Anime Moment Lab emblem. A SHA256-pinned, owner-selected image derivative is bundled at `media-worker/app/assets/anime_moment_lab_emblem_preview.png` (optimized 160×160 transparent representation of the approved original solely for small preview use). New narrow `media.aml-watermark-previews.render` [CONTROL] action takes **no arguments** and maps to `POST /api/v1/media/aml-watermark-previews/render`, which uses local PIL/FFmpeg to render four different intro/exit effects, showing the mark from 5.0 to 7.0s, under `generated/videos/aml-watermark-previews/`, and SHA-manifests the files without overwrite. No episode clips, caption/audio work, source video modifications, publishing, or YouTube writes. Files are not claimed to exist on the Windows host until **guarded updater passes/tests+deployed SHA and a real terminal HTTP200 render/readback**. Source: `media-worker/app/aml_watermark_preview.py`, `media-worker/app/main.py`, `control-agent/app.py`, tests: `media-worker/app/test_aml_watermark_preview.py` and `control-agent/test_app.py`. Reviewer chooses one effect later; no AMV V2 caption/picture preset changed.

> **2026-10-22 EPISODE4/5 DOWNLOADED ENGLISH-DUB CC WORD CLOCKS — CODE STAGED, DEPLOY MUST BE VALIDATED:** `local-media.jjk-s02-cc-force-align` maps to `POST /api/v1/media/local-episode/dub-transcript/local-s02-cc-force-align`, a **read-only original-media + SHA-pinned locally downloaded `generated/cc/jjk/S02/01.srt`.. `23.srt`** CPU WhisperX forced align with strictly <=30 seconds per audio window and exact matching source episode number. Outputs candidate native-audio scored word times and explicit rejected/low-scored words, caching successful immutable source+CC+model+range results beneath `generated/media/s02-cc-dub-word-alignment-cache/` to prevent repeated model runs. Does **not** change source raw word clocks, silently import CC text to P03, render Highlights/Recaps, or modify YouTube. CC text remains an input candidate, not acoustic proof; only scoring-gated word timings can be reviewed for corrections. Owner specifically prioritized P03 captions for source89 and source90; old Shorts untouched. Code: `media-worker/app/main.py`, `media-worker/app/cc_alignment_cues.py`, `control-agent/app.py`. Tests required before deployment.

> **2026-10-22 READ-ONLY LOCAL JJK CC DIAGNOSTIC (SOURCE-STAGED, NOT YET DEPLOYED):** Control action `local-media.jjk-cc-inspect` reads **only** `generated/cc/jjk` within the host mounted generated root through `control-agent/app.py::inspect_local_jjk_cc`. `args:{"mode":"inventory"}` returns bounded subtitle file names/sizes/SHA256. `args:{"mode":"cues","relativePath":"<inventory-returned-relative-file>","startTimeSeconds":...,"endTimeSeconds":...,"maxCues":...}` returns parsed, bounded timed ASS/SSA/SRT/VTT/TXT candidate cues with file identity and no writes. Symlinks, traversal and oversized files are rejected. **Caption source is research-only**, not authenticated English-dub CC or WhisperX clock authority. This action exists to compare owner-located local season-wise CC text against high-confidence source90 native English ASR and explicit source fingerprints; no P03 approval, stage transitions, video re-render or YouTube operation happens automatically. Local tests in `control-agent/test_local_jjk_cc_inspection.py`. Full deployment requires the guarded platform capability contract, actual test passes and deployed SHA. This entry fixes `PlatformCapabilitiesDocumentationTests` for the new control action.

> **2026-10-21 OWNER-APPROVED POTENTIALMAN BATCH ONE FLAT MUSIC ARCHIVE — TERMINAL COMPLETE:** First ten approved meme Shorts have six rotated local soundtracks embedded and were physically **SHA-verified on Windows as a FLAT folder** `generated/memes/Batch One/`: exactly ten `01-...` to `10-...-audio.mp4` files plus `batch-one-manifest.json`, no meme-type child folders and **old ten nested type folders successfully removed**. [Original migration #5953](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5953) HTTP200; [independent same-data readback #5954](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5954) HTTP200 reusedExisting=true; exact manifest SHA256 `72e7e9987e021609eb106f584e0871ac4e56f39bd0e6fd9be6fef5043220f7a5`; guarded deployed worker SHA `3a51cdce6e616c104cb2baacd671ffd5faa245dc`, tests passed. Current authoritative inventory: `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`; [full 10 audio-rotation hash receipts and migration ledger](docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md). **Supersedes any earlier nested Batch One type-folder and silent-release instructions**; for FUTURE numbered batches, keep `generated/memes/{Batch Name}/` flat, meme type in manifest only, vary/rotate suitable audio from `generated/audio/meme` (avoid unnatural repeat or song truncation, prefer ending alignment where suitable). Existing unbatched `generated/memes/Minor Inconvenience/` cashier pilot, original silent `generated/videos/` renders, audio source files, and soundtest backups untouched; no `generated/final/` duplicates, no YouTube writes. Local downloaded soundtrack provenance and YouTube rights remain UNVERIFIED—review before publishing.\n\n> **2026-10-21 OWNER FLAT BATCH ONE AUDIO REPLACEMENT (PENDING GUARDED DEPLOY):** Explicitly owner-approved 10-track rolling soundtrack conversion uses existing verified `media.meme-sound-preview` `POST /api/v1/media/meme/sound-preview` to create ten video-stream-copy plus AAC outputs in generated/videos. New strictly allowlisted `media.meme-batch-flat-replace` → `POST /api/v1/media/meme/batch-flat-replace` accepts **one exact GitHub committed** `ANIME_MEME_BATCH_FLAT_V1` manifest with ten per-file old release hashes, old sidecar hashes, soundtest and audio source hashes. Worker `media-worker/app/meme_batch_flat_archive.py` validates every old meme-type child folder and all ten previews, stages byte-copies and one manifest, then atomically swaps to **flat `generated/memes/Batch One/` with 10 audio MP4s and one `batch-one-manifest.json` only**, destroys only verified old nested folders after new readbacks, and restores old layout on failed swap. No other meme batch, unbatched Mahoraga r7, original source renders/audio, Recaps/Highlights, `generated/final/`, uploads/schedules are changed. Rolling 6-source selection recorded in `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-rotation.json` and run ledger `docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md`. Newly staged code MUST be deployed and 10/10 hash readback proven before claiming success. **Locally sourced sound license unverified; do not assert cleared for YouTube upload.**\n\n> **2026-10-21 VERIFIED END-ALIGNED MEME SOUND PILOT:** Existing allowlisted `media.meme-sound-preview` supports optional `alignmentMode: "END_ALIGNED"`, selects suffix of SHA-pinned audio via `sourceAudioDuration - videoDuration` at FFprobe precision, **no looping/end fade**, `-c:v copy` H264, AAC audio, immutable uniquely revisioned `-soundtest-r2.mp4` and sidecar in `generated/videos/`. Backward-compatible `MANUAL_START` r1 remains. Guarded worker SHA `0d1ac361022c4a709b432dfe6523ec874d174aa4`; actual #5908 HTTP200 produced Megumi High Cortisol r2 SHA `d4ba4aad659abc36fbb1e286a3f95c2a0c990ad353855865f937a15a6c99f75c`, 1080²/7.132s; host seek 8.448465s (audio 15.580590s − video 7.132125s); AAC packet endpoint 7.132s, −17.56 LUFS / −3.49 dBTP and full-bleed frame QA #5909–#5912. Approved Batch One originals unchanged, no YouTube actions. Read `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`.\n\n> **2026-10-21 MEME AUDIO-LIST AND REVIEW MUX VERIFIED ON HOST:** `media.meme-audio-list` → `GET /api/v1/media/meme/audio-list` (#5883) actual `generated/audio/meme` local inventory; `media.meme-sound-preview` → `POST /api/v1/media/meme/sound-preview` (#5893) exact SHA-guarded sound-on `generated/videos/*-soundtest-r1.mp4` preview without original video re-encode/overwrite/YouTube actions. Deployed healthy SHA c68373d8. Full result `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`, output SHA `117ca7e8cabfd1b97003410c146b0ad6eb5b586369cb7fb0352c97543f58a453`, audio source SHA `ceaf6328d54d556e801e2c70396cec8e5f18d6ea28434df030b7f42d3f368d4a`, 1080-square, 7.132s with AAC and −18.16 LUFS/−5.27 dBTP. Retain all ten silent Batch One original archive MP4s. Rights and owner sound-fit review remain outstanding.\n\n**2026-10-21 Meme Sound Pilot Route Index (required Spring documentation contract):** `GET /api/v1/media/meme/audio-list` is the read-only host audio inventory route; `POST /api/v1/media/meme/sound-preview` is the SHA-pinned review-only AAC mux route. GitHub control actions `media.meme-audio-list` and `media.meme-sound-preview` dispatch only these routes. No automated posting or modification to approved Batch One archive.\n\n> **2026-10-21 LOCAL MEME SOUND PILOT (PENDING GUARDED HOST DEPLOY):** New scoped `media.meme-audio-list` GET reads only `generated/audio/meme` filename/duration/codec/hash; separate `media.meme-sound-preview` reads a committed `ANIME_MEME_SOUND_PREVIEW` manifest from `docs/short-production-runs`, requires original approved `generated/videos` H264 1080-square source and exact source/audio SHA, performs **video bitstream copy** plus normalized/faded AAC into an independent `-soundtest-r1.mp4` under generated/videos, and writes a preview provenance sidecar. It does **not** replace/move any Batch One release, modify original silent masters, upload/schedule or assert music rights. Code: `media-worker/app/meme_audio_preview.py`, `media-worker/app/main.py`, `control-agent/app.py`; tests: `app.test_meme_audio_preview`, `test_meme_control`. Must inspect actual Windows-host folder listing and deploy SHA before claiming audio present or merged. Owner runbook: `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`.\n\n> **2026-10-21 POTENTIALMAN BATCH ONE COMPLETE 10/10 ON LOCAL WINDOWS HOST:** User-approved first posting cohort physically archived at `generated/memes/Batch One/{Meme Type}/` with ten category subfolders, each holding the exact selected r1/r2 MP4 and its immutable provenance sidecar. **Every control [#5861–#5870](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5861) terminal HTTP200**, 10/10 exact SHA256 matches and sidecar SHA readbacks, `sourcePreserved=true`, `copiesInGeneratedFinal=false`, `youtubeUploaded=false`. Guarded healthy deployed worker SHA `4dde9db3ca46b19ce78a88a3612f492ddd45466a` (#5860). The canonical ordered batch inventory with every real receipt is `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`; [complete run ledger](docs/short-production-runs/2026-10-21-potentialman-meme-batch-10-ledger.md). Original Mahoraga cashier r7 remains unbatched, not part of ten. No re-encode, no YouTube upload/schedule/music. This entry **supersedes earlier Batch One code-staged / not yet archived notes**.\n\n> **2026-10-21 MEME BATCH ONE ARCHIVE EXTENSION:** Same narrowly scoped `media.meme-archive` GitHub issue-control and existing `POST /api/v1/media/meme/archive` route now accept an optional validated `batchName: "Batch One"` field in the committed owner-approved file-specific manifest. New destinations `generated/memes/Batch One/{Meme Type}/` preserve category and prior unbatched semantics; SHA256 verified input, immutable source, atomic verified output/manifest, no YouTube uploads or `generated/final/`. Locked exact ten-file index: `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`. This is code-staged until runtime guarded tests/deployed SHA and real ten host HTTP200 receipts confirm capability.\n\n> **2026-10-21 R7 ACTUAL MEME COLLECTION ARCHIVE COMPLETED ON WINDOWS-HOST GENERATED MOUNT:** Owner-approved PotentialMan Editz Mahoraga r7 is now copied **without re-encoding** into `generated/memes/Minor Inconvenience/meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4`. [Successful local control #5806](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5806) returned HTTP200 and readback SHA256 `c1b95fafe48bbbb27be55be8fa65d9ff1fe691ed8e2031f4b449f3412927ea68`, size **2,848,738 bytes**, per-video `*.manifest.json` SHA256 `200e86f071b4f0ca3f3877ee2fadb8d6a6e1a1a8f5d91bdc7f669851c013c65b`, `sourcePreserved=true`, `copiesInGeneratedFinal=false`, `youtubeUploaded=false`. [Guarded deployed SHA check #5805](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5805) confirmed stack `d147410231fed641afd1cc12d3585c083b6f8c53` healthy, succeeded after existing tests. **This is the release collection; generated/videos remains immutable working render**. Follow [canonical collection contract](MEDIA_COLLECTION_FOLDER_NAMING.md) and r7 style; no season/episode folders for Memes.

> **2026-10-21 NEW MEME-TYPE ARCHIVE (SOURCE-STAGED UNTIL DEPLOYED):** The owner accepts the actual locally rendered Mahoraga r7 master (SHA256 `c1b95fafe48bbbb27be55be8fa65d9ff1fe691ed8e2031f4b449f3412927ea68`) as the `PotentialMan Editz` visual reference. A new scoped `media.meme-archive` GitHub-control action passes a vetted repo JSON to `POST /api/v1/media/meme/archive` where `media-worker/app/meme_collection_archive.py` copies the immutable source from `generated/videos/` into `generated/memes/{Meme Type}/`; SHA256-verify, manifest, no overwrites, no `generated/final/` or YouTube. First category `Minor Inconvenience`, **not** JJK S02E17. Do not claim completed host archive until guarded test/build deployment and live control HTTP200 + hash-readback. [Canonical style/folder standard](MEDIA_COLLECTION_FOLDER_NAMING.md).

> **2026-10-21 MAHORAGA MEME RENDERER V2 — SOURCE UPDATE / DEPLOYMENT STILL UNVERIFIED:** Owner corrected false GitHub-write-access claim (see root `AGENTS.md` verified write commit `9bf14f9705a8`) and requested actual first Mahoraga meme using locally mounted JJK S02E17. New `media-worker/app/meme_short_renderer.py` retains the deployed compatible `POST /api/v1/media/render-meme-short` and existing allowlisted `media.render-meme-repo-file` action, now supports **1–4 actual source clips** (5–9sec total pilot), **up to four compact caption lines positioned TOP/CENTER/BOTTOM via `captionPosition`**, `captionFontSize` 30..54, permanent SMALL TOP RIGHT `Anime Moment Lab` text, **NO MP4 AUDIO STREAM** (`-an` everywhere; creator later adds chosen sound using YouTube Shorts picker), and native 1080×1080 `PREMIUM_SDR_BOLD` original-episode VIDEO crop/CAS018. No new endpoint or control action added. Prior first demo Gojo/Utahime r1/r2 had synthetic music and no brand and remain **immutable historical video files**, not current instruction. New V2 tests in `media-worker/app/test_meme_short_renderer.py` cover no baked music, brand, placement, cropping, safe source and no overwrite. **Do not claim tests passed/host deployed/actual video produced until guarded updater returns terminal SHA and local worker render + independent `review.metadata`/frame QA succeed.** Meme idea family `MEME-DISC-002`: established 2020–2023 Megumi “With This Treasure I Summon” disproportionate-overreaction to minor inconvenience; community evidence https://knowyourmeme.com/memes/with-this-treasure-i-summon ; on-disk source confirmed via `local-media.search` issue #5688 (JJK S02E17 original dub locally present). No source/community images copied, old recap/highlight pipeline untouched, no upload, no new channel created.

> **2026-10-21 SEPARATE EXPERIMENTAL ANIME MEME — NEW LOCAL VIDEO RENDERER (NOT YET DEPLOYED):** New allowlisted action `media.render-meme-repo-file` loads a safe committed JSON from `docs/short-production-runs/` and calls local media-worker `POST /api/v1/media/render-meme-short`. Unlike narrated `NARRATION_OVER_SOURCE` and audio-preserving `PLAY_SOURCE`, this separate route produces original-episode moving video, small persistent unspoken text, muted original dub and an in-house generated low-key music bed; native 1080×1080 full-bleed square, deterministic whole-film `PREMIUM_SDR_BOLD`, CAS018, source-verified cut points, output only to Windows-bind-mounted `generated/videos/meme-*.mp4`. Strict local source URL, unique no-overwrite basename, 5–9s total and 2–3 shots; no competitor source meme, TTS/WhisperX, YouTube actions, AML brand or old Recap/Highlight changes. Source: `media-worker/app/meme_short_renderer.py` and `media-worker/app/main.py`, control `control-agent/app.py`, tests `media-worker/app/test_meme_short_renderer.py` + `control-agent/test_meme_control.py`; [full original Gojo Utahime meme run](short-production-runs/2026-10-21-source86-first-original-anime-meme-local-pilot.md). **Deployment test outcome must be explicitly verified**; initial guarded updater #5641 rejected by `PlatformCapabilitiesDocumentationTests` because these two strings were missing in this index; this addition addresses that safety test without bypassing it. Status pending reattempt; no completed MP4 may be claimed until host HTTP200 and P06 receipt.

> **2026-10-21 NEW GENERIC ANIME HIGHLIGHT-ONLY ARCHIVE (CODE STAGED, MUST GUARDED DEPLOY + ACTUAL VERIFY):** To implement user's no-duplicate-final rule for all future Episode Highlights, new reusable `media-worker/app/episode_highlight_archive.py::archive_episode_highlights` now accepts a strictly validated exact source/season/episode, 1–12 contiguous 2-digit `highlightNumber` filenames, full expected SHA256 per previously rendered/reviewed file and unique `collectionRevision`. It preflights **all** originals and existing targets/manifests, uses hash-verified no-overwrite atomic same-volume copies, retains immutable `generated/videos/`, writes ONLY `generated/highlights/{Anime} - Season {SS} - Episode {EE}/highlight-series-manifest.json`, never `generated/final/`, `generated/recaps/` or YouTube. Route `POST /api/v1/media/episode-highlight/archive` in `media-worker/app/main.py`; allowlisted mutating `media.episode-highlight-archive` in `control-agent/app.py` accepts `args:{"repoFile":"docs/short-production-runs/<sha-verified-approved-manifest>.json","ref":"feature/engagement-bait-cross-episode-render"}` (idempotencyKey required) and validates exact manifest schema, no direct local paths. Worker regression `app.test_episode_highlight_archive` is now included in guarded updater tests and control-agent mapping tests. **Runtime NOT YET DEPLOYED/EXERCISED** while source88 E03 four AMV render jobs #5566–#5569 are ongoing; never use archive action until independent updater terminal confirms deployed source SHA and all MP4s have actual reviewed full hashes, P06 QA and user acceptance/valid release gate. Historical source87 dual-copy exporter remains immutable, not template.

> **2026-10-21 NEWEST OWNER-APPROVED SINGLE COLLECTION ROUTING — DO NOT COPY FUTURE RECAPS OR HIGHLIGHTS TO `generated/final/`:** For future episode-based Recaps the *sole user-facing release folder* is `generated/recaps/{Anime} - Season {SS} - Episode {EE}/`; for Highlights it is `generated/highlights/{Anime} - Season {SS} - Episode {EE}/`, with SHA manifests. Immutable render/review originals remain in `generated/videos/` and are NOT treated as a second release copy. Both are AMV-style retention-edited, preserving strong fights/impacts/reactions, native English-dub actor audio, meaningful fast–slow–fast pacing and no forced cut/zoom/pan quota; see [AMV contract](AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md). Older `media.final-short.promote` and special `media.final-short.promote-source87-episode2-highlights` both target `generated/final/` in their **historical, already-executed or unrelated** lanes; the source87 exact-five dual-destination success #5562/#5563 is *not* the template for new Highlights. Do not replay that export for new content, delete existing originals/finals, or reinterpret source-code presence as a new runtime automation. New episode-format archivers must choose the format-specific folder only, use existing `media_collection_relative_path`, verify source→collection SHA and QA, and never auto-publish. A library/runtime enhancement is only needed if new production discovers a missing allowlisted collection action; do not automatically route via obsolete `final` fallback.

> **2026-10-19 GOOGLE FLOW 2D HALLWAY SIX-IMAGE VIDEO POC PLAN (STILL NOT RENDERED):** New source `docs/short-production-runs/2026-10-19-flow-hallway-blink-poc-animation-script-v1.md` precisely maps generated ChatGPT reference stills from no-door → closed-eye blink → door-after state. Google Flow documented `Video → Frames` accepts start/last frames, first `cautious_figure_in_a_moody_hallway.png`, last `cyan_doorway_at_corridor_s_end.png`; intermediate `blinking_in_the_midnight_corridor.png` useful only as edit/2-take fallback. Veo 3.1 Lite 9:16 6s single clip, estimated 10 non-Ultra credits; timeline 0–1.8 empty hall, 1.8–2.1 blink, 2.1–2.3 instant cyan door, 2.3–4.2 still reaction, 4.2–6 small hand motion. Tight camera, no 3D / brows / mouth, no dialogue; full QA and fallback documented. **Source only, not an actual Google Flow action, upload or bill.** No local renderer code changed.

> **2026-10-19 FLOW G1 TWO MASTER IMAGES PRODUCED IN CHAT (NOT IN GOOGLE FLOW):** Original still `faceless_shadow_in_coral_hoodie.png` actor (exactly two tiny cream eyes, no eyebrow/mouth) and `cyan_door_in_a_midnight_corridor.png` empty layered corridor (cyan far door, amber lamps, flat geometric shadow). Both generated as conversational images, not deployed to Flow, GitHub, Windows local worker or encoded video. Next G2 ONE `HALLWAY_SCENE_MASTER_2D_01` combine locked character LEFT foreground plus unchanged corridor, followed by before/after matched blink stills and only then a short image-to-video pilot. Current full story not approved/locked. [Owner checkpoint](short-production-runs/2026-10-19-flow-fresh-hallway-2d-style-frame-g0-g1.md). Do not revert 3D style or assert video done.

> **2026-10-19 FRESH Google Flow G0/G1 IN PROGRESS — DOCUMENTED IMAGE PROMPT, NO ACTUAL GENERATION:** User replied "lets continue" after clean 2D style reset. A first original candidate (NOT approved story) is `Every Time He Blinked, Another Door Appeared`: adult-proportioned 2D round-black-head/ivory-eye figure in original coral hoodie; graphic apartment hallway layers, asymmetric amber/cyan light, anomalous extra door. Detailed ONE 9:16 Flow image prompt, strict no 3D/3D texture/copying benchmark rule, source/quality gate in `docs/short-production-runs/2026-10-19-flow-fresh-hallway-2d-style-frame-g0-g1.md`. No character-model sheets, 18-shot screenplay, Veo videos or old NOX/mirror continuation started; no Google account billing/tool access implied. Source baseline remains `docs/short-production-runs/2026-10-19-google-flow-clean-slate-cinematic-2d-baseline.md`.

> **2026-10-19 CROSS-FILM ORIGINAL 2D SHAPE VISUAL STANDARD + GOOGLE FLOW FRESH START (DOCS-ONLY):** [New authoritative clean-slate decision](docs/short-production-runs/2026-10-19-google-flow-clean-slate-cinematic-2d-baseline.md). User reconfirmed source `vidssave.com What if your IQ was 10x higher _ 720P(2).mp4` as *future baseline* of premium flat 2D actor shapes/cutouts with rich layered geometric sets, graphical ambient/rim/practical light, parallax, and expressive pose timing, **not any 3D model/CGI look**. New Flow creative production is UNSTARTED; the old Film01 mirror thriller's NOX model, assets, exact 18-shot/120s script, VO, old image and video prompts, and manifest are **archived reusable historical materials, not current production input**. Previous verified local PNGs/worker/source remain preserved. Next action: choose/confirm NEW concept and write only one new 2D master-still Flow prompt, review first actual frame, then scale scene and video stages. No new media generated, no credits spent, no publication. This newest decision supersedes older Film01-only source-of-truth entries below.

> **2026-10-19 FILM01 REFERENCE-ACCURATE 2D SHAPE ART LOCK SUPERSEDES PRIOR 3D IMAGE PROMPTS:** Uploaded **actual full 525.300s 1280x720 60fps** IQ What-If reference sampled across entire timeline 175 points every 3sec + motion 12×0.33sec at classroom, lab and mirror (7:51–7:55). User says EXACT visual direction is **crisp cinematic 2D character shapes** rather than 3D modeled actor. Original NOX identity will use dark simple round head, tiny ivory eye ovals and thin articulated limbs, flat colorful original coat silhouette with 1–3 cel shade planes. Rich spatial finish comes from vector/shape-based multi-layer environment, long geometric sun shadows, controllable parallax, glowing cyan/warm/cool compositing and refined edit/acting. Old `2026-10-19-film01-flow-detailed-image-prompts-batch01.md`, `2026-10-19-film01-google-flow-visual-model-bible-v1.md`, `2026-10-19-film01-google-flow-prompt-pack-v1.md` art language marked SUPERSEDED, not user-approved. Google Flow Pro selected for video but new 2D image models/plates not yet generated. Original film's 18 shots/120 sec/5 VO and no text remain valid. Authority: `docs/short-production-runs/2026-10-19-film01-2d-shape-reference-full-video-style-lock.md`; source renderer medium of uploaded third-party video is UNKNOWN, not proven SVG or 3D.

> **2026-10-19 ORIGINAL STICKMAN Film01 detailed FLOW IMAGE prompt batch 01:** User asked for detailed copy-paste *image-only* prompts one phase at a time. Source at `docs/short-production-runs/2026-10-19-film01-flow-detailed-image-prompts-batch01.md` describes exact 9:16 1-image Flow Nano Banana-style prompts for `HERO_MASTER_V3` (solo consistent unbranded H01/NOX), `ROOM_MASTER_V3` (unoccupied high fidelity bathroom, believable mirror, intact cup LEFT), and `COMPOSITION_MASTER_V3` (the identical NOX both outside left and sinister reflection behind right fogged glass), plus reference attachments/quality checks. No Flow image/clip requested or created by these docs. Next keyframe-image-only batch starts after user's review. Retains original existing 18x120s screenplay and JSON manifest.

> **2026-10-19 ORIGINAL FILM01 GOOGLE FLOW DESKTOP OPERATING GUIDE (USER ACTIONS, NOT AUTOMATION):** Click-by-click 9:16 Google Flow Pro scene creation/image upload/Cast Characters @NOX/Frames/Ingredients/Veo 3.1 Lite pilot/all 18 shot requests/Scenebuilder/download/audio polish now authored at `docs/short-production-runs/2026-10-19-film01-flow-desktop-step-by-step-v1.md`. Reuses 18-shot screenplay, visual model bible, prompt pack, 22-clip manifest. Current official Flow project settings support `Return silent videos`, and separate reusable `Characters` creation (1–2 single actor references); Gemini Omni vs Veo feature differences documented. Video still NOT created in user's Google Flow; no connected Flow programmatic actions, credits, or MP4 claimed. No change to Windows anime/local worker APIs or authorization. Google Flow official help https://support.google.com/flow/answer/16353334 and https://support.google.com/flow/answer/16935308.

> **2026-10-19 STICKMAN Film01 FLOW PREPRODUCTION (CONTENT ONLY, NOT FLOW RENDERED):** User reports Google One Pro with Flow Pro video and requests full production script/model/prompt package. Original 18-shot, 120s, five-VO screenplay `docs/short-production-runs/2026-10-19-film01-google-flow-screenplay-v1.md`; visually reusable H01/H01R original graphite-headed character and bathroom `docs/short-production-runs/2026-10-19-film01-google-flow-visual-model-bible-v1.md`; exact 18 shot-specific prompts plus image master prompts, 4-clip pilot, cost/QC/retry `docs/short-production-runs/2026-10-19-film01-google-flow-prompt-pack-v1.md`; machine JSON `stickman-renderer/films/mirror-took-my-life/flow-generation-plan-v1.json` and validation test `stickman-renderer/test/film01-flow-generation-plan.test.mjs`. 5 ChatGPT-generated reference illustrations exist as conversation assets (character v1, refined sheet, hero isolate, mirror master, clean bathroom), NOT copied into public GitHub or Windows or Flow. USER CHANGED artistic production from unsuccessful local SVG V1/V2 to Flow image-to-video; local worker remains future editing/mix/final verification when assets physically available. Flow account action currently unavailable, therefore NO Flow image or video job started, no consumption of credits, and production approval only after pilot. 18 editorial shots map to 22 expected Lite video generations baseline 220 credits (4 pilot ~40). No on-frame words/branding.

> **2026-10-19 PREMIUM FILM01 V2 LIVE WINDOWS SINGLE FRAME, TECH PASS ART FAIL:** Guarded deployed SHA `d36838793ccf14457972601245f9afd8e430f746` [#5144](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5144). Actual worker render [#5145](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5145), final original CPU-composited 1080x1920 `generated/images/stickman-film01-premium-reference-still-v2.png` 1858427 bytes/SHA `2b096845d73e15776fbdbc580864476a0894a1ff5e93c15d1ee7e15796eb0c9d`; editable `...v2.svg` 61908B/SHA `1dbed9ba176025de25318f0eeb3f602d9b295887bdb24f7b3c94f25d75798619`; separate `...v2-base.png` 1204469B/SHA `a76f0e96889c6ec520f2d3a9746ed63de4c7a2db0950f044bf8fcdd7b8062be2` and immutable manifest. Independent host byte/shas [#5146](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5146) and actual image preview [#5147](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5147) checked. **Technical POC succeeds; art is still flat relative to user's reference, P05 not approved; no MP4.** V2 code `render()` formerly returned status PRESENT due to dict unpacking; scoped correction now source staged, not yet separately deployed, returns RENDERED without changing existing immutable files. 8GB RAM/~4GB Docker insufficient for local strong diffusion model: provider connection/remote option needed before high-quality V3 still. [Owner evidence](short-production-runs/2026-10-19-premium-still-v2-material-composite-and-creator-research.md).

> **V2 premium still full exact media-worker/control index (2026-10-19):** `POST /api/v1/media/stickman-film01/premium-reference-still-v2/render`; `GET /api/v1/media/stickman-film01/premium-reference-still-v2/inspect`; `GET /api/v1/media/stickman-film01/premium-reference-still-v2/preview`. Supported no-args control actions: `media.stickman-film01.premium-reference-still-v2.render`, `media.stickman-film01.premium-reference-still-v2.inspect`, `media.stickman-film01.premium-reference-still-v2.preview`. Sidecar original base action `POST /api/v1/stickman/film01/premium-reference-still-v2/render`. All source-staged; Windows V2 rendering not yet proven. Full endpoints are documented explicitly for machine-enforced platform capability-index coverage.

> **2026-10-19 FILM01 PREMIUM STILL V2 SOURCE IMPLEMENTATION (not yet local-render-verified):** New versioned `stickman-renderer/films/mirror-took-my-life/premium-reference-still-v2.mjs` reuses editable V1 SVG actor rig with volumetric garment/material layers, and `media-worker/app/stickman_film01_premium_reference_still_v2.py` does reference-free original CPU Pillow/Numpy fabric texture, physical light pools, contact shadows, glow and deterministic PNG+SHA manifest. Exact Node sidecar POST `/api/v1/stickman/film01/premium-reference-still-v2/render`, worker POST `/api/v1/media/stickman-film01/premium-reference-still-v2/render`, GET `.../inspect`, GET `.../preview`. Strict empty-args control actions `media.stickman-film01.premium-reference-still-v2.render` (mutating), `...v2.inspect`, `...v2.preview`. Expected local only `generated/images/stickman-film01-premium-reference-still-v2.svg`, `...v2-base.png`, `...v2.png`, `...v2-manifest.json`; no new MP4, no art approval until actual V2 local preview. [V2 research and owner gate](short-production-runs/2026-10-19-premium-still-v2-material-composite-and-creator-research.md).

> **2026-10-19 LIVE VERIFIED FILM01 ONE-FRAME PREMIUM STILL (TECH PASS, ART FAIL; supersedes source-only entry):** Guarded deployment exact SHA `69794d4f391211dac17a0536ba37c9498c88afe2` healthy after corrected resvg tests, checked [#5105](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5105). One real Windows worker render [#5106](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5106) created `generated/images/stickman-film01-premium-reference-still-v1.png` (1080x1920, 858656 bytes, SHA `7776cf79c61f7e5162fca8ddf452ddb86797ca84857c989f65e42b971be186fb`) and companion `.svg` (50223 bytes, SHA `186226951dcd9708ac2b84295e13858b2dbf1c24534a6510f388c82bdc30d1bc`), independently actual host verified [#5107](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5107). Worker preview image [#5108](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5108) actual inspected. **Visual FAIL: still simplified cartoon, not user's premium reference; no video generation authorized until material/lighting redesign and new single-frame QA.** [Owner checkpoint](short-production-runs/2026-10-19-stickman-reference-worker-still-poc.md).

> **2026-10-19 PREMIUM MIRROR ONE-FRAME POC — SOURCE BUILT ONLY, NOT YET DEPLOYED/RENDERED:** Native vector sidecar source `stickman-renderer/films/mirror-took-my-life/premium-reference-still-v1.mjs`. Exact Node `POST /api/v1/stickman/film01/premium-reference-still-v1/render` and GET `/api/v1/stickman/film01/premium-reference-still-v1/inspect`, GET `/api/v1/stickman/film01/premium-reference-still-v1/preview`; media worker `POST /api/v1/media/stickman-film01/premium-reference-still-v1/render`, `GET /api/v1/media/stickman-film01/premium-reference-still-v1/inspect`, `GET /api/v1/media/stickman-film01/premium-reference-still-v1/preview`; control actions `media.stickman-film01.premium-reference-still-v1.render`, `media.stickman-film01.premium-reference-still-v1.inspect`, `media.stickman-film01.premium-reference-still-v1.preview`. One 1080x1920 original SVG-resvg PNG plus vector master under `generated/images/stickman-film01-premium-reference-still-v1.png`/`.svg`, NOT video, NOT art approval, NOT a Windows output until actual local control proof. [Owner documentation](short-production-runs/2026-10-19-stickman-reference-worker-still-poc.md).

> **2026-10-19 PREMIUM SVG FILM01 LOCAL VIDEO ACTUALLY VERIFIED (supersedes staged entry below):** Deployment ce361301593a8e0cf72cb77bf163bbf2013191d0 healthy after 185/185 Spring test gate, control #5082. Native Windows review MP4 generated #5083 under `generated/videos/stickman-film01-premium-mirror-motion-v1.mp4`: 4.0 sec/1080x1920/24 FPS H264 silent, 393920 bytes, SHA256 `0b90cfa3fe45d7ded9ce25a08ca5c950e98257524ad7b1847a65b83a3113806a`. Independent `review.metadata` #5084 and source-video frame #5085 confirmed actual Windows bytes and reflection action. **User playback feedback PENDING; full 120s film NOT rendered; premium image quality NOT approved.** [Full evidence](short-production-runs/2026-10-19-premium-actual-local-video-evidence.md).

Premium preview and render exact route index: `POST /api/v1/media/stickman-film01/premium-v1/render`; `GET /api/v1/media/stickman-film01/premium-v1/preview`.
> **2026-10-19 PREMIUM SVG FILM01 WINDOWS SAMPLE DELIVERY (SOURCE ONLY UNTIL VERIFIED):** Unmerged PR #5069 premium 2.5D original SVG renderer now has a constrained four-second native 1080x1920 @24fps pipeline: Node /api/v1/stickman/film01/premium-v1/{render-frames,inspect,preview}, local worker POST /api/v1/media/stickman-film01/premium-v1/render, GET /preview, and fixed control actions `media.stickman-film01.premium-v1.render` (empty args only), `media.stickman-film01.premium-v1.preview` (read-only). Target immutable local host `generated/videos/stickman-film01-premium-mirror-motion-v1.mp4`. Frame source `stickman-renderer/films/mirror-took-my-life/premium-puppet-v1.mjs`, 96 original SVG frames, silent H264, no text, productionReady=false, no two-minute film. **Never claim deployed, encoded or Windows-available until control-agent guarded deployment and real on-host review.metadata/readback succeed**. User has explicitly requested local playback review before proceeding to longer film. Owning status: [premium motion POC worklog](short-production-runs/2026-10-19-premium-svg-poc-worklog.md). No YouTube/paid GPU.

> **2026-10-19 ORIGINAL STICKMAN PREMIUM 2.5D FILM ART GATE — NOT AN IMPLEMENTED CAPABILITY:** Actual user-uploaded 525.3s H264/AAC 1280x720 60fps IQ “What-if” animation visual sample study exposes **major premium artwork gap**: existing @resvg clean 8sec mirror actor supports flat heads/torso, independent blinks/reach, but NOT professional layered material/face/cloth/lighting/ambient environment/purposeful hand acting. An unfinished/unmerged feature/stickman-film01-cinematic-shot-engine-20261019 branch has a proposed all-18-shot scene engine and resumable chunks, but it is **not deployed**, and its flat geometry fails the updated director's quality target; DO NOT call four-second/eight-second demos or staged code premium 120sec production. We have basic original asset registry, resvg vector render, FFmpeg and local Kokoro but need original 2.5D actor/costume/material/lit background and visual preflight before expensive 2880 frames. No verified original SVG/3D source file from competitor; generic 2.5D vector inference only. Do not copy uploaded user reference art/audio, no onscreen text. [Exact sample evidence & art-first roadmap](short-production-runs/2026-10-19-user-uploaded-iq-what-if-premium-vector-reference-audit.md). This is a DOCUMENTATION change only.

> **2026-10-19 ORIGINAL STICKMAN FILM01 LIVE PHASE2 MIRROR-ACTING RENDER (SUPERSEDES SOURCE-STAGED STATUS BELOW):** Live deployed exact SHA `323ba029ad98cf127b335ba0cb12e83ed6ded578` after guarded checks 185/185 Spring PASS. New fixed 8sec original true resvg articulated actor/mirror benchmark is operational; `media.stickman-film01.mirror-acting-v1.render`→`POST /api/v1/media/stickman-film01/mirror-acting-v1/render`, `media.stickman-film01.mirror-acting-v1.preview`→`GET /api/v1/media/stickman-film01/mirror-acting-v1/preview` read-only; Node inner sidecar fixed render/inspect/preview. Actual host `generated/videos/stickman-film01-mirror-acting-benchmark-v1.mp4` 8s, native1080x1920 24fps H.264, silent, whole SHA256 `1a19a7f5814ef8f7996bc15a4d8d086d5657287c1bf535266627112dd5341fda`, 699215 bytes; [render #5058](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5058), [independent metadata #5059](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5059), actual frames #5060–5062. Editable original SVG `generated/images/stickman-film01-mirror-acting-still-v1.svg` SHA 3715819f5a2f786df8fef18ee375bb38b35d814fc5a9117a8a353731ea8e516a, PNG SHA 2e192e8590226c67d07bc12ab39a943161b4fb46fcad4aa41979a417ffc0fcfa. **AVAILABLE now:** bounded 8sec mirror blink/pose actor preview. **NOT AVAILABLE:** full 120sec multi-shot SVG film engine, rich acting/mirror-swap, original voice/foley/music track integration, complete AV quality release gate. Output explicitly productionReady=false, fullFilmRendered=false. Director critical QA notes friendly faces/horizontal reflection line/static camera: [actual owner run](short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md). No external paid calls or YouTube writes.

> **2026-10-19 ORIGINAL STICKMAN FILM01 PHASE2 REAL SVG ACTING BENCHMARK (SOURCE STAGED, NOT DEPLOYED/RENDERED):** New fixed true-vector 8s/192frames 1080×1920 @24fps scene `stickman-renderer/films/mirror-took-my-life/acting-benchmark-v1.mjs` uses existing @resvg; SAME original actor anatomy for hero and reflected self; independently timed actor blinks, gaze/eyebrows, mirrored hand reaches, static planted feet, actual mirror clip/glow, ambient lamp and liquid-glass ripples. No screen words, embedded raster, external footage, or paid models. Node sidecar `POST /api/v1/stickman/film01/mirror-acting-v1/render-frames`, `GET /api/v1/stickman/film01/mirror-acting-v1/inspect`, `GET /api/v1/stickman/film01/mirror-acting-v1/preview`. Media worker fixed `POST /api/v1/media/stickman-film01/mirror-acting-v1/render` and read-only `GET /api/v1/media/stickman-film01/mirror-acting-v1/preview`. Control actions `media.stickman-film01.mirror-acting-v1.render` (mutating, empty args/idempotency) and `media.stickman-film01.mirror-acting-v1.preview` (read-only, empty args). Target Windows `generated/videos/stickman-film01-mirror-acting-benchmark-v1.mp4`, `generated/images/stickman-film01-mirror-acting-still-v1.svg`/PNG and frame folder; all immutable. **This is an INTERNAL SILENT 8s motion-quality test and NOT the user's FIRST COMPLETE 120s film.** No Windows MP4, preview, test or deployment has been verified yet in this source-only state. [Owning film ledger](short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md).

## 2026-10-19 P03 bounded public original-dub subtitle ZIP inspection (source87)

- Control action `local-media.subdl-cc-package-inspect` is strictly **read-only evidence discovery**, added in control-agent/subdl_caption_probe.py, called with `releaseId` numeric-id-pair, `seasonNumber` int, `episodeNumber` int, `maxChars` 1000–100000. It fetches ONLY https://dl.subdl.com/subtitle/{numeric-pair} using HTTPS and restricted redirects; <=8MiB compressed ZIP, bounded entry count, maximum single caption byte size/decompression ratio; in-memory inspection only, no filesystem extraction, no user media/proxy/transcript/index/clock changes. It returns the single uniquely matching episode subtitle entry text and SHA-256/candidate filenames or a not-uniquely-matched status, and never silently approves original-dub spoken wording.
- Source87 public potential CC pack https://subdl.com/s/info/wD0izYvVfk/jujutsu-kaisen, archive releaseId=3723545-8644817, seasonNumber=2, episodeNumber=2. Uploader labels it CR English Dub SDH CC; until returned file and exact original dubbed waveform/wording are checked it is a third-party listing, NOT verified source87 actor caption truth.
- Isolated tests control-agent/test_subdl_caption_probe.py cover parsing, episode-specific matching, untrusted paths/redirects/size limitations and non-ZIP error; app control dispatcher and Dockerfile wired. Uses local guarded updater; a new GitHub Action run is neither needed nor authorized.
- First updater #5025 FAIL-CLOSED at PlatformCapabilitiesDocumentationTests because this capability action was not yet indexed. This paragraph corrects the exact documentation-contract test defect before retry; old running deployed stack remains intact. Full repo/host verification must still be observed, not inferred from a commit.

> **2026-10-19 PREPRODUCTION-ONLY ORIGINAL THRILLER PLAN (SOURCE ADDED, NO NEW RUNTIME CAPABILITY):** User LOCKED original psychological WHAT-IF MINI-THRILLERS. A director-authored 120sec/24fps/2880-frame, 18-shot original mirror-trap P04 plan exists at stickman-renderer/films/mirror-took-my-life/film-plan-v1.json; film-plan-validator.mjs and Node tests enforce no in-image text, contiguous scene clocks, stable two-actor original vector intent and explicit NOT_RENDERED. Node sidecar Dockerfile now COPYs films/ for future test/build, but **these commits have NOT been deployed and native Node tests not yet executed**. An isolated JavaScript-code invocation of the fetched validator passed 1 valid case and rejected 8/8 mutation cases. Existing `media.stickman-svg-motion-v1.render` remains **fixed 4sec silent** and cannot render this 120sec film. No new control action or HTTP endpoint exists; story-scene rendering and audio remain pending. [Owning run, exact blockers and next work](short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md). Preserve users' existing Windows videos and unrelated anime lanes.

> **2026-10-18 ORIGINAL STICKMAN DIRECTOR / APPROXIMATELY TWO-MINUTE FILM — HONEST CAPABILITY AUDIT, DOCUMENTATION ONLY:** User approves the clean TRUE-SVG look, delegates story/art/storyboard/camera/acting/audio/edit/pacing decisions to ChatGPT, wants NO onscreen text, and expects the FIRST complete user-visible film render to be good after our own internal quality checks. Niche is NOT chosen, original two-minute film NOT rendered. Already operational: CPU stickman-renderer true resvg 96-frame 4sec no-audio demo (`stickman-renderer/svg-motion-v1.mjs`), local Node+Remotion Still, media-worker FFmpeg, Kokoro/TTS engine, local mastering, fixed control-agent action `media.stickman-svg-motion-v1.render` -> `POST /api/v1/media/stickman-svg-motion-v1/render`, read-only `media.stickman-svg-motion-v1.preview` -> `GET /api/v1/media/stickman-svg-motion-v1/preview`, Windows update and `review.metadata`/`review.frames`/`review.loudness` tools. NOT YET operational: general 120sec original animated story/scene engine, grounded body/prop IK/contact, camera-aware shot timeline, SVG-to-Kokoro film mix/mastering integration, narrative QA through real full audiovisual playback. No existing four-second action accepts a custom film plan. After niche decision, choose portrait or landscape as DIRECTOR, implement only needed reusable parts and quality test BEFORE first full user-facing version. No new control routes, deploy, job, paid GPU, media or YouTube writes in this documentation change. [Full source-checked capability matrix and locked creative authority](STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md).

> **2026-10-18 LIVE VERIFIED TEXT-FREE TRUE-SVG MOTION (supersedes STAGED text below):** [fixed worker render #5010](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5010) actually produced Windows `generated/videos/stickman-svg-vector-chase-v1.mp4`, native resvg vectors→96 frames→FFmpeg, 1080x1920, 24 FPS, 4.0sec, 764761 bytes, whole SHA256 `69c6e2e49cd09c7e9e704fe3b2b8cae05028be175241cf04dc6dcfff239e4585`; true editable `generated/images/stickman-svg-hero-motion-v1.svg` SHA256 `c44e450a795fc9ddc002488fb6cc76e9f8febefb6f8159d2737c9c40fddd8a17` and PNG preview SHA256 `4d6feb865058959cbf68158f13fdabece42f7b5ff9172bce8ea485464d219c45`. Independent actual video metadata #5011 and frame reviews #5012–5015 PASS for existence, sharp vector paths, consistent faces, actual pose changes and **ZERO on-screen text**; sound intentionally absent, production-art quality still unaccepted. Guarded updater first failed 184/185 missing exact GET-doc token, fixed; second updater #5009 verified deployed `61830503d91c13beb5f0a075f2e8c874fb77cf8a`, 185/185 PASS. Actions `media.stickman-svg-motion-v1.render` (POST `POST /api/v1/media/stickman-svg-motion-v1/render`) and read-only `media.stickman-svg-motion-v1.preview` (`GET /api/v1/media/stickman-svg-motion-v1/preview`). [Full durable run](short-production-runs/2026-10-18-stickman-true-svg-motion-sample-v1.md).

> **2026-10-18 SVG MOTION DOC-INDEX REGRESSION FIX:** Full exact control-and-worker route names for enforced Spring capability audit: `media.stickman-svg-motion-v1.render`, `media.stickman-svg-motion-v1.preview`, `POST /api/v1/media/stickman-svg-motion-v1/render`, `GET /api/v1/media/stickman-svg-motion-v1/preview`. The last GET route was previously described only as 'GET preview', causing the 2026-10-18 guarded Windows updater to correctly fail 184/185 Spring tests before any deployment. This line removes the documentation-index failure without weakening tests or changing media/video behavior. Host SVG/MP4 remain NOT YET RENDERED until new guarded updater and independent physical QA.

> **2026-10-18 FIRST TRUE SVG MOTION VIDEO (CODE STAGED, HOST OUTPUT NOT YET VERIFIED):** No more Pillow/paintbrush drawing and NO on-screen text, captions, titles or graphics. Existing CPU `stickman-renderer` sidecar now creates 96 ORIGINAL live SVG poses via deterministic joint transforms at 24fps, native 1080x1920 `@resvg/resvg-js` rasters and a true `generated/images/stickman-svg-hero-motion-v1.svg` source (matching PNG). Fixed internal `POST /api/v1/stickman/svg-motion-v1/render-frames` / GET inspect/preview; media worker `POST /api/v1/media/stickman-svg-motion-v1/render` / GET preview; GitHub control `media.stickman-svg-motion-v1.render` requires empty args+idempotency, `media.stickman-svg-motion-v1.preview` read-only. Existing FFmpeg outputs new `generated/videos/stickman-svg-vector-chase-v1.mp4` silent H.264 4secs 24fps. No asset pack, paid GPU, YouTube or source-video operations. Local deployment/real SHA and visual review PENDING. [Evidence and intended gates](short-production-runs/2026-10-18-stickman-true-svg-motion-sample-v1.md).

> **2026-10-18 LIVE VERIFIED STICKMAN MOTION TEST (supersedes prior STAGED line below):** Fixed no-args GitHub action media.stickman-motion-test-v1.render is deployed at fb342db0af896867b5084c4a0f307bf504b71d0a; actual worker #4988 HTTP200 RENDERED Windows-generated generated/videos/stickman-zombie-chase-local-motion-v1.mp4, 6.0s, 1080x1920/24fps, H.264+AAC, 1230762 bytes, SHA256 6a7ebb81d7d5c0f54b0283bb7a17c3e26dd5b2ad55c4c37a510f682b8e174fe7; independent file hash/frame/video/audio QA #4989–#4993. Three moving-stickman frame samples verified; original foley is weak (-33.59 LUFS); not a publication master. See [full Windows live evidence](short-production-runs/2026-10-18-stickman-six-second-motion-poc-v1.md). User review pending, no extra asset pack.

> **2026-10-18 STICKMAN SIX-SECOND MOTION-ONLY BENCHMARK (EXPERIMENT — source staged, host render not yet verified):** Fixed, empty-body GitHub control action `media.stickman-motion-test-v1.render` (idempotencyKey required) → media-worker `POST /api/v1/media/stickman-motion-test-v1/render` → immutable Windows `generated/videos/stickman-zombie-chase-local-motion-v1.mp4`. Worker code `media-worker/app/stickman_motion_benchmark.py` reuses deterministic articulated character drawing; 6 seconds at 24fps, 1080x1920 H.264/AAC original synthetic Foley, no TTS/GPU, no user scripts/paths, no YouTube writes, no asset-pack generation or art-quality approval. **Distinct from verified chat-local 6s MP4; neither host deployment nor host rendered SHA is yet claimed.** [Run/evidence and verification gate](short-production-runs/2026-10-18-stickman-six-second-motion-poc-v1.md).

> **2026-10-18 STICKMAN COMIC TEXT LAYOUT R3 (SOURCE STAGED):** Real R2 Windows PNG and text visibility validated #4948–#4953; remaining `THROW!` glyph overflow of comic burst fixed in shared `stickman-renderer/library/hero-preview.mjs::comicBurstFontSize`, with a new rendered-pixel glyph bounds regression test. Existing no-option routes `POST /api/v1/media/stickman-hero-art/render`, `GET /api/v1/media/stickman-hero-art/inspect`, `GET /api/v1/media/stickman-hero-art/preview-run`, `GET /api/v1/media/stickman-hero-art/preview-throw`, `GET /api/v1/media/stickman-hero-art/preview-bus`, `GET /api/v1/media/stickman-hero-art/preview-sheet` now strictly target NEW `-v0-2-r3.png` files when deployed. All previous V0.2/R2 PNG files and the approved original RUN! reference remain immutable. R3 **not yet live verified**, hero remains DRAFT; zombie rig identity is separate future art work. [Source run](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md).

> **2026-10-18 STICKMAN HERO STATIC R2 TYPOGRAPHY QA (SOURCE PATCH STAGED):** The existing fixed, allowlisted `media.stickman-hero-art.render` and `media.stickman-hero-art.preview-{run,throw,bus,sheet}` actions now target new immutable `-v0-2-r2.png` outputs (original `-v0-2.png` and approved RUN still preserved). The first live V0.2 renders were hash/dimension verified (#4919/4920) but **lacked ALL comic text** in independently inspected images (#4921–4924); art and temporary zombies were also below illustrated reference quality. New renderer module `stickman-renderer/art-fonts.mjs` explicitly loads free local system DejaVu font and requires visible black `RUN!` glyph pixels, preventing silent blank text. No remote font or paid model. **Do not say r2 rendered or accepted before separate live QA.** [Canonical run](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md).

> **2026-10-18 NEW DRAFT REUSABLE HERO SVG POSE REVIEW (STAGED, NOT ACCEPTED):** Local original-parts art renderer fixed route `POST /api/v1/media/stickman-hero-art/render` / action `media.stickman-hero-art.render`; exact read-only routes/actions `GET /api/v1/media/stickman-hero-art/inspect` = `media.stickman-hero-art.inspect`, `GET /api/v1/media/stickman-hero-art/preview-run` = `media.stickman-hero-art.preview-run`, `GET /api/v1/media/stickman-hero-art/preview-throw` = `media.stickman-hero-art.preview-throw`, `GET /api/v1/media/stickman-hero-art/preview-bus` = `media.stickman-hero-art.preview-bus`, `GET /api/v1/media/stickman-hero-art/preview-sheet` = `media.stickman-hero-art.preview-sheet`. Four fixed host-mounted static image outputs (2× story genres; both 1080x1920 and 1920x1080) use `stickman-renderer/library/hero-preview.mjs` and separately editable hand-authored SVG body/face parts `character.neutral-stick-hero@0.2.0`. All artwork **DRAFT_REVIEW_ONLY**, `poseRigComplete=false`, not user-approved, no video/AI/GPU/YouTube or anime changes. Evidence and precise filenames in [draft pose run](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md). Live deployment/visual score PENDING.

> **2026-10-18 SOURCE86/FUTURE JJK RECAP COLLECTION — STAGED NOT DEPLOYED:** `media.episode-recap-archive` is a new **mutating but analytics-independent** control action accepting ONLY an allowlisted `docs/short-production-runs/*.json` repository manifest (`args.repoFile`). It maps to `POST /api/v1/media/episode-recap/archive` in `media-worker/app/main.py` and invokes `media-worker/app/episode_recap_archive.py::archive_episode_recap`. Required JSON shape is `{"animeTitle":"JJK","season":2,"episode":1,"sourceContentId":86,"seriesRevision":"jjk-s02e01-hidden-inventory-recap-r1","files":[{"partNumber":1,"fileName":"source86-jjk-s02e01-recap-part1-....mp4","expectedSha256":"<64 lowercase sha hex>"},...]}` with exact 2–12 contiguous parts. It verifies source, episode, part identity and SHA256 of each **already-rendered and reviewer-accepted** MP4 and copies byte-identically to `generated/recaps/JJK - Season 02 - Episode 01/`; originals in `generated/videos/` remain. Immutable manifest/filenames, atomic same-volume staging, fail-closed overwrite/symlink/path restrictions; no TTS, FFmpeg, transcription, YouTube analytics, upload, schedule or publication. Future highlights have the corresponding human-readable `generated/highlights/JJK - Season 02 - Episode 01/` folder. This endpoint is **NOT a substitute** for current missing S02E01 P03 verification, V41 recap registration, actual renders, or P06 review; it will only be used after all those conditions and SHA readbacks. Source staged tests `media-worker/app/test_episode_recap_archive.py`, `control-agent/test_app.py`, and local updater test gate. Do not call it until deployed, final MP4s exist and independent hashes are confirmed.

> **2026-10-18 NEW STICKMAN REFERENCE SVG SIDE-CAR LIVE VERIFIED (STATIC PNG ONLY):** local deployed commit `c7f00ce92e76de30e46d3ce0bbe605c1f40fffc3`, guarded Windows updater #4822 reported Spring 185/185, standalone SVG Node tests pass and healthy `content-platform-stickman-renderer`. Fixed sidecar via media/control returned real local file [#4826](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4826), exact `generated/images/stickman-run-reference-svg-benchmark-v1.png` 1080×1920, **101220 bytes**, SHA256 `4b0207e3d772e308129d0e573ca211dcb8e10bf83ca68e9238228fe8873e1a70`, independent same-file metadata #4828, image preview #4829. It renders vector-traced approved artwork with resvg, Remotion `Still` is ready but no articulated actors exist yet. Static art 8.0/10 **provisional sampled** (270×480); **user approval and future animation rig PENDING**. Exact control action `media.stickman-run-reference.render` and read-only `media.stickman-run-reference.inspect`, `media.stickman-run-reference.preview`; routes `POST /api/v1/media/stickman-run-reference/render`, `GET /api/v1/media/stickman-run-reference/inspect`, `GET /api/v1/media/stickman-run-reference/preview`. No video, paid GPU, YouTube or anime work. [Full proof](short-production-runs/2026-10-18-stickman-run-svg-remotion-static-benchmark.md).

> **2026-10-18 COMPLETE SVG STILL WORKER ROUTE INDEX (Spring documentation gate):** `POST /api/v1/media/stickman-run-reference/render` renders exactly one 1080×1920 static PNG on the new local SVG sidecar; `GET /api/v1/media/stickman-run-reference/inspect` reads the fixed local output name/SHA/dimensions; `GET /api/v1/media/stickman-run-reference/preview` returns a bounded image preview. Control-agent counterparts: `media.stickman-run-reference.render`, `media.stickman-run-reference.inspect`, `media.stickman-run-reference.preview`. No arbitrary URLs, paths, prompts, scripts or publishing. These three routes are recorded using exact method/path pairs so `PlatformCapabilitiesDocumentationTests` can verify them.

> **2026-10-18 FIXED FREE STICKMAN SVG STILL BENCHMARK — CODE STAGED (NOT YET DEPLOYED):** Separate Node Docker service `stickman-renderer` exposes only internal `POST /api/v1/stickman/render-run-still`, `GET /api/v1/stickman/run-still-inspect`, `GET /api/v1/stickman/run-still-preview`. No caller-supplied scripts/paths/prompts, no exposed host port. Media worker proxies only these fixed endpoints as `/api/v1/media/stickman-run-reference/{render|inspect|preview}`; control-agent allowlist `media.stickman-run-reference.render` (mutating/idempotency key) + read-only `media.stickman-run-reference.inspect` and `media.stickman-run-reference.preview`. Output fixed `generated/images/stickman-run-reference-svg-benchmark-v1.png`, 1080×1920 host mount. SVG artwork is vector-traced from the user-approved original AI reference, static raster through MPL-2.0 resvg, same SVG used in Remotion future `Still`. **DO NOT CLAIM AUTOMATED ACTOR RIGGING, AI RENDER GENERATION, APPROVED QUALITY OR WINDOWS DELIVERY UNTIL USER/QA ACCEPTS THE LIVE PNG**. Independent anime pipeline unaffected; no paid GPU, YouTube or media-worker video mutation. Canonical [P06 run](short-production-runs/2026-10-18-stickman-run-svg-remotion-static-benchmark.md).

## 2026-10-18 LIVE ASR subprocess -9 diagnostic capability (SOURCE86)

- `review.asr-runtime-diagnostics` — **read-only no-argument GitHub control action** mapped by `control-agent/app.py` to worker `GET /api/v1/media/review/asr-runtime-diagnostics` (router in `media-worker/app/review_artifacts.py`). Does NOT import Torch/WhisperX, start jobs, accept paths, read media, modify files, launch a paid GPU, or make YouTube writes.
- Implements `media-worker/app/asr_resource_diagnostics.py::audio_asr_runtime_diagnostics`: reports bounded numeric Linux cgroup memory usage, limit, peak, oom and oom_kill counters plus `/proc/meminfo MemAvailable` and non-secret requested WhisperX device/model/compute settings. Counters belong to the **entire container**, not definitively to a particular task; OOM-cause attribution must be correlated with previous and subsequent state rather than assumed.
- Current source86 6-sec independently isolated local `large-v3` reviewer control [#4797](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4797) **FAILED HTTP503**, precise `ASR_CHILD_NO_RESULT`, `childReturnCode=-9` (OS-killed child). Both larger tests failed HTTP500 before safe error classification existed; no independent review artifact persisted. Healthy actual cached proxy verified by #4788. **Never repeat large-v3 until memory/resource cause checked**.
- New read-only diagnostic includes tests `media-worker/app/test_asr_resource_diagnostics.py` + control-agent tests; guarded updater #4798 initially FAILED closed in Spring documentation index test because this exact control-action label was missing from PLATFORM_CAPABILITIES. This entry rectifies the documentation issue; *redeploy/tests and live runtime output still required before claiming diagnostic was executed*.
- P03 `getReady` full-episode transcript quality gate for V41 recap remains mandatory. A child SIGKILL diagnostic does NOT authorize fabricating review passes, marking 2288 words verified, or bypassing gate.

> **2026-10-18 STICKMAN EXPRESSIVE V4 — STAGED AND NOT YET ACCEPTED:** `media.stickman-comic-v4.render` is a fixed no-input local control mutation to `POST /api/v1/media/stickman-comic-v4/render` and immutable Windows-host-mapped `generated/videos/stickman-zombie-whiteboard-expressive-comic-v4.mp4`. New `media-worker/app/stickman_comic_v4.py` reuses V3's nine original articulated-motion scenes, Kokoro am_michael, exact-caption partition, original SFX and within-render 2-pass audio, but critically enlarges human and zombie heads, eyes and mouths, thickens limbs, draws mitten hands/inky feet, torn-zombie garments/claws and increases character scale throughout. V3 technical PASS but sampled user-approved comic likeness visually FAIL; never call V3 accepted. New worker/control tests exist; V4 guarded local deployment/render/independent QA PENDING, no anime/YouTube/paid GPU mutation. [P06 active run](short-production-runs/2026-10-18-stickman-whiteboard-expressive-v4.md).

> **2026-10-18 STICKMAN WHITEBOARD COMIC V3 — STAGED / DEPLOYMENT AND REVIEW PENDING:** User rejected prior dark-background, cyan-line zombie V1/V2 as poor visual style despite technical media success and approved the illustrative white-background/black expressive-stickman reference frames. New fixed no-argument action `media.stickman-comic-v3.render` (control mutation with idempotency key) maps to worker `POST /api/v1/media/stickman-comic-v3/render`; fixed immutable deliverable `generated/videos/stickman-zombie-whiteboard-comic-action-v3.mp4`. Code `media-worker/app/stickman_comic_v3.py` uses 9 original action beats, continuously interpolated articulated limbs/actor world motion, expressive eyes/mouth, phone physical trajectory, barrier climb, hard 2D comic shot transitions; Kokoro `am_michael` without fallback; actual measured scene voice lengths and exact phrase-partition captions, worker's existing two-pass FFmpeg audio mastering within the SAME render, no dark backgrounds/paid GPUs/third-party assets/YouTube writes. New isolated code and tests are **staged only**, not yet deployed or renderer-accepted. Runtime media proof requires live SHA+control render+independent metadata/loudness+visual frame review. [Current P06 run](short-production-runs/2026-10-18-stickman-whiteboard-comic-action-v3.md).

> **2026-10-18 ZOMBIE V2 AUDIO MASTERING — DEPLOYED AND INDEPENDENTLY VERIFIED:** Live V1 Kokoro zombie render #4703 and independently matching SHA #4704 are successful, but loudness QA #4705 found -27.91 LUFS. Existing read-only two-pass mastering-preview #4708 achieved -16.81 LUFS / -4.89 dBTP with video stream copy; transient output was NOT user-delivered. New **fixed no-argument** `media.stickman-zombie-v2.master-audio` → `POST /api/v1/media/stickman-zombie-v2/master-audio` reuses the same native `remaster_video_audio_two_pass` from worker `main.py`, requires source V1 SHA-256 `be7c3c8cbc81d18b35ec8251ffac4583a5ac6578cd741d8f0bbdf4e19d9298d8`, saves separate immutable `generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4`; V1 H264 frames copied, only audio remastered, must verify target loudness -18.5…-14 LUFS and peak <= -1.2 dBTP before atomic publish. **LIVE VERIFIED:** deployed SHA `82a0a97d3b2e77afbd0c41a5a1dc9217b4c746be` (#4717), local master HTTP200 (#4718), independent file and hash (#4719) and loudness (#4720) PASS: 31.3 seconds, 1080×1920, 24fps, 4,276,888 bytes, full SHA `ddc58b2249e335430c657a5fde25b7e388499fd5fef40558c9a087653d859742`, -16.81 LUFS, peak -4.89 dBTP. Screenshot-like visual check #4721 confirms closing scene. No path/script/API/YouTube parameters, no anime/GPU work. Canonical [zombie run](short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md).

> **2026-10-18 ZOMBIE SURVIVAL STICKMAN V1 — CODE STAGED, NOT VERIFIED ON WINDOWS YET:** Fixed no-argument `media.stickman-zombie-v1.render` (idempotency key required; no script/path/URL/YouTube fields) maps to worker `POST /api/v1/media/stickman-zombie-v1/render` and fixed immutable `generated/videos/stickman-zombie-survival-kokoro-cinematic-v1.mp4`. The new `media-worker/app/stickman_zombie.py` uses explicitly instantiated real Kokoro (voice am_michael, English, speed 1.12), nine measured spoken scenes with exact matching on-screen captions, layered rainy city, animated stickman/zombies, running/climbing, phone decoy/car alarm, and suspense twist. Local CPU/FFmpeg; no paid GPU, no anime workflow modifications or automatic YouTube upload. Deployment/actual local render/independent hash MUST be recorded before stating user delivery complete. Canonical current run: [short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md](short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md).

> **2026-10-18 STICKMAN V0 LOCAL DELIVERY CAPABILITY — DEPLOYED and independently verified:** New bounded `media.stickman-v0.render` control action (mutating, idempotency key required, **args exactly `{}`**) forwards `POST /api/v1/media/stickman-v0/render` to the media worker. It renders a fixed original six-scene vertical stickman *Two-Minute Rule* preview using locally installed eSpeak, Pillow/NumPy and FFmpeg, saving one immutable artifact as `MEDIA_ROOT/videos/stickman-two-minute-rule-vertical-worker-v1.mp4`, which should map to the user's Windows `generated/videos/` bind mount. Response includes actual filePath, durationSeconds, width, height, fps, sizeBytes and SHA256. File re-runs validate/reuse the existing output rather than silently overwrite. This is an **experimental preview only**; no caller script/path/URL can be supplied, no paid GPU and no YouTube write or Anime Pipeline mutation. **LIVE PASS:** deployed SHA `3d4738b925c4a82ee4dd16c0074dfc6036b91a2b` (#4688); HTTP200 local render (#4689) and independent worker `review.metadata` (#4690) both confirm `generated/videos/stickman-two-minute-rule-vertical-worker-v1.mp4`, 1080×1920, 24fps, 30.075011sec, size 1,244,832 bytes, full SHA256 `0ab4bb70533b929da8bf92dd0036bce7f0647f6ff1e7c269aec2d4ee7621a2e2`. Sandbox earlier v0 is not the same bytes. Future scripts/long-form remain unimplemented. Canonical roadmap: [STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md](STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md).

## 2026-10-20 source87 owner-accepted five-Highlight final export — DEPLOYED, 5/5 SHA-VERIFIED

- Control action `media.final-short.promote-source87-episode2-highlights` (mutating, idempotencyKey required, `args:{}` only) maps to media worker `POST /api/v1/media/final-short/promote-source87-episode2-highlights`. It is a pinned batch *direct-render* promotion, not a DB media job promotion. No arbitrary source paths, media re-encode, or YouTube writes.
- `media-worker/app/episode2_highlights_final.py` fixes exactly five source87 filenames, full SHA256 hashes/byte sizes and GitHub render/metadata provenance. Owner specifically approved their look and requested `generated/final`. Existing read-only P06 verified square video/audio metadata, uninterrupted AAC packet chronology, and loudness around -14 LUFS; a full uninterrupted AV viewing/Content ID approval is **not** claimed.
- Byte-verified original MP4s are retained in `generated/videos/`; verified copies are written to both flat `generated/final/<reviewed-name>.mp4` and required human-friendly `generated/highlights/JJK - Season 02 - Episode 02/<reviewed-name>.mp4`, each with manifests. Full source/copy SHA, no conflicting overwrite, no symlinks and idempotent identical retries are enforced.
- **Live success:** guarded updater #5553, independent postdeploy #5561 confirms SHA `a0f64e64480c3e8d30c748139a8567a7c47ab8eb` with local tests and healthy stack. Export #5562 HTTP200 copied all five owner-approved Highlights into `generated/final/` and `generated/highlights/JJK - Season 02 - Episode 02/`, preserving original source bytes; independent second actual-worker readback #5563 HTTP200 reports all five `alreadyPresentFinal` and `alreadyPresentCollection` true, verifies all fifteen matching full hashes and manifest SHA `7f7a6f14e1ad9496bbd1d620ff5bdc9a4e93b368a8bd0a80b58aefdb48f29475`. No YouTube write or re-encode. See Episode2 production ledger for exact files/receipts.

## 2026-10-18 human-readable episode collections: folder rename, no video edits

> **2026-10-18 MANDATORY HUMAN-READABLE EPISODE MEDIA COLLECTION FOLDERS (RECAPS + HIGHLIGHTS):** Do not name end-user File Explorer archive folders after DB/internal source IDs such as `source119`. Authoritative Windows-host collection convention is `generated/recaps/{Anime} - Season {SS} - Episode {EE}/` and `generated/highlights/{Anime} - Season {SS} - Episode {EE}/`, e.g. `generated/recaps/JJK - Season 03 - Episode 12/` and `generated/highlights/JJK - Season 03 - Episode 12/`; files inside may retain provenance filenames. This naming standard applies to ALL FUTURE recap/highlight delivery, not only source119. Derive trusted anime/season/episode from source metadata, validate with `media-worker/app/episode_collection_paths.py`, keep `generated/videos/` original versions, make only hash-proven bytes-only local copies, and store source IDs/hashes in manifests rather than end-user folder names. Separate recap and highlight release collections; don't bulk-migrate unrelated independently owned highlight files. Source119 existing six-part recap collection will be renamed via existing allowlisted local worker action after successful guarded deployment/metadata recheck, without re-encode, file rename or YouTube upload. Full policy: [docs/MEDIA_COLLECTION_FOLDER_NAMING.md](docs/MEDIA_COLLECTION_FOLDER_NAMING.md).

The existing no-input `media.sendai-recap-series-archive` action now idempotently detects the old `generated/recaps/source119-sendai-r2/` (if present), verifies all 6 known SHA256s and the exact old manifest, safely renames the folder to `generated/recaps/JJK - Season 03 - Episode 12/` on the same host volume, preserves historical manifest under `recap-series-manifest.legacy-source119.json`, rewrites current canonical manifest paths, and verifies each MP4 original hash. P06/user-selected future highlights use the same shared path naming helper under `generated/highlights/`, but the independent highlights owner controls its own writes. Runtime deployment/verification must precede claims that the folder was renamed.

> **2026-10-18 VERIFIED DEPLOYED AND EXERCISED:** `media.sendai-recap-series-archive` is LIVE on healthy local Windows worker SHA `03bdf46e00d90487594ac3e43ca39f0e6bbbab40`; archive #4631 HTTP200 and independent six-MP4/manifest identity recheck #4632 HTTP200. Exactly 6 MP4s, 392700595 bytes in `generated/recaps/source119-sendai-r2/`, original videos unchanged, manifest `recap-series-manifest.json` SHA `ff60b292ead2adc023e7e90b9feead4df365562472aa1a0c823d9c12ced2d4b1`. User accepts quality for review/strategy; not an auto final-master legality claim. Deployed planning-only YouTube guard fix; future centered animated AML intro is **DOCUMENTATION ONLY**, no existing MP4 changes.

## 2026-10-18 ACTIVE CAPABILITY — source119 Sendai recap immutable local six-Part archive and planning-only preflight

- **Control:** `media.sendai-recap-series-archive` (mutating, **no arguments**) → `POST /api/v1/media/sendai-recap-series-archive`. Worker implementation `media-worker/app/recap_series_archive.py::archive_six_sendai_recaps`, from `media-worker/app/main.py`; six SHA256-locked exact source119 branded MP4 basenames in `MEDIA_ROOT/videos`, strictly verified BEFORE writing, byte-identical copied into `MEDIA_ROOT/recaps/source119-sendai-r2`, manifest `recap-series-manifest.json` with filenames/full hashes/sizes, no overwrites, content edits, FFmpeg, TTS, GPU, publication or network media transfer. Original `generated/videos/` files remain. Separate `generated/recaps/source119-sendai-r2` is an ORGANIZED USER-ACCEPTED SERIES, not a claim of full independent P06 audiovisual/legal copyright approval. Suitable for user manual YouTube Studio later. Run once via issue control after guarded deployment, verify returned six-byte identities + manifest in actual local worker, not merely GitHub code.
- **Phase correctness update:** `NEXT_SHORT_START_GUARDED_ACTIONS` in `control-agent/app.py` now only `episode.creative`, `moment.plan`, `recap.series.register`. Fresh read-only Data+Analytics gate stays at NEW creative planning/strategy; **no** forced Analytics at `moment.queue`, `moment.queue-all`, `moment.retry`, `media.render`, `media.render-repo-file`, P06 QA or this archive. P07 `SCHEDULE_RECOMMENDATION` remains separate and mandatory. The previous transient #4580 Part5 HTTP503 demonstrates why finished plans should not depend on Google during render; unrelated YouTube/Studio actions remain user-only.
- **Future branding design, not applied to existing files:** AML symbol + 'ANIME MOMENT LAB' centered for ~3–4 seconds over opening, tasteful text shadow and smoothly eased entrance/exit, then no channel logo; white-only recap title and part top-left persist. Do NOT re-render/modify already user-accepted six previous MP4s solely to alter old upper-right AML intro.

> **2026-10-17 RECENT DEPLOYED LOCAL SHORT REVIEW CAPABILITY:** All SIX source119 Sendai Recap branded square MP4s are verified in the user's host `generated/videos`, exact whole hashes and checks in `docs/short-production-runs/2026-10-17-source119-sendai-recap-parts4-6-branded-production-run.md`. New allowlisted `media.sendai-recap-white-brand-finish` / `POST /api/v1/media/sendai-recap-white-brand-finish` are tested and DEPLOYED (sha `f9b65801b3b0bcd4e7a9c597ee86b2e4a65dfed4`, control #4608, 185 Spring test pass), executed P1–P3 #4609–#4611; all independent SHA/geometry/audio readbacks passed #4612,#4615,#4618. The new channel AML intro disappears after 3.5s; white-only recap label persists. No full uninterrupted A/V approval nor Studio upload is claimed. Exact originals retained.


## 2026-10-17 direct final Sendai recap white-brand consistency finish (P1–P3)

The **exact allowlisted** control action `media.sendai-recap-white-brand-finish` (arguments `{"partNumber":1|2|3}` only) maps to the native media-worker route `POST /api/v1/media/sendai-recap-white-brand-finish`. This is a separate, narrowly scoped versioned local artifact finish from the already verified original Sendai P1–P3 square MP4 hashes: prints always-on **WHITE-only no-black-box** `SENDAI RECAP / PART N / 6` top-left label and transient top-right branded `◆ AML / ANIME MOMENT LAB` slide/fade for only the first 3.5 seconds, applies the previous graded visual treatment, preserves the original complete AAC with stream copy and reuses Part3 validated black-frame visual replacement. It creates new immutable verified outputs beneath user Windows generated/videos: `source119-sendai-recap-part1-white-aml-brand-v5.mp4`, `source119-sendai-recap-part2-white-aml-brand-v3.mp4`, `source119-sendai-recap-part3-white-aml-brand-v3.mp4`, not overwriting any older outputs. Input full hashes, 1080x1080 geometry, 24000/1001 fps, near-identical duration/audio and postcopy hash are checked. No external URL, binary transfer, paid GPU, source preprocessing or YouTube write. **Source committed / guarded deployment pending** until exact local SHA/test/health verified; never claim working until runtime controls finish successfully. The prior `media.sendai-recap-retention-fix` remains supported to reproduce the previous dark-box versions, but is not the user-requested final consistent brand.

> **2026-10-17 ALL THREE SENDAl RECAP REVISED MP4S AUTONOMOUSLY GENERATED ON USER WINDOWS:** Deployed source119 local worker visual-only action successfully at SHA `4aa656f758427cf36c8d9dfbb534dba1a8987602`, confirmed #4559. Direct `media.sendai-recap-retention-fix` control jobs #4560/#4561/#4562 finished HTTP200 and independently verified `generated/videos/source119-sendai-recap-part1-native-square-retentionfix-v4.mp4` 120.453s SHA `643b8587695481816b36faf29389b2e38b92e254bd4d365fa4b935207eba47ac` (#4563), `generated/videos/source119-sendai-recap-part2-uro-and-fujiwara-retentionfix-v2.mp4` 88.296s SHA `cf90e5ad757fd1f60d9fb32f38f583abed9a6f94e2a836ac26ab6b4c16bb2bbb` (#4564), and `generated/videos/source119-sendai-recap-part3-ryu-dessert-retentionfix-v2.mp4` 135.76s SHA `7bb58919ee2065035b8e471adb08c8a433ab2e9b5a63c577581f48157399b919` (#4565). All true1080-square/AAC. Part3 replaces three black visual spans while preserving full audio; #4566 sampled actual source frames and CTA in the formerly black ending. No user downloads or PowerShell execution required. All three are review copies; user-only YouTube upload and full P06 uninterrupted A/V remain pending. See Part3 run ledger for complete actual evidence.

> **2026-10-17 VERIFIED PRODUCTION CAPABILITY (supersedes earlier “source only” or “OAuth blocked” notes below):** `youtube.analytics.live-preflight` read-only control action is DEPLOYED and **actually live-tested** at healthy SHA `fd4bd1d4bb391b082838c671fcf0da36005a562d`, 178/178 focused Spring tests PASS [#4466](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4466). Independent `NEXT_SHORT_START` [#4467](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4467) and `SCHEDULE_RECOMMENDATION` [#4468](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4468) issued fresh Data+Analytics calls HTTP200/`apiDirectResponseVerified:true` and identified one region-blocked/private Kurourushi and one scheduled/private Ryu. `publication.scheduling-recommendations` [#4469](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4469) independently rechecked Google and included current API `publishAt` occupancy. The video Analytics top-videos query requires explicit `maxResults=200` (implemented). Both P01 and P07 must request FRESH calls for each future decision; no historic receipt/DB sync is a current call. Studio-only rights/claim details and schedules remain user-confirmation pending; user-only upload/schedule/publish still in force.

> **2026-10-17 RUNTIME UPDATE (supersedes old “not deployed” statements below):** The direct Google-only `youtube.analytics.live-preflight` API/control mapping and automatic Short/scheduling gates were deployed safely at SHA `8105d80bc2fe1867998d0981725b4792df9a3adf`; 178/178 selected Spring tests passed [#4442](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4442) and local stack health was confirmed [#4445](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4445). Real `NEXT_SHORT_START` [#4446](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4446) and `SCHEDULE_RECOMMENDATION` [#4447](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4447) independently FAILED CLOSED HTTP503 at `channels.list` because authorized Google access was unavailable. OAuth **browser initiation** remains available through `/api/v1/youtube/oauth/authorize` (read-only by default) [#4448](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4448). Runtime feature exists; live factual preflight **NOT PASS** until user restores own OAuth and a fresh Google response is actually recorded. Old assertions that a new endpoint is not implemented/deployed are historical only. No YouTube write action is permitted.

> **2026-10-17 NEW READ-ONLY YOUTUBE LIVE PREFLIGHT (SOURCE COMMITTED, NOT DEPLOYED/VALIDATED):** The active feature branch adds `youtube.analytics.live-preflight` with arguments `{"trigger":"NEXT_SHORT_START","days":28}` or `{"trigger":"SCHEDULE_RECOMMENDATION","days":28}`. Control routes by GET to `/api/v1/youtube/analytics/live-preflight`, which executes new authorized `channels.list`, `playlistItems.list`, `videos.list(snippet,status,contentDetails,statistics)`, Analytics `reports.query(day,country[,province])` every request and returns `apiDirectResponseVerified`, per-video eligibility/region/privacy/schedule status, fresh counters and actual latest Analytics day. It does NOT use database snapshots. The scheduling advisor now calls it per recommendation and fails closed on missing mandatory live evidence; Studio manual schedule and copyright/claim checks remain pending. Never treat this as operational until the code is deployed and a new actual API call is verified. Binding requirements in [YOUTUBE_LIVE_API_PREFLIGHT.md](YOUTUBE_LIVE_API_PREFLIGHT.md).

# Platform Capabilities and Control Index

> **2026-10-17 live preflight capability GATE — documentation, not deployed feature:** Mandatory before starting any next Short and again immediately before any schedule advice: fresh authenticated direct Google Data API video-level status/region availability/statistics + direct YouTube Analytics report, with Studio-only Content ID/restriction/schedule checks explicitly pending. Existing `youtube.analytics.channel/videos/video` read **persisted DB**, `youtube.analytics.sync` fetches Google then persists, and `publication.scheduling-recommendations` obtains fresh country/province Analytics but uses **DB publication schedule** and does NOT check `videos.list(status,contentDetails.regionRestriction)` or Content ID. Hence **none alone meets the gate**; missing live video-status transport is a real implementation gap, not a silently passed stage. Until supported via verifiable existing read-only access or a separately authorized implementation, report `LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED` and do not present DB-backed scheduling as live. See [binding workflow](YOUTUBE_LIVE_API_PREFLIGHT.md). This adds no control action, endpoint, deployment or write capability.


## 2026-10-16 — SHA-guarded Uro v4 one-final revised export (newly staged)

- Control action `media.final-short.promote-source119-uro-v4` forwards only an explicit `qaStatus=PASS`, `criticalDefects=false`, overall >=8.5, hook >=8, pacing >=8, full SHA256-hash-pinned source119 candidate 2 direct-render receipt (#4340) to the local worker. No DB mediaJobId is fabricated, no YouTube mutation is allowed. Existing Uro v1/v3 and Ryu promotions remain separate and immutable.
- Worker route `POST /api/v1/media/final-short/promote-source119-uro-v4` verifies exact original render filename `source119-uro-fujiwara-grudge-cinematic-final-candidate-v4.mp4`, authoritative CreativePlan, QA evidence path, hash and guards before atomic byte-identical export to `generated/final/source119-uro-fujiwara-grudge-cinematic-final-v4.mp4` and JSON lineage manifest. Repeated identical requests are idempotent.
- First local deployment attempt **FAILED** on documentation capability audit: the route/action above had been added to source but not the indexed list of all control actions/routes. This capability entry fixes the discovered missing documentation as required by `PlatformCapabilitiesDocumentationTests.capabilityIndexDocumentsAllControlActionsAndMediaWorkerRoutes`. **Do not assert deployed or final promoted until focused/full regression, updater health and independent final hash readback pass**. Single v4 video render already completed at SHA `3f94d46d505b1537599f1f2cfde326d1fb36b2494bcf9ffacb94b899820ca0be`; do not rerender.



> **2026-10-16 Uro v3 direct final exporter — SOURCE STAGED / MUST PASS V2 ACTUAL QA AND DEPLOY BEFORE ACTION.** Distinct `media.final-short.promote-source119-uro-v3` maps to `POST /api/v1/media/final-short/promote-source119-uro-v3` and never calls YouTube. The new worker handler in `media-worker/app/final_short_promotion.py` is strictly pinned to sourceContentId119/candidateIndex2, new control render issue4316, new plan `docs/short-production-runs/2026-10-16-source119-uro-ancient-grudge-production-v3.json`, new exact source `generated/videos/source119-uro-ancient-grudge-cinematic-production-v3.mp4`, evidence file `docs/short-production-runs/2026-10-16-source119-uro-v3-production-final-qa.md`; source SHA256 must match independently checked actual full SHA. QA must PASS with overall>=8.5, hook>=8, pacing>=8 and zero observed critical defects. Rehash source, atomically promote unique `generated/final/source119-uro-ancient-grudge-cinematic-final-v3.mp4`, verify SHA and write direct-GitHub-control provenance manifest (correct `mediaJobId:null`); no collision with old Uro v1/Ryu masters. Control mapping in `control-agent/app.py`; new tests in `media-worker/app/test_final_short_promotion.py`, `control-agent/test_app.py`. **Code is NOT deployed or enabled yet**; requires live render HTTP200, strict P06 acceptance, normal local updater unit+Spring+health validation before any action, no fake copy/approval from code commits alone.



> **LIVE runtime receipts**: [#4304](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4304) healthy deployment `4cbe9ab60586e9bd02b4695bb6fa51f32c55320e`, local 170/170 Spring and media/control/bridge tests PASS; [#4305](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4305) guarded reviewed Uro actual production v1 `PROMOTED` to `generated/final/source119-uro-sky-and-grudge-final-v1.mp4`, source and final SHA `2167c480fdbfb5e440467951a477d360568d2d8d532a3526d85ca0dde88d8036`, size35,953,171 bytes, manifest/issue4288/QA; independent readback [#4306](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4306) `ALREADY_PRESENT` matching SHA and file. No YouTube write, no Ryu final mutation.
> **2026-10-16 source119 Uro direct final promotion — DEPLOYED AND SHA-VERIFIED:** For the distinct Uro×Yuta source119 candidate #2, once actual **production** render control [#4288](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4288) and final independent P06 QA are complete, one pinned local-only reviewed exporter is available in SOURCE (deploy+validate first). Allowlisted `media.final-short.promote-source119-uro-v1` → `POST /api/v1/media/final-short/promote-source119-uro-v1`. It accepts ONLY source119/candidateIndex2, render issue4288, authoritative exact repo CreativePlan `docs/short-production-runs/2026-10-16-source119-uro-sky-grudge-production-v1.json`, source `generated/videos/source119-uro-sky-and-grudge-production-v1.mp4`, SHA-256 verified against live generated-video metadata, and QA ledger `docs/short-production-runs/2026-10-16-source119-uro-final-p06-qa-v1.md`, with `qaStatus=PASS`, overall≥8.5, hook≥8, pacing≥8, criticalDefects=false. Performs atomic verified local copy to **`generated/final/source119-uro-sky-and-grudge-final-v1.mp4`** plus explicit SHA and direct-control lineage manifest `mediaJobId:null`; never uploads YouTube, changes Ryu's final master, or assumes source review pack is a master. Source/test file paths: `media-worker/app/final_short_promotion.py`, `media-worker/app/main.py`, `media-worker/app/test_final_short_promotion.py`, `control-agent/app.py`, `control-agent/test_app.py`. **Commits are not deployment; a real source Short QA PASS and successful local update plus final SHA readback are required before calling it final.**
> **2026-10-15 v5.7 release transport — DEPLOYED AND ACTUALLY SHA-VERIFIED.**
> For a reviewed direct repo-file render such as source119 v5.7, do not fabricate a Spring DB `mediaJobId`, and do not call the old v5-specific promoter whose allowlist is SHA-pinned to another file. The current code changes add:
> - Existing read-only `review.metadata` for a `GENERATED_VIDEO` now returns optional `fullSha256` (actual streamed SHA-256 of exact MP4 bytes), only for the **explicit single metadata operation**, not during `review.artifacts` bulk listing, all frame/audio probes or source/analysis proxy listing. `artifactFingerprint` remains the separate cache fingerprint, NOT whole-file integrity.
> - Exact **QA-gated local-only** `media.final-short.promote-source119-v57` action to the worker `POST /api/v1/media/final-short/promote-source119-v57`, pinned to sourceContentId119/candidateIndex0, GitHub render control issue4238, its versioned creative-plan file, and `docs/short-production-runs/2026-10-15-source119-ryu-v57-publish-qa-run.md`. Must supply genuine metadata `fullSha256` as `expectedSha256`, `qaStatus=PASS`, scores overall≥8.5, hook≥8, pacing≥8, criticalDefects=false. Re-hashes exact approved MP4, copies atomically to unique `generated/final/source119-ryu-actor-first-vibrant-cinema-final-v5-7.mp4`, checks copied SHA, writes true GitHub-control provenance and `mediaJobId:null`, guards overwrite by old exact final SHA, leaves older v5 final untouched, never uploads to YouTube.
> **Live proof:** [local updater #4254](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4254) successfully deployed and [independent #4257](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4257) confirmed active SHA `fca92ff742aedabd8382d53ab509a8cca5e436d1`; Spring170/170 and local worker/control/bridge tests PASS. New explicit metadata [#4258](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4258) returned real `fullSha256=2d8295fbeacb01f87be8f8d862fce905f19aea1d725bf0d38457f8ab5230650a` for source119 v5.7. Reviewed local final promotion [#4259](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4259) `PROMOTED` unique `generated/final/source119-ryu-actor-first-vibrant-cinema-final-v5-7.mp4`; separate [#4260](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4260) returned `ALREADY_PRESENT` with matching whole-file SHA and manifest. No YouTube write. Existing older v5 final unaffected.
> - Source implementation: `media-worker/app/review_artifacts.py`, `media-worker/app/final_short_promotion.py`, `media-worker/app/main.py`, `control-agent/app.py`. Focused tests `media-worker/app/test_review_artifacts.py`, `media-worker/app/test_final_short_promotion.py`, `control-agent/test_app.py`. Required next: local updater test/deploy/health and independent whole SHA readback, then exact QA signoff and final promotion; commits alone do not certify deployment.


> **2026-10-12 P06 LIVE REVIEW + SCENE GRADE CAPABILITIES:** `review.frames` accepts optional `maxWidth` integer240–720 for JPEG-only review thumbnails, preserving original file/hash and avoiding 50KB GitHub comment truncation; omitted parameter retains existing full review samples. `review.audio-packet-timing` accepts one approved `GENERATED_VIDEO` with audio up to180sec (still rejects analysis proxies/long episodes) and reports source AAC packet gaps, overlaps, decoded duration and end-window sound without changing media. Deployed/tested SHA `43de09197e9182a3e0fa305b642b9c5da82d9741` (#3551/#3553); actual source119 job40 #3554 measured2,456 AAC packets, **zero gaps or overlaps**, not a pre-render assertion. Separate optional authoritative `FinalPlan.Scene.pictureGrade` -> `CreativeVisual.pictureGrade` -> worker per-scene pre-caption filters now deployed/tested SHA `274e9d33c67b06ca0e41133944a269c10b328c9f` (#3561/#3565); old request-wide grade remains default when absent. Source119 first full candidate job40 completed at52.615sec (not 90sec estimated) and remains **UNPROMOTED P06 REVIEW ONLY**, while color visual preview #3566 is awaiting actual QA. Active owner registry [#3486](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3486) requires non-owner chats to remain read-only; never duplicate job40 or publish through APIs.

## 2026-10-11 P0 OPERATING RULE — ONLY TWO CORRECTING CAPTION PASSES FOR FUTURE EPISODES

This is an **agent-read requirement**, not a deployed endpoint change. Follow `AGENTS.md` newest P0 and `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` newest P0 BEFORE invoking caption or Short workflow controls.

**Future original-dub caption processing:** after one cached complete original-source `WHISPER_X` baseline and scoped large omitted-speech recovery, **Pass1 reviews AND fixes every known original indexed and unindexed source-speech error**, with corrected effective text/evidence and unsafe word-clock flags; **independent Pass2 rechecks every indexed word, every missing-speech span and all first-pass corrections**, fixes omissions and discrepancies, checks adjacent utterances and reconciles final decisions. Both passes must provide complete indexed/omission coverage and actual corrections—not just provisional findings. **No routine third/fourth correction pass.** Then submit one full `episode.transcript-verification.submit`, independently read `episode.transcript-verification` `READY` and zero ambiguous spans, and enforce separate native dialogue/creator narration/real clip audio QA before creative production and render.

**Source119 exception:** existing two 1,733-word contextual reviews predate this integration and left corrections unapproved. Preserve them and perform **two additional TARGETED correction/reconciliation passes only for those incomplete flagged/gap regions**, then actual Spring submission/READY. Previous P0 text below referring to two additional passes is **source119 remediation history only**, not future standard.

Direct ChatGPT listening to the whole original-dub audio remains deferred; all viable strict audio timing, native/creator caption identity, speech-boundary, mix and mastering checks remain mandatory. Neither CC cue timings nor contextual confidence authorizes invented native word clocks; unanchored actor speech remains `SOURCE_AUDIO_CAPTION_UNSAFE`. No audio code/model/worker deployed by changing documentation.

## 2026-10-11 SOURCE119-only historical extra correction passes — future episodes use newest P0

**Operator must read `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`, `docs/NEXT_SHORT_CREATION_SOP.md` latest P0 notes and source-specific risk/pass ledgers before invoking audio/transcript verification or starting post-caption production.**

**Capability distinction (no new endpoint claimed):** The platform can cache/import local source-fingerprinted full-episode `WHISPER_X` word timing, run **source-specific bounded** original-dub alignment/ASR diagnostics, read source CC as supporting evidence, inspect real source pictures, persist complete corrected verification via `episode.transcript-verification.submit`, and read runtime state via `episode.transcript-verification`. ChatGPT still cannot actually **hear every source word through current connector transport**, so the `DIRECT_FULL_DUB_LISTENING_DEFERRED` item is separately future scope; never present local ASR results, source text or image frames as direct human/model hearing.

**Source119-only one-time runtime gate (future episodes use two full correcting caption passes):** original full indexed contextual Pass1 and independent Pass2 → **two additional TARGETED independent correction-verification passes over the union of all flagged errors/omissions, including unindexed/unaligned dub** → explicit final resolution/approved effective correction overlay → complete verified Spring submission → **`READY` with zero lexical ambiguity on independent readback** → strict selected native-audio caption coverage, source clip/utterance boundaries, TTS/caption sync, no audio collisions, actual A/V PTS, final mastering and render QA. If genuine speech remains without actual aligned word timestamps, mark native `SOURCE_AUDIO_CAPTION_UNSAFE`, do not supply made-up captions, and do not call the problem solved without addressing lexical transcription separately. A missing Spring record is a hard stop.

**Source119 last verified actual read [#3187](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3187): HTTP404/no final verification record**, despite completed contextual original1,733×2. No runtime status change in this documentation-only decision. Reuse 140 existing local14s/2s source119 caches and original word timestamps. See [current source119 audit](transcript-verification/source-119-two-pass-quality-audit-2026-10-11.md).


## 2026-10-10 audio stability — one whole-episode job with cached recovery

**User's new governing rule:** Start/reuse **one logically whole-episode original-dub WHISPER_X CPU job** and finish the complete source-aligned baseline before manual caption correction. The supervised job may run internally as overlapping saved windows: that is one resilient episode operation rather than hundreds of chat-authored requests or one fragile large inference. If stopped, call read-only job status, identify exact missing interval, resume existing source-fingerprinted cached job with the same validated stream/model/windows/overlap, and check for real checkpoint advancement; don't retranscribe completed windows. Current source119 uses 14s windows/2s overlap and medium.en. Do not arbitrarily change to 30s/6s, another provider, or another engine.

**After complete baseline import:** use original English CC + verified audio to find substantial omitted/misaligned dialogue, do **targeted local ASR only for those long gaps**, then manually reconcile remaining short lexical errors, keeping genuine original baseline index/timing anchors and independent evidence. Complete *both* full indexed word-by-word Pass1 and Pass2, attain actual Spring READY and validate selected-source speech/captions before rendering.

**Code stability:** avoid changes to tested working audio/media-worker/Kokoro/WhisperX/FFmpeg/overlap/word-clock code without a verified reproducible issue that operational cache-safe resume or bounded data correction cannot solve. Where justified, keep change minimal, backward compatible and regression-tested with safe deployment/rollback. An HTTP500 detail naming Groq on a `localWhisperxOnly=true` worker route may be its generic global-provider error **label**, not evidence of Groq being selected; investigate true exception if repeated. No code modifications are implied by this documentation policy.


## 2026-10-10 operator safety override — YouTube publishing capability is not user-authorized for ChatGPT

The code still contains `publication.*`, OAuth `youtube.upload`, safe one-job review and scheduling machinery as *historical / technically available capabilities*, but the latest user policy is **NO ChatGPT/agent/API YouTube writes whatsoever**. Never use these routes to upload even a private/unlisted review, schedule/publicize, mutate existing remote metadata/status or deploy temporary job permits; keep the global writer OFF and both review/schedule IDs 0. Local generation, QA, metadata drafting, and read-only YouTube analytics remain allowed. The user exclusively handles YouTube Studio uploads/releases. Two former publishing watch automations were confirmed disabled and changed to read-only on 2026-10-10. The earlier source95 job39 review-upload deployment blocker is now **closed as a revoked workflow**, not a reason to retry deployment. The last real source95 `publication.queue` returned empty; no API upload occurred for it. This policy supersedes older capability descriptions below, and altering it needs a fresh explicit user instruction.


## Color grading capability vs latest creative policy — 2026-10-10

**Latest user editorial policy:** every Short needs bespoke, frame-reviewed **polished, clear, attractive** grading, not a global G9 MAX_RICH formula or dark/gloomy tint; within one video multiple coherent section/scene grades are desirable when they truly improve different lighting/FX sections. Preserve artist-intended palette, character/line detail, highlights/shadows, mobile captions, source audio timing and color continuity. AI/editor chooses the looks per Short after comparing real source/graded frames and actual moving result; deterministic renderer executes the chosen approved processing before ASS subtitles/captions.

**Actual current code:** `media-worker/app/main.py` `PICTURE_GRADE_FILTERS` includes `NONE`, light/cinematic/rich/bold/deep/vivid/cool/warm/G9 profiles. `CreativeRenderRequest.pictureGrade` is **one value for the entire render request**, and `default_approved_anime_grade` automatically inserts `PREMIUM_SDR_MAX_RICH` for `sourceUrl:` beginning `local-media:` **when no explicit grade is passed**. Explicit supported alternate profile is honored; **true per-shot/per-section grade mapping with timestamps, application, Java request transport and tests is NOT present/validated yet**, so do not imply the documentation alone makes it live. New endpoint/worker features require separately approved implementation and tested safe deployment; **do not deploy while source119 CPU WhisperX is running**. See SOP Step17G, visual-finishing latest override and `docs/FUTURE_SCOPE.md`. No code, runtime or output file changed in this grading-policy turn.


Updated: 2026-10-09

This is the canonical operational capability index for the Content Platform.

Future ChatGPT sessions must read this file during startup before asking the
user to perform a manual operation. If the platform can already do something,
reuse the existing capability instead of asking the user to repeat work.

## Maintenance rule

This file is part of the implementation contract.

Whenever a meaningful capability is added, removed, renamed, discovered or
materially changed, update this file in the same repository change. This
includes:

- control-agent actions;
- media-worker endpoints;
- important Spring/admin/review endpoints;
- deployment/rebuild controls;
- local/remote artifact access;
- GPU lifecycle controls;
- notification controls;
- publication controls;
- any other operational tool future chats are expected to reuse.

Do not leave a new operational capability documented only in chat history or
only in source code.

## Repository and deployment control

Repository source of truth:

    yatharthkatyayan/content-intelligence-platform

Active working branch:

    feature/engagement-bait-cross-episode-render

Normal code changes are made directly in GitHub.

Local deployment uses the manually started Windows update listener. This is
deliberate work-session control: there is no scheduled updater while the machine
is idle, and the absence of a scheduled updater task is not a failure. Future
sessions do not need the user to git pull, rebuild or redeploy manually while
the listener is running.

Deployment replacement is render-aware. Candidate builds/tests may proceed in
advance, but immediately before container replacement the updater waits while
any `CREATIVE_RENDER` media job is actually `PROCESSING`. If render state
cannot be read, deployment fails closed. Background anime preprocessing does
not block deployment: application-start recovery requeues an interrupted
PROCESSING episode workflow at the same persisted stage without incrementing
retry count, and completed/cache-backed artifacts are reused.

Preferred control sequence:

- `control-agent.listener-status`
  - verify the listener heartbeat before requesting deployment;
  - returns `LISTENING` or `STOPPED` and heartbeat metadata;
  - during an in-flight deployment the listener invokes the updater synchronously,
    so heartbeat refresh pauses until that updater call returns; a stale heartbeat
    can therefore make this action report `STOPPED` while the user-visible updater
    terminal is still actively building/deploying;
  - once an explicit update has started, use updater terminal/log progress and
    `control-agent.update-status` deployment SHA as the authoritative completion
    signals; do not restart or duplicate a deployment solely because the heartbeat
    ages out during the synchronous updater call.
- `control-agent.update`
  - requests the host updater to fetch the active branch and deploy it;
  - the updater uses its isolated deployment clone;
  - runs control-agent tests;
  - runs focused Spring tests;
  - builds Spring API, media worker and control-agent images;
  - deploys the stack;
  - health-checks it and preserves rollback images.
- `control-agent.update-status`
  - returns deployed SHA, pending request and updater log tail.
- `control-agent.listener-stop`
  - stops the listener only when the user explicitly asks.

If `listener-status` reports STOPPED, ask the user to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

Do not ask the user to manually run git pull/build/deploy when the listener is
available.

### GitHub Actions are optional/manual-only

Repository GitHub Actions are not an operational dependency. They do not launch
the control agent, preprocess anime, run GridShare jobs, render Shorts, send
Telegram events, move R2 artifacts, or publish to YouTube.

The local updater is the authoritative deploy gate and directly builds/tests the
candidate stack before assigning the stable `:local` image tags. All hosted
validation workflows are therefore `workflow_dispatch` only. See
`docs/GITHUB_ACTIONS_POLICY.md`.

## 2026-10-10 window-specific overlap mapping versus deployed local code

**Latest user rule for original English-dub WhisperX:** **14-second windows use 2-second overlap; 30-second windows use 6-second overlap.** This does not instruct every future job to use 6s. No overlap formula or default for other lengths has been authorized; follow the appropriate validated job/diagnostic-specific settings and read the transcription workflow.

**Actual local worker implementation (verified in active branch):** `control-agent/whisperx_episode_job.py` declares `OVERLAP_SECONDS = 2.0` and `WINDOW_SECONDS=30.0`; `windowDurationSeconds` supports 10–30, but there is **no overlapSeconds operator arg**. Thus 14s/2s is already supported and deployed for source119, whereas **30s/6s is NOT currently supported in this local supervisor**, even though generic Spring `episode.transcript-preprocess` has `chunkSeconds/overlapSeconds` and Groq lossless chunking historically used 6s. The worker's globally configured Groq provider is not an authoritative substitute for local WHISPER_X timestamps.

**Future scoped engineering, not a live update:** implement/test window-dependent overlap (14→2, 30→6) with resume safety, deterministic midpoint window ownership, crossing-word precision, absolute timing, source/model/config identity, cached-interval compatibility and single-local-CPU protection. Do not blindly change global overlap to6. Avoid deployment/restart during source119's currently running 14s/2s `medium.en` job. See `docs/FUTURE_SCOPE.md` and `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`.

## Control-agent action catalog

The control agent is the preferred remote bridge from ChatGPT to the local
Content Platform. It is allowlisted and is not an arbitrary shell.

### Platform/update

- `control-agent.listener-status`
- `control-agent.listener-stop`
- `control-agent.update`
- `control-agent.update-status`
- `mcp.tunnel.status` — **legacy / non-production**
  - retained only because the historical optional tunnel implementation has not
    been deleted wholesale;
  - do not use it as part of normal Short production;
  - the user retired Secure MCP Tunnel from the active production path on
    2026-10-07 because the tunnel could transport MCP calls but did not make MCP
    AudioContent listenable by the ChatGPT model;
  - the temporary 2026-10-07 false-READY observability fix was reverted by user
    decision, so this legacy diagnostic must not be relied on while the tunnel
    sidecar is inactive;
  - tunnel code may be revisited only if ChatGPT/OpenAI later exposes
    model-consumable MCP audio and a real end-to-end listening test succeeds.

### Notifications

- `notification.send`
  - Every ChatGPT session must read `docs/PLATFORM_NOTIFICATIONS.md` before its first Telegram send.
  - Before every chat-authored send, apply the mandatory readability self-check: concrete title, human-readable subject identity, scannable result/progress, explicit action when needed, no raw JSON/log dumps, and phone-friendly paragraph spacing.
  - kinds: `INFO`, `APPROVAL_REQUIRED`, `ACTION_REQUIRED`;
  - supports a dedicated compact `title` plus a longer `message` body;
  - Telegram delivery uses a 4000-visible-character total budget, safely below
    Telegram's 4096-character `sendMessage` ceiling;
  - the title renders bold, paragraph breaks are preserved, and dynamic content
    is HTML-escaped before Telegram HTML parsing;
  - existing inline action buttons remain supported;
  - all user-facing notifications must follow
    `docs/PLATFORM_NOTIFICATIONS.md`'s mandatory detailed format: a useful
    title plus enough body context to explain what happened, which
    source/job/artifact it concerns, the important result or failure, what
    happens next, and any explicit user action required;
  - the 4000-character budget is a ceiling rather than a target, but meaningful
    context must not be discarded merely to imitate the historical terse
    notification style.
- `media.notification-test`

### Local media and original-episode inspection

- `local-media.search`
  - find supported local episode/video files.
- `local-media.inspect`
- `local-media.dub-transcript-full`
  - diagnostic direct call to the media worker's existing full-episode dubbed
    transcript endpoint;
  - requires `relativePath`; optional `language` and `audioStreamIndex`;
  - bypasses Spring transcript persistence so provider/media errors remain
    visible during benchmarking;
  - when the configured provider is Groq this consumes Groq Free transcription
    quota, so use only for explicit bounded diagnostics and never as a hidden
    retry loop.
  - inspect local media metadata.
- `local-media.dub-transcript-window`
  - read-only diagnostic transcription of an exact local-episode audio window
    through the currently configured dub-transcription provider;
  - does not persist or replace the episode's authoritative transcript;
  - supports windows up to 180 seconds so Groq Free quota/provider health and
    known lexical problem regions can be checked cheaply before another
    full-episode run.
- `local-media.visual-context`
  - retrieve targeted original-source visual context.
- `local-media.shot-analysis`
  - inspect shots/framing/subjects for selected source ranges.

### Safe review artifacts

- `review.artifacts`
  - list approved review artifacts such as analysis proxies and generated
    videos.
- `review.metadata`
- `review.audio-packet-timing`
  - read-only AAC/decoded-frame timing diagnostics on **only approved flat-name GENERATED_VIDEO clips <=30 seconds**, no raw file paths, commands or URLs;
  - `control-agent/app.py` allowlists action `review.audio-packet-timing` to worker `POST /api/v1/media/review/audio-packet-timing`;
  - `media-worker/app/review_artifacts.py` uses bounded FFprobe audio packets and decoded frames to return sample rate, codec, packet count, packet start/end timestamps, FFmpeg Skip Samples/discard-padding metadata, decoded frame count, valid sample sum/derived duration and first/last decoded PTS;
  - does **not** change source bytes, run transcription, encode or prove words were heard; container duration must never be equated to decoded sound duration without measurements;
  - deployed/live validated for source95 in controls #2452–#2455 and expanded deployment #2468 (local SHA `ad08273ed9b0dcb19701114a2c1a5c8fc40f9f1e`), focused Spring 130 tests and media/control/bridge gates PASS. Returns top signed packet-PTS discontinuities (versus previous packet end), positive/negative gap counts/totals, summed packet durations and mean dB of immediately adjacent final 200ms audio windows using read-only FFmpeg `volumedetect`. Actual source95 probes #2469/#2471/#2472 found no inter-packet PTS gaps/overlaps, but summed packet duration exceeded decoded sample-count duration and last windows had nonzero mean audio level. Audio energy cannot establish speech or listening QA. Tests in `control-agent/test_app.py` and `media-worker/app/test_review_artifacts.py`.
- `review.loudness`
  - performs read-only FFmpeg loudnorm analysis on an approved local review
    artifact and reports measured input integrated LUFS, loudness range,
    true peak dBTP and threshold;
  - supports generated Shorts without downloading/re-uploading them and does
    not alter or rerender the media;
  - use it to verify final-master loudness empirically instead of assuming the
    configured loudnorm target was achieved.
- `review.mastering-preview`
  - accepts an approved `GENERATED_VIDEO` artifact and runs a temporary,
    non-persistent two-pass mastering experiment against that exact local file;
  - first measures the input program with FFmpeg loudnorm, then applies a
    measured second pass while copying the video stream and re-encoding only
    audio, then measures the temporary result;
  - returns before/after integrated LUFS, LRA and true-peak metrics;
  - deletes the temporary remaster after measurement, so it is a QA/proving
    primitive rather than a publication or artifact-mutation path;
  - use it before spending a full creative rerender when changing the mastering
    strategy.
- `review.frames`
  - supports both `ANALYSIS_PROXY` and `GENERATED_VIDEO`;
  - for GENERATED_VIDEO it returns real sampled JPEG frame bytes from the local
    rendered MP4, not merely paths/metadata;
  - repository ceiling is now 60 samples per request instead of the old 18;
  - the sampler remains bounded and shot-aware; prefer targeted chronological
    windows for dense QA rather than assuming one sparse whole-Short request is
    sufficient;
  - use repeated windows when needed so captions, reframing, fast cuts and brief
    defects are not skipped merely because the Short contains more than 60
    meaningful visual beats;
  - use it for direct visual inspection of locally present rendered Shorts.
- `review.audio`
  - returns a direct compressed audio clip from an `ANALYSIS_PROXY` only;
  - requires an exact timestamp range within the approved proxy duration; there is no application-enforced maximum clip duration;
  - returns the proxy artifact fingerprint, exact start/end timestamps,
    `audio/mpeg` MIME type and base64 audio payload;
  - this is the mandatory direct-audio evidence path for word-by-word caption
    validation; ASR-to-ASR comparison alone is not sufficient;
  - is intentionally silent on phone because it is an internal validation
    primitive.
- `review.audio-transcript-full`
  - reads the full English-dub audio from one `ANALYSIS_PROXY`;
  - independently transcribes it once with a verification model (default
    `large-v3`);
  - persists a reusable cache keyed by proxy fingerprint + language + model +
    cache version;
  - returns absolute proxy/episode word timestamps;
  - later calls reuse the cached transcript unless the proxy/model changes;
  - is intentionally silent on phone because it is an internal validation
    primitive.
- `review.audio-transcript`
  - reads audio from an `ANALYSIS_PROXY` only;
  - accepts an exact <=45-second time window;
  - when the matching full-audio review cache exists, slices that cached
    transcript without launching WhisperX again;
  - otherwise independently transcribes only that proxy-audio window with the
    requested verification model;
  - returns absolute proxy/episode timestamps for the verification words;
  - is intentionally silent on phone because it is an internal validation
    primitive.
- `review.shots`
  - supports GENERATED_VIDEO as well as ANALYSIS_PROXY;
  - live validation on 2026-10-06 returned shot framing, motion, faceCount,
    focusX and confidence from a local rendered Short.
- audio transport / perception status:
  - the deployed control-agent `review.audio` action currently accepts only
    ANALYSIS_PROXY and rejects GENERATED_VIDEO;
  - live control issue #1106 proved the ANALYSIS_PROXY path itself works and
    returned a real `audio/mpeg` clip with base64 payload for a 12-second
    proxy range;
  - in the current ChatGPT connector/tool surface that payload arrives as text
    containing base64 rather than as model-consumable AudioContent, so ChatGPT
    cannot truthfully claim it heard the clip;
  - therefore extending `review.audio` to GENERATED_VIDEO alone would not fix
    final audio QA; the transport must expose audio as an actual consumable
    audio item (or another directly reviewable media primitive).

These are the preferred whole-episode/editorial/review tools. They avoid
arbitrary filesystem access and preserve source timestamp mapping.

### Anime episode workflow

Persisted preprocessing order:
`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

`ANALYSIS_PROXY` is persisted first and stores the reusable proxy artifact
identity/source fingerprint/config fingerprint/duration on the episode workflow.
`CAPTION_VALIDATION` is the user-facing validation stage. The existing
`episode.transcript-verification-*` actions are the correctness/storage APIs
used by ChatGPT to complete that stage. The returned validation context includes
the analysis-proxy artifact ID. ChatGPT must use proxy audio for explicit
word-by-word review, perform two complete passes, and submit the exact reviewed
word-index attestation before the artifact can become READY.

- `episode.ingest`
- `episode.preprocess`
- `episode.transcript-preprocess`
  - mutating direct transcript-preprocessing control for a persisted source;
  - calls the production `/{sourceContentId}/dub-transcript/preprocess`
    endpoint rather than a benchmark-only path;
  - with Groq configured, prefers one full-episode request and persists the
    result in the same `AnimeDubTranscript` / aligned-word storage used by
    local WhisperX;
  - response includes full coverage, total request/chunk count, engine, model,
    word count and measured `elapsedSeconds`;
  - use for controlled provider validation/benchmarking and explicit transcript
    refreshes; do not use it to bypass normal episode workflow gating.
- `episode.preprocess-batch`
  - args: `sourceContentIds`;
  - queues up to 100 episodes idempotently;
  - an already-PROCESSING workflow is returned unchanged and is never
    requeued/restaged underneath its active worker;
  - suppresses per-item QUEUED phone events and emits one coalesced batch QUEUED
    notification instead;
  - individual episodes still notify when they actually START, wait for
    CAPTION_VALIDATION, complete, or fail.
- `episode.transcript-verification-context`
  - returns the full immutable persisted aligned-transcript word/timing
    verification context, regardless of whether it was produced by local
    WhisperX or the validated Groq provider;
  - use this for mandatory whole-episode wording review/correction before
    production.
- `episode.transcript-verification.submit`
  - persists complete word/span verification for the entire episode;
  - accepts `args.payload` or `args.repoFile` + optional `ref` for large
    whole-episode submissions;
  - production requires the resulting verification to be READY with no
    ambiguous spans.
- `episode.transcript-verification`
  - reads the current persisted whole-episode verification.
- `episode.status`
- `episode.editorial-context`
  - returns the production editorial context only after full transcript verification is READY;
  - uses the READY verification's authoritative transcript configuration identity for transcript/correction lookup instead of the media worker's current transcription-provider config;
  - this prevents a later provider/config change (for example WHISPER_X -> Groq) from breaking or silently switching the already-verified timing baseline;
  - live source94 validation on 2026-10-07 returned WHISPER_X / distil-large-v3 with 1,877 verified words and 379 cached video edits after this fix;
  - Episode Intelligence is still navigation/reference rather than final exact-media truth: final source selections require direct frame/shot/media inspection.
- `episode.analysis-proxy`
- `episode.intelligence.submit`
- `episode.creative`

Reuse existing cached artifacts whenever possible.

Local/free episode preprocessing and analysis-proxy work exposed by the existing
platform actions is operator-owned: ChatGPT may queue/resume it autonomously
when it is needed for the selected Short. Do not ask the user to run manual
processing that an allowlisted platform action can perform.

Explicit user approval remains required before paid/cloud GPU launches, paid
service enablement or other real cost/security-boundary changes. If approval or
missing source media is required, send the dependency through the Telegram
notification path rather than relying on active chat monitoring.

### Source-segment inspection

- `source.segments`
  - read-only view of persisted `SourceSegment` rows for one `sourceContentId`;
  - use this when candidate/editorial materialization depends on exact segment
    granularity or anchor-to-segment assignment;
  - maps to `GET /api/v1/source-content/{sourceContentId}/segments` and does not
    re-segment or mutate the episode.

External anime editorial planning now self-heals stale/sparse planning segments
before candidate, final-plan and render-request materialization:

- when `content.anime.intelligence.provider=EXTERNAL`, the Moment Hook pipeline
  derives dialogue-rich planning `SourceSegment` rows from the current READY
  verified transcript's **effective text** and immutable aligned timings;
- this replaces/repairs older ingest-era segment sets that may contain only
  embedded subtitle/title-card text and therefore cannot cover the GPT-selected
  dialogue anchors;
- verified corrections are honored while empty/suppressed effective transcript
  words are omitted from the derived planning text;
- the repair is deterministic/local and reuses the existing transcript-segment
  materializer; it does not run a new ASR pass;
- `source.segments` remains read-only, but after this self-heal it may show the
  newly materialized dialogue-rich rows because those are now the persisted
  planning segments;
- a moving `NARRATION_OVER_SOURCE` scene may legitimately have no dialogue
  `segmentIds` when its selected visual window is action-only. Explicit
  source start/end timestamps remain authoritative for rendering; absence of a
  dialogue segment ID is not by itself an error.

Live source94 validation on 2026-10-07 repaired the old sparse title/subtitle
rows into **190 dialogue-rich segments** (IDs 7927–8116). The persisted
`maki-three-verdicts` final plan then passed both
`moment.final-plan.preview` and full `moment.plan` materialization as an
**18-scene / 85-second** executable plan. The action-only Hei visual scene at
1059.600–1066.600s intentionally retained explicit video timing with no
dialogue segment IDs.

### Anime Moment Hook / editorial workflow

- `moment.plan`
- `moment.materialized-candidates`
- `moment.editorial-package.get`
  - reads the current external-GPT Moment Hook candidate/story package.
- `moment.editorial-package.submit`
  - persists the external-GPT candidate/story package required before scripts/final plans;
  - accepts `args.payload` or `args.repoFile` + optional `ref` for large submissions.
- `moment.editorial-script.get`
  - reads the current external-GPT script for one `candidateKey`.
- `moment.editorial-script.submit`
  - persists one external-GPT candidate script;
  - accepts `args.payload` or `args.repoFile` + optional `ref`.
  - live source95 Step19B validated chronological multiple separate NARRATION beats (up to 8) inside one explicitly declared compressible section while preserving original source-anchor dialog; one opening/closing narration per placement, unique required source audio anchors, and no backward chronology remain enforced. Source95 package/script POST/GET #2774/#2783/#2784 passed on locally deployed a9e8e44e0dfe with 138 selected Spring tests, no failures. Regression in `AnimeMomentHookEditorialScriptServiceTests.java` committed but not confirmed part of the selected suite; see `short-production-runs/2026-10-09-source95-step19b-live-editorial-fetch.md`.
- `moment.jobs`
- `moment.queue`
- `moment.retry`
  - **deployed and live validated** (2026-10-10, SHA `9028e250e4eec81cd02479869cbd62cc7b4101e9`): `args: {"sourceContentId":95,"mediaJobId":37}` invokes existing `POST /api/v1/anime-source-content/{sourceContentId}/moment-hook/jobs/{mediaJobId}/retry`. Requires positive job ID and exact source-scoped ownership; backend rejects PROCESSING, returns COMPLETED unchanged, and resets/requeues FAILED or PAUSED media job without changing its persisted render request/FinalPlan. Live source95 call #2849 succeeded: SAME job37 was requeued, then #2850 confirmed COMPLETED within 0.556 seconds, and post-recovery MP4 SHA-256 was unchanged (#2851). No full render repeated. **Never call while PROCESSING; verify exact matching persisted job, output revision and media probe first.**
- `moment.queue-all`
- `moment.final-plan.get`
- `moment.final-plan.preview`
  - deterministically materializes the persisted final plan into the executable story/script/CreativePlan without rendering.
- `moment.final-plan.submit`
  - persists the authoritative GPT final editorial plan;
  - accepts `args.payload` or `args.repoFile` + optional `ref`.

 
**2026-10-09 source95 selected-audio-caption transport BLOCKER (NOT a deployed capability):** Despite complete two-pass lexical verification, the immutable full-episode `WHISPER_X` can contain **zero words** over selected source speech; source95 has no raw word rows for **881.75–885.93s Yuji confession or 888.805–895.93s Judgeman verdict**. The active EXTERNAL FinalPlan `AnimeMomentHookFinalEditorialPlanService.validateSourceDialogueVerification` refuses `sourceDialogueWords` when there are no overlapping authoritative global WhisperX words; `AnimeMomentHookPipelineService.verifiedFinalEditorialDialogueWords` only forwards those approved words. The media worker's aligned-word track then suppresses CC fallback on those scenes, so **original source dialogue can render without captions** even though the real dub is recoverable. It is **UNSAFE** to submit a FinalPlan for these essential clips by setting `sourceDialogueWords=[]`, silently copying original CC *cue* boundaries as per-word clocks or overriding immutable full-episode IDs. Real original audio1 / embedded English CC3 12+4 selected waveform-aligned words are captured in audited nonrenderable [source95 Step16B supplemental evidence](short-production-runs/2026-10-09-source95-step16b-original-audio-supplemental-word-evidence.json), and their 15-scene source positions are recorded in [Step16B selected scene routing](short-production-runs/2026-10-09-source95-step16b-selected-scene-routing.json). Engineering ticket [#2310](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2310) requires a strict *separate source-fingerprint-bound selected-local audio word evidence lane* with independent acoustic scores/lexical confidence, preserved raw/verified full-episode fingerprint, Java/media worker transport, local tests and a bounded actual media caption proof. **Step16C next.** No such lane is present/validated in the active code today; do not treat this paragraph as instructions to use an unsupported production API.

**2026-10-09 Step16C caption bridge DEPLOYED, previous blocker above now historical:** the current EXTERNAL FinalPlan Java validator permits reviewed supplemental selected-original-dub words only when the whole-episode authoritative `WHISPER_X` word list has **zero words** for an exact `SOURCE_AUDIO` clip. The new `ApprovedSupplementalSourceCaptionRegistry` checks sourceContentId + original source SHA, exact clip boundaries, every approved word/real local acoustic time, source-provenance metadata, model acoustic score >=.45 and separately submitted lexical review confidence >=.90, and rejects missing/hidden/reordered/unapproved words and nonmatching original sources. Approved source95 manifest: `src/main/resources/anime/approved-supplemental-source-words/source95-20261009.json` (12 authentic Yuji confession + 4 Judgeman verdict words, independently aligned against local original dub and source English CC3). The normal indexed WHISPER_X strict path for all other source scenes is **unchanged**; no raw baseline/corrected overlay indexes/times were touched. Java verified source words propagate through the *existing* `AnimeMomentHookPipelineService.verifiedFinalEditorialDialogueWords` / `CreativeRenderRequest.sourceDialogueWords` and worker ASS phrase caption renderer; no new operator control action is required. Local updater controls #2314/#2324 deployed first implementation then tested focused regressions: healthy SHA **`f3a561566019840f923132c48c5f40c72a7d1843`**, **130 Spring tests PASS**, local media/control/bridge gates. Real local 2-source-clip render #2325 returned MP4; metadata #2328 1080x1920, 24000/1001fps, audioPresent true, 12.223s; real visual screenshot #2327 confirms visible white source dialogue captions on Yuji/Judgeman. **NOT YET FULL PRECISION READY**: nominal selected footage 11.305s and still-caption word offset near `deny` (see [source95 Step16D bug #2331](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2331)); actual audio-to-caption synchronization and concat PTS/duration require a separate localized quality validation before source95 complete creative video/Step19 FinalPlan. Code, test and operational detail in [Step16C completed transport checkpoint](short-production-runs/2026-10-09-source95-step16c-supplemental-caption-bridge.md). Do not misrepresent an HTTP200 rendered video as confirmed synchronized speech, or invent per-word clocks; address only the selected clip/FFmpeg PTS issue.



### Creative shot-aware wide/portrait renderer, local only (2026-10-09)

Shared media-worker `CreativeRenderRequest.videoShotEdits` now accepts scene-local mixed framing **by source-absolute edit intervals**, using `framing=FIT_BLUR` to keep the full 16:9 source inside a blurred vertical background and portrait edits with `focusX` for strong single-subject shots. `videoShotEdits` override the scene's fallback framing, so provide explicit wide edits wherever necessary or omit shot edits for an intentionally all-wide source scene. No new control/API action is needed: `media.render-repo-file` loads validated JSON and `review.metadata`/`review.frames`/`review.audio-packet-timing`/`review.loudness` are the read-only QA tools.

- Implemented in `media-worker/app/main.py` and `media-worker/app/test_creative_renderer.py`, deployed via local updater [#2644](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2644) at SHA `9f9d19341635543678c83b2ab3013306f4d26205`; 130 focused Spring tests, media-worker incl. creative renderer regression, control-agent and bridge tests PASS.
- Source95 real original local renders: five-narration-scene preview [#2645](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2645), 25.838s at 1080x1920 with 14 real rendered samples and measured −14.46 LUFS/−1.64 dBTP; original actor/source-caption 6.91-second clip [#2649](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2649) with readback [#2651](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2651) and 0 AAC packet duration anomalies/gaps [#2653](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2653).
- Proven **technical** capability only: source95 quality rejects nearly-black distant actor @1148s and a semantically mismatched bright corridor despite working mixed framing. Must separately approve the actual edit, no full production/publishing shortcuts. Specific checkpoint `docs/short-production-runs/2026-10-09-source95-step17b-mixed-framing-preview.md`.

### Original-source visual reaction insert without muting the dub (2026-10-09)

**Deployed and bounded real-render proven at SHA `b126e9cb2cc73afcc19d91998f16a9851d886641`** through the local media-worker `CreativeRenderRequest.videoReactionInserts` JSON property; no new operator action or external source is involved. Each insert has `sceneOrder`, `destinationStartTimeSeconds`, `destinationEndTimeSeconds` (original PLAY_SOURCE source-absolute clocks), `visualSourceStartTimeSeconds` (alternate VIDEO moment from the **same** original source), and `framing` currently `PORTRAIT_CENTER` or `FIT_BLUR`. The current contract allows at most **one** insert per render request, 0.2–6s contained within a PLAY_SOURCE. It overlays only the **moving picture** (no alternate audio), preserves the untouched original voice track at1.0x from input0, retains original source-audio word timing, then burns caption ASS after video composition. Unsupported type/window/framing rejected; original exact source segment audio trim unaffected.

Actual source95 real [#2672](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2672) generated `source95-step17c-higuruma-innocence-original-audio-yuji-reaction-v1-1080.mp4`. Read-only metadata [#2673](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2673) shows 6.945s MP4 /6.912s audio, identical to the original-dub no-insert control; packet check [#2675](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2675) found **zero gaps/overlaps/outliers** and exactly 331776 decoded 48k samples, with original baseline word indexes1690–1697 unchanged. Actual review [#2674](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2674) shows the formerly black overhead replaced with authentic moving Yuji close, and late [#2676](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2676) verifies original white `YOU'VE COMMITTED NO CRIME.` appears over Yuji at t6.05s. This is a **worker render/request capability**, not yet evidence of Java authoritative FinalPlan transport or full perceived audio QA. The final-plan materializer must be checked/extended safely before using the worker-only property in persistent production. See [source95 Step17C ledger](short-production-runs/2026-10-09-source95-step17c-reaction-cut-audio-preservation.md).

### Java FinalPlan visual-only original-dub insert transport (2026-10-09)

The Java final editorial Scene now optionally accepts `videoReactionInsert` on SOURCE_AUDIO. Validated 0.2–6s single inserts are forwarded through materialization into `CreativeRenderRequest.videoReactionInserts`, then copied by candidate-specific queue naming, stored request JSON and idempotent render revision. The source remains the same episode; original dubbed audio/word timestamps remain unchanged. Java refuses out-of-source/story windows or narration inserts and rechecks post-refinement source bounds. Older Java constructors remain supported and absent optional inserts are omitted from JSON so legacy job revisions stay stable.

Source code: `AnimeMomentHookFinalEditorialPlanSubmission.java`, `AnimeMomentHookFinalEditorialPlanService.java`, `AnimeMomentHookPipelineService.java`, `CreativeRenderRequest.java`, `SourceVideoReactionInsert.java`, `AnimeMomentHookBatchProductionService.java`, `MediaProcessingJobService.java`; new service/JSON/mapping regression tests. First deployment `f91b0743` passed 133 Spring tests; next revision with direct mapper test requires terminal deployment proof. See `docs/short-production-runs/2026-10-09-source95-step17d-creative-transport-and-duplicate-qa.md`.

**Final gate accepted (2026-10-09):** Local control [#2717](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2717) returned **134 Spring tests PASS** (new mapper class explicitly on local `-Dtest` allowlist), zero failures/errors, plus worker/bridge/control checks; [#2720](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2720) confirmed deployed SHA `77eadcfe1c367d73eeaa201568f6b05f388e758e`, API/media-worker/control agent up and Postgres healthy. No final source95 plan has been submitted. Per-shot focus and G9 remain a separate pending transport scope.

This does NOT yet prove manually authored per-shot videoShotEdits/focusX parity or typed G9 pictureGrade through Java queue; check these separately before full Short rendering.

### Step17E Java shot-focus authority and explicit G9 grading (2026-10-09)

**Transport implemented, focused local Spring tests PASS 138/138; local deployment SHA to verify before operational acceptance.** Unlike the older Java final-plan model, `AnimeMomentHookFinalEditorialPlanSubmission.Scene` now accepts optional source-absolute `videoShotEdits` (start/end, framing, normalized `focusX`, static motion) in addition to the separately approved one-off original-audio `videoReactionInsert`. Service validation requires finite 0–1 portrait focus, no focus on FIT_BLUR, 24 or fewer contiguous sorted intervals, no gaps or overlaps, exact coverage of the **actual materialized moving source clip**, all inside validated episode/story bounds. Missing manual shot edits mean the GPT scene framing takes precedence, **not auto-generated portrait crops**. For EXTERNAL editorial production only, the pipeline converts those exact source-absolute intervals to authoritative worker `VideoShotEdit` items, rechecks normalization boundaries and does not call cached `analyzeVideoShots`. Nonexternal/legacy pipelines keep current auto shot analysis.

`CreativeRenderRequest.java` now also has explicitly serialized optional `pictureGrade` and `renderProfile`; the local anime request factory sends **`PREMIUM_SDR_MAX_RICH` (G9)** and `STANDARD_1080` (1080x1920) rather than relying on the Python worker's implicit local-media default. Both are retained through Java scene/caption/reaction/shot normalization, candidate naming, persisted render-job JSON and content revision fingerprint. Other-source/non-anime requests retain previous default behavior. Nullable properties annotated `@JsonInclude(NON_NULL)` keep old persisted request JSON and historical render revisions stable. Source-aware actor audio1.0x and WhisperX word timing are not changed.

Focused test scope: `AnimeMomentHookReactionTransportTests` verifies exact source95 three-part Executioner's Sword focusX 0.72/0.30/0.52, intentional FIT_BLUR without cached override and invalid source-partition fail-closed. `AnimeMomentHookFinalEditorialPlanServiceTests` verifies approved wide+portrait segments and rejects uncovered source. `MediaProcessingJobServiceTests` verifies G9/profile JSON round-trip, revision changes and backward-compatible null fields. Existing `ops/control-agent-updater.ps1` local test allowlist includes those tests; updater evidence [#2732](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2732) **138 Spring tests PASS, zero errors/failures/skips**. First attempt #2724 failed only due to malformed Java test assertion escaping (fixed at commit `10f4a1c36fb9`), first retry suffered transient local git fetch 128; second retry #2730 successfully fetched, compiled and passed all 138 tests. Do not claim new deployed SHA until separate healthy readback.

**Not final-output signoff:** previously tested real media worker preview #2686/#2689 proves sword shot framing and #2645/#2647 proves FIT_BLUR/portrait switching and G9, but source95 full Java FinalPlan has not been submitted; no complete 16-scene/roughly 79s Short exists. Exact Java NARRATION_OVER_SOURCE integer `durationSeconds` can require an approved shot ending at t978.000 versus previously tested t977.850; resample last shot before final plan. Stage18 audio/caption checks and Stage19 full render/QA remain mandatory. See `docs/short-production-runs/2026-10-09-source95-step17e-production-parity.md`.

**Step17E acceptance update:** local [#2732](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2732) 138 focused Spring tests PASS and [#2735](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2735) healthy deployed SHA `10f4a1c36fb9560ba4c943f53c02b9d1e2e7ebef` (API, media worker, control agent up, PostgreSQL healthy). Actual original source frame @977.935 [#2736](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2736) preserves the full Higuruma face and sword through the Java-approved 5-second `973–978.000` shot boundary; [source95 shot preset draft](short-production-runs/2026-10-09-source95-step17e-authoritative-shot-preset-draft.json). These certify production-request parity and source framing **not** a fully rendered Short.

### Explicit QA-approved local final Short folder (2026-10-10 STAGED / NOT DEPLOYED)

**Purpose:** separate `generated/videos/` (every render/QA revision) from `generated/final/` (only the accepted per-candidate publication-ready master, exported after independent model QA). Renderer responses and persisted media jobs are **unchanged**: they continue to reference `generated/videos/<revision>.mp4`. No automatic publish, YouTube upload, render mutation or unverified promotion.

**Code staged:** `media-worker/app/final_short_promotion.py`, `media-worker/app/main.py` explicit `POST /api/v1/media/final-short/promote`; `control-agent/app.py` mutating `media.final-short.promote` with mandatory idempotency key; `media-worker/app/test_final_short_promotion.py` and `control-agent/test_app.py` tests; included in **local** updater gate `ops/control-agent-updater.ps1`. Request validates sourceContentId/candidateIndex and exact flat revision filename in `generated/videos/`, mediaJobId, `expectedSha256`, `qaStatus:PASS`, finite model-led `overallScore>=8.5`, `hookScore>=8`, `pacingScore>=8`, `criticalDefects:false`, `qaEvidencePath` under `docs/*.md`; Pydantic and deterministic filesystem guards reject invalid requests. Target stable filename `generated/final/content-{sourceContentId}-moment-hook-candidate-{candidateIndex}-final.mp4` with matching `.mp4.json` manifest. Copies locally via temp+atomic rename, independently verifies SHA of copied bytes, preserves source, idempotent if same SHA. If a **different** existing final revision exists, 409 until `expectedExistingSha256` explicitly matches current target hash. This guard prevents uploading job35 when the accepted version is job36, provided the agent uses the existing QA ledger for identity/hash.

**Deployment constraint:** source119 local 14s/2s episode WhisperX currently active; **do not redeploy/restart media worker or control agent during that process**. Implementation is source-staged, not tested/deployed/live yet; no folder copy/backfill was executed as part of this change. After local ASR reaches a safe terminal checkpoint, use the normal isolated local updater gate (including newly added regression tests), verify deployed SHA/healthy services, then promote known QA-passed source94 job36 / source95 job39 and inspect both manifests/hashes. Existing Spring/media-render paths remain compatible. User alone uploads any final master through Studio. See `docs/NEXT_SHORT_CREATION_SOP.md` Step26A.


### Media/render jobs

- `media.jobs`
- `media.job`
- `media.render`
- `media.render-repo-file`
- `media.rendered-access`
- `media.rendered-access-ensure`

`media.rendered-access` is read-only.

For locally present rendered Shorts, prefer the direct local review path first:
`review.artifacts` with `artifactType=GENERATED_VIDEO`, then
`review.metadata` / `review.frames`. This avoids unnecessary R2 use and has
been live-validated against generated Shorts.

`media.rendered-access` / `media.rendered-access-ensure` remain the
whole-file private bridge when a complete MP4 must be retrieved outside the
local review primitives.

`media.rendered-access-ensure` is the mutating rehydration path. If a finished
Short has aged out of R2 and is `LOCAL_ONLY`, this action requeues the
authoritative local MP4 for temporary R2 upload and a new private access link.

### GridShare / GPU lifecycle

Read-only / discovery:

- `gridshare.account`
- `gridshare.gpus`
- `gridshare.instances`
- `gridshare.instance.status`
- `gridshare.worker.bootstrap-status`
- `gridshare.worker.benchmark-status`

Mutating / lifecycle:

- `gridshare.instance.launch`
- `gridshare.launch-best-gpu`
- `gridshare.instance.stop`
- `gridshare.worker.bootstrap`
- `gridshare.worker.bootstrap-start`
- `gridshare.worker.upload-episode`
- `gridshare.worker.benchmark`
- `gridshare.worker.benchmark-start`
- `gridshare.worker.fetch-artifacts`
- `gridshare.worker.import-artifacts`
  - imports a fetched full-episode GPU WhisperX transcript into the persisted
    local transcript cache after validating the authoritative local source
    fingerprint;
  - promotes the fetched analysis proxy into the normal local
    `analysis-proxy` cache using the authoritative local source fingerprint;
  - makes expensive cloud preprocessing immediately reusable by normal
    editorial/review workflows.

Cloud GPU scratch storage is disposable. Important preprocessing outputs must be
copied back to durable local storage before a GPU is released.

Paid GPU execution must use observable start/status actions by default.
`bootstrap-status` and `benchmark-status` expose persisted local job state,
PID, inferred stage, elapsed time, log size/age/tail, live `nvidia-smi`
utilization/VRAM, active GPU compute processes, artifact counts/bytes, and
`stallSuspected`. A running instance alone is never proof of useful work.
When a paid GPU job fails or is reported stalled, stop the instance promptly
before debugging or retrying.

For anime creative discovery:
- use `local-media.search` to discover downloaded episodes before assuming a
  source is unavailable;
- downloaded-but-unprocessed episodes may be sent through the existing
  GridShare/episode preprocessing workflow;
- paid/cloud GPU preprocessing requires explicit user approval before launch;
- future chats may ask the user for a specific missing episode/season/anime when
  a concrete editorial hypothesis needs it.

## Notification execution isolation

Notification production/delivery is now isolated from long processing lanes:

- media-worker notifications -> dedicated media notification executor -> Spring
  notification outbox;
- control-agent task notifications -> dedicated control notification executor ->
  Spring notification outbox;
- explicit `notification.send` / `media.notification-test` controls ->
  dedicated control-agent notification issue loop;
- Spring outbox -> lightweight notification poll scheduler -> dedicated
  multi-thread delivery executor -> Telegram;
- Spring API/control-plane startup is not gated on media-worker startup.

The central outbox uses `FOR UPDATE SKIP LOCKED`; the poller fans out one
transactional claim per delivery worker, allowing true concurrent notification
delivery without duplicate claims.

Therefore media rendering, WhisperX, local preprocessing, GPU work, analytics
sync, and other long jobs must not be used as a reason for delaying a
user-facing notification.

All blockers, small or large, must be surfaced through `notification.send`.
Use ACTION_REQUIRED/APPROVAL_REQUIRED when the user must act or approve; use
INFO when no immediate action is required. This includes any code/platform
limitation that prevents ChatGPT from producing or verifying the desired Short
quality.

Routine internal media calls are intentionally silent on phone when the
persisted episode workflow already owns the meaningful lifecycle. This includes
WhisperX windows/cache checks/full-episode callbacks, subtitle extraction,
visual/shot review and review-artifact sampling. Logs/observability remain
available.


### YouTube analytics / feedback loop

Current OAuth mode is intentionally read-only:

- `youtube.readonly`
- `yt-analytics.readonly`

The platform does **not** currently request `youtube.upload` or
`youtube.force-ssl`.

Available control actions:

- `youtube.channels`
  - lists every YouTube channel owned by the current OAuth identity;
  - use this when a Google account owns both a personal channel and one or
    more Brand Account channels so analytics can be pinned to the intended
    channel ID instead of trusting API response order.
- `youtube.auth-test`
- `youtube.auth-url`
  - returns the one-time browser authorization URL.
- `youtube.auth-revoke`
  - explicitly revokes/deletes the stored OAuth credential before narrowing
    scopes; mutating external auth state.
- `youtube.analytics.status`
  - reports whether automatic read-only refresh is enabled plus cadence and
    recent-lookback configuration.
- `youtube.analytics.sync`
  - mutates the local analytics store and may idempotently create the
    read-only YouTube Reporting job used for reach data;
  - it never uploads, edits, schedules, publishes or deletes YouTube content;
  - `backfill=true` discovers the owned channel/uploads and refreshes all
    available historical Analytics data;
  - `backfill=false` refreshes the recent lookback window plus current
    lifetime snapshots/retention/traffic sources.
- `youtube.analytics.channel`
  - persisted channel summary; optional `days`, default 30.
- `youtube.analytics.videos`
  - persisted per-video comparison; optional `days`, default 30.
- `youtube.analytics.video`
  - one video's summary, daily series, snapshots, traffic sources and
    retention; requires `videoId`.
- `youtube.analytics.retention`
  - 100-point YouTube retention curve when available.
- `youtube.analytics.traffic-sources`
  - persisted traffic-source breakdown.
- `youtube.analytics.reach`
  - daily thumbnail impressions and thumbnail CTR from the YouTube Reporting
    API; optional `days`, default 30.

Freshness interpretation rule:

- use the newest `youtube_video_realtime_snapshots` / Data API
  `videos.list(statistics)` values as the current source for views, likes and
  comments on recent uploads;
- deep YouTube Analytics rows/snapshots can lag Studio/current totals by roughly
  48-72 hours, especially for the newest Short;
- engaged views, watch time, AVD, average percentage viewed, shares, subscriber
  gains/losses, traffic sources and retention remain deep-Analytics metrics, so
  label them as processed/lagging when their latest populated daily row is behind
  the current realtime snapshot;
- current-performance reviews must not treat the lagging deep summary as the
  current view/like/comment total when a newer realtime snapshot exists.

Analytics persistence currently includes:
- channel video catalog;
- daily engaged views/views/watch time/average duration/average percentage;
- likes/comments/shares/subscriber gains/losses;
- periodic Analytics total snapshots;
- near-real-time Data API snapshots for views/likes/comments because deep
  Analytics can lag by roughly 48-72 hours;
- retention curve points;
- traffic-source aggregates;
- daily thumbnail impressions and impression CTR from
  `channel_reach_basic_a1`.

`youtube.analytics.sync` also ensures the read-only Reporting API reach job
exists and imports any new downloadable reports. A new reach job may initially
return `WAITING_FOR_REPORT`; YouTube says the first generated report can take
up to about 24 hours, while historical reports for roughly the prior 30 days
are generated after a new job is scheduled.

Automatic read-only refresh is live and runtime-validated:
- enabled: true;
- cadence: 30 minutes;
- rolling refresh lookback: 14 days.

The first reach/CTR Reporting job exists and will be ingested automatically
when YouTube generates downloadable reports.

### YouTube publication

**2026-10-08 OAuth publication readiness, preparation only:** active branch now contains an explicit opt-in OAuth scope mode.

- `YOUTUBE_PUBLICATION_OAUTH_ENABLED=false` (default): requests **only** `youtube.readonly` and `yt-analytics.readonly`, as before.
- `YOUTUBE_PUBLICATION_OAUTH_ENABLED=true` (operator-controlled local environment setting, **not yet activated**): the authorization URL additionally requests `youtube.upload` and `youtube.force-ssl`. A new browser OAuth consent is needed; the existing read-only grant must not be assumed to expand by itself. This setting by itself **never** enables uploads.
- **OAuth phase 2 explicit consent (2026-10-08):** `youtube.auth-url` now accepts `args.publication=true` to return an URL with publishing scopes for a single intentional browser consent **without changing the default read-only flag**. Spring `GET /api/v1/youtube/oauth/start?publication=true` and `/oauth/authorize?publication=true` provide the equivalent route. OAuth callbacks must include an expiring, one-use cryptographic `state` and a fresh offline refresh token. `include_granted_scopes=true` requests incremental Google consent. The callback preserves the previous stored grant if no refresh token is returned. This must be validated in local updater and then by the user via Google browser.
- **Verified current read-only connection:** control issues #1840/#1841 returned HTTP 200 with exactly one owned channel, **Anime Moment Lab** ID `UCTRpUFj2JlOaEmprYFjaylw`. This does not prove newly granted upload scopes.
- **Validated local deployment:** issue #1850 returned healthy SHA `7d77d77f62b95b52ca76b970f51ed2a7f7fa3fc5`, and updater passed **99 Spring tests, 0 failures**. Dedicated browser OAuth entry: `http://localhost:8080/api/v1/youtube/oauth/authorize?publication=true` (on local host PC). **User Google consent and actual granted publishing scopes not yet verified**. A transient control URL generation attempt was blocked by tool safety checks. Neither publishing writer nor uploads were enabled.
- Google public-upload API project audit remains to be checked. YouTube privacy/update flow is only available after a separately user-authorized upload and with independent `YOUTUBE_PUBLICATION_WRITE_ENABLED=true`.
- `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` continues as the separate upload/publication write gate, left **off**.
- Existing `publication.*` actions and workers are unchanged, including human approval before public/scheduled finalization.
- Repository code + focused scope tests committed; **no compile/deploy/live OAuth or upload validation has been claimed** at this checkpoint.
- User explicitly chose existing dedicated **AI QA** as the release-score gate: >=8.5 overall, >=8 hook, >=8 pacing, no critical defects. Record PASS in `docs/GENERATED_SHORT_SCORES.md` before initiating any upload. **Do not build a redundant Java/database quality-score gate.** See `docs/YOUTUBE_PUBLICATION_READINESS.md` for full process, channel and audit prerequisites.
- The user explicitly requested continuing OAuth consent, **not uploading**; it is now appropriate to generate the opt-in publishing-scope link. Do not flip the writer flag or upload a review copy yet. Google API projects may be private-only until audit.


Publication code remains in the repository for later use, but writes are
currently disabled by default with
`YOUTUBE_PUBLICATION_WRITE_ENABLED=false`.

Existing publication control actions remain discoverable:

- `publication.prepare`
- `publication.get`
- `publication.queue`
- `publication.approve`
- `publication.retry`
- `publication.create-media-job`

While quality-validation mode is active, publication queue creation/approval/
retry and the upload/finalization worker fail closed. Do not re-enable YouTube
write scopes or publication writes until the user explicitly accepts the
production-quality gate.

Human approval remains authoritative for publication even after writes are
eventually restored.

## Dubbed-anime transcription providers

The existing dubbed-transcript HTTP/storage contract is provider-neutral.

Runtime configuration:
- `ANIME_DUB_TRANSCRIPTION_PROVIDER=local_whisperx|groq`;
- default: `local_whisperx`;
- Groq Free model default: `GROQ_TRANSCRIPTION_MODEL=whisper-large-v3`;
- Groq secret: `GROQ_API_KEY` (local runtime secret only; never commit);
- Groq base URL default:
  `https://api.groq.com/openai/v1`;
- current Groq experimental configuration identity:
  `GROQ_TRANSCRIPTION_CONFIG_VERSION=groq-v4-quality-wav-3chunk`.

The same endpoints remain authoritative:
- `POST /api/v1/media/local-episode/dub-transcript/cache-key`;
- `POST /api/v1/media/local-episode/dub-transcript/window`.

Groq experimental preprocessing currently uses the same 16 kHz mono
`pcm_s16le` WAV extraction as local WhisperX. Long-form configuration prefers
three ranges with 6-second overlap and supports up to three parallel Free-tier
requests. Responses are normalized into the same
`AnimeDubTranscript` / aligned-word persistence shape with
`engine=GROQ_WHISPER`, `model=whisper-large-v3` and nullable confidence.

Important quality boundary: persisted Groq timestamps are **not currently
timing-authoritative for production captions**. Caption-verification context
selects `WHISPER_X` timing explicitly. Groq rows remain available for lexical
comparison/diagnostics and future hybrid alignment work.

Cost invariant: Groq is Free-Plan-only for this project. Quota/rate-limit
exhaustion must defer/fail; never auto-upgrade, add billing, or switch to a paid
transcription provider without explicit user approval.

## Media-worker HTTP endpoints

Current media-worker routes:

- `POST /api/v1/media/review/audio`
- `POST /api/v1/media/review/audio-transcript`
- `POST /api/v1/media/review/audio-transcript-full`
- `POST /api/v1/media/local-episode/inspect`
- `POST /api/v1/media/local-episode/transcript`
- `POST /api/v1/media/local-episode/dub-transcript/cache-key`
- `POST /api/v1/media/local-episode/dub-transcript/window`
- `POST /api/v1/media/local-episode/gemini-video`
- `POST /api/v1/media/local-episode/dub-transcript`
- `POST /api/v1/media/local-episode/visual-context`
- `POST /api/v1/media/local-episode/shot-analysis`
- `POST /api/v1/media/assemble`
- `POST /api/v1/media/visual-finish-benchmark`
- `POST /api/v1/media/render-creative`

Prefer the corresponding control-agent action when one exists. Direct endpoint
use is mainly for local implementation/testing or when adding a deliberately
allowlisted control action.

### Visual finishing benchmark — DEPLOYED and runtime-validated

Active-branch code now exposes:

- control action: `media.visual-finish-benchmark`;
- media-worker endpoint: `POST /api/v1/media/visual-finish-benchmark`

Purpose:
- generate bounded 2160x3840 visual-only A/B clips from an already-generated
  local Short under `VIDEO_DIR`;
- compare deterministic finishing filters before committing to a full 4K
  production render;
- preserve source frame rate and BT.709 SDR metadata;
- exclude audio intentionally because the endpoint is a visual benchmark, not a
  deliverable master.

Current candidates:
- `lanczos`;
- `cas018` — Lanczos + CAS strength 0.18;
- `cas028` — Lanczos + CAS strength 0.28;
- `deband_cas018` — light deband + CAS 0.18.

Safety bounds:
- one range <=12 seconds;
- total requested source duration <=60 seconds;
- at most eight ranges and four candidates;
- inputs are restricted to simple generated-video names beneath `VIDEO_DIR`;
- outputs are written beneath `MEDIA_ROOT/finish-benchmarks`, outside the
  authoritative rendered-Short directory;
- benchmark task notifications are phone-silent.

Repository commits:
- endpoint: `539d597c81f9a67c2819e61a6b646cc3787cdf58`;
- media-worker focused guard tests:
  `43df8572adb38f5898f073ab0240302f54a9d026`;
- control action:
  `4e78abe4e2196a562d63493088a915e71b0941ce`;
- control-agent action tests:
  `a9c625fcd03a730edbcacd2a453475462f1a6e41`.



Control usage:

`media.visual-finish-benchmark`

with `args.payload` shaped like:

```json
{
  "inputName": "content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4",
  "ranges": [
    {"label":"hook","startTimeSeconds":1.0,"endTimeSeconds":3.0}
  ],
  "candidates": ["lanczos","cas018"]
}
```

This control action is mutating because it creates benchmark artifacts, but the
underlying media-worker task remains phone-silent by policy.

Runtime validation:
- first deployed benchmark/control SHA:
  `f209b269d17f48d2c2d5ded726c9869c34d12579`;
- local updater gate passed **96 Spring tests, 0 failures/errors**, plus the
  control-agent/media-worker component gates;
- control issue **#1549** successfully rendered 10 real 2160x3840 source94
  benchmark clips through `media.visual-finish-benchmark`;
- the runtime result reproduced the Phase 2 deterministic preference for
  `cas018` over plain Lanczos.

### Finish-benchmark review artifacts

The deployed review path also supports:

- artifact type: `FINISH_BENCHMARK`;
- `review.metadata`;
- `review.frames`.

Unlike normal GENERATED_VIDEO IDs, FINISH_BENCHMARK IDs may be a nested
**relative** path beneath `MEDIA_ROOT/finish-benchmarks`, for example:

`content-94-...-f262f56262/cas018/hook.mp4`

The resolver rejects absolute paths and any `..` escape before confirming the
resolved file remains under the approved benchmark root.

Repository commits:
- benchmark review root/type:
  `617fad58bcf8751e109c014624089a4af0f4c6d3`;
- control-agent artifact-type support:
  `9b4d5ca91a7cdee50ad2c8d350bf3ea8c8b5665d`;
- path-confinement test:
  `bd81fa305b0cbf28ddd502aa16c952b732608214`;
- control review-frame test:
  `7ad42d0ba9a6ee9832d1b4e69ed239410efab79e`.

Review-bridge deployed SHA:
`7ad42d0ba9a6ee9832d1b4e69ed239410efab79e`.

Local updater again passed **96 Spring tests, 0 failures/errors**, the media
worker/control-agent gates, and healthy stack deployment.

Live validation:
- `review.frames` successfully returned real JPEG frames for source94 Lanczos
  and CAS 0.18 benchmark clips through control issues #1553-#1556;
- `review.metadata` on the CAS 0.18 action clip through issue #1559 returned
  2160x3840, 24000/1001, 2.002s, no audio, and fingerprint
  `de3560c9ae7b40f20294bc443a632075d3064da19ccf57694eeba033244d365a`.

The benchmark artifacts are visual-only test material and must never be treated
as publication-ready or authoritative rendered Shorts.

### Full-length visual finish master — DEPLOYED and runtime-validated

The platform exposes:

- control action: `media.visual-finish-master`;
- media-worker endpoint: `POST /api/v1/media/visual-finish-master`;
- review artifact type: `FINISH_MASTER`.

Purpose:
- create one isolated full-length 2160x3840 comparison master from an already
  accepted generated Short;
- leave the authoritative `MEDIA_ROOT/videos` file untouched;
- preserve the accepted audio stream by FFmpeg stream copy rather than
  re-encoding it;
- preserve native source cadence while applying an accepted deterministic
  finishing profile;
- recover/reuse a valid expensive finish master after a post-encode control
  failure instead of blindly rendering it again.

Request contract:

```json
{
  "inputName": "content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4",
  "outputName": "content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b-4k-cas018-phase4.mp4",
  "profile": "cas018",
  "expectedInputSha256": "28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d"
}
```

Safety/invariants:
- input is confined to the authoritative generated-video directory;
- output is confined to `MEDIA_ROOT/finish-masters`;
- output name may not reuse the input name;
- caller must supply the exact expected input SHA-256 and the worker fails
  closed on mismatch before any FFmpeg render/reuse decision;
- accepted profiles are only `lanczos` and `cas018`; experimental
  `cas028` / global-deband profiles are rejected;
- current Phase 4 profile uses 2160x3840 Lanczos + CAS 0.18, libx264,
  CRF 15, veryfast, yuv420p, BT.709 / TV range;
- audio uses `-c:a copy`;
- a missing output is rendered once;
- an **existing** output is never blindly overwritten: it is accepted only
  after the input SHA still matches and the existing output passes duration,
  source-frame-rate, 2160x3840-resolution and audio-presence validation, then
  the output is hashed and returned with `reusedExisting=true`;
- post-encode probe/hash has bounded retry for transient bind-mount settling;
- output remains a non-authoritative comparison artifact and this action does
  not promote it to R2/publication storage;
- the internal media task is phone-silent; explicit phase notifications remain
  the user-facing checkpoint.

Review:
- `review.metadata`, `review.frames`, and `review.loudness` accept
  `artifactType=FINISH_MASTER`;
- FINISH_MASTER IDs are flat file names under the isolated finish-master root.

Repository implementation lineage:
- media-worker full-master endpoint:
  `2faa3ae981b842515eff0c06230f2db6a73ccf67`;
- finish-master review root:
  `0681dfcf5810c1eb056a57c77fb9c6c56533603c`;
- control action:
  `1cd21cd5c38d437f231a47355977bbc0d9ffd25e`;
- endpoint tests:
  `9a12d3a9ddbc0ea795246079b97ed5f8aa74765e`;
- updater visual-finishing test gate:
  `be4266a0f5337438f669fc9173664b7f51e11f32`;
- review path test:
  `771c6f11e84a6bdd22b5020a7821a35f3c061705`;
- control/review tests:
  `823b1ec46552f2b1f977f1b9e25c0f44d69c6151`;
- existing-output recovery:
  `5f25a10f7f2d1f989ad200cfc6952da1b5cf94ab`;
- recovery tests:
  `29a200640d31856c93b1a6c1809463f3201e24aa`;
- safe post-finalization error detail:
  `a09c66f8d08ad6b0c827af21e159d17df30bd61d`;
- duplicate task elapsedSeconds fix:
  `62e75f8ba8221c8f84b74bf162ff448739471413`;
- completion metadata regression test:
  `05cf6d476535a8dafd4f909b267934dd6f6e8954`.

Runtime validation:
- final deployed SHA:
  `05cf6d476535a8dafd4f909b267934dd6f6e8954`;
- local updater gate passed **96 Spring tests with 0 failures/errors** plus
  control-agent, media-worker visual-finishing/review, and media-bridge tests;
- source94 full 4K comparison master:
  `content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b-4k-cas018-phase4.mp4`;
- output SHA-256:
  `acf2058100d1bfb95ea3541f349992b32aa24ed2b4e7782a9bcdac8e0f1f29ef`;
- review fingerprint:
  `0845817ef7630c2e31917bc9add01f6e912ae51c2485a6687ac2b6282c4257b7`;
- metadata: 2160x3840, 24000/1001, 86.959s, audio present,
  197,026,883 bytes;
- loudness: -14.51 LUFS / -1.72 dBTP / 5.8 LU LRA / -25.12 LUFS
  threshold;
- final recovery issue #1599 returned HTTP 200 in 1.247s with
  `reusedExisting=true`, proving the valid expensive master was not re-encoded;
- final metadata #1602 and loudness #1601 both passed.

This is a **comparison/validation capability**, not yet the normal final-delivery
pipeline. Do not point rendered-access, R2 or publication identity at
FINISH_MASTER until the versioned production-quality render path has been
implemented and accepted.

### Creative narration baseline — 2026-10-07

- local creative narration uses Kokoro by default;
- accepted anime engagement narrator: `am_michael`;
- media-worker and Docker Compose fallbacks are aligned to `am_michael`;
- Kokoro engine speed remains 1.0 unless an explicit render policy says otherwise;
- current Anime Moment Hook pipeline playback rate is 1.0x;
- `NARRATION_OVER_SOURCE` mutes anime source audio and renders only generated narration;
- `SOURCE_AUDIO` preserves original anime audio and never receives generated voiceover.

## Important Spring endpoint families

Key application surfaces include:

- `/api/v1/admin/anime/**`
  - anime admin/media-job and rendered-access operations.
- `/api/v1/anime-source-content/**`
  - episode workflow, transcript/editorial/candidate/final-plan operations.
- `/api/v1/notifications/events`
  - generalized persistent platform notification intake.
- `/api/v1/youtube/**`
  - YouTube OAuth/authentication surfaces.
- `/api/v1/publications/**`
  - publication state/actions.
- `/actuator/health`
  - deployment health check used by the updater.

The control-agent catalog above is the preferred ChatGPT-facing interface for
these local endpoints.

## Analysis-proxy capability

Analysis proxies are a first-class editorial review tool.

Future chats can:

1. list approved proxy artifacts with `review.artifacts`;
2. inspect metadata with `review.metadata`;
3. retrieve exact timestamped frames with `review.frames`;
4. inspect shot windows with `review.shots`;
5. use `local-media.visual-context` / `local-media.shot-analysis` on the
   original local episode when final high-resolution validation is needed.

Do not assume a transcript is enough for visual editorial decisions.

## Rendered Short / R2 access capability

Local storage is the authoritative store.

R2 exists only to make selected files temporarily accessible to ChatGPT/the
user's phone.

For rendered Shorts:

1. the completed MP4 must exist locally before upload;
2. the private R2 copy is temporary;
3. default/max R2 retention is 72 hours;
4. cleanup verifies the local file before deleting R2;
5. after deletion the artifact becomes `LOCAL_ONLY`;
6. if remote access is needed later, use
   `media.rendered-access-ensure` to upload the local file again;
7. use `media.rendered-access` to obtain current status/new signed access.

Never treat R2 as the primary or only durable copy.

See:

- `docs/RENDERED_SHORT_ACCESS.md`
- `docs/R2_COST_GUARD.md`

## Phone notification capability

The generalized PostgreSQL notification outbox and Telegram provider are the
single user-facing notification mechanism.

Current supported notification use includes:

- media job lifecycle;
- media-worker task STARTED/COMPLETED/FAILED;
- GridShare/GPU task STARTED/COMPLETED/FAILED;
- episode preprocessing milestone notifications: QUEUED, first STARTED,
  CAPTION_VALIDATION waiting, terminal COMPLETED/READY, and terminal FAILED;
- rendered Short ready/watch links;
- ChatGPT information/approval/action requests;
- R2 storage/operation safety warnings and blocks.

Use `notification.send` instead of inventing a second notification path.

## Before asking the user to do something manually

Check this index first.

Examples:

- need current code deployed -> check listener heartbeat, then
  `control-agent.update`;
- need deploy progress -> `control-agent.update-status`;
- need a proxy/frame/shot -> review actions;
- need original episode shot validation -> local-media actions;
- need a finished Short -> `media.rendered-access`;
- R2 copy expired -> `media.rendered-access-ensure`;
- need cloud preprocessing -> GridShare actions;
- need user approval/attention -> `notification.send`;
- need current channel/video performance -> YouTube analytics actions;
- need retention/traffic-source diagnosis -> per-video analytics actions;
- need publication state/action -> publication actions (writes currently
  disabled during quality validation).

Only ask the user for an operation when the required capability genuinely is
not available or requires explicit user permission.


### GridShare SSH automation key

GridShare does not use the user's personal SSH key.

The control agent maintains a dedicated ED25519 automation keypair under its
private persistent state directory:

- generated automatically with no passphrase;
- private key mode forced to `0600`;
- public key supplied on every GridShare instance launch;
- matching private key used for all SSH/SCP operations;
- never committed to Git;
- independent from Windows-mounted personal SSH keys.

This avoids Windows bind-mount permission issues and avoids requiring a user's
personal SSH-key passphrase for unattended GPU work.

Future chats should use the normal GridShare control actions and should not ask
the user for an SSH passphrase or manually generated GridShare key.


### GridShare relay host-key isolation

GridShare relay host/port combinations can be reused across different
ephemeral instances. A single shared OpenSSH `known_hosts` file therefore
creates false host-key-change alarms when a new instance inherits an old relay
endpoint.

The control agent uses one private known-hosts file per GridShare instance.
`StrictHostKeyChecking=accept-new` accepts the first host key for that
specific instance, and subsequent SSH/SCP calls for the same instance must
continue matching it.

Do not disable SSH host-key checking globally to work around relay reuse.


## Automatic GPU audio finalization

`gridshare.worker.benchmark-start` now owns the complete paid-GPU audio
lifecycle. For normal preprocessing it requires:

- `instanceId`
- `remoteRelativePath`
- `sourceContentId`
- `sourceRelativePath`
- optional `artifactKey`

When the remote benchmark actually exits successfully, the control agent
automatically fetches the transcript/summary/proxy artifacts, verifies them
locally, stops the GridShare instance, then imports the local artifacts into the
normal pipeline.

`gridshare.worker.fetch-artifacts` has a hard cost-safety invariant: once the
required bundle is verified locally it always stops the paid GPU. There is no
normal `stopAfterFetch=false` escape hatch.

If remote preprocessing fails, the control agent attempts to stop the GPU
automatically. If artifact retrieval fails after bounded retries, the control
agent also stops the GPU and reports failure rather than leaving it billable.

Observable GPU `bootstrap-start` and `benchmark-start` notifications now
represent the actual background lifecycle. STARTED is emitted when launched;
terminal COMPLETED/FAILED is emitted by the background lifecycle, not when the
start API merely returns 202.

## Proxy-first GPU preprocessing

The approved GPU preprocessing transfer path is now:

1. `episode.analysis-proxy` — create/reuse the small proxy locally;
2. `gridshare.worker.upload-analysis-proxy` — copy the approved proxy file
   from `ANALYSIS_PROXY_ROOT` to the GPU scratch media directory with SHA-256
   verification;
3. `gridshare.worker.benchmark-start` — run full-episode WhisperX/proxy
   preprocessing on the uploaded proxy;
4. `gridshare.worker.fetch-artifacts`;
5. `gridshare.worker.import-artifacts` — rebind the transcript to the
   authoritative original source fingerprint and transcription config.

Analysis proxy v2 compresses video but uses `-c:a copy`; GPU WhisperX must not
use a lossy 96 kbps re-encode of the dub.

The original local episode is never replaced by the proxy and remains
authoritative for final rendering.

## Durable local anime-library discovery

The local anime source library is configured by `ANIME_MEDIA_HOST_PATH`
(repository default `./local-media`) and is mounted read-only at
`/app/local-media` inside the media worker and Content Control Agent.

ChatGPT should normally use `local-media.search` and the source-content
workflow rather than asking the user for the host path.

As of 2026-10-05, `local-media.search` confirmed JJK Season 3 Part 1
S03E01-S03E12 English-dub 1080p files are present in this mounted library.

See `docs/FUTURE_CHAT_HANDOFF.md` for the mandatory rule requiring future
sessions to persist newly discovered source locations, reusable IDs, cache
state, capabilities and other cross-chat facts.


### Whole-episode dubbed transcript correctness

Anime production treats the persisted preprocessing transcript's aligned word
indexes/timestamps as authoritative. Embedded subtitle and closed-caption
wording is advisory only and must not blindly overwrite the English dub
transcript.

Before an episode can enter normal editorial production, the full episode must
have a READY persisted transcript verification covering every aligned baseline
word.
Future Shorts reuse this verified whole-episode artifact rather than correcting
only the selected clip.


### Temporary analysis-proxy remote review access

Whole persisted analysis proxies can be temporarily mirrored to private guarded R2 for ChatGPT review while the local proxy remains authoritative.

Control actions:
- `episode.analysis-proxy-remote-ensure` (mutating, requires `sourceContentId`) — upload/reuse the local proxy and return signed review access;
- `episode.analysis-proxy-remote-access` (read-only, requires `sourceContentId`) — inspect current remote state/access;
- `episode.analysis-proxy-remote-delete` (mutating, requires `sourceContentId`) — immediately remove the R2 copy after verifying the local proxy.

Default/max proxy TTL is 96 hours (4 days). Expired/deleted proxies can be re-added from local without repeating preprocessing. Rendered-Short retention remains independently capped at 72 hours.


## ChatGPT media bridge — not yet operational

R2 remote access currently provides private temporary object access, but a signed MP4/MP3 URL is not itself proof that ChatGPT can consume the artifact as audio/video.

The platform is adding a dedicated narrow read-only media bridge. Until its first real media round trip is validated:
- do not claim ChatGPT can inspect an R2-only rendered Short as video/audio;
- do not mark caption words verified from URL/base64-only evidence;
- continue using the existing R2/local lifecycle and review extraction primitives;
- treat `docs/CHATGPT_MEDIA_BRIDGE.md` as the design authority for this capability.



### Local MCP media bridge — deployed / tunnel pending

The local stack now includes:
- `content-platform-media-bridge`;
- host loopback `127.0.0.1:8092`;
- Streamable HTTP MCP path `/mcp`;
- `get_analysis_proxy_audio` -> actual MCP audio/mpeg content for any exact in-artifact time range; no application hard cap;
- `get_review_frames` -> actual MCP image content;
- `get_review_metadata`.

The service delegates to the existing allowlisted media-worker review endpoints
and therefore does not accept arbitrary filesystem paths or arbitrary URLs.
The tunnel-visible bridge additionally defaults
`MEDIA_BRIDGE_ALLOWED_ARTIFACT_TYPES=ANALYSIS_PROXY`, so MCP access resolves
only beneath the worker's approved `/app/analysis-proxy` root unless a broader
artifact scope is explicitly configured.

Repository support also includes optional service `media-bridge-tunnel` using
OpenAI's official tunnel-client. When local `.env` contains both
`CONTENT_PLATFORM_MCP_TUNNEL_ID` and
`CONTENT_PLATFORM_MCP_TUNNEL_API_KEY`, the updater starts the tunnel
automatically. Secrets must remain local and must not be committed or pasted
into chat.

The bridge is not yet ChatGPT-callable until the one-time Secure MCP
Tunnel/app association is completed. A direct Desktop Server URL attempt using
`http://127.0.0.1:8092/mcp` failed as expected because ChatGPT does not
directly reach developer-machine loopback MCP servers. Use the **Tunnel** tab in
Create MCP App; do not retry localhost as a Server URL.



## Temporary phone-to-ChatGPT media handoff — current

Current review workflow does not require MCP to continue.

Supported temporary path:
- rendered Short or explicitly approved whole analysis proxy is mirrored to guarded private R2;
- platform issues a short-lived private signed GET URL;
- Telegram presents the user-facing action;
- user downloads the actual MP4 on the phone;
- user uploads that MP4 directly into ChatGPT for full media inspection.

Rendered Short phone action: existing `Watch Short`.
Analysis proxy phone action: accepted `Download Proxy` requirement, pending implementation/runtime validation.

This workflow preserves local authority and all existing R2 cost/retention guards.
Do not expose permanent R2 credentials to the phone and do not require a
third-party Cloudflare/R2 app.

MCP remains a future autonomy layer for removing the manual download/upload step.

### Groq full-episode PCM-WAV chunking and MCP runtime profile — 2026-10-06

Dubbed-anime Groq diagnostic preprocessing now has a quality-first full-episode
strategy using the same audio extraction format as local WhisperX:

- single 16 kHz mono `pcm_s16le` WAV request when the prepared file is safely
  below the Groq Free upload ceiling;
- otherwise 2 equal-duration PCM-WAV chunks with 6-second overlap;
- otherwise 3 PCM-WAV chunks with 6-second overlap;
- maximum concurrent Groq requests for those chunks: 3;
- overlap words are deterministically owned by the midpoint of the shared
  6-second region before absolute timestamp reindexing;
- no AAC/lossy size fallback;
- persistence remains the existing full-episode AnimeDubTranscript contract.

The local deployment gate runs app.test_groq_transcriber and
app.test_local_episode in addition to the existing media-worker validation.

MCP review runtime is on-demand:
- docker-compose.yml puts media-bridge under the media-bridge-tunnel profile;
- CONTENT_PLATFORM_MCP_TUNNEL_ENABLED defaults to false;
- the updater removes content-platform-media-bridge and
  content-platform-media-bridge-tunnel when the flag is false or credentials are
  incomplete;
- when the flag is true and both tunnel credentials are present, the updater
  starts both services together;
- the source, images and Compose definitions are retained for future direct
  ChatGPT media review;
- updater logs include a contentplatform Docker container inventory after
  runtime reconciliation.


### Groq WAV parity quality result — 2026-10-06

The deployed full-episode Groq diagnostic has now been tested on source 87 using
the exact WhisperX-style 16 kHz mono pcm_s16le WAV extraction. The known
approximately 285-295 second doctor/Shoko dialogue was still omitted. Treat this
as evidence that the observed completeness defect is not a FLAC-vs-WAV issue.

Operational rule:
- `local-media.dub-transcript-full` remains diagnostic only;
- avoid repeated full-episode Groq calls for the same hypothesis because they
  consume Free quota;
- production verification remains locked to `WHISPER_X` timing/coverage;
- Groq is lexical supporting evidence;
- ChatGPT remains responsible for explicit word-by-word, two-pass full-episode
  caption validation before READY.

## Notification delivery diagnostics and fail-fast control lane — 2026-10-07

The notification/control plane now has two read-only diagnostic actions:

- `notification.status` — returns safe Telegram/outbox health including
  configured/not-configured flags, PENDING/RETRY/FAILED/DELIVERED counts,
  oldest undelivered event and latest delivery error;
- `notification.event` with `args.eventId` — returns the delivery state,
  attempts, retry time/error and delivered timestamp for one outbox event.

Both actions are priority-side-channel operations. Priority HTTP actions have a
separate 10-second default timeout
(`CONTENT_CONTROL_PRIORITY_REQUEST_TIMEOUT_SECONDS`) and must never inherit
the 30-minute timeout intended for long media/control work.

For the single-owner Telegram bot, notification delivery defaults to one
dispatcher worker. The 2-second poll cadence intentionally favors reliable
ordered delivery over concurrent bursts into one private chat.

A returned `PENDING` event from `notification.send` is an outbox acceptance
state, not proof of Telegram delivery. Always use the diagnostic actions when
final delivery state matters.

## Control-agent dead-poll recovery fallback — 2026-10-07

The Telegram/control incident on 2026-10-07 established an additional recovery
boundary for the local control plane.

A container restart alone is not sufficient evidence of recovery. After
restarting `content-platform-control-agent`, create a harmless fresh control
probe and verify that it receives a `CONTENT CONTROL PROCESSING` comment. If a
fresh priority probe **and** a fresh non-priority/local-only probe remain
untouched, treat the control agent as non-polling rather than merely blocked on
one Spring/media request.

When the control agent cannot consume its own update request, the supported
fallback is the installed one-shot updater:

```powershell
$root = Join-Path $env:LOCALAPPDATA "ContentPlatform\Updater"
$config = Get-Content (Join-Path $root "config.json") -Raw | ConvertFrom-Json

@{
    requestedAtEpoch = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    requestedRef     = [string]$config.branch
    reason           = "Recover Content Platform control plane"
} | ConvertTo-Json | Set-Content `
    -LiteralPath (Join-Path $root "update-request.json") `
    -Encoding UTF8

powershell -ExecutionPolicy Bypass -File "$root\run-control-agent-update-once.ps1"
```

The fallback still uses the isolated deployment clone and normal validation /
rollback path; it is not a bypass around testing.

Live validation from this incident:

- deployed SHA `0734cb4f7a64c2275dfdd87c7a4a40e131fa8cbc`;
- 94 tests, 0 failures/errors;
- updater returned `IDLE`;
- Spring API, control agent, media worker and PostgreSQL were healthy;
- Telegram status: 0 PENDING, 0 RETRY, 0 FAILED, 405 DELIVERED;
- historical event 397: DELIVERED on attempt 1;
- fresh smoke event 406: DELIVERED on attempt 1.

Therefore an outbox `PENDING` response must not be conflated with a stuck
Telegram provider message, and lack of a control result must not be conflated
with a failed notification. Diagnose the control plane and outbox/provider state
independently.


### Final editorial plans may use intentional flashbacks/replays — 2026-10-07

External GPT/ChatGPT final editorial plans are ordered by **output scene order**,
not by monotonically increasing timestamps inside one episode.

The final-plan validator therefore permits a later output scene to select an
earlier source timestamp when the edit intentionally flashes back, replays a
receipt, or otherwise uses non-linear source chronology. Each selected range
must still:
- stay inside the declared story envelope;
- satisfy its own source/narration duration and dialogue-boundary rules;
- use explicit contiguous output scene order;
- preserve the existing source-caption verification contract.

This matches the media worker, which already preserves intentional flashbacks /
replays while preventing accidental forward overlap. The old Java-only
monotonic-timestamp validator was removed in commits
`35fe2125500fcbfbb68947ad27585973957bd0e0`,
`7ff842038f2b0f608ba4f9047d9543aa0d7f8daa` and
`4670bd1123413b24e3b5f6116bc3bd4003e8bb58`.

Local updater validation passed **94 Spring tests, 0 failures / 0 errors**, plus
the existing control-agent/media-worker/media-bridge gates, and deployed SHA
`4670bd1123413b24e3b5f6116bc3bd4003e8bb58` successfully.

Do not weaken a stronger engagement edit merely to keep episode timestamps
monotonic. Non-linear editorial order is supported; accidental overlap and
invalid scene ranges remain rejected/normalized.


### Shot-edit framing precedence — 2026-10-07

For creative anime rendering, `videoShotEdits` take precedence over a scene's
fallback `visual.framing` in both `PLAY_SOURCE` and
`NARRATION_OVER_SOURCE`.

Current behavior:
- when shot edits exist, the media worker renders the shot-aware 3:4 portrait
  foreground over the blurred 9:16 background;
- `focusX` controls the precise horizontal crop center;
- `PAN_LEFT` / `PAN_RIGHT` animate that portrait crop around the detected
  subject;
- scene-level `PORTRAIT_LEFT/CENTER/RIGHT` or `FIT_BLUR` is consulted only
  when no shot edits exist for that scene.

Operational implication:
- do not assume setting a scene to `FIT_BLUR` will preserve the full source
  composition if cached/generated `videoShotEdits` are also present;
- if a future shot genuinely requires full-source/FIT_BLUR composition, either
  suppress/override shot edits for that scene or add an explicit wide-safe
  shot-edit mode before rendering;
- this is not a blocker for source94 Stage 17: direct proxy-frame review found
  all selected scenes readable with the current portrait-first shot edits.


### Rendered-access master identity reconciliation — 2026-10-07

`media.rendered-access-ensure` is also the authoritative reconciliation action
when an artifact is already `AVAILABLE`.

It now verifies that the stored remote artifact size and SHA-256 fingerprint
still match the authoritative local completed MP4. If the local master was
revised in place after the original R2 upload, ensure-access changes the
artifact to `PENDING` so the existing guarded R2 sync overwrites the stale
private object. No stale signed URL is returned during that reconciliation.

A matching AVAILABLE artifact is left untouched. Artifact-ready notification
deduplication is keyed by media job plus artifact fingerprint, allowing a
genuinely revised master to produce a new ready/watch event without producing
duplicate ready messages when identical bytes are merely rehydrated after
normal R2 expiry.

This preserves all existing local-first retention, private-bucket and R2
storage/operation cost guards.


#### Live source94 reconciliation proof — 2026-10-07

The AVAILABLE-identity reconciliation was validated end to end against source94
media job #30:

- local updater deployment request #1525 completed through the normal local
  build/test/rollback gate;
- deployed runtime SHA:
  `ab72dfbb5ed4a767a1f76dca4e16cf74b0891b45`;
- Spring gate: **96 tests, 0 failures, 0 errors, 0 skipped**, with the existing
  control-agent, media-worker notification/review and media-bridge gates also
  passing;
- control issue #1531 called `media.rendered-access-ensure` against the stale
  AVAILABLE pre-mastering object and received `PENDING` with no signed review
  URL, proving stale access was suppressed before replacement;
- after guarded R2 sync, control issue #1535 returned `AVAILABLE`,
  **35,698,219 bytes**, content SHA-256
  `28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d`;
- the current final MP4 attachment independently hashes to the same SHA-256;
- control issue #1536 reran ensure-access and left the matching artifact
  AVAILABLE, proving unchanged bytes are not requeued;
- the resulting ARTIFACT_READY event **#532**, titled `🎬 Short ready`, was
  confirmed **DELIVERED** on attempt 1 with no delivery error by control issue
  #1537.

This validates the full stale-remote-to-current-master repair path without a new
creative render and without relaxing any R2 cost/retention guard.


### Creative picture grading — DEPLOYED — 2026-10-08

`CreativeRenderRequest` now accepts:

`pictureGrade`

Supported values:
- `NONE`;
- `PREMIUM_SDR_LIGHT`;
- `PREMIUM_SDR_CINEMATIC`;
- `PREMIUM_SDR_RICH`.

Behavior:
- deterministic source-picture grading;
- applied before vertical framing/composition;
- applied before ASS source-dialogue / creator-caption burn;
- moving `PLAY_SOURCE` and `NARRATION_OVER_SOURCE` paths are supported;
- unknown values fail closed with HTTP 400;
- output keeps the existing BT.709 / TV-range encode contract;
- no auto exposure, auto white-balance, frame-adaptive contrast or fake HDR.

Current source94 bounded winner:
`PREMIUM_SDR_RICH`.

Current deployed SHA:
`e5a04bd1a9a4314bf0f86cc75cb9210465e2fb31`.

Relevant implementation lineage:
- named grade profiles:
  `cf9aef302f44f239daf3b8165f4cda292bcbbf04`;
- grade propagation before captions:
  `40a1cf65a68d6f8110421d29f3d89a7417641184`;
- focused tests:
  `469554c591a8c5fb4365ed3b4884a4c59eccfdc7`;
- local updater grading gate:
  `d5c5a54ba5bde74446338ae82276ff4ef82e2551`;
- rich profile:
  `80bdfd335bfa41545e056017ee2630c0d17ca18a`;
- rich profile test:
  `b47f0cd004150f5083e52116ef07354fcab0cfc5`.

This capability is currently validated on the bounded source94 Phase 5B test.
It is not yet the default production grade for every Short.


### Bounded VIDEO focus/zoom camera motion — DEPLOYED — 2026-10-08

The media-worker creative-render request now supports optional VIDEO
`CreativeVisual` fields:

- `focusX`: normalized 0.0–1.0;
- `focusY`: normalized 0.0–1.0;
- `zoomScale`: 1.0–1.15.

For VIDEO `COVER_CROP`, supported motion now also includes:
- `PUSH_IN`;
- `PULL_OUT`.

Behavior:
- motion uses deterministic smoothstep easing;
- focus is fixed for the scene rather than recomputed each frame;
- captions are still burned after picture grade/framing;
- native source frame rate is preserved;
- PUSH_IN/PULL_OUT requires COVER_CROP and zoomScale > 1.0;
- PORTRAIT wide/context shots keep the existing safe behavior.

This capability is currently validated through the bounded source94 Phase 5C
experiment. The Java production CreativeVisual record has **not yet** been
expanded with these fields; normal Java-authored production plans therefore do
not emit them yet. This is intentional until the bounded visual language is
fully accepted.

Repository lineage:
- implementation:
  `b215be862444008ed55f25338fc54978af2110cc`;
- focused tests:
  `813103c209baa0ec448b2f6cb674a71f13213362`;
- updater gate:
  `1d9af4972ea4d6e46f66b68373e3a4277f3278a1`;
- deployed validation/request SHA:
  `9da2117a2a5a95a342ba741756501941d117fbca`.

## Native-4K bounded creative render and generated-video watch access — 2026-10-08

The media-worker creative-render request has an additive `renderProfile`
contract. Existing callers default to `STANDARD_1080` and keep the established
1080x1920 behavior unchanged.

The bounded technical-quality profile is:

- `PREMIUM_4K_CAS018`;
- native final canvas: **2160x3840**;
- source video is composed directly to the 4K canvas rather than rendering a
  1080 master and upscaling it afterward;
- current source94 winner `PREMIUM_SDR_RICH` remains picture-only and is
  applied before captions;
- CAS detail finishing uses `cas=strength=0.18` at the final picture canvas;
- CAS runs **before ASS caption burn**, so caption glyphs/colors are not
  sharpened or recolored;
- ASS PlayRes, font size, outline, shadow, safe margins and positions scale from
  the existing 1080x1920 authoring coordinates to the final canvas;
- the bounded local x264 profile uses CRF 17, `veryfast`, and two encoder
  threads to keep native 4K viable on the local 8 GB machine;
- FFmpeg failures expose the process return code in addition to the stderr tail.

For safety, `PREMIUM_4K_CAS018` currently fails closed unless every scene is a
moving `PLAY_SOURCE` or `NARRATION_OVER_SOURCE` scene. The Java production
CreativeRenderRequest/CreativeVisual path has not been promoted to this profile
yet; the full source94 Short therefore remains on the accepted production
contract until bounded validation is complete.

### Guarded whole-file access for bounded generated-video experiments

Control action:

`media.generated-video-access-ensure`

Required argument:

`outputFileName`

Optional argument:

`durationSeconds`

The action registers an explicitly selected local
`generated/videos/<name>.mp4` as a completed `REVIEW_ARTIFACT` media job and
then reuses the existing rendered-short access subsystem.

Important invariants:
- the local generated MP4 remains authoritative;
- only an existing MP4 under the approved generated-video root is accepted;
- review artifacts are not production `CREATIVE_RENDER` jobs and do not gain
  source/candidate/publication identity;
- private R2 storage, SHA-256 reconciliation, signed URLs, operation budgets,
  storage caps, retry behavior and remote cleanup remain the same as normal
  rendered-short review access;
- remote retention remains bounded by the existing 72-hour absolute maximum;
- this capability exists only to let a human watch bounded comparison renders
  without promoting them into the production pipeline.

### Actual OAuth grant scope diagnostic — 2026-10-08

- Spring: `GET /api/v1/youtube/oauth/granted-scopes`.
- ChatGPT control: **`youtube.auth-scopes`**, empty `args`, read-only.
- The server introspects the **actual stored Google access token** over HTTPS using tokeninfo POST; returns `grantedScopes`, `uploadScopeGranted`, `manageScopeGranted`, `publishingScopesGranted`, and `authorized`. Never returns the token or refresh token. Scope list is not proof of successful YouTube API public visibility; the Cloud API project's audit/visibility status remains a separate prerequisite.
- User confirmed browser consent completion; live `youtube.auth-test`/#1854 and `youtube.channels`/#1855 showed exactly Anime Moment Lab `UCTRpUFj2JlOaEmprYFjaylw`. Diagnostic code is newly committed; do not claim live `youtube.auth-scopes` until deployed/tested.
- Upload worker remains OFF and the AI QA release gate is existing editorial workflow only.

**2026-10-08 OAuth verification completed:** deployed scoped diagnostic at **`a42be62aa3ae345754aaa871b48bd2afac287e89`**, with **100 Spring tests PASS** (control #1861). Live `youtube.auth-scopes` (#1862, HTTP 200) returned **authorized=true, uploadScopeGranted=true, manageScopeGranted=true, publishingScopesGranted=true** and all four read-only/analytics/upload/force-ssl scope names. Post-consent auth/channel controls #1854/#1855 confirmed sole channel Anime Moment Lab `UCTRpUFj2JlOaEmprYFjaylw`. No more consent required unless token authorization changes. **Do not equate this with Google API public-upload audit status or authorizing uploads**. Writer remains OFF by default. Future agents should use `youtube.auth-scopes`, not assume auth-test confirms publisher permissions.

## Approved default anime picture grade — G9 (2026-10-08)

The user reconfirmed G9 `PREMIUM_SDR_MAX_RICH` as a **pipeline invariant** for standard local anime editing. `media-worker/app/main.py` `CreativeRenderRequest` pre-validator defaults **omitted** `pictureGrade` to G9 only if the top-level source starts `local-media:`; for non-anime/image-only input legacy `NONE` remains, and explicit grades are never overwritten. `media-worker/app/test_picture_grading.py` covers local-anime G9 implicit default, explicit lighter override, retained non-anime ungraded default and pre-caption-burn ordering. Agents must still **write the G9 grade explicitly in every anime JSON render request** to preserve reproducibility. Deployment verified in updater control #1878: healthy deployed SHA `8f03ab948974d324080828df810ed4c5bb3a825e`; local Spring and media/control unit gates passed. This is the live anime default, not just documentation. This does not change audio or output-resolution policy.

### Scoped YouTube unlisted review upload — temporary source94 activation (2026-10-08)

To avoid switching on a global write worker without a Java-persisted score gate (the user explicitly requires **AI QA**, not a new score DB gate), the app has a fail-closed permit for **one** explicitly approved `MediaProcessingJob`. Config: `content.publication.review-only-media-job-id=${YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID:0}` in general; temporary operator-authorized fallback `36` for the current v2 Naoya Short while awaiting review upload. With `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`, `PublicationService.createForMediaJob` only permits selected ID, `PublicationQueueProcessor` only picks its own PENDING_UPLOAD, `YouTubePublicationService.uploadUnlisted` permits exactly that ID. Other media jobs, general video publications, retry/approve and all automatic YouTube PUBLIC/scheduled finalization remain blocked. **Revert temporary value from 36 to 0 as soon as upload terminal state is verified, then redeploy.** This is not an editor-score validator; documented AI QA PASS remains authoritative. Tests: `ReviewOnlyUploadPolicyTests.java`.

### YouTube upload — safe nonpublic metadata operation (2026-10-08)

`publication.review-metadata` is a dedicated control action (POST `/api/v1/publications/{publicationId}/review-metadata`) that prepares the title/description/tags for an existing uploaded **unlisted/private media-job review**. Its args: `{"publicationId":20,"payload":{"title":"...","description":"...","tags":["..."],"publishAt":null}}`. Non-null `publishAt` is rejected; YouTube operation updates **only the snippet**, never `status`, verifies nonpublic visibility before and after, and records prepared metadata in the existing publication row. This is not `publication.approve` and cannot change public visibility. New code/tests have been committed but require local updater deploy before usage; do not claim the action is live without runtime proof.

One-job review-only upload successfully produced YouTube unlisted video `B2XHz2aLbdE` via publication #20 and media job #36 (live control #1934), and the temporary permit has been closed: review-only media job fallback 0, global writer OFF, deployed SHA `bc6a3f2c8757e8e1193baeb8de7d1efec41181a6` (issue #1936). For future QA-PASS media jobs, use a new explicitly selected job permit rather than globally enabling public-finalization writes.

**Review-metadata capability live-validated 2026-10-08:** local updater healthy deployed SHA `628b35741eca34ca71eca6d1620c860ca82a6f56`, **107 Spring tests PASS**. Action `publication.review-metadata` HTTP 200 on publication #20 (control #1945), with title/tags/description applied to existing unlisted YouTube video `B2XHz2aLbdE` via `videos.update(part=snippet)`, no `status` mutation. Video retained `privacyStatus=unlisted`; publication state `READY_FOR_PUBLISHING` is **not public approval**. The user manually controls PUBLIC state; global writer and temporary job permit stay OFF. Future release-ready QA-passed Shorts must individually receive an unlisted upload permit, never global public/scheduled finalization.

### Exact-video schedule API — 2026-10-08

The user explicitly authorized direct scheduling of publication #20 / media-job #36 / YouTube video B2XHz2aLbdE at **2026-10-08T18:15:00Z (23:45 IST)**. A new fail-closed one-job scheduling implementation is committed but **not verified as deployed yet**. Control action `publication.schedule-review` (POST `/api/v1/publications/{publicationId}/schedule-review`), args `publicationId`, `mediaJobId`, `youtubeVideoId` and ISO-8601 `publishAt`; read-only action `publication.youtube-schedule` GET reads Google's actual `privacyStatus`, `publishAt`, `uploadStatus`. Current temporary configuration `content.publication.review-schedule-media-job-id=${YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID:36}` authorizes only that job; **restore to 0 and deploy immediately after use**. Global writer stays OFF, and this does not enable general automatic PUBLIC publication. YouTube's scheduling API transitions UNLISTED review to PRIVATE until publishAt; if Google audit blocks it, stop and notify. Tests: `ReviewSchedulingSafetyTests`, `control-agent/test_app.py`. Detailed operator ledger: `docs/short-production-runs/2026-10-08-source94-youtube-direct-schedule.md`.

**Live proof 2026-10-08:** `publication.schedule-review` successfully scheduled *only* user-selected YouTube video `B2XHz2aLbdE` (publication 20, media job 36) through control #1965, and Google `publication.youtube-schedule` #1966 confirmed PRIVATE until exactly `2026-10-08T18:15:00Z` (23:45 IST). The local backend deployed `978f332c2b946978ab5b99e97c0131363cb1c421`, with **111 selected Spring tests passing**. This operation is an explicit single-video exception to user-manual-publication policy, *not* permission to auto-release other content. Config `YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID` falls back to 0 after scheduled release request (commit `9bb282642676ecaa7452107e29c46df5cbdcb633`); rollback deploy is in progress. Writer continues OFF; YouTube does timed public change independent of local worker.

### Geo-aware YouTube Shorts scheduling recommendations (2026-10-08)

- GET `/api/v1/publications/scheduling/recommendations?days=28&count=3`; control action `publication.scheduling-recommendations`, args `{"days":28,"count":3}` (or omit for defaults), **read-only**, no video modification.
- `YouTubeReleasePlanningService` requests fresh Google Analytics `dimensions=country` watch time and optional US `province` watch time, plus local `SCHEDULED`/`PUBLISHED` timestamps. It sends no raw tokens or personal data to control output. When Google data unavailable/sparse, `evidence=FALLBACK_NO_COUNTRY_ANALYTICS` rather than invented live audience percentages.
- `YouTubeReleaseSlotPolicy` ranks local audience time windows in next 72h, limits 1–3 candidate recommendations, blocks within 3h of an existing release, max three scheduled in a US Eastern calendar day, and returns timezone-aware US Eastern/Pacific/IST timestamps through IANA conversion; supports DST. It uses geo watch-time weights and a simple recency penalty, not an actual API-supplied hourly heatmap (which is not available from YouTube Analytics API).
- The existing `publication.schedule-review` remains the **separately gated** private-until-publishAt YouTube write, called only after existing ChatGPT/AI QA PASS and unlisted upload+metadata verification, with an exact one-media-job authorization. General write/public finalize remains OFF. Initial code committed, local updater deploy and live geo evidence validation still required before declaring this capability operational.
- Target: 2–3 distinct Shorts per US Eastern release calendar day, first eligible best-fit slots instead of waiting for weekends. Do not suggest the target bypasses quality or implies an unattended auto-QA engine.

**First actual geo scheduling read-back #1989 (2026-10-08):** HTTP 200, `evidence=LIVE_COUNTRY_ANALYTICS`, country watch-time weighted **US 48.0% (520 min), IN 16.8% (182 min), PH 14.0% (152 min)**; US state breakdown accessible, YouTube Studio hourly heatmap not available via API. Existing user-authorized release at `2026-10-08T18:15:00Z` was correctly excluded from close neighboring proposals. This confirms useful geo reporting rather than only a default U.S. guess. The first deployment #1988 reported healthy SHA `1a57bc796480b76475da53fe551a5d267e60167c`, **116 selected Spring tests 0 failures**. A bounded wait-penalty correction was subsequently committed; another deployment/check required before declaring revised recommendations live.

**Final release-planning iteration validated:** deploy `a8457014f5998feb6ef63c2767b9d32d38adcab3` in control #1994, **116 Spring tests PASS**, and live geo recommendation control **#1995** HTTP 200. The planner selected eligible future slots Thu Oct 8 18:00 and 21:00 EDT (Fri 03:30 and 06:30 IST), plus Fri Oct 9 21:00 EDT (Sat 06:30 IST), always avoiding the existing Maki 18:15Z schedule by >=3h. None of these slots is a new YouTube schedule yet. A bounded time-wait penalty avoids ranking poorer next-day U.S. midday above the better Friday evening, while keeping the first-next high-fit opportunity within 72h. Agent checks before any new QA-passed upload.

A standing **hourly ChatGPT condition watch**, `Shorts Release Scheduler`, was enabled on 2026-10-08. It checks repo QA ledgers, excludes previously scheduled videos and only uses one-job guarded upload/scheduling; it also checks for overdue Google PRIVATE videos and notifies through Telegram on failures. It is an AI/operator step rather than a persisted Java automatic QA approval gate. The code does **not** itself synthesize or QA 2–3 new Shorts daily.

## Long-gap original-dub repair usage — 2026-10-09

**No new endpoint is required**: for an authentic multi-second transcription omission or timing shift during the two-pass full-episode caption workflow, the deployed existing control action `local-media.dub-transcript-window` already supports opt-in local CPU WhisperX with `localWhisperxOnly:true`, explicit `modelOverride` (e.g. `small.en`), the original media-worker `relativePath`, and source-local `startTimeSeconds`/`endTimeSeconds`. Send the authenticated JSON control request through an existing `[CONTROL]` issue, wait for `CONTENT CONTROL RESULT` and HTTP 200, then inspect actual returned `sourceFingerprint`, `audioStreamIndex`, `engine`, `model`, `text`, and source-aligned `words`. For long gaps split into **10–16-second windows overlapping 1–3 seconds**, using already cached/staged diagnostics when possible, processing one CPU-heavy window at a time on the 8GB laptop. A failed/incomplete local diagnostic is not evidence of no dialogue. After bounded retranscription, repair only leftover small missing phrases manually using original English-dub CC and contextual proof. The result is read-only independent evidence: it **must not** silently replace the immutable 1,925-word episode baseline or create synthetic subtitle word times. If no adequate word timing was recovered, the chosen native-audio portion remains `SOURCE_AUDIO_CAPTION_UNSAFE`. Canonical full workflow: `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`; production SOP `docs/NEXT_SHORT_CREATION_SOP.md`.

## Bounded transcript-window preprocessing repair — 2026-10-08

Code added in `control-agent/app.py`: operator action **`episode.transcript-window-cache`** with args `sourceContentId`, `startTimeSeconds`, `endTimeSeconds` (finite, ordered, duration **<=180s**). The action maps to the **already existing** Spring POST `/api/v1/anime-source-content/{sourceContentId}/dub-transcript/cache?startTimeSeconds=...&endTimeSeconds=...`, whose `AnimeDubTranscriptCacheService.getOrCreateWindow` reuses a covering transcript or reprocesses that window and persists the window cache. Unlike `episode.transcript-preprocess` (chunk size/overlap full-episode call), this is an actual scoped source-time API. Negative, NaN, infinite, zero, reversed and oversized ranges fail before the HTTP request; focused tests in `control-agent/test_app.py`.

**Safety limitation:** the media worker's configured `ANIME_DUB_TRANSCRIPTION_PROVIDER` still determines the returned engine. **A Groq window is NOT a WHISPER_X authoritatively timed caption window**, and a 180-second repair does NOT create the required fully verified WhisperX episode baseline or relax full-episode two-pass caption review. Check the response's `engine` and source/config fingerprint before integrating it. Use this only after locating an actual bounded failure and verifying the current engine is appropriate; do not call it blindly when the required engine is absent entirely. Source95 is currently missing the **whole** WHISPER_X baseline and therefore needs a separate full-source WhisperX recovery/import; this new bounded tool alone does not solve it.

Deployment status: code committed and awaiting explicit local updater validation at creation. Update with actual deployed commit SHA/test outcome after updater verifies it. User priority is **quality first**, with no daily Short-count quota.

## User-mandated local-only next Short execution — 2026-10-08

The latest instruction is **NO PAID GPU; use the existing local media worker**. For active source95 (JJK S03E09, Yuji/Higuruma), work must remain local CPU/media worker, even if a full WHISPER_X baseline is missing. Local hardware is memory-constrained; use small diagnostic windows, bounded serialized model processes, appropriate reuse of cache and precise failure reporting. Never trigger paid GridShare or cloud GPU from this workflow. Source95's CAPTION_VALIDATION error cannot be bypassed with unverified Groq source dialogue or isolated section VO. A provider-aware local WhisperX recovery path is under validation; don't claim a full transcript is ready prematurely.

## Local WhisperX CPU-only window diagnostic (source95, 2026-10-08)

Added **read-only provider inspection** `local-media.dub-transcript-cache-key` with `args.relativePath`, forwarding to existing worker `/api/v1/media/local-episode/dub-transcript/cache-key`. It reports the *actual configured* ASR provider, source/config fingerprints, and whether full-episode processing is preferred.

Added opt-in **bounded, local-worker CPU WhisperX diagnostic** via existing `local-media.dub-transcript-window` action: pass `localWhisperxOnly:true`, `modelOverride:"medium.en"`, and `startTimeSeconds/endTimeSeconds` with duration **at most 30 seconds**. For this explicitly marked request, `media-worker/app/main.py` bypasses the global configured Groq provider and runs local `whisperx_transcriber.transcribe_aligned` in its isolated ephemeral subprocess, using the named local model, and returns `engine=WHISPER_X` with separately fingerprinted **diagnostic-only** identity. Non-explicit requests retain the global provider. Only models `small.en`, `medium.en`, `large-v3` are eligible, bounded by the short limit; this avoids accidental expensive 24-minute CPU inference. This is a **nonpersisting probe**; it does not create a full-episode verified cache and must not be substituted for source95's existing full-episode `WHISPER_X` prerequisite.

Code: `media-worker/app/main.py`, `control-agent/app.py`. Tests: `media-worker/app/test_local_episode.py`, `control-agent/test_app.py`. **Deployment pending verification**; do not invoke this action before a successful updater run. No paid GPU, GridShare or remote inference is involved in the opt-in probe. Results should drive an explicit, memory-bounded local WhisperX full-episode recovery plan, not rushed upload/render. 

**Live 2026-10-08 local diagnostic deployment:** control #2033 confirmed local stack `efdc1f506dcd0d5492b9b73d6ef86efbd8472709` healthy, updater passed 116 Spring tests and media/control worker gates. Read-only `local-media.dub-transcript-cache-key` #2034 confirmed S03E09 media worker global ASR provider **groq**, config/source fingerprints valid. A provider-overriding **14-second local WhisperX CPU** diagnostic (#2035) was started separately. This is the no-paid-GPU path; do not call global `episode.transcript-preprocess` until a true local WHISPER_X full-source flow is in place.

## Resumable CPU-only WhisperX transcript recovery (source95; code staged 2026-10-08)

New control-agent operator actions (in `control-agent/whisperx_recovery.py` and `control-agent/app.py`), **pending local updater deployment/validation**:

- `local-media.whisperx-recovery-window`: args `sourceContentId` (positive integer), `relativePath`, `expectedSourceFingerprint` (original source SHA-256), `startTimeSeconds`, `endTimeSeconds` (0 < duration <=30s), optional `modelOverride:"medium.en"`. Calls the EXISTING isolated `localWhisperxOnly:true` worker diagnostic, then persists exact real aligned word output atomically in the durable control-agent state volume `/app/state/whisperx-recovery/source-<id>/<sourceFingerprint>/medium.en/<startMs>-<endMs>.json`. Checks current source identity *before* each call; a valid matching checkpoint is reused without running CPU ASR again. No global Groq change and no GPU.
- `local-media.whisperx-recovery-status`: args `sourceContentId`, `relativePath`, `expectedSourceFingerprint`, `episodeDurationSeconds` and optional `modelOverride`. Read-only scan of the durable checkpointed window files; reports coverage gaps, count and readiness for full-episode **import**, not for caption validation.
- `local-media.whisperx-recovery-import`: same args as status. **Fail-closed** if entire episode [0,duration] is not covered, adjacent windows do not overlap, engine/source/model/stream/config identity differs, any word indexes/timestamps are invalid, or original source fingerprint has changed. Combines the owned halves of overlapping windows deterministically using time midpoints, assigns sequential whole-episode word indexes and calls existing Spring `POST /api/v1/anime-source-content/{sourceContentId}/dub-transcript/import` as `WHISPER_X`. A distinct `local-whisperx-cpu-recovery-v1` final config fingerprint derives from the actual local window identity. After import, **two full word-by-word correction/review passes are still mandatory**; do not treat the import as VERIFIED/READY.

Safety: the import action is **not** a reason to race through hundreds of CPU windows or ignore partial-speaker/join errors. For source95, make small serialized calls, reusing checkpoints; 14-second local tests proved alignment but showed lexical ambiguity in `Judgeman`, requiring correction. Every action uses the local media worker and persists only its owned data; no global transcription provider switch, paid GPU, or automatic render/upload.

Source 95 diagnostic evidence: GitHub control #2035 returned 41 aligned words, `WHISPER_X medium.en`, 1073–1087s; #2040 returned 12 words, 878–892s. Both responses used source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438` and window config fingerprint `bdbbcbeb438f70b17b35596efc71d73b29f7bf2eac28a79b1df18f960a405139`. Issue-created-to-closed wall times were ~12m12s and ~1m54s, respectively; these include queue/process overhead, so are not measured inference-only times. The pre-existing direct diagnostic **does not itself create a durable window checkpoint**; use the new recovery action after deployment for recoverable work.

**Deployed and validated 2026-10-08:** local updater via #2042 confirmed commit `e70be9353a25d25844da00bcf57c244a733b5596` on the local stack (#2048). Candidate control-agent tests, 116 Spring tests, media-worker/media-bridge gates passed; healthy containers. Recovery control #2049 checkpointed the source95 original 0–20s window (0 aligned words); read-only status #2050 confirmed the persisted 20s coverage and correctly refused to mark the complete 1420.01s episode ready. Further windows must be serialized and checked; the operation currently does **not** automatically run the full 24-minute source or perform caption verification.

## 2026-10-10 whole-episode entrypoint selection (do not confuse Groq chunking with WhisperX)

**Preferred single action for an episode missing an authoritative WHISPER_X baseline while the worker's global provider is Groq:** `local-media.whisperx-recovery-episode-start`, followed by `local-media.whisperx-recovery-episode-job-status`. That action already invokes the original audio window transcription worker serially *for every uncovered chunk*, checkpoints progress, reuses existing overlapping source-matched windows, and automatically imports the finished whole episode. The generic `episode.transcript-preprocess` is also whole-episode/chunked and cached, but uses the **global configured ASR engine**: on Groq it produces GROQ_WHISPER and is not a substitute for WhisperX word-alignment authority. Do not change global provider to process one source, or route the whole episode through a manual chain of `local-media.dub-transcript-window` diagnostic calls.

Required args: exact `sourceContentId`, local `relativePath`, `expectedSourceFingerprint`, `episodeDurationSeconds`, `modelOverride:"medium.en"`; deployed optional `windowDurationSeconds` between10 and30 (normal default30). `-job-status` reports actual `active`, `windowCount`, `coverageMaxEndSeconds`, `lastWindow`, `uncovered`, `error`. A pre-existing active job must be left alone. Only `FAILED_RESUMABLE` or `INTERRUPTED_RESUMABLE` with no live worker may be resumed, after exact error and cached-window inspection; source119's 30s native child failed repeatedly, while its 14s source-specific fallback was tested and deployed. Current actual [#3056](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3056): source119 `RUNNING`, 14s, 11 windows, contiguous0–166s of1710.058s, no error. Use partial CPU time for read-only scene/idea evaluation, not native captions/script locks. Full successful import still requires original-English-dub CC omission audit, recoverable-long-gap local window repair, full independent Pass1/Pass2 and READY readback.

## Whole-episode local CPU WhisperX preprocessing orchestration — 2026-10-08

The existing `episode.transcript-preprocess` / Spring `/{sourceContentId}/dub-transcript/preprocess` automatically processes whole episodes and persists cached windows under the media worker's **global provider**. If runtime provider is `groq`, it cannot supply the compulsory timing-authoritative `WHISPER_X` transcript. Do not globally switch the worker to serve one source or rely on Groq as timing evidence.

To allow a single whole-episode operation while retaining the current Groq config for other work, `control-agent/whisperx_episode_job.py` and `control-agent/app.py` add:
- `local-media.whisperx-recovery-episode-start`: args `sourceContentId`, `relativePath`, `expectedSourceFingerprint`, `episodeDurationSeconds`, optional `modelOverride:"medium.en"`. Creates one local **daemon worker thread** and returns promptly. It drives the **existing** opt-in `localWhisperxOnly:true` media-worker transcript-window endpoint, 30 seconds/window with 2s adjacent overlap, CPU-only, serial. Existing durable [0,20] and [18,38] checkpoints are reused. It loops over uncovered episode intervals rather than requiring ChatGPT to manually send dozens of requests.
- `local-media.whisperx-recovery-episode-job-status`: same args; returns actual thread-active state, last completed window, durable checkpoint count, full coverage/missing spans and errors. A persisted RUNNING state without an actual thread (e.g. after Docker restart) reports `INTERRUPTED_RESUMABLE`; simply start again to resume.
- `local-media.whisperx-recovery-episode-pause`: same args; requests safe pause after the current CPU request; checkpoints are retained.
- On zero gaps, the job calls **existing Spring full-episode import** with `WHISPER_X` model/config identity and original-source fingerprint, then reports `TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW`. This is raw aligned preprocessing only, NOT READY captions or a publish gate. Any step error is `FAILED_RESUMABLE` and retains prior checkpoints.
- A single active episode local CPU job is allowed at a time. No GPU, provider config change, mass reprocessing of already good video/anime-analysis assets or automatic render.

These new actions require the local updater deployment/validation after the code commit. The previous one-window actions remain for selective re-ASR and individual verification. A terminal milestone goes through the isolated notification outbox; intermediate windows are deliberately silent. For caption errors, use the existing scoped `episode.transcript-window-cache` only when its current provider is verified as suitable, or the local-specific window recovery action when Groq remains globally active. Do not rewrite WhisperX word timing through purely lexical corrections.

## Original English dub embedded CC supporting-evidence control — 2026-10-08

`local-media.subtitle-transcript` forwards to the **already-existing** media-worker `POST /api/v1/media/local-episode/transcript` and accepts `args.relativePath` (exact local file) plus `args.subtitleStreamIndex` (required nonnegative integer). This returns subtitle cues with original time ranges; it is read-only media extraction, does not launch ASR, and **never overrides immutable aligned WHISPER_X word timing**. Source95 / JJK S03E09 inspection control #2008 identifies **stream index 3** as `English Closed Captions [CR]` (SubRip); index 2 is merely `English Signs [CR]` (ASS). Explicitly use index 3 for dialogue supporting evidence to improve lexical Pass 1/2 and to identify uncertain ASR passages. Compare English CC against *English dub*, not as a blind copy: CC may omit, paraphrase or mistime some speech.

Code: `control-agent/app.py`; tests: `control-agent/test_app.py`. Newly committed action requires successful local updater/deployment validation before live use.

**2026-10-08 live CC bridge acceptance:** local deploy SHA `fae19cd887f6577f574fd4c5855059a2b508e77a`, updater status #2079, **116 Spring tests PASS** with media/control gates and healthy local stack; new `local-media.subtitle-transcript` action control #2080 returned HTTP 200 and the selected 427 original English CC cues from source95 stream 3. Use this *original-source* subtitle track to identify missed or suspect dialogue in the persisted WhisperX baseline, never to overwrite timing from CC; some full-episode ASR windows have genuinely missed dialogues despite media coverage being 100%. Scoped re-alignment/versioned baseline refresh is necessary before PASS 1 is attested if important dialogue lacks any timed WhisperX word.

## Versioned scoped WhisperX repair staging and import — 2026-10-08

After `source95` full-episode preprocessing, the original English CC stream 3 exposed missing source dialogue despite 100% time coverage. Rather than mutate any of the 52 durable checkpoints or the existing 1,925-word imported baseline, `control-agent/whisperx_scoped_repair.py` adds **three review-gated local control actions** (deployed state must be independently confirmed before use):

1. `local-media.whisperx-scoped-repair-stage` accepts `sourceContentId`, `relativePath`, `expectedSourceFingerprint`, `modelOverride:"medium.en"`, `controlEvidenceIssue` (a completed `local-media.dub-transcript-window` GitHub control issue). The control agent fetches the ORIGINAL diagnostic response from GitHub comments (not caller-invented transcript words), checks engine `WHISPER_X`, source SHA/model/config/word timing/English stream; atomically records the window in `/app/state/scoped-whisperx-repair/source-<id>/<sha>/medium.en/windows/<startMs>-<endMs>.json`. Conflicting rewrites are refused. **No GPU or ASR call** for already completed source diagnostic.
2. `local-media.whisperx-scoped-repair-preview` requires the same source identity, `expectedRawTranscriptFingerprint` from the current Spring `episode.transcript-verification-context` and `replacements: [{windowStartTimeSeconds,windowEndTimeSeconds,replaceStartTimeSeconds,replaceEndTimeSeconds}]`. Fetches the authoritative full-episode raw words from the existing Spring verification-context endpoint, validates all staged WhisperX windows, ordered nonoverlapping replacement boundaries, source durations and word timing, and proposes exact removals/insertions, a proposed new total, `previewFingerprint`, and a distinct new config fingerprint. This is **read-only** and does not auto-approve lexical output, audio or captions.
3. `local-media.whisperx-scoped-repair-import` accepts the same preview args plus `approvedPreviewFingerprint` and `approvedEvidenceIssues` covering *every* selected source diagnostic. It recomputes the entire preview against the current authoritative raw transcript and only then calls existing Spring `/{sourceContentId}/dub-transcript/import` with a separate deterministic config fingerprint. The former full episode import remains unchanged in DB; a new version becomes the latest `WHISPER_X` full-episode context. Result is `REVISED_TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW`, never automatic READY. **Use only after human/model has actually verified that every required original-dub spoken line in those repair regions has real WhisperX alignment.** Wrong lexical words (e.g. `Beauty!` vs original CC `Guilty!`) require a later audited correction overlay; CC is not timing authority.

Code: `control-agent/app.py`, `control-agent/whisperx_scoped_repair.py`, `control-agent/test_whisperx_scoped_repair.py`, `control-agent/Dockerfile`. This does not modify Spring/media-worker because those already support full immutable-versioned transcript imports and local WhisperX window inference. The durable base `whisperx-recovery` folder and original full-episode Spring record remain unchanged. **CAUTION**: the new version should be imported only after *all* known critical missing-dialogue spans are recovered; downstream verification fingerprint and all Pass 1/2 indexes necessarily change upon repair. The user's no-paid-GPU and complete two-pass review rules remain strict.

**2026-10-08 live deployment acceptance:** updater status #2092 verified SHA `2f4f8d10c4ce41518af10456451fbce2a7fa41b3`, **116 Spring tests PASS** and local control/media/bridge gates, healthy Docker stack. Staging controls #2093/#2094/#2095 each returned HTTP 200 `STAGED` for actual GitHub diagnostics #2086/#2081/#2087. The initial preview #2096 rejected an out-of-window proposed removal safely; corrected two-region preview #2097 returned HTTP 200 `PREVIEW_ONLY_NOT_IMPORTED` with 26 newly aligned words and one old word removed, proposed 1,950 words, zero DB mutation. This shows index/bounds protections are actually live, **not** proof all source95 missing dialogue is fixed. Because the original confession is mis-timed before its staged diagnostic window, a new 875–887s source audio diagnostic #2098 is needed before its overlap removal is safe. Do not import a partial repair as READY.

## Audio-grounded English CC forced alignment for missed source dialogue — 2026-10-08

An opt-in **local CPU-only review diagnostic** now provides `local-media.dub-cc-forced-align-window`, forwarding to the media worker's new `POST /api/v1/media/local-episode/dub-transcript/cc-forced-align-window`. Input: exact `relativePath` local English-dub episode, `startTimeSeconds`, `endTimeSeconds` (positive <=30s), required explicit `subtitleStreamIndex` for original English dialogue/closed captions (source95 uses **3**, NOT the signs-only stream 2), optional `audioStreamIndex` (source95 uses **1**), and `language:"en"`. It does **not** call Groq, remote APIs, paid GPUs, the full-episode preprocess path, or the ASR model.

The media worker independently extracts original embedded source CC via FFmpeg, rejects non-English/non-dialogue subtitle streams, removes speaker/sound-effect bracket cues, excludes incomplete window-edge subtitle cues, extracts the exact original English dubbed audio window at 16 kHz mono, then passes **candidate text segments plus cue-level search bounds** to the existing `whisperx.align` English acoustic model through the reused ephemeral isolated subprocess. `whisperx_transcriber._force_align_caption_cues_in_process` requires CPU, <=30s audio, 1–50 original source cues; it returns only genuinely timestamped words with acoustic alignment score >=0.45, recording low-score/unscored rejections and skipped cues for manual review. Source CC timestamps are segment *hints*, never copied as word timestamps. The response identifies `alignmentMethod:"CC_GUIDED_FORCED_ALIGNMENT"`, `reviewRequired:true`, rejected/suspect word metadata and the authentic original source fingerprint, separate alignment config fingerprint and dub stream ID.

This is **review evidence, not verified audio truth**: even a forced alignment can place incorrect candidate words if original captions are wrong, so compare with dialogue context and audio QA; incomplete/low-scored words must not silently pass. Successful controls can be staged by existing `local-media.whisperx-scoped-repair-stage` using the original GitHub `controlEvidenceIssue`, with the same identity/time checks as ordinary diagnostic windows. Immutable original 1,925-word source95 baseline and 52 window checkpoints remain untouched until **all** critical gaps have defensible timed words and a separately versioned scoped repair preview is explicitly accepted. Two full independent caption passes still follow, never bypassed. This action is pending local updater deployment/validation at documentation time.

Files: `media-worker/app/whisperx_transcriber.py`, `media-worker/app/cc_alignment_cues.py`, `media-worker/app/main.py`, `media-worker/app/test_whisperx_transcriber.py`, `media-worker/app/test_cc_alignment_cues.py`, `control-agent/app.py`, `control-agent/test_app.py`, `ops/control-agent-updater.ps1`. Do not run the new action before active deploy SHA and focused tests are verified.


### 2026-10-09 — opt-in cue-end acoustic search slack (Phase 10, requires local updater validation)

Existing `local-media.dub-cc-forced-align-window` now accepts optional **`args.cueEndSlackSeconds`** (finite numeric 0–1.25; default 0). The same media-worker route's Pydantic request and review response carry this field. Intended for original English-dub audio alignment when fast dialogue crosses the visible original CC cue-end timestamp. It **extends the end of an already fully enclosed dialogue cue search region by at most the requested slack, clipped at the real extracted audio window end**. The original cue text and start bound stay unchanged. An incomplete cue at an outer audio-window boundary is still rejected. Strict default output and fingerprint remain unchanged; nonzero cue-end slack is included in the diagnostic config fingerprint and response for provenance.

This is a **diagnostic aid, never lexical verification or guessed timing**. The CPU-isolated WhisperX acoustic model still runs against actual original dub audio, requires >=0.45 per-word score and nonempty timing, reports missing/rejected candidates, and never imports to Spring without the separate auditable scoped repair gate. Near-adjacent cue audio may be available to multiple hinted segments, so inspect semantic consistency and duplicates; do not automatically merge relaxed candidates into the authoritative transcript. Use exact source95 English dub stream 1 and original CC stream 3.

Files: `media-worker/app/cc_alignment_cues.py`, `media-worker/app/main.py`, `control-agent/app.py`, plus `media-worker/app/test_cc_alignment_cues.py` and `control-agent/test_app.py`. **The implementation is committed to the active branch but NOT considered live until `control-agent.update` completes its local updater gate and `control-agent.update-status` confirms the deployed SHA.** Do not use `cueEndSlackSeconds` in control issues before that deployment. GitHub-hosted Actions and paid GPUs remain forbidden without explicit approval.


**Live local updater acceptance (2026-10-09):** update request control **#2149** accepted and local updater built/tested/deployed SHA **`66e9084d111319fcf31eb4f5d913b2c971363303`**. Terminal `control-agent.update-status` control **#2157** returned `status=IDLE`, deployed SHA matching, **116 Spring tests PASS, 0 failed/error**, control-agent and media-worker candidate test stages completed, media-bridge unit tests passed, Docker stack Up including API, control agent, media worker and healthy PostgreSQL. This validates that opt-in `cueEndSlackSeconds` support is *live* (not merely committed). Retain default strict mode and distinct fingerprint for nonzero slack. Phase 10B original-audio validation requests **#2158** (Yuji 345.9–349.0, slack 0.9) and **#2159** (ATM 417.1–419.1, slack 0.9) were submitted *after* healthy deployment; their results must be read back before claiming recovery. No source95 raw baseline or Pass1/Pass2 mutation.

**Original-dub live clinical acceptance for cue-end search (source95, 2026-10-09):** controls **#2158** (345.9–349.0s, slack 0.9, original English audio stream1/CC3) and **#2159** (417.1–419.1s, slack 0.9) both returned HTTP 200 with **zero rejected words** after prior strict controls #2137/#2138 had failed. #2158 yielded all 8 scored words including `prove` score 0.774, `I` 0.706, `entered` 0.749 with genuine source times ~348.07–348.60s. #2159 yielded all 5 scored words `The store has an ATM` including `ATM` **418.256–418.718s** score **0.863**. Both independently corroborate earlier, separate small.en acoustic runs #2142/#2143. **This validates that opt-in cue-end slack repairs those exact source words, not that it resolves the whole episode, that CC text is universally correct, or that Pass1/Pass2 happened.** Scoped-repair staging is a separate action and final whole-episode import remains gated.



**Live local validation of `review.audio-packet-timing` (2026-10-09):** Local updater [#2452](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2452) healthy deployed feature SHA `ea56a4370309e6ed751d76443db86d210c59c1c4`, 130 focused Spring tests passing + control/media-worker/bridge gates. Three read-only, approved 4.234s, 7.221s, 11.452s source95 generated AAC MP4s returned HTTP200 via actions [#2453](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2453) [#2454](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2454) [#2455](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2455) with real packet counts, last packet PTS+duration, 48k sample rate, decoded audio frame/sample counts. Response is not a playback/audio-perception proof or safe duration fix. No raw paths/URLs, media mutation, transcription, paid GPU or upload. Use it when codec/container PTS duration diverges from decoded sample duration; examine packet gaps and actual signal before applying timing edits.


**AAC packet duration outlier candidate 2026-10-09:** The existing allowlisted, generated-video-only, read-only `review.audio-packet-timing` action adds AAC packet-duration outlier statistics (>0.1 ms from 1024/sampleRate), largest packet indices/PTS and decoded frame sample counts. Not a new renderer capability or audio mutation. Pending local updater gate and actual source95 diagnostic verification (see Step16D run ledger).


**AAC outlier measurement live-validated 2026-10-09:** `review.audio-packet-timing` reports AAC packet-duration anomalies relative to 1024/sampleRate. Local health SHA d964a90697aee98d0bf10d7f9bdb2b10360d2460; live source95 artifacts #2487–#2489 confirmed outliers in packet durations without media mutation. The sample-clock renderer A/B was rejected and reverted; see source95 Step16D ledger.


**Opt-in creative AAC handoff diagnostic candidate (2026-10-09):** Media-worker `CreativeRenderRequest.diagnoseAudioHandoff`, default `false`, bounded to at most four PLAY_SOURCE scenes and <=30 seconds of selected source. When true, creative render response includes read-only FFprobe AAC packet summaries of each temporary scene encode, the concat demuxer, and final master, for diagnosing native-dub packet-duration anomalies. No renderer audio/picture behavior change. Pending local updater/test/render validation; not a regular production default. See active source95 Step16D run ledger.


**Experimental final-master-only AAC clock A/B (candidate, 2026-10-09):** `CreativeRenderRequest.experimentFinalMasterSampleClock` defaults false and is permitted only with `diagnoseAudioHandoff=true`, no overlays; appends `aresample=48000:async=0,asetpts=N/SR/TB` after final dynamic loudnorm for a bounded native PLAY_SOURCE test. No source audio/visual changes, no trims or atempo; not enabled in production default. Local updater and measured short A/B required before acceptance. See source95 Step16D technical ledger.


**Final-master audio clock controlled validation 2026-10-09:** Opt-in CreativeRenderRequest.experimentFinalMasterSampleClock (default false, requires diagnoseAudioHandoff and no audioDesign overlays) appends aresample=48000:async=0,asetpts=N/SR/TB **after final measured loudnorm only**. Deployed healthy SHA158cf4962b757d3a86871d8bbad709372ad90ada, 130 Spring tests and worker/bridge passed. Actual source95 11.305s original dub + G9 +16 authentic captions render #2538 changed final AAC packet end11.452s ->11.328s, removed both large AAC packet-duration anomalies; metadata #2539 shows audio11.328s and MP411.366s; packet #2540 reports 0 gaps/outliers, native captions confirmed with real frames #2541–#2543. **This is validated for the bounded source95 two-scene A/B only, not enabled by default for full production or audio overlay mixes**. Next promote/test deterministic shared final-master rule with source audio1.0x and video invariant preserved; do not treat as playback perception proof or enable regular production without integration gate.


**Production creative AAC final sample-clock promotion candidate (2026-10-09):** `media-worker/app/main.py::finalize_creative_video` applies the validated final 48k sample clock `aresample=48000:async=0,asetpts=N/SR/TB` AFTER measured dynamic loudnorm in both ordinary source/no-overlay and mixed `audioDesign` final mastering. Removes temporary `experimentFinalMasterSampleClock` opt-in from request. Scene source trims and 1.0× actor playback, video copy, captions and G9 are unaffected. `diagnoseAudioHandoff` remains default-off and limited to <=4 PLAY_SOURCE/<=30s, separate from normal renders. Candidate commits `560fdb26f8f728a6092a9cdd400f6ad3b6712ace` and tests `74132ff4755a9c49afeddc8fe958babaee0329ef` await local deployment and real two-path QA before calling this production-validated. See source95 Step16D detailed ledger.


**Validated production AAC final-master clock (2026-10-09):** `media-worker/app/main.py::finalize_creative_video` now **always** appends `aresample=48000:async=0,asetpts=N/SR/TB` AFTER measured dynamic loudnorm in both no-overlay and mixed audioDesign final-master branches, with source actor PLAY_SOURCE audio1.0x and source word clocks, video copy, captions, G9 and no `-shortest` unchanged. Removes `experimentFinalMasterSampleClock` request opt-in entirely; bounded default-off read-only `diagnoseAudioHandoff` is still available for tiny original-source tests, does not constrain regular15-scene production. Code commit `560fdb26f8f728a6092a9cdd400f6ad3b6712ace`; tests `74132ff4755a9c49afeddc8fe958babaee0329ef`; deployed local healthy SHA `d7f4897c9f70aedadc1915cc9567c7626367a257` [#2558](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2558), Spring130/worker/bridge checks PASS. Real controlled source95 2-scene original-dub (11.305s) ordinary production [#2559](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2559), normal MP4 [#2561](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2561) and AAC [#2562](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2562); low-volume audioDesign mixed production [#2560](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2560), MP4 [#2563](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2563) and AAC [#2564](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2564) both **MP4 11.366s/video11.344667s/audio11.328s**,48k AAC zero duration outliers/gaps and 543744 decoded samples. Measured LUFS−14.08/−14.09 and dBTP−1.49/−1.85 (#2570/#2571). Real original-word caption frames in mixed path (#2567/#2568/#2569) PASS. **Source95 Step16D technical gate COMPLETE; full-video perceptual listening and release QA separate and still required.** No hosted Actions, paid GPU, full render or YouTube upload.

### Creative render retry reconciliation (source95 job37; 2026-10-10 DEPLOYED)

**Operational status: DEPLOYED, TESTED and LIVE RECONCILED.** Local updater #2836 deployed SHA `9028e250e4eec81cd02479869cbd62cc7b4101e9`, verified in terminal status #2845 with 141/141 Spring tests passing, media-worker/control-agent/bridge gates and healthy containers. This changes internal Java behavior and adds scoped control action `moment.retry`; existing `media.job`, `review.metadata`, `review.artifacts`, `moment.queue`, and updater controls remain.

An actual local source95 rendering anomaly exposed the need for this guard: `generated/videos/content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4` was independently proven valid by read-only media-worker metadata (91.988s,1080x1920,24000/1001, audio,25,411,909 bytes) while the same DB mediaJobId37 kept retrying through retryCount3. Merely having a completed file does not assert AI QA PASS; the exact exception causing the first failure still lacks retained per-attempt readback.

The new `MediaProcessingJobProcessor` may reconcile existing creative output before an initial render or on retry **only** for a DB-backed job whose `outputName` suffix matches the first eight hexadecimal digits of its persisted 64-digit `renderRevision`. It invokes `MediaWorkerClient.inspectExistingCreativeRender`, a bounded read-only call to existing `POST /api/v1/media/review/metadata`, and accepts only genuinely probed GENERATED_VIDEO MP4 output with exact expected file identity, nonzero size, target 9:16 width/height and frame rate, audio present, measured duration 0–180 seconds and sensible A/V stream lengths. On successful inspection the same job is completed without an expensive duplicate render; missing/invalid outputs use the prior real render path. This includes explicit retry after the backend resets retryCount to zero, using the new control action `moment.retry` above. If a worker response fails **after** producing the finalized MP4, the same probe provides post-error reconciliation before scheduling retry.

The `MediaProcessingJobService.complete` transition now commits media COMPLETED independently of optional rendered-artifact/R2 bookkeeping. After COMMIT, artifact registration runs in a separate `REQUIRES_NEW` transaction; failures are logged and must not roll back media success. Artifact access can be repaired separately; this change never approves video publication or bypasses model-led QA. New tests: `MediaProcessingJobProcessorTests.retriedRevisionBoundCreativeJobReusesValidatedMP4WithoutRerender` and `MediaProcessingJobServiceTests.completedRenderMustNotRetryWhenArtifactRegistrationFails`; updater selected Spring tests now explicitly include both classes.

**Safe rollout:** first confirm existing source95 job37 is terminal; do not restart the media worker while the third/final retry attempt is still actively PROCESSING. Then deploy through the existing local updater and verify focused tests, actual deployed SHA, healthy containers and a guarded real current-revision reconciliation against the existing MP4. No paid GPU, GitHub-hosted Actions, ASR, caption/grade changes, new media job or YouTube action. Full incident and evidence: `docs/short-production-runs/2026-10-10-source95-step19d-first-full-render.md`.

**Live recovery evidence:** exact source95 revision-bound existing MP4 passed read-only review.metadata #2848, `moment.retry` #2849 requeued **only original failed mediaJob37**, read-only #2850 confirmed `COMPLETED` within **0.556s**, output `generated/videos/content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4` with rounded job duration92s, and final read-only #2851 reconfirmed original SHA-256 `bf48690bfaba9b1ac3ae153cc30f877b9eb1865a51cbc56499e02f51aa3c4bd1` and original bytes exactly unchanged; no fifth full render. Low-level reason earlier Spring/media-worker HTTP connection was lost remains unknown; this fix safely reconciles worker result and isolates optional artifact registration. **Model-led visual/audio QA of the 91.988s Short remains OPEN, no YouTube mutation.**


## Source-specific bounded CPU WhisperX windows and child exit-code diagnostics (2026-10-10)

The deployed *capability as coded in branch*, pending normal local updater validation, is source-specific `local-media.whisperx-recovery-episode-start` optional `args.windowDurationSeconds` **10–30 seconds**, default **30 seconds** for old jobs. For known source119 repeated 30-second child failures, send **14 seconds**: control-agent `whisperx_episode_job.py` validates before enqueue, uses the same **2-second overlap** and original `WHISPER_X medium.en` engine, exact source path/fingerprint and immutable window caches. It resumes at the **first uncovered** interval, including mixed previous windows 0–30, 28–58, 56–70; next new window is **68–82**. The final import remains strict about full source coverage, >=1s adjacent overlap, single WhisperX config/audio stream and consistent word-index timing; this change **does not change whole-episode word authority, two-pass lexical review, Groq fallback or caption-safe requirements**. Status/start include `windowDurationSeconds` when set. The bound does not enable parallel local CPU inference, GPU or any remote paid work.

`media-worker/app/whisperx_transcriber.py` now preserves the **actual subprocess child returncode** in failure text when a WhisperX child exits without a JSON result (e.g. `childReturnCode=-9`). A negative code might imply signal termination, **not automatically an OOM diagnosis**; inspect runtime/host evidence before claiming root cause. Previously it surfaced only an opaque missing-payload message. Regression tests added to `control-agent/test_whisperx_episode_job.py` and `media-worker/app/test_whisperx_transcriber.py`.

For **source119 JJK S03E12**, the single 14s `local-media.whisperx-recovery-window` [#3025](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3025) **COMPLETED/CHECKPOINTED** 56–70s with **43 aligned source-matched words** and original config. Recovery status [#3030](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3030) confirmed three cached windows, **0–70s, 172 raw words before overlap dedup**, but older 30s whole-episode runner **FAILED_RESUMABLE**; previously deployed SHA **`a6d73386b65f`** per control [#3028](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3028), listener [#3029](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3029) **LISTENING**. Before starting the new 14s entire-episode orchestrator, **deploy branch via safe local updater, validate regression tests, confirm deployed SHA/healthy containers**. Do not use the old 30s runner against known failing third window, and do not duplicate already cached results. If repeat failure with 14s, preserve evidence and narrow by actual returncode/resource condition; no blind indefinite retries. **User's no-YouTube-write policy remains absolute.**


## 2026-10-14 research-only Real-ESRGAN AnimeVideo-v3 CPU benchmark capability — DEPLOYED, quality NOT ACCEPTED

The existing allowlisted `media.visual-finish-benchmark` action now accepts `esrgan_animev3` **only** with `outputGeometry: native_square_1080`, at most two ranges each <=0.25s. Request still uses `inputName` restricted to an existing generated-video filename under `VIDEO_DIR`, and outputs remain restricted to `MEDIA_ROOT/finish-benchmarks`. Existing `lanczos/cas018/cas028/deband_cas018` candidates unchanged. No new control action, paid provider, arbitrary shell, model-input URL, episode-transcript or final publication access was added. Implementation is `media-worker/app/real_esrgan_benchmark.py` and the guarded switch in `media-worker/app/main.py`; tests `media-worker/app/test_real_esrgan_benchmark.py`. Deployed/healthy source SHA `94270788aea51a1808aea5ea0ea31470434e9a29` confirmed by control #3978, after #3974. Two real CPU inference requests #3979 and #3984 returned HTTP200 and generated A/B local MP4s; independent metadata/frame reviews #3980–#3983 and #3986/#3988/#3989/#3990 confirmed output and modest/no clear quality improvement compared with native-square CAS0.18 on source119 v5.

**NOT a production finish:** source frames were already graded/CAS-sharpened/caption-burned; to meet current 4GB Docker memory cap the model inputs are downscaled by 50%, official x4 neural output then resized to1080. The short 0.125s samples cannot establish full temporal quality, A/V caption timing or better results. Do not run long source clips through this candidate, choose it automatically, claim Topaz-equivalent or promote a master. Model inference runs via official tagged model weights with `torch.load(weights_only=True)`; future production must establish model artifact hash pinning and full source-first motion/line-quality tests. AI pilot comparison evidence in `docs/research/2026-10-14-free-ai-anime-video-restoration-options.md` and source119 finishing ledger. User-only YouTube publication rule unchanged.


## 2026-10-14 bounded FULL native-1080 Real-ESRGAN CPU benchmarking — DEPLOYED and ACTUALLY EXECUTED
An optional `esrgan_animev3_fullres` candidate now exists **only** in the allowlisted existing `media.visual-finish-benchmark` with `outputGeometry: native_square_1080`, max 2 ranges <=0.125sec. Unlike the older `esrgan_animev3` candidate that downsamples inputs to540 first, this sends the entire native1080x1080 frame into official CPU x4 AnimeVideo-v3 network and returns via final1080 Lanczos; inference tiles bound temporary RAM. Neither profile touches source audio or normal creative renderer. Source files `media-worker/app/real_esrgan_benchmark.py`, `media-worker/app/main.py` and tests `media-worker/app/test_real_esrgan_benchmark.py`; guarded deployed SHA `b787420fa77c1d522671b8add662cbbb8ae92d10` via #3995/#4000. Real native CPU renders #4001 (Ryu punch) and #4006 (Ryu smile) both HTTP200; independent encoded output metadata/frame QA #4002–#4005 and #4007–#4010. 0.042s requested each became 2 frames/0.083s actual, 1080x1080 24000/1001. Wall 108s and114s respectively. Full-res CPU works but is much too slow for production, and decoded images showed little if any gain relative to CAS0.18 v5. This is **research only**, not a new production/default option. Do not infer backend GPU access, temporal quality, copyright safety or user approval of final output. Full detail in `docs/research/2026-10-14-free-ai-anime-video-restoration-options.md`; source119 owner #3486. No paid GPU, R2, generated/final promotion or YouTube writes.


## 2026-10-14 SOURCE119 bounded GPU ESRGAN trial — DECLARED, deployment/test pending
The following *source-code* control actions and media-worker route are **not a claim that the latest platform stack is deployed**. They were added on `feature/engagement-bait-cross-episode-render` and are gated by the existing Spring `PlatformCapabilitiesDocumentationTests` test, which requires exactly backticked action identifiers and the HTTP method+route syntax:
- `gridshare.esrgan-trial`: explicitly authorized experimental, single-run GridShare GPU-inference path for two fixed source119 Ryu v5 native 1080×1080 samples. Must validate the explicit ≤₹30 user budget, available node ≤₹20/hour, SSH/CUDA real inference, per-step checkpoints, stall timeouts, and rental stop in a `finally` path. No paid GPU should be launched until candidate control agent has successfully tested and deployed and safety watchdog is verified; no R2, full-video GPU master, YouTube publication or arbitrary code-execution interface.
- `gridshare.esrgan-trial-status`: priority read-only state/status of the exact bounded Ryu experiment, for verifying test progression and that any rental stopped; cannot start a GPU or modify media.
- `POST /api/v1/media/ryu-esrgan-gpu-inputs`: purpose-specific local media-worker sample extractor using existing FFmpeg; exactly the two hardcoded v5 1080-square Ryu punch/face timestamps, outputs under `generated/finish-benchmarks/esrgan-gpu-inputs`. Avoid installing duplicate FFmpeg into the control-agent container.
The old `esrgan_animev3_fullres` CPU test remains the only **confirmed deployed** native-full-resolution model experiment before the GPU feature rollout.
**Concrete prior deployment failure:** updater on 2026-10-14T17:13:28Z terminated with 170 Spring tests, 1 failure at `PlatformCapabilitiesDocumentationTests.capabilityIndexDocumentsAllControlActionsAndMediaWorkerRoutes`. The test output explicitly required the `gridshare.esrgan-trial` string. Rechecking the current Java test against control-agent/app.py/media-worker/app/main.py showed exactly THREE undocumented identifiers: `gridshare.esrgan-trial`, `gridshare.esrgan-trial-status`, and `POST /api/v1/media/ryu-esrgan-gpu-inputs`. All three are documented here before deployment retry. This corrects the documentation gate, not the runtime by itself.


### 2026-10-14 GPU marketplace rate switch for source119, still ₹30 total
The preceding Ryu `gridshare.esrgan-trial` trial had a conservative ₹20/hour node guard. Read-only marketplace check after deployment #4064 confirmed **both RTX 4060Ti ₹20/hour nodes were fully rented**, RTX3060 ₹15/hr and RTX5060Ti ₹28/hr were also unavailable; the only CUDA offer was RTX5070Ti **₹37/hour**. The user's limit is **₹30 total expenditure**, not ₹20/hour. Code commit `ffae15bd5e1b99f5776990cfe56dd769e8b0cd8f` adjusted the absolute-in-run max rate to ≤₹37/hour, retaining ≤₹30 total approval, 110-second provisioning timeout, short neural run timeout, GPU stop-in-finally and stop confirmation. Preview data stays on disk; do not embed base64 image data in issue results. These are code changes **pending a new deployment** and must not be presented as live until updater verifies SHA/tests. Do not launch the ₹37/hour device through the older ₹20/hour-enforcing deployed controller, and do not infer a full video is planned.


### 2026-10-14 source119 GPU recovery artifact readback (no rental)
The source119 GPU trial completed real ESRGAN inference on RTX5070Ti (punch 4412ms, smile300ms), but the second `smile.ppm` SCP timed out; automatic stop succeeded, actual cost ₹1.6316 and provider saved workspace. New **read-only, priority side-channel** control `gridshare.esrgan-trial-artifact` accepts only `args.label="punch"|"smile"` and reads already-local artifacts beneath the fixed source119 trial cache. It performs strict P6 1080×1080 length/header validation, reports SHA256 and presence status and returns a compact at most 42KB preview PNG (baseline left/neural right) if both local files verified. No paid GPU, arbitrary path/URL, SSH, writer or render begins. A missing remote-only second image must be reported as MISSING/INCOMPLETE, not deemed copied merely because provider workspace was saved. Function `control-agent/gpu_esrgan_trial.py::read_trial_artifact`, registered `control-agent/app.py`, regression `control-agent/test_gpu_esrgan_trial.py`; requires a new healthy deployment/tests before using. Source119 v5 remains unchanged.


## 2026-10-14 experimental stronger Anime6B FULL source119 square-Short GPU pipeline — CODE ONLY, NOT DEPLOYED OR RENDERED
User asked to try a heavier anime enhancement network and produce a complete actual Short rather than single-frame results. The existing `realesr-animevideov3` XS 2-frame CUDA A/B was fast but not notably better than CAS0.18 v5; actual last charged run ₹1.6316, provider STOPPED, original v5 remains the baseline.
New code-only capability `gridshare.anime6b-fullshort` (mutating, allowlisted) and `gridshare.anime6b-fullshort-status` (priority READ-ONLY) are for a **single** experimentally transformed source119 v5 `1080×1080, 24000/1001, 70.967sec` Short:
- `media-worker/gpu-esrgan-anime6b-full-video.py`: authentic official `RealESRGAN_x4plus_anime_6B` RRDBNet 6-block x4 model (larger and illustration-optimized than XS AnimeVideo-v3, not a universal "best"), loaded with `torch.load(weights_only=True)` and strict state dict, no WhisperX/Python environment install. Checks exact fixed 1080x1080 source FPS/duration/frame count, prebuilt CUDA and FFmpeg/libx264, turns compressed MP4 through bounded FFmpeg raw video pipes and tiled inference with 4x AI restoration downsampled to the original 1080x1080 frame, copies original audio without altering script/dialogue timing, encodes a distinct full MP4. Logs full progress every 24 frames and refuses full render if the first 24 frames project an excessive total runtime. Benchmark/trial mode exists in the source CLI. This is a proposed experiment against already-graded/CAS/captioned source; clean-source enhancement can be superior, but is not implemented in this path yet.
- `control-agent/gpu_anime6b_fullshort.py`: fixed v5 file AND authoritative exact source SHA allowlist, no arbitrary video upload; one live GridShare GPU with prebuilt PyTorch/CUDA, rate ≤₹37/hour and **additional ≤₹25 budget** (combined with prior verified ₹1.6316 remains below the user's original ₹30 spending cap); prior-run state prevents overwriting/duplicating paid work. One compressed source MP4 transfer, bounded real neural work and FFmpeg A/V output, at most 1,100s inference and explicit startup/progress stalls, GPU stop-in-finally with provider state check, ≤175s final compressed MP4 download attempt. Retains incomplete remote-encoded output in GridShare saved workspace if transfer fails; no retry GPU launch implicitly. Saves successful exact-hash output to a review-only generated/finish-benchmarks subfolder after stopping GPU; **not** generated/final, no YouTube writes, no automatic promotion.
- `docker-compose.yml`: controller gets **only** generated/finish-benchmarks RW for authorized derivative output while entire generated source remains RO. `control-agent/Dockerfile` bundles helper + safety test. Offline tests in `control-agent/test_gpu_anime6b_fullshort.py` and `media-worker/app/test_gpu_esrgan_anime6b_full_video.py`.
The code has NOT been deployment-tested, user-reviewed, or executed at time of writing. A passed GPU encode is NOT sufficient for P06 full Short QA: compare cuts/temporal line flicker/face integrity/caption sharpness; verify H264 A/V, captions, exact 1080-square frames, duration and audio sync, SHA, source footage rights. Preserve original v5. Use only available/preflight-verified CUDA device; automatically stop if no progress. The current GPU success does not imply `RealESRGAN_x4plus_anime_6B` would look better. Experimental output if completed: `generated/finish-benchmarks/source119-ryu-anime6b-fullshort-20261014/source119-ryu-anime6b-native-square-full-review-v6.mp4`. A future explicit P06 QA PASS would be needed before promoting this to `generated/final/`.


## 2026-10-15 P06 direct-reviewed source119 v5 final export (NOT YouTube publication)
The existing `media.final-short.promote` action retains the mandatory persisted `mediaJobId` provenance and conventional content filename. The Ryu 14-scene v5 true-square review master, however, was created **directly** by registered source119 owner GitHub control issue #3962 via `media.render-repo-file` from exact `docs/short-production-runs/2026-10-14-source119-ryu-battle-restored-native-square-graded-v5.json`, without a DB-backed media job. Source119 persisted media jobs 40 and41 are different source-derived older artifacts; pretending one created v5 would be falsified lineage.
New purpose-specific **mutating** allowlisted control action `media.final-short.promote-source119-reviewed` maps to `POST /api/v1/media/final-short/promote-source119-reviewed` and allows ONLY source119/candidate0, exact direct-render issue #3962, exact reviewed v5 generated-video basename and pinned full SHA256 `d0629b491922472b61aab5da8b0d13e1a74ec1f43daeba1bce8e9b9ad593623b`, exact source render repo JSON and exact new v5 P06 QA report `docs/short-production-runs/2026-10-15-source119-ryu-v5-P06-final-qa.md`, `qaStatus=PASS`, zero critical defects, scores overall≥8.5/hook≥8/pacing≥8. No arbitrary paths, jobs, source replacements, linked YouTube action, uploader credentials or rights guarantee. Writes **only** a SHA-checked idempotent local copy `generated/final/source119-ryu-commentary-true-square-final-v5.mp4` and accompanying .json manifest, with `renderProvenanceType=GITHUB_CONTROL_REPO_CREATIVE_RENDER`, real issue 3962, `mediaJobId=null`, `youtubeUploadPerformed=false`, `rightsApprovalGuaranteed=false`. Rejects wrong hashes, path substitutions, existing conflicting final unless exact prior SHA explicitly supplied. Existing job-derived final export unchanged. Implementation `media-worker/app/final_short_promotion.py`, `media-worker/app/main.py`, `control-agent/app.py`, regression `media-worker/app/test_final_short_promotion.py`.
**Status in this documentation commit:** code only pending guarded updater build, source-hash validation, real atomic copy, then read-only final file/manifest verification. Do not equate a source report with a released artifact. User may preview locally, but YouTube publishing remains user-only. Subtitle/retention legal implications distinct from internal render acceptance.

## 2026-10-17 — Multi-part anime recap blueprint API — DEPLOYED, DRAFT-ONLY

**Code validation:** source HEAD `03a15b8d945d533900629813e271bc6b33c9cb32`, guarded local updater `control-agent.update` [#4480](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4480), independent `control-agent.update-status` [#4484](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4484), Spring **185/185 selected tests PASS** (seven added `EpisodeRecapSeriesServiceTests`), API/control/media health UP, Postgres healthy. V41 migration additive new `episode_recap_series` and `episode_recap_parts` tables; legacy single-video EPISODE_RECAP and Highlights unaffected.

**New endpoints:**
- `POST /api/v1/anime-source-content/{sourceContentId}/recap-series`: submits `EpisodeRecapSeriesSubmission` JSON `{sourceFingerprint, seriesRevision, requiredBeatIds, parts:[{partNumber,sourceStartSeconds,sourceEndSeconds,targetDurationSeconds,title,narrationOutline,endingHook,beatIds}]}`; require current independently READY P03 fingerprint, serialize per source row, unique (source, fingerprint, revision), disallow incompatible overwrite. Validates 2..12 ordered parts and bounds, each target <=180sec, every mandatory story beat once and no unexplained chapter gaps. Returns HTTP201 `EpisodeRecapSeriesResponse` with DRAFT status and all parts; identical revision is idempotently read back. **DRAFT registration is NOT source-verified P04 or a license/rights verdict.**
- `GET /api/v1/anime-source-content/{sourceContentId}/recap-series/{revision}`: returns only the revision for the current verified source fingerprint and part details. **No render, no scheduling, no YouTube writes.**
- CTA helper `EpisodeRecapOutroPolicy.outroNarration(part,total,nextPartConfirmedLive)` gives narration identical to returned caption, default never claiming the next video has already been published. Final Part invites viewers to explore the channel. The future actual CreativePlan/TTS append and final duration/range rendering remain unimplemented—these fields are prepared editorial inputs.
- source119 concrete six-part `sendai-recap-r1` DRAFT submission JSON: `docs/short-production-runs/2026-10-17-source119-six-part-recap-series-draft-request-v1.json`. **No proof yet of POST-ing it to live deployed API**; health check is not the same as executing a new endpoint.

**Not exposed through current GitHub control-agent allowlist:** the new source119 POST/GET endpoints have no dedicated GitHub-control bridge mapping; do not claim ChatGPT issued a live HTTP request through the control agent. Source fingerprint and readiness must be current whenever invoked. No automatic media job enqueue or full series lifecycle in this slice.

### 2026-10-17 follow-up: controlled recap series REST bridge (source changes pending second deployment)

The active feature branch additionally includes narrow control-agent actions `recap.series.register` (**mutating DRAFT-only**, sourceContentId + `payload` OR a `docs/short-production-runs/*.json` `repoFile`; requires a completely **new** direct `NEXT_SHORT_START` Google Data+Analytics preflight inside `execute_action` before POST) and `recap.series.get` (read-only sourceContentId + safe `seriesRevision`). They map strictly to `POST /api/v1/anime-source-content/{sourceContentId}/recap-series` and `GET .../recap-series/{revision}`, without shell/YouTube/media mutation or writable arbitrary URL. Negative traversal/invalid-length/part-count and guard membership tests are in `control-agent/test_app.py`. These are **source code only until a second guarded updater deploy/test completes**; previous healthy Spring SHA `03a15b8d945d...` contains the REST API but NOT this newest control bridge. Do not report actual control readback before it has been executed.

### 2026-10-17 latest superseding control-bridge deployment and real persisted proof

The narrow `recap.series.register` and `recap.series.get` control actions are now **DEPLOYED**, not pending: updater [#4485](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4485) and independent live deployment [#4489](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4489) show healthy SHA `d1c0b010d452b9957b39fd976d1fe5beaf421b81` (same Spring185/185 passing, control-agent unit test passed). The REGISTER action is mutating only the local DRAFT series and **automatically requires a fresh direct YouTube Data+Analytics P01 preflight**, and accepts only `args.payload` or a constrained `docs/short-production-runs/*.json` `args.repoFile` with `sourceContentId`; GET requires safe series revision. They **do not** enqueue media jobs or write YouTube.

ACTUAL source119 call [#4490](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4490) HTTP201 registered `seriesId=1,revision=sendai-recap-r1,totalParts=6,DRAFT`, full direct new P01 preflight at 13:24Z Oct17 `apiDirectResponseVerified=true`; independent control GET [#4491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4491) HTTP200 retrieved six parts IDs1–6 and all twelve required beat assignments with identical outro voiceover/caption text. **This replaces the immediately prior paragraph's historical “bridge source only” warning.** Part renderer pipeline not yet implemented, no generated recap MP4, no series publication or rights clearance.


> **2026-10-17 SOURCE119 LOCAL VISUAL DELIVERY ACTION (source committed; deploy/runtime proof REQUIRED):** New exact allowlisted `media.sendai-recap-retention-fix` control action calls the worker `POST /api/v1/media/sendai-recap-retention-fix` with ONLY `{"partNumber":1|2|3}`. It verifies full original SHA-256 and exact 1080×1080 video/audio/23.976 fps durations for the three pre-existing source119 Sendai recap first-review MP4s beneath authoritative `MEDIA_ROOT/videos`, applies modest consistent grading/sharpening plus square-safe `SENDAI RECAP / PART N / 6` labels, and outputs exact user-visible filenames `source119-sendai-recap-part1-native-square-retentionfix-v4.mp4`, `source119-sendai-recap-part2-uro-and-fujiwara-retentionfix-v2.mp4`, `source119-sendai-recap-part3-ryu-dessert-retentionfix-v2.mp4` under the same local `generated/videos` mount. Part3 fixes three confirmed near-black end spans with bounded overlaid source stills and **copies complete original AAC audio without dropping narration or retiming**. Existing output is only returned after local probe verification and hash; new output is staged/validated and copied with exclusive destination creation and final SHA-256 verification; originals never overwritten. No arbitrary URL, paths, shell, FFmpeg options, cloud transfer, GPU, Source preproc or YouTube writes. Unit tests included in updater media worker gate. This is a P06 **review** revision, not final QA promotion. No claim that the new control action works on the local runtime until guarded updater success plus three independent result/metadata readbacks. Current fallback PowerShell helper is unnecessary once deployed.


### 2026-10-23 — Generic local phonk audio/video source and immutable AMV V2 overlay review

**New strictly scoped CONTROL actions** (commit-era 2026-10-23, must be guarded deployed and terminal verified before calling the service live):

- `media.highlight-phonk-assets` (read-only; no args) → `GET /api/v1/media/highlight/phonk-assets`. Inspects only flat regular, non-symlink files beneath Windows-mounted `generated/audio/phonk/`, with a 40-file limit and upper file-size bound. Supports `.mp3`, `.m4a`, `.aac`, `.wav`, `.flac`, `.ogg`, `.opus` and `.mp4`, `.mkv`, `.mov`, `.webm`, `.m4v`; returns full SHA256, duration, type (`VIDEO_WITH_AUDIO`/`AUDIO_ONLY`) and probe outcome. No arbitrary filesystem path.
- `media.highlight-phonk-overlay-preview` (mutating; repo manifest only) → `POST /api/v1/media/highlight/phonk-overlay-preview`. Args exactly `{"repoFile":"docs/short-production-runs/<file>.json","ref":"feature/engagement-bait-cross-episode-render"}`. The committed JSON manifest must have **exactly** `formatType:"AMV_PHONK_OVERLAY_PREVIEW_V1"`, `sourceFileName`, `sourceSha256`, `phonkFileName`, `phonkSha256`, `outputFileName`, `startSeconds`, `fightStartSeconds`, `fightEndSeconds`. Worker verifies source H264/AAC 1080×1080 under `generated/videos/`, both actual file SHA256 hashes, safe names, 12–180s source duration and unlooped song coverage. The sole output is an **immutable new** `*-phonk-r1-review.mp4` under `generated/videos/` plus source/track/full-output SHA sidecar. No source changes, YouTube actions, external downloads, AI-generated narration or GPU usage.
- The feature copies the exact original video H264 bitstream, keeps original English dub/impacts at unity gain, re-encodes only AAC audio, normalizes the phonk input around -14 LUFS, puts its gain near 0.50 under source dialogue, 0.70 around bounded specified fight/impact window, then 0.36 for closing native dialogue. Mild 1.8:1 sidechain compression, fade 2s from end, peak limiter. Different from the older hardcoded H05/ROOMLOST 0.76/0.88 mix; all source audio/music licensing remain unverified. This is **not** original music stem removal or proof of audible quality; owner must audition generated Windows file.
- Implementation: `media-worker/app/highlight_phonk_custom.py`, routes in `media-worker/app/main.py`, allowlisted dispatcher in `control-agent/app.py`, tests `media-worker/app/test_highlight_phonk_custom.py` and `control-agent/test_highlight_phonk_custom_control.py`. Original `media.highlight-phonk-video-list`/`media.highlight-phonk-preview` H05-only actions unchanged.
- First exact SHA-pinned test: source89 E04 H02 Gojo Red + `MONTAGEM LADRAO SLOWED.mp4` from real host inventory #6631; request and run proof: `docs/short-production-runs/2026-10-23-source89-e04-h02-ladrao-phonk-overlay-r1.json` and `2026-10-23-source89-e04-h02-ladrao-phonk-audio-overlay-pilot.md`. Keep all former AMV V2 videos untouched. Need Windows updater terminal, actual preview HTTP200 and independent metadata/AAC/loudness/frames before approval.


### 2026-10-23 phonk overlay r2 nominal 75% dialogue volume
After owner playback found the LADRAO phonk r1 too quiet, `media.highlight-phonk-overlay-preview` now accepts one **optional, strictly enumerated** manifest key `mixProfile` with `BALANCED_R1` (the unchanged legacy default, no field needed) or `DIALOGUE_75_PERCENT`. r2 uses new immutable `*-phonk-r2-review.mp4`, soundtrack isolated loudnorm `I=-14:TP=-2`, linear gain **0.75** during speech and closing, **0.85** at selected fight impact, low native-audio sidechain ratio **1.1** and threshold **0.40**, original native dub/SFX at unity gain, ffmpeg video bitstream copy. These are nominal amplitude multipliers, not measured isolated voice LUFS; soundtrack may be adjusted after owner audition. Legacy r1 behavior, assets, output hash and manifest remain unchanged. Worker and control allowlist reject unknown `mixProfile` values and wrong output revision suffixes; Windows guarded deploy and terminal runtime QA are mandatory.

First r2 manifest (same pinned unmixed master + phonk SHA): `docs/short-production-runs/2026-10-23-source89-e04-h02-ladrao-phonk-overlay-r2-75pct.json`; output intended under `generated/videos/source89-jjk-s02e04-highlight-02-gojo-red-toji-amvv2-ladrao-phonk-r2-review.mp4`. User explicitly requested this increase. No old approved file or r1 overwrite or YouTube writes. See `docs/short-production-runs/2026-10-23-source89-e04-h02-ladrao-phonk-audio-overlay-pilot.md`.


### 2026-10-23 source89 JJK S02E04 H01 — corner AML / cinematic cosmetic finish owner test

Two strictly independent phases, both **review-only**, not publishing, not a Content ID removal mechanism:

1. First pass uses existing `media.render-repo-file` pointed at `docs/short-production-runs/2026-10-23-source89-e04-h01-toji-geto-corner-brand-no-vo-r3-test.json`. Existing V2 source/color/caption layout kept explicitly but this standalone owner-requested exception uses `amvStyle=DEFAULT`, `watermarkStyle=NONE` and `channelBrand=true` to invoke previous `media-worker/app/recap_branding.py::render_highlight_brand_ass` 2-line permanent **top-right** source brand rather than V2 logo at 5–9s; never change global current AMV V2 lock for prior videos. Exact output `generated/videos/source89-jjk-s02e04-highlight-01-toji-geto-aml-corner-brand-r3-intermediate.mp4`. Need actual SHA before second pass.
2. New guarded `media.highlight-cosmetic-finish-preview` action, `POST /api/v1/media/highlight/cosmetic-finish-preview` accepts `args:{repoFile,ref}` only and reads an **exact 7-key GitHub manifest** `formatType=SOURCE89_H01_CORNER_GRAIN_FINISH_V1`, `sourceFileName,sourceSha256,outputFileName,outputFps=25,grainOpacity=0.08,audioMode=PRESERVE_ORIGINAL`. Media worker `media-worker/app/highlight_cosmetic_finish.py` allows precisely H01 source intermediate and fixed new output `source89-jjk-s02e04-highlight-01-toji-geto-aml-corner-grain8-25fps-r1-review.mp4`. It refuses symlinks, unpinned SHA, mismatched 1080-square H264/AAC, missing source, overwrites or time changes, and produces immutable hash-audited Windows MP4 plus `.finish-review.json` sidecar. FFmpeg video re-encodes 25/1 fps with an *aesthetic grayscale noise image sequence at exactly 8% opacity* (base92% + grain8%); copy native actor/SFX AAC stream, `-map_metadata -1 -map_chapters -1` to remove nonessential source container tags/chapters. This should be regarded as a separate visual export style comparison, NOT a technique to bypass YouTube Content ID or copyright rights.
3. Implementation `media-worker/app/highlight_cosmetic_finish.py`, route `media-worker/app/main.py`, allowlist `control-agent/app.py`, tests `media-worker/app/test_highlight_cosmetic_finish.py` and `control-agent/test_highlight_cosmetic_finish_control.py`; worker must deploy with guarded `control-agent.update` and real P06 metadata, 25/1 FFprobe FPS, AAC 0-gaps, loudness, source SHA and decoded 3-point frames. No pitch changes intended to evade matching; source dialogue kept unchanged. User only authorized pilot and no archive promotion.
4. Online facts: YouTube Content ID scans audio/video media against rightsholders' reference files, not simple MP4 tag hashes (support.google.com/youtube/answer/2797370). Simply converting FPS, metadata or adding noise does not grant permission or ensure any claim will disappear. The compliant options are actual commentary/criticism where applicable, necessary short references, licensed content, YouTube Studio's claim handling tools, legitimate disputes after reviewing source rights. See `docs/short-production-runs/2026-10-23-source89-e04-h01-corner-aml-visual-finish-pilot.md` for the precise public-reference links and owner-requested output gate.


## Multiplane depth-travel 2.5D media-worker POC (2026-10-25)

New opt-in endpoint: POST /api/v1/media/multiplane-depth-travel/poc. Bounded control-agent action: `media.multiplane-depth-travel.poc` (no args for frozen r1; only optional {"revision":"r2"} for immutable quality-timing correction). Uses seven procedural 2D RGBA portal layers, a camera moving forward through planes, Pillow plus FFmpeg, and creates an immutable generated/videos/multiplane-seven-portals-vertical-r1.mp4 and verified JSON manifest on the Windows host. Only call after guarded worker deployment/validation. Read docs/MULTIPLANE_DEPTH_TRAVEL_POC.md. Existing render-creative, AMV and Fishing defaults unchanged.


**2026-10-25 cinematic PNG inspection:** Safe read-only control action `media.multiplane-depth-travel.image-inventory` forwards GET `/api/v1/media/multiplane-depth-travel/poc/image-inventory`. No caller path/URL. Lists bounded PNG filenames and alpha/dimension/hash evidence already stored in locally mounted `generated/images` and its `multiplane-poc` child; does not modify source images or publish outputs. Owner approved r2 and has downloaded seven original gothic/cathedral scene layers into `generated/images`; inspect names before planning cinematic render. See `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`.


**2026-10-25 owner-authorized cinematic 2.5D Gothic POC:** `media.multiplane-depth-travel.cinematic-gothic.render` (no args) calls `POST /api/v1/media/multiplane-depth-travel/cinematic-gothic/render`. This reads *only* the seven pinned, exact-hash verified owner-downloaded AI original assets from Windows `generated/images`: six RGBA cutouts plus one opaque moonlit castle background; preserves original sources. Uses continuous Pillow affine camera push/parallax, bounded opacity soft passes, subtle far background push, FFmpeg encode, immutable `generated/videos/multiplane-cinematic-gothic-cathedral-r1.mp4` and JSON hash, no video/YouTube publication. Guarded deployment and HTTP200 plus independent readback remain required. Read `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`.


**Seven-word perspective motion test (2026-10-25):** Owner-approved opt-in render via control action `media.multiplane-depth-travel.words.render` (no arguments); POST `/api/v1/media/multiplane-depth-travel/words/render` reads ONLY seven hash-pinned owner-downloaded transparent title PNGs ONE through SEVEN in Windows `generated/images`. Renders immutable `generated/videos/multiplane-words-one-to-seven-r1.mp4` with JSON fingerprint and host metadata verification. Pure diagnostic 2.5D typography camera movement, silent 9:16 1080×1920/24fps; no source video, publication, or preset changes. See `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`.


**2026-10-25 seven-word readability r2:** Fixed action `media.multiplane-depth-travel.words.r2.render` POST `/api/v1/media/multiplane-depth-travel/words/r2/render` creates immutable `generated/videos/multiplane-words-one-to-seven-r2.mp4`. Preserves prior r1 and adds .78x baseline/readable hold before each depth pass. Same seven pinned word images, 1080×1920/24fps/8s; no source/preset/publication changes. Request requires no arguments; review against r1 with host SHA and decoded frames.


**2026-10-25 word negative-space pass-through revision r3 (owner correction):** Fixed opt-in action `media.multiplane-depth-travel.words.r3.render` POST `/api/v1/media/multiplane-depth-travel/words/r3/render` using original seven hash-locked ONE..SEVEN PNGs. Unlike rejected r2 sideways-exit trick, r3 stacks the fixed foreground-to-background planes and moves the **camera** through verified low-alpha actual O/R counter holes and interletter gaps; the following word remains visible through the foreground transparency. Validates gap patch alpha and image hashes, uses inverse perspective warps with inter-plane Z camera path, preserves r1/r2, emits immutable `generated/videos/multiplane-words-negative-space-r3.mp4` and fingerprint JSON. No existing video/preset/channel/episode modifications; independent Windows host render and actual decoded-frame QA required before completion.


**2026-10-25 owner-approved r4 NONSTOP virtual drone word traversal:** r3 real-alpha letter-hole pass was judged better than r2 but owner rejected per-word Z stopping and center-reset. New opt-in control action `media.multiplane-depth-travel.words.r4.render` uses strict empty args and POST `/api/v1/media/multiplane-depth-travel/words/r4/render`. Seven independently SHA-pinned PNG words at fixed 3D world Z with all plane X/Y origins (0,0); single continuous global forward-Z trajectory and C1-Hermite XY spline flying through six authentic transparent holes; no per-plane stops, re-centering, word movement, alpha fading or cuts, and only global final approach slowdown. Immutable expected output `generated/videos/multiplane-words-continuous-drone-r4.mp4` and JSON. Independent Windows host render, SHA/probe and critical frame/trajectory QA required to claim completion; previous r1–r3/Gothic videos, art, presets and publishing preserved. Canonical decisions in `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`.


**FINAL r4 REAL-WINDOWS PROOF (2026-10-25):** Owner-requested continuous drone word traversal **rendered successfully** via `media.multiplane-depth-travel.words.r4.render`, [terminal control #7171](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7171) HTTP200, `generated/videos/multiplane-words-continuous-drone-r4.mp4` (1080×1920, 24fps, 8s, H264 no audio, 3,468,603 bytes, SHA256 `3b34e37cec9bd33c4a4ba8fd3e1c277d5f3f4c706085470611b235e0c77ed7d9`). Independent [metadata #7172](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7172) matches byte size/SHA and video properties; real decoded frame readbacks [#7173–#7180](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7173) show successive word alpha tunnels, off-axis SIX, readable SEVEN. Guarded deployment SHA `6255befc811083c4628ac1c36756f77e94f7230b`, 185 Spring tests passed. All r1–r3, Gothic samples and user PNGs preserved. **Engineering result verified; owner full-motion artistic approval pending**. All owner decisions and 6 exact physical gap waypoints: `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`.



**2026-10-25 unrestricted 2D XY camera gap navigation:** r4 owner-reviewed positively, but its hand-picked real O/counter openings were horizontally distributed. `media-worker/app/word_multiplane.py::resolve_xy_gap_targets` now supports **any finite normalized X/Y point** with actually transparent alpha, 13x13 clearance and exact explicit-point rejection if blocked; optional bounded nearest-gap adjustment for automatically chosen openings. Existing global C1 XY spline and uninterrupted Z are reused; no X-biased band restriction, fixed-plane repositioning or recentering. Opt-in no-args proof `media.multiplane-depth-travel.words.r5.render` requests large vertical/diagonal swings through actual transparent sections of the original downloaded word PNGs and creates immutable `generated/videos/multiplane-words-full-xy-drone-r5.mp4` (not a change to approved r4). Full documentation: `docs/MULTIPLANE_DEPTH_TRAVEL_POC.md`. Require Windows render receipt and independent SHA/frame review before marking r5 complete.



**Full-XY gap engine + Windows r5 proof completed 2026-10-25:** r4 owner-approved visual baseline is preserved. Internal `resolve_xy_gap_targets` supports any valid X/Y normalized source alpha gap, balanced bounded lookup, 13×13 transparency clearance, strict opaque rejection and global continuous camera through fixed word planes. r5 opt-in full-XY sample was rendered by [#7189](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7189), Windows `generated/videos/multiplane-words-full-xy-drone-r5.mp4`, **1080×1920, 24fps, 8s, silent**, SHA256 `1f41b8e7d33f11ce65774f0c37137271a71241f59ac9964fba5470368054957e`; independent [#7190](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7190) hash match and valid real decoded frames [#7199–#7206](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7199) demonstrate Y and diagonal travel. Guarded Windows deployed SHA `a30537c36f9d522c63a30d3320acf5c260a4980d`, 185 Spring tests pass. Owner creative acceptance of r5 pending; r1–r4/other content unchanged. [Full decision ledger](MULTIPLANE_DEPTH_TRAVEL_POC.md).


**2026-10-25 ORIGINAL IMAGE ASSET LIBRARY (owner authorization):** Categorize all 14 Windows `generated/images` root PNGs into stable reusable images under `scene-layers/gothic-cathedral/` (7 ordered RGBA/RGB cinematic layers) and `typography/number-words/chrome/` (7 number-word alpha cutouts). Implemented fixed media-worker module `media-worker/app/asset_library.py` with immutable SHA pinned byte-for-byte copy, atomic writes, no source deletes, descriptive slugs, ID, tags, provenance/alpha/size/depth catalog `generated/images/_library/catalog.json`; read action `media.asset-library.catalog` and strictly no-args user-authorized write action `media.asset-library.organize`. Compatible renderers `word_multiplane.py` and `cinematic_multiplane.py` prefer canonical locations but fall back to legacy original filenames (both SHA verified), preserving historic outputs. For future new props, search the catalog first; reserve `props/foliage/falling-leaves/` as *future*, do not assert a falling-leaves prop exists. Preserve originals as legacy compatibility aliases during initial non-destructive migration, report unknown files rather than guessing. Need real guarded Windows deployment, copy/index HTTP200, independent catalog/hash readback before claiming completed. Canonical docs: `docs/ASSET_LIBRARY.md`.

- **2026-10-26 Forest original PNG alpha-registration V2, original cutouts unchanged:** `media.forest-png-compare-v2.render` is the fixed no-args mutating call to `POST /api/v1/media/forest-png-svg-compare-v2/render`, and `media.forest-png-compare-v2.inspect-png` / `media.forest-png-compare-v2.inspect-svg` are read-only calls to `GET /api/v1/media/forest-png-svg-compare-v2/inspect/png` / `GET /api/v1/media/forest-png-svg-compare-v2/inspect/svg`. Uses exact already-installed nine original raster masters and seven SVG masters: register thresholded PNG alpha bounds against authored reference visible boxes before shared-camera projection, preserving 10 permanent XYZ placements, 55-degree lens, same sky and ground original PNG cutouts, and all earlier V1 immutable stills. V2 writes new `forest-approach-b-alpha-registered-windows-v2-{png,svg}.png` plus source/transform/hash receipt to the existing Windows generated/images scene-pack preview. Static stills only; ground remains static art plate, not horizontal flyable terrain. Requires independent Windows decoded visual QA before any camera animation. [Run ledger](short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md).
