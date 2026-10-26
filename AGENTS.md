> **2026-10-26 LATEST MULTIPLANE OWNER DIRECTION — DRONE FREEDOM + DISNEY PAINTED SCENE, NOT DESTINATION:** The owner's latest correction **supersedes** earlier recommendations to limit how closely the camera can approach the boy, keep the boy inside the frame, choose a cinematic ending or pre-plan a forest destination. The camera is a **virtual drone that can translate in all X/Y/Z and orient yaw/pitch/roll**, limited only by whether corresponding world-space illustrated artwork has been authored (not by the historic Disney camera rig). Near props growing extremely large, cropped or passed are **legitimate intended perspective**, not defects. Only scene *breaks* are urgent: missing painted backgrounds revealed under transparent cutouts, meadow alpha island showing blue sky beneath ground, inconsistent rooted/foot contacts, missing art at panorama edges or unseen viewpoints, suddenly skipped cutout planes, incorrect ground Z order, and seam/halo/cardboard edges. Disney's original multiplane system used separate painted **clear-glass levels** with independently completed foreground/mid/background painting; it did NOT simply segment a single flattened image. Our initial frame is a reconstruction/compositing target: build **real silhouette alpha art AND completely painted/extended backing scenery hidden by foreground masks**, a continuous fixed illustrated terrain underlay beneath original `ground_meadow.png` decoration, correctly grounded anchors, real near-plane clipping and per-depth occlusion. All objects stay fixed while drone moves. **Next work is reusable generalized scene authoring and multi-view completeness**, NOT a prescribed path/ending, new video, animation of weather/leaves, or PNG/SVG parity. See [canonical newest source-to-scene research and requirements](docs/DRONE_MULTIPLANE_CUTOUT_CONSTRUCTION_FROM_OPENING_FRAME_2026-10-26.md), [updated camera design](docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md), and [120-frame audit's superseding correction](docs/short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md). Original V1 Windows MP4 and original SVG/PNG artwork remain unchanged. This note is research/documentation only; no new render occurred.

> **2026-10-26 FIRST FOREST CAMERA-ONLY MP4 — NEW FULL-RES 120-FRAME QUALITY GATE:** The owner reviewed the actual first Approach B Windows forest MP4 and said the depth idea is **coming to life but needs fixes**. The exact 6.0s 20fps/120-frame SHA-verified uploaded MP4 (`5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`) was inspected **frame-by-frame**, including all original-size decoded frames and camera source math, against the actual Disney Family Museum multiplane reference. **TOP P0 BLOCKERS:** the source meadow RGBA **has a floating island green alpha boundary, visibly exposing sky-blue below/at frame edges even at t0**; the fixed horizontal ground `Y=-1.30` fails grounded hero/root contacts (boy world-cutout lower bound `≈-1.081`); forward camera to `Z=3.53` produces **3.25× boy enlargement**, starts left clipping at frame 85/4.25s, and ends about 58% visible with **no deeper scene payoff**. The distant mountain moving only ~1.10× is CORRECT Disney-style parallax, NOT itself a defect; do not increase mountain zoom independently. **P1:** near-plane whole-quad dropout risk, static terrain occlusion draw-order risk, sparse midground depth/reveal, source PNG size limitations. **NEXT V2** must fix source-only seamless fixed terrain/ground contact, purposeful camera corridor/reveal and stop view before polish/30fps/SVG parity; leave all cutouts stationary. Actual code `media-worker/app/forest_approach_b_camera_v1.py`; precise complete test steps in [`docs/short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md`](docs/short-production-runs/2026-10-26-forest-camera-only-v1-120-frame-visual-qa.md). Analysis updated documentation only; **NO V2 code or MP4 render has been performed**. Existing Windows V1 SHA and videos immutable.

> **2026-10-26 FIRST APPROACH B DISNEY MULTIPLANE CAMERA-ONLY FILM — ACTUAL WINDOWS SUCCESS:** The FIRST camera-only fixed-world forest **is now a real rendered Windows MP4**, not merely stills. New isolated source `media-worker/app/forest_approach_b_camera_v1.py`, routed through GitHub control agent action `media.multiplane-depth-travel.forest-approach-b-camera-v1.render`. Windows worker actual deployed SHA `a419620d55135bf334f5e2b7353af171667a63e0` [#7491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7491). [Actual render #7492](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7492) completed 1280x720 20fps 6.0s H264 at `C:\\contentplatform\\contentplatform\\generated\\videos\\forest-approach-b-png-camera-only-multiplane-windows-v1.mp4`, full SHA256 `5e334996a527b21c74b0bda3cda5c382a548f10d57f96a11798e5c6a9b69cd75`; source 9 original PNGs, 10 frozen XYZ placement quads, physically horizontal approved meadow, fixed authored sky and one world camera. Independent actual Windows SHA/FFprobe [#7493](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7493) and decoded frames [#7494–#7496](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7494) passed. **Creative limitation: final close-up boy at left becomes oversized and edge-clipped; owner visual approval still FALSE.** This is a camera-only PNG technical baseline, not yet SVG moving comparison, pass through boy legs or mountain; improve future camera route/whole-frame clearance without moving cutouts. Prior AGENTS note saying no moving Approach B MP4 exists is historical and SUPERSEDED. Canonical record: [actual run ledger](docs/short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md) and [current direction](docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md). Preserve all original artwork, V1/V2 stills and earlier forest videos.

> **2026-10-26 DISNEY MULTIPLANE CAMERA-ONLY FIRST FOREST TEST — OWNER LOCK:** The first new **Approach B** pastoral forest 2.5D camera test is explicitly **CAMERA MOTION ONLY**. Every cutout (boy, trees, rocks, bushes, hills, ground/paths, clouds as part of sky artwork), orientation, size and world X/Y/Z remains physically fixed. No independent sway, falling leaves, cloud drift, character movement, per-layer fake speed, sliding/recentering, or per-frame compensation. Reference: the Disney multiplane camera's depth/parallax illusion extended to one continuous forward +Z and selective X/Y gap-steering camera. First match an artistically approved frame-0 composition and build real fixed horizontal meadow terrain using the already approved PNG, one proper perspective world camera and viewport-clearance checks; then compare PNG and SVG footage on the Windows worker only if explicitly requested. **CURRENT VERIFIED STATE:** all 9 original source PNGs were found at existing mounted `C:\\contentplatform\\contentplatform\\generated\\images`, installed and verified (GitHub #7455, #7466–#7468); the original 7 SVG masters are also verified. V1 PNG/SVG static comparison #7469–#7471 was followed by **corrected and VERIFIED V2 alpha-pivot registration** #7478–#7481: the old oversized PNG-vs-SVG source dimensions issue is **not an unresolved blocker**. New V2 outputs are STILL IMAGES, not a 2.5D MP4 or owner-approved composition; horizontal ground geometry, correct camera rotation and the first camera-only flight remain unfinished. Read [full up-to-date design/technical audit](docs/DISNEY_MULTIPLANE_CAMERA_ONLY_FOREST_REFERENCE_2026-10-26.md) and [canonical multilayer direction](docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md). Preserve all original assets/old renders. **Documentation update alone is not implementation, deployment or a render.**

> **2026-10-26 VERIFIED WINDOWS IMAGE SOURCE-ROOT PRIORITY — DO NOT REPEAT DOWNLOADS MISLOCATION:** The owner stores newly downloaded/approved scene image cutouts in **`C:\\contentplatform\\contentplatform\\generated\\images`**. This path is ALREADY Docker-mounted to the media worker and image renderer as **`/app/generated/images`** through `CONTENT_PLATFORM_GENERATED_HOST_PATH` in `docker-compose.yml`. For all future forest, multi-plane and source-PNG tasks, FIRST inspect this canonical source directory through GitHub issue-backed Windows control actions. The existing `media.multiplane-depth-travel.image-inventory` [#7455](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7455) found and exact-SHA-verified all NINE approved forest source images there (7 PNG props + sky + ground). Previous assistant mistakenly searched `USERPROFILE/Downloads` only and declared sources absent. That failure was **wrong search-root choice, not user missing files**. Current `media-worker/app/forest_png_scene_assets.py` searches `MEDIA_ROOT/images` root first and uses Downloads only as fallback; [#7466](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7466) 9/9 source discovery, [#7467](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7467) Windows source import, and [#7469](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7469) two actual static rendered comparisons independently QA verified [#7470](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7470)/[#7471](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7471). Preserve originals; never substitute assistant-container images or claim missing source until you have inspected the canonical mounted path. Do not add another bind mount or request a different download folder unless this evidence fails. See `docs/SCENE_COMPOSITION_AND_ASSET_LOD.md` and `docs/short-production-runs/2026-10-26-forest-approach-b-png-vs-svg-cutouts.md`.

> **2026-10-26 REPEAT ACCESS-DENIAL ROOT CAUSE AND MANDATORY LIVE TOOL PROBE — NON-NEGOTIABLE FAILURE PREVENTION:** A later assistant turn falsely claimed the GitHub/Windows worker connector was unavailable **after this same chat had already used the connection successfully**. We examined the failed-turn actions: instead of invoking the provided `functions.exec` orchestrator and discovering GitHub connector actions via `ALL_TOOLS`, the assistant repeatedly invoked `container.exec` with no-op commands, then `web.open` (which gave `DisabledError`). It concluded access was absent merely because GitHub was not a visible standalone namespace. This conclusion was demonstrably **wrong**: in the very next turn, `functions.exec` enumerated **89 `mcp__GitHub__*` connector actions**; `mcp__GitHub__get_repo` confirmed admin/push rights, `mcp__GitHub__fetch_file` read the real repo, and a **fresh new issue [#7352](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7352) returned terminal HTTP200, status IDLE, connected feature ref, deployed SHA `54e58ca09438ead16ae6fb75020261d983dc4d6c`** from the Windows control agent. The failure was assistant **tool selection/inventory reasoning**, NOT project access, Windows availability, source-code limitations, permissions, or a broken local-media worker.
>
> **Mandatory FIRST ACTION for every Content Platform code, Windows-worker, render, repo-update, or status task:** explicitly call `functions.exec` and execute:
>
> ```javascript
> const github = ALL_TOOLS.filter(x => x.name.startsWith("mcp__GitHub__"));
> text(github.map(x => x.name));
> ```
>
> If relevant tools are present, invoke them from that SAME code-mode path via `await tools.mcp__GitHub__fetch_file(...)`, `await tools.mcp__GitHub__update_file(...)`, `await tools.mcp__GitHub__create_issue(...)`, etc. `functions.exec` is the **connector-discovery and invocation transport**, not the OS shell, and it is listed independently from `container`/ `web`. The `ALL_TOOLS` global lists deferred connectors not displayed as standalone namespaces; tool methods have strict signatures in each `description`. A successful control issue means the GitHub listener is available; Windows render remains a separate operation requiring deployment, a terminal render receipt, metadata/decoded frames, and immutable host output.
>
> **False-negative prohibition / fail-closed checklist:** Before saying any variation of “not exposed,” “cannot render in this runtime,” “switch sessions,” or “GitHub isn't callable,” record (1) whether a REAL `functions.exec` invocation was attempted, (2) its actual output including available `mcp__GitHub__*` names or a concrete tool error, (3) whether `get_repo`/`fetch_file` succeeded, and (4) whether the issue-backed `control-agent.update-status` route succeeded if an agent health check is necessary. **If no `functions.exec` attempt occurred, never claim lack of control access.** `web.open` returning `DisabledError`, `container.exec` lacking a checkout, and the absence of a top-level `mcp__GitHub__` tool namespace are NOT availability tests. If a real connector action fails, investigate the precise connector error and prior known-success issues before declaring a verified blocker. Do not tell the owner to switch runtimes/sessions based on speculation.
>
> **Known successful concrete Windows path:** read `control-agent/app.py` and `docs/PLATFORM_CAPABILITIES.md`; check live feature branch HEAD; submit allowlisted JSON issues titled `[CONTROL] ...` with action `control-agent.update` to deploy, poll with `control-agent.update-status`, run exact newly deployed `media....render` once, then independent `review.metadata` and `review.frames`. Prior successful Windows worker render [#7345](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7345), verified host artifact [#7346](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7346). Do not substitute assistant-container encoding. The owner's **pending forest r7** remains to be implemented/rendered separately: match the provided coherent opening image using only available props placed at different fixed depths; fly the word-r5 camera through the boy's *actually verified transparent leg opening*, another tight gap, then **over the mountain and stop**; all objects stationary. This access-rule correction itself does NOT represent an r7 render.

> **2026-10-26 EXACT TOOL-DISCOVERY RECIPE — LIVE VERIFIED ISSUE #7351 — REQUIRED BEFORE EVERY FALSE 'CONTROL AGENT NOT AVAILABLE' CLAIM:** The GitHub and Windows issue-backed control agent **ARE AVAILABLE THROUGH DEFERRED CONNECTED TOOLS**. They may NOT appear as ordinary named tool namespaces, and they do NOT run at `localhost` or inside the assistant container. The owner has repeatedly corrected assistant messages claiming otherwise. **Exact successful discovery sequence (tested in this chat):**
>
> 1. Call the connected-tool orchestrator `functions.exec`, not `container.exec` or `web.open`. Its JavaScript environment exposes `ALL_TOOLS` and `tools` globally. Discover names with `ALL_TOOLS.filter(x => x.name.startsWith("mcp__GitHub__"))`; inspect `description` for each method's strict argument schema. In this conversation this enumerated 95 GitHub/plugin-management actions and exposed `mcp__GitHub__get_repo`, `mcp__GitHub__fetch`, `mcp__GitHub__fetch_file`, `mcp__GitHub__update_file`, `mcp__GitHub__create_file`, `mcp__GitHub__create_issue`, `mcp__GitHub__fetch_issue`, `mcp__GitHub__fetch_issue_comments`. **Absence from a visually enumerated top-level tool list means nothing: inspect `ALL_TOOLS` FIRST.**
> 2. Within `functions.exec`, access the methods as `await tools.mcp__GitHub__get_repo({repository_full_name:"yatharthkatyayan/content-intelligence-platform"})` and `await tools.mcp__GitHub__fetch_file({repository_full_name:"yatharthkatyayan/content-intelligence-platform",ref:"feature/engagement-bait-cross-episode-render",path:"AGENTS.md"})`. Read `result` and `result.content`. Compare feature branches via `mcp__GitHub__fetch` on `https://api.github.com/repos/yatharthkatyayan/content-intelligence-platform/branches?per_page=100`, inspect branch HEAD commit history, existing `AGENTS.md`, and prior render/verification issues. The repository explicitly reported **admin/push** permissions on 2026-10-26.
> 3. The real Windows control agent is implemented in `control-agent/app.py` and runs as a GitHub **issue listener**, polling bracketed `[CONTROL]` issues. Do **not** look for a direct `mcp__ControlAgent__` tool or a local TCP port. Inspect allowlisted `MUTATING_ACTIONS` / `command_to_call`, relevant `docs/PLATFORM_CAPABILITIES.md`, and historical successful issue bodies and result comments. To prove the path is alive without rendering, create a safe issue using `await tools.mcp__GitHub__create_issue({repository_full_name:"yatharthkatyayan/content-intelligence-platform",title:"[CONTROL] Verify Windows control-agent status",body:JSON.stringify({version:1,action:"control-agent.update-status",args:{}},null,2)})`. Poll it with `fetch_issue` and `fetch_issue_comments`; the terminal comment `CONTENT CONTROL RESULT` must show `result.httpStatus=200`, `body.status`, `body.deployedSha`. **Real live proof:** [issue #7351](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7351) reported **HTTP200**, `status=IDLE`, `requestedRef=feature/engagement-bait-cross-episode-render`, `deployedSha=54e58ca09438ead16ae6fb75020261d983dc4d6c`, `pendingRequest=null`.
> 4. To deploy approved code, first commit code/tests/route/control action/**capability-index documentation** to the verified feature branch; then submit one issue `{"version":1,"action":"control-agent.update","idempotencyKey":"<unique-revision-key>","args":{"reason":"<specific approved change>"}}`; HTTP202 means *accepted for update*, **NOT deployed**. Poll independent issues with `control-agent.update-status` until the new SHA and Windows worker health are confirmed. **Past working proof:** [deployment #7335](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7335), [deployment status #7344](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7344).
> 5. For a user-authorized Windows-only render, inspect the exact allowlisted action/route in `control-agent/app.py`, submit exactly one issue using a UNIQUE idempotency key and `args` restricted to that action's schema. Historical r6 action: `media.multiplane-depth-travel.cartoon-forest-word-camera-r6.render`; [render #7345](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7345) terminated **HTTP200** with actual Windows relative MP4 path, SHA256 and duration. Never submit an r6 render just as an availability probe; preserve immutable outputs and don't start duplicate jobs.
> 6. Independently verify the *actual Windows MP4* using read-only `review.metadata` (artifactType `GENERATED_VIDEO`, artifactId `<basename>.mp4`) and `review.frames` (bounded start/end/sample count, `maxWidth` integer **240–720**); historic [metadata #7346](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7346) and [frame inspection #7347](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7347). A GitHub commit, accepted update request, or render issue without terminal receipt is NOT a delivered video.
> 7. **Persistence rule:** Treat the discovered GitHub tools and issue-backed Windows agent as the *default project path in every subsequent conversation*. Repeat tool discovery and the real health check before ever asserting access is absent. A `web.open` `DisabledError`, missing `.git` folder, `localhost:8080` mismatch, or missing explicit top-level GitHub namespace **does not disprove access**. If `functions.exec` or the needed GitHub actions genuinely are absent, only then describe the specific observed missing entry/error and the limits; do not invent that Windows itself is offline. Read this rule FIRST and do not require the owner to remind you again.

> **2026-10-26 CONNECTOR DISCOVERY GATE — PREVENT FALSE ACCESS DENIALS:** GitHub repository access and the established issue-backed Windows control-agent route are **connector workflows, not local-folder/localhost workflows**. BEFORE telling the owner that GitHub, code editing, control-agent access, or Windows rendering is unavailable, enumerate available functions/connector actions (including deferred tools) via `functions.exec` / `ALL_TOOLS`, discover `mcp__GitHub__get_repo`, `mcp__GitHub__fetch_file`, `mcp__GitHub__update_file`, `mcp__GitHub__create_issue`, `mcp__GitHub__fetch_issue` and relevant issue-status operations. Verify active feature branch and inspect the latest successful Windows render issue/receipt; follow the existing allowlisted control-agent issue route for deployment/render/QA. **Absence of a checked-out Git repository, a local `control-agent/` directory, or a localhost Windows worker endpoint in the assistant container is NOT evidence these connector pathways are unavailable.** Only report a blocker if the actual connector/control path was attempted and its specific failure independently verified. The assistant **can edit the owner's Content Platform code** through its GitHub write connector when permissions allow; inability to modify OpenAI/ChatGPT's internal tool-provisioning infrastructure is unrelated and must never be conflated with inability to modify project source code. Never claim a Windows MP4 was rendered merely because GitHub access or issue submission succeeded: require terminal worker receipt and Windows QA. This rule is an operational discovery correction, not a video-render completion report.

> **2026-10-26 OWNER'S ABSOLUTE VIDEO RENDER/DELIVERY RULE — HIGHEST PRIORITY:** For **every user-requested video render, rerender, animation preview, edit, or final export in this Content Platform project**, the ONLY acceptable execution and delivery environment is the **owner's Windows/local media worker**, triggered through the established **GitHub issue-backed control agent** and saved under its **Windows-mounted `generated/videos/`** (or other user-confirmed Windows-worker destination). **NEVER render the requested MP4 in ChatGPT's sandbox, `/mnt/data`, Python/Jupyter, the assistant container, or other temporary/local-to-assistant storage; NEVER substitute a sandbox video or deliver a sandbox link as the video.** This applies to technical prototypes and short tests too. The user cannot access assistant-side temporary files and has repeatedly rejected local-render substitutions. Repo/source editing, static code/test/manifest inspection and documentation can be done in the assistant environment, but the actual VIDEO ENCODE must run in the Windows worker. Prior ChatGPT-local examples (forest r2/r3/r3b, etc.) are **historical failed deliveries, never precedents for new video tasks**. **Check and use the already-proven Windows control-agent route FIRST, rather than repeatedly asserting that access is unavailable.** If control-agent deployment/render fails or is temporarily blocked, diagnose status via GitHub, check historical known-success control actions, recover and resume the same guarded job; do not silently switch to sandbox rendering or falsely claim completion. If genuinely unavailable after checking, state the precise blocker and that NO Windows-rendered MP4 was delivered. Require an actual agent render HTTP receipt + independent Windows FFprobe/metadata/decoded-frame QA, and return the exact Windows path. Never claim success from code/manifest creation alone. Do not start duplicate expensive jobs, overwrite accepted videos, or use a local demonstration as a substitute. **OWNER'S WORDING:** "i don't want your local memory video, i want the video to be rendered using the local media worker always." This rule supersedes all older notes presenting sandbox generation as a fallback.

> **2026-10-25 OWNER-LOCKED MULTILAYER DEPTH VIDEO DIRECTION — READ FIRST ON ANY MULTILAYER TASK:** **`MULTILEVEL_MULTILAYER_VIDEO` / "multilayer depth videos" = flying through stacked illustrated worlds, where each completed layer naturally opens into the next scene behind it.** The camera moves **primarily FORWARD along +Z through the whole world**; each major scene has independent near-foreground props, mid-scene action, a **real background/mountain reveal gate**, and a distinctly authored **next major scene ALREADY deeper behind it**. X/Y camera corrections only route through real gaps; continuous travel, no primarily horizontal side-scroll, no cut/stop/recenter and no flat dead-end background. **The owner explicitly approved this exact definition. DO NOT ask them to restate it or mistake earlier side-track forest r1 for the final direction.** Required creative spec: [`docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md`](docs/MULTILAYER_DEPTH_VIDEO_DIRECTION.md), [v2 registry](docs/video-categories/multilevel-multilayer-video.v2.json), [word r4/r5 movement history](docs/MULTIPLANE_DEPTH_TRAVEL_POC.md), [local forest r2 honest test ledger](docs/short-production-runs/2026-10-25-cartoon-forest-depth-multilevel-z-r2-local.md). The 6s/12fps local r2 **did not cross mountain gate**; no real Windows r2 exists; only forest r1 was Windows verified. This update is DOCS ONLY; do not claim a new render. 

> **2026-10-24 FISHING r4 COMPLETED FULL-BLEED GRADED HD + AUDIO-SAFE WINDOWS MASTER (LATEST):** Render control [#6985](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6985) returned terminal HTTP200 for **`generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-fullbleed-graded-hd-pilot-r4.mp4`**. Independent metadata [#6986](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6986) confirms true **1080×1920 9:16 30fps, 31.328s, source audio present, 32,001,479 bytes, SHA256 `e3c73280b33accd2239ce88c26e63593b32922775af3f544531a7f5def538a39`**. Real decoded [#6987](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6987) shows full-bleed cleaver/fake hand/actor on mobile hook at t4.733 (original letterbox bars eliminated) and anime blade attack t6.417/7.183. **Tight cut [#6990](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6990) t5.583 visually shows real cleaver RAISED before contact; [#6991](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6991) t6.007 shows anime slash/flash in progress.** This verifies the pre-contact handoff more convincingly than a filename-based assumption; precise physical sound peak still remains an editorial timing call. Final [#6988](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6988) shows Toji dialogue and Geto down at t30.237. Independent [#6989](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6989) loudness **−14.43 LUFS and safe −1.72 dBTP**, improving on r3 +0.48 dBTP. **r4 is the current first Fishing polished HD review master**; r3 is preserved (separate file), not overwritten. Hook grade is source-specific; anime remains SDR BOLD. Original hook, original episode, all 65 Fishing pickup bank clips and prior accepted videos unchanged; **no YouTube upload**. [Complete Windows r4 proof and QA ledger](short-production-runs/2026-10-24-fishing-cleaver-toji-geto-graded-hd-r4-terminal-delivery.md). User visual/creative acceptance and broader Fishing virality remain to be tested; do not treat the first render as a measured retention win.

> **2026-10-24 LATEST OWNER FISHING VISUAL FORMAT / TRANSITION TIMING OVERRIDE:** Future **Fishing** videos (viral real footage hook → anime pickup → anime source continuation → emotionally earned payoff) must be native **9:16 portrait, optimized for mobile viewing**, default `1080×1920` via renderer `STANDARD_1080`, never silently inherit AMV V2 square `NATIVE_SQUARE_1080_CAS018`. For action-led viral→anime handoffs, **transition ~0.25 seconds BEFORE anticipated hook contact/impact**, using anime footage that shows the corresponding windup/contact; not at or after the collision, and not a generic 0.25s fade. Verify true action/sound frames, shot-aware portrait crop, captions and mobile-safe UI margins, and ensure subsequent anime footage delivers a satisfying ~30s complete Short. Original square cleaver→Toji/Geto `r1` plan is **SUPERSEDED**; current unrendered [r2 vertical pre-impact request](docs/short-production-runs/2026-10-24-fishing-cleaver-toji-geto-30s-vertical-early-impact-r2.json) targets nominal 30.262s, provisional hook cut 5.750s and anime start 463.088s; frame/sound QA still pending. [Canonical Fishing rules](docs/FISHING_VIRAL_HOOK_ANIME_PAYOFF_2026-10-23.md), [pilot progress and QA](docs/short-production-runs/2026-10-24-fishing-first-local-hook-to-anime-pilot.md). Do not overwrite existing 65 bank source previews or claim actual render from a manifest.

> **2026-10-23 OWNER FINAL LOCK — AMV V2 R2 APPROVED + NO NARRATION DEFAULT:** Owner has watched JJK S02E02 Highlight 05 r2 and explicitly approved it for **all future AMV V2**: source-video grade identical to AMV V1 `PREMIUM_SDR_BOLD`, native 1080 square/full-bleed CAS018, Montserrat ExtraBold **40px** x540/y562 source-dub uppercase CC captions with verified word clocks and subtle shadow/95→106% scale, approved original Neon Brush PNG **390px wide at 60% overall opacity**, brief bottom-center **Glitch Shift** 5.0–9.0s, no permanent top-right logo. **NARRATION OFF BY DEFAULT:** only add minimal original narration when the story truly cannot be understood with edited original dub/action; document the necessity. Source speech/actions/impacts preserved. Engineering default `amvStyle=AMV_V2` (on **explicit V2 requests**) now chooses this watermark and caption preset, without affecting legacy non-V2 renders. Owner requests new source87 E02 Highlights 01–04 using this style, original CC and no unnecessary narration. Existing approved five archival H01–H05 originals and new H05 r1/r2 unchanged; don't auto-replace, upload, or render E03. **Canonical settings and scope:** [AMV V2 locked contract](docs/AMV_V2_LOCKED_STYLE_AND_NO_NARRATION_DEFAULT.md). R2 actual [render #6438](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6438) / exact SHA `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`. This supersedes any old **provisional** or r6-36px/default centre-identity notes, not earlier completed media.

> **2026-10-23 PROVISIONAL OWNER REVIEW — E02 H05 AMV V2 R2 SMALLER TRANSLUCENT WATERMARK + LARGER CAPS:** After watching the first E02 H05 narration-free AMV V2 pilot, the owner said the **source video/edit itself looks good**, but the 560px fully opaque bottom-center logo hijacked attention and captions needed slightly larger text. The owner requested **a single r2 revision**, not any other E02/E03 highlight renders. Active code now draws the verified original **2172×724** Neon Brush source at **390px wide with 60% composite alpha**, still animated Glitch Shift at **5.0–9.0s** bottom-center, and uses Montserrat ExtraBold **40px** (previous approved r6 look was 36px), same center position (540,562), original dialogue words/timing and global premium SDR BOLD square grade. This is a **provisional revised style pending owner review**, not a blanket license to alter prior masters or render more highlights. Actual NEW r2 Windows output **COMPLETED**, 1080-square, 64.523s, full SHA256 `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`, file `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-larger-captions-pilot-r2.mp4`, terminal [render #6438](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6438), independent file/audio/watermark QA [#6439–#6443](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6439). Full status and provenance: [Episode 2 single pilot run](docs/short-production-runs/2026-10-22-source87-episode2-highlight05-amvv2-neon-brush-single-pilot-run.md). Do not silently revert these requested changes based on earlier r6 36px guidance; get r2 user approval before scaling. R1 remains immutable.\n\n> **2026-10-22 ANIME MOMENT LAB WATERMARK OWNER SELECTION — GLITCH SHIFT, NOT BLURRY PREVIEW ASSET:** Owner selected **04 Glitch Shift** Neon Brush watermark for *future* Anime Moment Lab video branding. Required timeline in normal-length Shorts: enter at 5.0s, remain for a four-second window, exit by 9.0s; bottom-center. The 720-square previews on Windows used a **280×93** downsampled bitmap enlarged to 520px, causing owner-reported softness; **NEVER** reuse that low-resolution `anime_moment_lab_neon_brush_preview.png` for production. Actual videos must use the approved transparent original **2172×724** (SHA256 `c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658`) or verified high-resolution equivalent with one high-quality downscale, sharp stationary text and glitch only during short entrance/exit. **This is not yet integrated into real creative renders:** existing `channelBrand` remains legacy top-right text; no one may claim production quality validated until original asset is staged on Windows, a separately named production style is implemented, and a real immutable 1080×1080 host-rendered pilot is inspected. Do not modify finished videos without owner direction. Detailed status: `docs/short-production-runs/2026-10-22-aml-neon-brush-watermark-four-second-previews.md`.

> **2026-10-22 ABSOLUTE OWNER RULE — VIDEO FILES ON WINDOWS, NOT CHATGPT TEMP STORAGE:** Every Content Platform video sample, watermark animation, render or final MP4 intended for owner playback **must be rendered and verified by the Windows local media worker**, saved in the configured host-bound `generated` tree and accessible directly through Windows File Explorer. ChatGPT sandbox `/mnt/data` is NOT an owner-accessible destination and must never be substituted for Windows-host delivery. Before claiming success, check the real local render control returned terminal HTTP200 and verified each MP4 filename, duration and SHA256; mere GitHub commits, control enqueue acknowledgments or chat artifacts are not completion. Preserve approved existing Shorts and use immutable new preview paths. Apply this rule across all future chats and agents, without waiting for the owner to restate it.

> **2026-10-22 18:14 IST LATEST AMV V2 OWNER OVERRIDE — CHECK ACTUAL UPLOADED REFERENCE FIRST:** The owner uploaded `source89-jjk-s02e04-highlight-03-r2-amv-v1-picture-v2-center-montserrat-r6-experiment.mp4` (independently decoded and visually inspected, 75.908458s 1080×1080). This **r6 is the approved STYLE reference** for ALL FUTURE AMV V2 captions: **Montserrat ExtraBold 36px** uppercase, centered (540,562), subtle black outline/shadow, tiny blur, faithful source-dialogue timing, slight 95→106% text scale/fade. The owner did **NOT** select the later Fredoka Bold/44px r9 as the AMV V2 default; those remain historical opt-in tests only. **AMV V2 VIDEO must always be AMV V1's global `PREMIUM_SDR_BOLD` grade and `NATIVE_SQUARE_1080_CAS018` full-bleed square**, without experimental AMV_V2_NEON_CRISP. Every NEW AMV V2 renderer manifest must include `"amvStyle":"AMV_V2"` (server enforces exact r6 caption preset and V1 finish, rejects conflicts). Avoid assuming the latest numbered experiment supersedes the explicitly uploaded visual reference. Actual uploaded video also shows ~42–50s dark/low-information footage and some captions across faces: do not mistake style acceptance for final editorial/video P06 approval. Full [owner visual evidence and binding implementation contract](docs/short-production-runs/2026-10-22-amv-v2-uploaded-r6-style-approval-and-preset-lock.md). Never change prior videos or prior Fredoka experiments unless expressly requested. **This overrides all earlier same-day Fredoka AMV V2 default statements in this document and lower files.**

> **2026-10-21 OWNER-APPROVED POTENTIALMAN BATCH ONE FLAT MUSIC ARCHIVE — TERMINAL COMPLETE:** First ten approved meme Shorts have six rotated local soundtracks embedded and were physically **SHA-verified on Windows as a FLAT folder** `generated/memes/Batch One/`: exactly ten `01-...` to `10-...-audio.mp4` files plus `batch-one-manifest.json`, no meme-type child folders and **old ten nested type folders successfully removed**. [Original migration #5953](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5953) HTTP200; [independent same-data readback #5954](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5954) HTTP200 reusedExisting=true; exact manifest SHA256 `72e7e9987e021609eb106f584e0871ac4e56f39bd0e6fd9be6fef5043220f7a5`; guarded deployed worker SHA `3a51cdce6e616c104cb2baacd671ffd5faa245dc`, tests passed. Current authoritative inventory: `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`; [full 10 audio-rotation hash receipts and migration ledger](docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md). **Supersedes any earlier nested Batch One type-folder and silent-release instructions**; for FUTURE numbered batches, keep `generated/memes/{Batch Name}/` flat, meme type in manifest only, vary/rotate suitable audio from `generated/audio/meme` (avoid unnatural repeat or song truncation, prefer ending alignment where suitable). Existing unbatched `generated/memes/Minor Inconvenience/` cashier pilot, original silent `generated/videos/` renders, audio source files, and soundtest backups untouched; no `generated/final/` duplicates, no YouTube writes. Local downloaded soundtrack provenance and YouTube rights remain UNVERIFIED—review before publishing.\n\n> **LATEST 2026-10-21 OWNER OVERRIDE — FLAT MEME BATCH + SOUND ROTATION:** User approved ten Batch One meme visuals and now directs adding sounds from host `generated/audio/meme` across the whole ten on a rolling/varied basis, replacing the old `generated/memes/Batch One/{Meme Type}/` nested category structure with only **10 audio-backed MP4s directly inside `generated/memes/Batch One/` plus one manifest**. Meme-type becomes metadata, not folder; this supersedes all older Batch One type-folder/archive rules. Preserve immutable silent `generated/videos/` originals, soundtest previews/provenance, original audio, and separately archived unbatched Mahoraga cashier pilot. Rotate among sufficiently long compatible audio (do not force noisy loops for short sounds), use end-aligned excerpt when relevant, keep zero YouTube uploads, review music rights in Studio. Actual latest host audio inventory #5913 has eight audio files; selected six-source rotation, hash-pinned preview manifests, safe flat atomic migration and terminal receipt plan at `docs/short-production-runs/2026-10-21-potentialman-batch-one-flat-audio-refresh.md`. **Never claim flat migration done until real guarded deployment, 10/10 MP4 checksums, and old nested folder removal verified.** [Folder naming standard](docs/MEDIA_COLLECTION_FOLDER_NAMING.md).

> **2026-10-21 MEGUMI AUDIO TAIL R2 COMPLETE ON WINDOWS HOST:** Owner rejected start-of-song audio for Batch One #01 and chose sound around original 9s with song/video ending together. Guarded worker deployed SHA `0d1ac361022c4a709b432dfe6523ec874d174aa4`, Spring 185/185 tests. Real mux [#5908](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5908) HTTP200 generated **`generated/videos/meme-jjk-s02e17-captcha-vs-megumi-square-sdr-bold-r1-soundtest-r2.mp4`**, SHA256 `d4ba4aad659abc36fbb1e286a3f95c2a0c990ad353855865f937a15a6c99f75c`, **video unchanged 7.132s**, worker-probed audio length 15.580590s → selected audio **8.448465s–15.580590s**, so original 9s beat plays at 0.5515s. No loop/end-fade, true endpoint AAC 7.132s. Independent #5909 metadata, #5910 audio packets no gaps/tail non-silent, #5911 loudness −17.56 LUFS/−3.49 dBTP, #5912 frames hands→face→Mahoraga full bleed with captions/watermark. Old r1 test and all 10 silent Batch One releases untouched. Owner listening/usage rights pending; no upload/schedule. Full [audio pilot ledger](docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md). Treat tail end-alignment as the default approach when the user requests music ending exactly with video; do not force all future sounds to this mode without contextual direction.\n\n> **2026-10-21 OWNER AUDIO-SYNC CORRECTION (AUTHORITATIVE):** For the separate Megumi CAPTCHA Batch One sound-on review, DO NOT use beginning of `High-Cortisol-vs-SnapYT.App.m4a`. Owner says trendy moment is around original audio **9s**; make a distinct immutable r2 sound preview using the song **ending simultaneously with 7.132125s video**, deriving audio source in-point at runtime as `audioDuration - videoDuration` (known approx 15.581−7.132125=**8.448875s**; the original 9s moment occurs around video **0.551s**). Renderer supports vetted `alignmentMode: END_ALIGNED` with no sound looping/end fade and video H264 stream copy. Preserve original 10 owner-approved silent MP4s, old soundtest r1, source/video/audio SHA, and no YouTube writes. Details + real QA outcomes (as completed) in `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`; r2 exact manifest `docs/short-production-runs/2026-10-21-potentialman-batch-one-01-captcha-local-soundtest-r2-end-aligned.json`. Guarded deployment required before claiming output.\n\n> **2026-10-21 MEME HIGH-CORTISOL AUDIO PILOT ACTUALLY COMPLETED:** User asked to inspect host `generated/audio/meme` and test one soundtrack in first publishing cohort. Actual inventory control [#5883](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5883) found exactly `High-Cortisol-vs-SnapYT.App.m4a` (AAC, 15.581s, SHA `ceaf6328...`). Review-only 1080-square Megumi CAPTCHA mux created at `generated/videos/meme-jjk-s02e17-captcha-vs-megumi-square-sdr-bold-r1-soundtest-r1.mp4`, control [#5893](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5893) HTTP200, full SHA256 `117ca7e8cabfd1b97003410c146b0ad6eb5b586369cb7fb0352c97543f58a453`, 7.132s, H264 video copied, AAC added; loudness QA #5895 −18.16 LUFS/−5.27 dBTP, decoded frames #5896 show hands→eyes→Mahoraga, watermark/caption/full-bleed intact. The 10 originally approved silent `generated/memes/Batch One/{Meme Type}` files remain immutable and unmodified. **Creative timing owner review and soundtrack licensing are OPEN; do not publish or replace Batch One automatically.** Full host receipt/fix/history and TikTok source/rights research in `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`.\n\n> **2026-10-21 NEW POTENTIALMAN BATCH ONE AUDIO TEST:** Owner asked to inspect actual Windows-host `generated/audio/meme`, add the existing soundtrack to **one** approved Batch One meme as a separate review-only video, and research TikTok anime-meme sounds. Control: `media.meme-audio-list` scoped to generated/audio/meme; `media.meme-sound-preview` via exact repo JSON with audio/source SHA256 and original H264 bitstream copy, AAC soundtrack trim/fade, output under generated/videos `-soundtest-r1.mp4` (not approved Batch One folder). No silent-master replacement, no YouTube upload, no music rights assumed. Check real host listing/deployed build and media QA; TikTok music licenses don't transfer automatically to YouTube Shorts. Owner's run ledger: `docs/short-production-runs/2026-10-21-potentialman-batch-one-audio-pilot.md`.\n\n> **2026-10-21 POTENTIALMAN BATCH ONE COMPLETE 10/10 ON LOCAL WINDOWS HOST:** User-approved first posting cohort physically archived at `generated/memes/Batch One/{Meme Type}/` with ten category subfolders, each holding the exact selected r1/r2 MP4 and its immutable provenance sidecar. **Every control [#5861–#5870](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5861) terminal HTTP200**, 10/10 exact SHA256 matches and sidecar SHA readbacks, `sourcePreserved=true`, `copiesInGeneratedFinal=false`, `youtubeUploaded=false`. Guarded healthy deployed worker SHA `4dde9db3ca46b19ce78a88a3612f492ddd45466a` (#5860). The canonical ordered batch inventory with every real receipt is `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`; [complete run ledger](docs/short-production-runs/2026-10-21-potentialman-meme-batch-10-ledger.md). Original Mahoraga cashier r7 remains unbatched, not part of ten. No re-encode, no YouTube upload/schedule/music. This entry **supersedes earlier Batch One code-staged / not yet archived notes**.\n\n> **2026-10-21 OWNER-APPROVED POTENTIALMAN MEME BATCH ONE:** Ten locally rendered, hash-verified meme Shorts have explicit owner approval to archive as the **first posting cohort, Batch One**, while keeping meme-type subfolders: `generated/memes/Batch One/{Meme Type}/`. Owner approval applies only to the ten selected final revisions (six r1, four r2) listed with exact SHA256, publishing sequence, manifests and source P06 proof in `docs/short-production-runs/2026-10-21-potentialman-batch-one-release-index.json`. Reuse existing `media.meme-archive` with validated optional `batchName` and guarded deployment; preserve previously archived Mahoraga r7 in legacy `generated/memes/Minor Inconvenience/`, all `generated/videos/` originals, no `generated/final/`, no YouTube upload/schedule or automatic music. See `docs/MEDIA_COLLECTION_FOLDER_NAMING.md` and owning ten-video ledger. Do not report local archive success until 10/10 HTTP200 hash readbacks.\n\n> **2026-10-21 R7 ACTUAL MEME COLLECTION ARCHIVE COMPLETED ON WINDOWS-HOST GENERATED MOUNT:** Owner-approved PotentialMan Editz Mahoraga r7 is now copied **without re-encoding** into `generated/memes/Minor Inconvenience/meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4`. [Successful local control #5806](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5806) returned HTTP200 and readback SHA256 `c1b95fafe48bbbb27be55be8fa65d9ff1fe691ed8e2031f4b449f3412927ea68`, size **2,848,738 bytes**, per-video `*.manifest.json` SHA256 `200e86f071b4f0ca3f3877ee2fadb8d6a6e1a1a8f5d91bdc7f669851c013c65b`, `sourcePreserved=true`, `copiesInGeneratedFinal=false`, `youtubeUploaded=false`. [Guarded deployed SHA check #5805](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5805) confirmed stack `d147410231fed641afd1cc12d3585c083b6f8c53` healthy, succeeded after existing tests. **This is the release collection; generated/videos remains immutable working render**. Follow [canonical collection contract](docs/MEDIA_COLLECTION_FOLDER_NAMING.md) and r7 style; no season/episode folders for Memes.

> **2026-10-21 LATEST OWNER-APPROVED POTENTIALMAN EDITZ MEME LOCK / TYPE-BASED ARCHIVE:** The user accepted real local JJK S02E17 Mahoraga r7 as the canonical PotentialMan Editz meme style, not merely a pending sample. **Lock the approved visual baseline**: native full-bleed 1080×1080 after trimming source baked black bars, `PREMIUM_SDR_BOLD` grade, small black-shadowed AMV-caption-lane text when appropriate, bottom-center transparent Megumi/PotentialMan Editz IMAGE watermark, no baked audio/sound, meaningful setup→payoff footage. Supersedes this document's older meme-brand direction requiring small top-right Anime Moment Lab. One user-facing release collection: `generated/memes/{Meme Type}/` (NEVER episode-named or `generated/final/`). First approved file `meme-jjk-s02e17-mahoraga-card-declined-square-sdr-bold-r7.mp4` must archive under `generated/memes/Minor Inconvenience/`, preserving untouched `generated/videos/` immutable render, exact SHA256 `c1b95fafe48bbbb27be55be8fa65d9ff1fe691ed8e2031f4b449f3412927ea68`, and separate provenance manifest. New allowlisted repo-driven `media.meme-archive` action + local `media-worker/app/meme_collection_archive.py` are source-staged; verify guarded deployed SHA and real archive control receipt before claiming the file moved. Canonical [collection standard](docs/MEDIA_COLLECTION_FOLDER_NAMING.md) and [r7 run ledger](docs/short-production-runs/2026-10-21-mahoraga-first-meme-community-discovery-and-local-render-run.md). No YouTube write.

> **2026-10-21 ACCESS-DENIAL PREVENTION: DISCOVERY FIRST, NOT NAMESPACE GUESSING:** User again challenged a false claim that the assistant “only has container, web, python and image tools” after a prior repo/control-agent workflow. **Root cause of that incorrect answer: failing to inspect nested connector tool discovery; a visible namespace list alone is NOT a comprehensive capability inventory.** In this exact follow-up the assistant enumerated `ALL_TOOLS` through `functions.exec` and found **89 `mcp__GitHub__` actions**, including `fetch`, `fetch_file`, `create_file`, `update_file`, `create_issue` and `fetch_issue_comments`; successfully read branches and `AGENTS.md` from authenticated GitHub. **Do this first on EVERY relevant task BEFORE discussing access.** There is NO project rule requiring denial; the project's rules require checking GitHub/latest branch/history and working in chat. If a previous assistant said tools were missing, consider it **unverified misinformation**, not a persisted environmental fact. Claim “unavailable” only after discovery AND a concrete unsuccessful call with a specific error; a stale previous denial is never evidence. Likewise, don't promise perpetual access; connector availability must be verified each turn. The Windows local media-worker can be controlled via allowlisted GitHub `[CONTROL]` issues after checking deployed SHA; do not conflate connector tools with direct Windows shell commands. When a user raises this issue, acknowledge the execution mistake, verify a real authenticated call, correct repo documentation, and **return to the outstanding user-authorized task** instead of repeating another speculative refusal.

> **2026-10-21 VERIFIED GITHUB ACCESS RECURRING FALSE-DENIAL PREVENTION:** User explicitly corrected two **false assistant claims** that repo write/local render access was missing. A narrow list of visible namespaces does **not** establish tool unavailability. **Mandatory first action for repo/local-render tasks:** use `functions.exec` to enumerate `ALL_TOOLS` for `mcp__GitHub__` tools (`fetch_file`, `create_file`, `update_file`, `create_issue`, `fetch_issue_comments`) and try an authenticated GitHub read. Before declaring local render unavailable, inspect `docs/PLATFORM_CAPABILITIES.md` and past successful `[CONTROL]` GitHub issue actions (`media.render-meme-repo-file`, `review.metadata`, `review.frames`, `control-agent.update-status`) using the listener already installed on the user's Windows host. If permissions fail, report the actual failure with evidence. **Do not repeat an unverified 'tools not exposed' refusal or ask the user to repeat the repo-access request.** Real 2026-10-21 Mahoraga render r3 success confirms connector use and local output; see [run ledger](docs/short-production-runs/2026-10-21-mahoraga-first-meme-community-discovery-and-local-render-run.md). Always respect current connection permissions and branch authority; no blanket promise of availability in all sessions.

> **2026-10-21 OWNER-LOCKED NEVER STOP JUST BECAUSE BUILD IS SLOW:** A Docker/media-worker build or async render taking many minutes is **not** itself a blocker or user-approved phase boundary. Once a work task is authorized, continue polling supported progress signals, inspect prior repo history for recovery, wait for terminal success/failure, and automatically execute the next already-planned local render/QA steps. Use useful user-visible progress updates; don't demand another `continue` just because a build reached a checkpoint. Split work and state `ACTION REQUIRED` only for a **genuine** environment/tool limitation, hard execution deadline, safety/rights approval, need for a user-side action, or verified failure. Verify real deployed SHA rather than treating stale heartbeat while updater runs synchronously as a stopped listener. Example: Mahoraga first meme's 2026-10-21 guarded updater built worker for ~20 min, resumed without manual intervention, deployed successfully and rendered square silent r2; full evidence [ledger](docs/short-production-runs/2026-10-21-mahoraga-first-meme-community-discovery-and-local-render-run.md). **Do not repeat the earlier premature phase stop.**

> **2026-10-21 OWNER-LOCKED GITHUB WRITE-ACCESS VERIFICATION — NEVER CLAIM NO ACCESS WITHOUT CHECKING:** The connected GitHub integration **has actually supported authenticated repository reads AND writes** to `yatharthkatyayan/content-intelligence-platform` using the `mcp__GitHub__fetch_file`, `mcp__GitHub__create_file`, and `mcp__GitHub__update_file` tools. The active code source of truth is the latest relevant branch, currently `feature/engagement-bait-cross-episode-render`; `main` can be stale. **On every new chat/task, discover the available GitHub connector tools (via tool discovery / `functions.exec` / `ALL_TOOLS` when relevant), inspect branches/history and test actual authenticated read/write capabilities before stating access is unavailable.** Do not assume permission based on tool descriptions alone, nor claim writes are impossible solely because GitHub helpers are nested or require discovery. When a legitimate edit is requested, attempt the actual authorized commit on the correct branch and verify the new SHA. If a real 403/401/missing-capability occurs, report the specific observed failure, not a blanket false statement. **Do not claim write access is guaranteed at every future instant:** tool availability, user connection and permissions may change; *always verify* instead of either assuming access or assuming its absence. User specifically corrected an inaccurate 2026-10-21 statement about missing repo-write access after prior successful commits. Work in current chat, use prior successful GitHub history/control-agent Windows-worker workflow, and do not demand a source ZIP or ask for manual changes unless actually blocked.

> **2026-10-21 LATEST OWNER-LOCKED ANIME MEME DISCOVERY / COMMUNITY REUSE / CLIP BANK:** For ALL future experimental meme work, read the [binding MEME community discovery and sourcing contract](docs/ANIME_MEME_COMMUNITY_DISCOVERY_REUSE_AND_CLIP_BANK_CONTRACT_2026-10-21.md) before planning, sourcing or editing. Both LEGACY and NEW community memes; near-same jokes/captions/layouts and occasional direct community images/clips permitted as editorial choices **subject to proper reuse rights/provenance**, legitimate clean assets with no visible watermarks and non-identical-spam guard. Maintain separately **Meme Idea Bank** plus **reusable character/reaction Meme Clip Bank**: a Megumi moving clip can be reused for Potential Man, introvert, Mahoraga, etc. Future cross-episode/cross-anime comparison/engagement bait (e.g. Goku vs Gojo) is allowed. Small readable flexible caption placement including CENTER, no fixed 2-line cap; native 1080x1080 square full-bleed and global PREMIUM_SDR_BOLD; small 'Anime Moment Lab' top-right; **LOCAL FILE HAS NO BAKED MUSIC**, eventual sound added through YouTube Shorts picker. Meme workflow belongs to a separate experimental YouTube channel; no channel/upload authorized. This overturns older assistant bans on exact meme jokes/media, mandatory original phrasing, top-only max-two-lines, and fixed meme cooldowns/ratios; however copyright permission and YPP originality are separate publication checks. Current worker code still has legacy fixed top/two lines and synthetic audio: future implementation needed. Historical Gojo r2 remains untouched.

> **2026-10-21 OWNER RULE — NO ROUTINE SPOILER ALERTS IN SHORTS/METADATA:** Do **not** prepend or append generic "spoiler alert", "spoilers for [episode]", "episode spoilers", "major spoilers", warning emoji, or "contains spoilers" boilerplate to **any** new anime Short, Highlight, Recap, title, description, cover, pinned comment, or playlist copy. A spoiler notice is an exceptional, purposeful option **only for verified genuinely newly released** material where the major reveal still warrants a warning; it is not automatic even then. Established anime episodes should have confident, scene-accurate story descriptions and necessary rights attribution **without** spoiler-warning language. Applies to all future agents and chats; historical source footage and user-approved video files remain unchanged. Canonical [metadata standard](docs/YOUTUBE_VIDEO_METADATA_TAG_SELECTION_STANDARD.md) and [P07](docs/PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md).

> **2026-10-21 OWNER-LOCKED FUTURE ANIME RELEASE ROUTING + AMV RETENTION (OVERRIDES OLDER `generated/final/` PROMOTION INSTRUCTIONS FOR THESE FORMATS):** Every **new episodic Recap** has exactly ONE organized user-facing release destination: `generated/recaps/{Anime} - Season {SS} - Episode {EE}/`. Every **new standalone Highlight** has exactly ONE organized user-facing release destination: `generated/highlights/{Anime} - Season {SS} - Episode {EE}/`. **Do NOT also promote/copy either format into `generated/final/`**, or create another release-folder duplicate. Continue retaining `generated/videos/` immutable render/review source versions and hash/provenance manifests; that working source is not a second release collection. Existing JJK S02E02 five-Highlight dual-folder export #5562/#5563 and other already accepted historical masters are exceptions frozen in place—do NOT delete, rewrite or retroactively move them absent a separate explicit request. **BOTH formats MUST use the SAME high-retention AMV cinematic editorial principles:** immediately engaging truthful hook; source-first original 1× English-dub performances and effects; emotion-led fast–slow–fast rhythm; preserve strong attacks→impacts→reactions/payoffs and meaningful visual/action continuity; concise original explanatory narration only where helpful; purposeful shot-aware square crop/hard cuts; do not force zoom/pan/rapid cuts or trim impactful combat merely to chase cut counts. **Different narrative scopes remain:** Recap = connected selection of the episode's central events; Highlight = one independently satisfying standout moment/mini-story. Apply full 1080×1080 full-bleed square, uniform root `PREMIUM_SDR_BOLD`, small persistent top-right `ANIME MOMENT LAB` identity, real P06 QA and user-owned YouTube publication. Retention benefits are an editorial goal to test with real audience metrics, not a proven guarantee. Canonical [folder contract](docs/MEDIA_COLLECTION_FOLDER_NAMING.md) and [AMV editing contract](docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md).

> **2026-10-20 LATEST EXPLICIT OWNER GEOMETRY CORRECTION — OVERRIDES PRIOR 9:16-ONLY AMV EXPERIMENT NOTES:** Anime Moment Lab independent AMV review outputs must remain **1080×1080 native SQUARE (1:1)**, while using **ONE full-bleed, subject-focused cropped source frame** to occupy the entire square. NO `FIT_BLUR`, 16:9 inset, blurred background, letterboxing, or portrait 1080×1920 output. **The user asked for square output, NOT 9:16 portrait:** earlier portrait-only V5/V6 documents are historical and this newer owner directive supersedes their output-dimension requirement. Read [source87 Geto full-bleed V7 correction + actual worker geometry contract](docs/short-production-runs/2026-10-20-source87-geto-amv-square-fullbleed-owner-correction-v7.md). Code: `NATIVE_SQUARE_1080_CAS018` + per-VIDEO `COVER_CROP` + actor-safe `focusX`; rare `PUSH_IN/PULL_OUT` are supported, `PAN_LEFT/RIGHT` are not for COVER_CROP; `SQUARE_CINEMA` uses blur composition and is not the desired full-bleed mode. Preserve the Black Flash story-first original acting/pacing; avoid artificial cut quotas. Cropping is NOT a copyright workaround and does not guarantee Content ID clearance, original creator commentary/rights verification remain essential. Preserve V1–V6 and accepted recaps, no automatic upload.

> **2026-10-20 NEW OWNER PORTRAIT-ONLY AMV TEST RULE — COPYRIGHT-CLAIM FEEDBACK:** For the **independent anime-AMV Shorts experimental lane**, prioritize **full-bleed true portrait (9:16) character-focused visuals**, avoid FIT_BLUR, SQUARE_CINEMA and visible full-source 16:9 panels, and place intentional subject-aware punch/reaction cuts at real source evidence. Read [source87 portrait-only V5 source-shot review, verified screenplay and copyright caveat](docs/short-production-runs/2026-10-20-source87-geto-amv-portrait-only-owner-feedback-and-v5-render-plan.md). This does **not** retroactively override approved episodic recap framing, the authentic Black Flash story-first pacing standard or selected original actor dialogue 1x. The owner reports a copyright claim for wide-looking V3; **do not claim wide framing caused it or that portrait cropping, color grading or pan/zoom avoids Content ID or clears rights**. Actual copyright claim/strike, music vs image and Studio enforcement must be reviewed separately. No aspect-ratio obfuscation, pitch/speed tricks or mirroring to bypass detection. Existing worker `COVER_CROP` supports STATIC/PUSH_IN/PULL_OUT at focusX; true PAN with COVER_CROP is NOT IMPLEMENTED. Approved source-first meaningful commentary remains mandatory; never pretend an unsupported motion exists. Original source87 V1–V4 archives untouched.

> **2026-10-20 HIGHEST PRIORITY AMV RHYTHM REFINEMENT — OWNER BLACK FLASH VIDEO DIRECTLY INSPECTED:** Anime Moment Lab must favor **story-directed, emotionally earned fast–slow–fast pacing**, NOT arbitrary 1.5–3s cuts or a mandatory 18–35 cut/change count. User supplied a real **160.34s, 640×640, 30fps** anime edit with purposeful ~4–8s live dialogue/actor/reaction holds, a deliberately quieter middle, and *concentrated* fast action/bright/red-black impact changes near the final climax. FULL direct source inspection and measured trigger caveats in [binding Black Flash editorial reference](docs/reference-video-reviews/2026-10-20-the-black-flash-160s-pacing-and-editorial-rhythm.md). This **SUPERSEDES earlier recommended numerical edit densities WHERE CONFLICTING**; the older values are only loose diagnostic examples, NEVER a release quota. Hold intact acting/meaningful wide shots, preserve original dub and controlled tension; cut on motivated actor reaction/physical action/plot turn, reserve flashes/punches/effects for the deserved payoff, use visibly polished scene-aware color. Still reject long BLANK/UNRELATED scenery under VO; length alone is not failure. **187 color-change detector triggers are NOT 187 physical hard cuts; MP4 alone provides no verified YouTube retention data.** Apply reference in P04/P05/P06 and distinguish the source87 Geto V1 16 scene/33.47s experiment and pending immutable V2 from any future user-approved source-first cinematic revision.

> **2026-10-20 PERMANENT ANIME MOMENT LAB AMV-QUALITY RULE — FUTURE CHATS/AGENTS (OWNER-LOCKED):** For ALL **new** anime Highlights, Moment Hooks and episodic recap Shorts, independently read the FULL [AMV pacing, visual-beat, camera, grade and QA contract](docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md) **before** P04 story lock, P05 scene/subclip plans or P06 render/approval. This is an enforceable editorial/QA standard, not optional inspiration. The source86 actual-video audit proves that 45 top-level static-square narrator scenes over 327s can leave 5–8s dark/blank/irrelevant source shots and underwhelming visual richness. No future agent may use scene-count, `motion: STATIC`, or `pictureGrade: VIVID` alone as proof of energetic editing/visible color grading. Plan exact SOURCE-VERIFIED narrative visual subbeats, recognizable faces and reactions, first-frame hook, purposeful cuts, sensible punch/pan when physically supported, explicit low-information hold limits, visible time-matched grade A/B and actual finished-MP4 QA. Default low-info >5s is a revise/fail unless a proven creative exception; ~1.5–3s typical narrated visual-change target and ~18–35 meaningful visual changes per 60–100s are testable defaults, **not compulsory cuts or evidence of YouTube uplift**. Safeguard natural actor audio/captions, 1:1 square geometry, source truth, emotional held performances, and existing >8.5 viewer score / >=8 hook/pacing. **Existing worker square crop currently does NOT support animated square zoom/pan or narration-under-multisubclip montage**; report `NOT_IMPLEMENTED`, do not fake it or break source/audio. Do not retroactively alter approved MP4s, interfere with in-flight sources or grant YouTube writes. Phase-specific links in P04/P05/P06 and finishing SOP are mandatory.

> **2026-10-20 ABSOLUTE OWNER RULES — HISTORY FIRST / NO CHECKPOINT STOP (ALL FUTURE AGENTS AND CHATS)**
>
> **A. BEFORE ANY PROJECT WORK:** Check the latest relevant GitHub branches/commits (do not assume `main`), active owner/run, mandatory agent and phase docs, and **actual earlier successful execution evidence**—source artifacts, correction ledgers, real submissions, control results, tests and independent READY/render readbacks—not merely summaries. Prefer the closest proven approach, understand past failures/workarounds, reuse cached successful outputs and record the specific precedent in the owning run. The user will **not** remind you to check history. If no precedent applies, document what was searched and the genuine difference. Do not ask the user for data, launch new pipelines or declare a blocker until the existing proven path has been checked.
>
> **B. AUDIO / TRANSCRIPT / CAPTIONS MUST CONTINUE:** A saved checkpoint, correction proposal, chunk, queue event, diagnostic result, docs commit or progress notification **is not an exit**. Do not stop unfinished P02 audio, P03 whole-episode English-dub corrections or P05 source/narration caption timing just to ask the user to say `continue`. Keep executing the remaining accepted-workflow steps in the same phase/chat until the actual exit tests are met, or a **serious evidence-proven and unrecoverable blocker** remains after trying historical workarounds and safe in-scope options. Keep immutable source timing and preserve genuine uncertainties; do not fabricate words or Spring READY. A lack of directly model-listenable audio or matching dub CC is **not automatically a blocker**: source87 (S02E02), source94 and source95 already passed contextual two-pass Spring verification with recorded caveats. Preserve P03/P05 separation and user-controlled publication.
>
> **Canonical full protocol:** [mandatory history-first / audio-caption completion contract](docs/HISTORY_FIRST_AND_AUDIO_CAPTION_COMPLETION_CONTRACT.md). Prior successful source87/94/95 artifacts and the source88 correction to earlier false blocker are cited there. This rule supersedes any older "pause at checkpoint", "request continue" or "must upload direct-listenable audio first" wording; it does not supersede safety, payment/authorization, single-owner or truthful quality gates.

> **2026-10-20 USER-LOCKED P03 AUTONOMOUS BATCH-BLOCKER AUDIT (ALL FUTURE EPISODES):**

**Binding instructions:** A user's explicit correction of an original dubbed word or phrase is the authoritative lexical adjudication for that specified source span, even when independent ASR decoders or translated subtitles disagree. Record the **exact owner-confirmed wording**, source fingerprint, original immutable word indexes/timestamp envelopes, contradictory ASR provenance, and separate `nativeWordTimeStatus=P05_PENDING`. Do not re-open or re-request a previously owner-confirmed lexeme. Confirmed words are not evidence that ChatGPT directly heard source audio, and do not, by themselves, complete full-episode P03 two-pass verification or Spring `READY`.

When a user requests continued episode production or explicitly says **do not stop until all blockers are found**, perform an **episode-wide, evidence-driven, bounded blocker sweep in the SAME owning phase** before asking for any further actor line. Read existing GitHub current branch, original context/overlay, actor sidecars, all indexed corrections, low-confidence tokens, long and short ASR gaps, credits/OST and preview, previously run original-dub model results, P03 Spring status and downstream P04–P06 prerequisites. Resolve all possible issues independently from cached resources and minimal genuinely distinct no-cost targeted calls. Do NOT interrupt after each ambiguous phrase, repeatedly ask user to type one line, duplicate expensive cached preprocessing, create third/fourth review passes or bypass mandatory quality gates. Save a **single consolidated blocker ledger** classifying each as `RESOLVED`, `SOURCE_EVIDENCE_OPEN`, `OWNER_LEXEME_NEEDED`, `P05_NATIVE_TIMING_LATER`, `ENVIRONMENT_RUNTIME`, or `DOWNSTREAM_NOT_YET_ENTERED`, with exact source windows/indices, prior evidence, next allowed action and grouping by urgency. Collect every genuine source-specific question for the user **at the end** of the exhaustive sweep rather than using per-line stop/continue loops. A user choosing to continue does not mean falsely claiming work can run asynchronously or P03 is READY. Keep subsequent phase work gated by genuinely accepted P03 even if useful read-only preplanning can proceed. Preserve single owner and report complete, honest status rather than generic timeouts.

**Current source88 precedent:** JJK S02E03 actor English-dub raw index1121–1123 approx799.762–800.284s has original `Give me new`; Groq original source also hears that, local small.en/medium.en hear `Give me your`; a caption variant suggests `gifting him`. On **2026-10-20 user explicitly confirmed `gifting him physical prowess.` is correct**, so **`gifting him` is the owner-approved original-English-dub lexical correction**, superseding the model disagreement, without manufacturing two separate word clocks or claiming complete P03. Riko 01:23–01:28 and Riko/Kuroi 17:38–17:49 were also independently user confirmed on 2026-10-20. See [source88 active recap run](docs/short-production-runs/2026-10-19-source88-jjk-s02e03-recap-production.md) and source88 transcript sidecars/working overlay.

> **2026-10-19 GOOGLE FLOW HALLWAY IMAGE-TO-VIDEO POC FIRST SCRIPT READY:** User asked "give the script to animate these images" after six ChatGPT original flat-2D stills were generated. **First/last-frame 6-second Veo Lite** motion uses actual images `cautious_figure_in_a_moody_hallway.png` (START: two ivory eyes OPEN, normal hallway) and `cyan_doorway_at_corridor_s_end.png` (END: eyes OPEN, one cyan end door). `blinking_in_the_midnight_corridor.png` (eyes CLOSED, normal hallway) is OPTIONAL middle motion reference / split-shot fallback, NOT a third input slot supported by Flow Frames. Beat timing: 0–1.8s quiet normal hall; 1.8–2.1s ONE fast blink; 2.1–2.3s cyan end door APPEARS INSTANTLY while eyes closed; 2.3–4.2s eye-open disbelief; 4.2–6s cautious hand move and door closed. Strict NO eyebrows/mouth/3D/extra actors/camera movement. Flow Video > Frames > Veo 3.1 Lite > 6s > 9:16 > ONE output, current estimated non-Ultra cost ~10 credits. Full exact paste prompt + 2-clip fallback+QA: [owner POC script](docs/short-production-runs/2026-10-19-flow-hallway-blink-poc-animation-script-v1.md). No Flow clip generated or credits spent in current chat. **Do not create a bulk film until user shares and QA approves this POC.** This supersedes earlier image-generation-only next-step checkpoint below.

> **2026-10-19 MOST RECENT FLOW HALLWAY MILESTONE — TWO ACTUAL 2D REFERENCE IMAGES GENERATED:** User liked **middle** of 3 Google Flow hallway images specifically for no eyebrows and no mouth. Assistant subsequently generated ChatGPT references in conversation: canonical `faceless_shadow_in_coral_hoodie.png` (dark flat 2D circular head, **TWO small ivory eyes ONLY**, no brow/mouth, coral hoodie, black thin limbs) and `cyan_door_in_a_midnight_corridor.png` (empty layered geometric purple-blue hall, amber lamps, cyan far doorway). **Not yet uploaded to Flow/GitHub or combined in a scene; no video/credits used.** User asks what's next: use BOTH existing image refs to create only ONE combined `HALLWAY_SCENE_MASTER_2D_01` still with same actor LEFT foreground looking down same corridor; inspect the literal 2D shapes/face/geometry before matched before/after-blink frames and first 4–8s Flow video pilot. No 3D/PBR, no eyebrow/mouth drift, no bulk rendering. [Live staged picture assets and next gate](docs/short-production-runs/2026-10-19-flow-fresh-hallway-2d-style-frame-g0-g1.md). Story still provisional. This supersedes earlier G1-not-generated status below.

> **2026-10-19 FRESH GOOGLE FLOW CONTINUATION — NEW G0 CANDIDATE, ONE IMAGE G1 (NOT YET GENERATED):** After clean-slate user said "lets continue"; without explicitly reselecting archived mirror film, assistant proposes original mystery **"Every Time He Blinked, Another Door Appeared"** as an UNAPPROVED creative default. Primary cross-film look remains premium FLAT 2D cutout shapes with richer perspective/geometric light/parallax, no 3D actors; original adult sticklike charcoal round-head/ivory eye character in burnt-coral hoodie, 2D midnight apartment hallway, one anomalous cyan-outlined door. One FULL copy/paste 9:16 IMAGE prompt and approval criteria at [G0/G1 owner document](docs/short-production-runs/2026-10-19-flow-fresh-hallway-2d-style-frame-g0-g1.md); **NO new Google Flow images/video/project/account actions/credits**, no media generation claimed. User must review the one actual Flow still before character sheets/other prompts/animation. Former Film01 mirror/NOX/3D assets remain ARCHIVED and are not active. This newest proposal is provisional until user approves concept/visual; user may instead select old mirror story without losing new 2D reference baseline.

> **2026-10-19 HIGHEST-PRIORITY NEW USER DIRECTIVE — CLEAN SLATE GOOGLE FLOW AFTER 2D VIDEO REVIEW:** The user explicitly says "start over with this style in mind as a future baseline ref" and to update docs *before* proceeding with fresh Google Flow work. The uploaded 8m45.3s high-IQ 2D shape-animated video is now the **cross-film future premium reference**: crisp flat charcoal round-headed 2D actors, minimal ivory eyes, pivoted thin limbs, simple vivid clothing with a few shade planes, layered geometric environments, effective warm/cool light, shadows/glow and edited parallax; **not 3D characters/models or hyperreal PBR shading**. New authoritative source: [Google Flow clean-slate cinematic 2D baseline](docs/short-production-runs/2026-10-19-google-flow-clean-slate-cinematic-2d-baseline.md), informed by [full-reference audit](docs/short-production-runs/2026-10-19-film01-2d-shape-reference-full-video-style-lock.md). ALL previous Film01 NOX reference images, mirror story/18-shot/120s narration+JSON plan, Google Flow 3D image prompts and clip prompt pack are **ARCHIVED history / OPTIONAL** and **NOT active production defaults**. Preserve prior artifacts/code, do not delete or rerender. Keep Google Flow Pro as selected production direction; next is concept confirmation (including optional mirror story choice), then **one NEW 2D still prompt/image** for user quality approval before more prompts or video. No new Flow content or charges were made during this docs reset. Supersedes outdated earlier "current lock" instructions below.

> **2026-10-19 HIGHEST-PRIORITY USER-FINAL STICKMAN STYLE DECISION (SUPERSEDES ALL PREMIUM 3D/CGI GUIDANCE):** User uploaded the full original high-IQ What-If reference video AGAIN `vidssave.com What if your IQ was 10x higher _ 720P(2).mp4` and explicitly wants **that premium 2D shape animation style, NOT 3D modeled characters**. Actual decoded entire 525.3s/1280x720/60fps source: 175 sampled frames every 3 seconds and three 12-frame motion strips (~14–17, 244–248, 472–475s). Characters are very simple DARK CIRCLE HEAD + tiny ivory eyes + sticklike hinge limbs + flat colored hoodie with 1–3 polygon shade tones; rich impression comes from layered geometric sets, gradients, polygon directional light, rim outlines, glow/particles, parallax and motivated pose/camera/editing. Existing 3D-focused Flow image batch1/visual bible/prompt pack now marked STYLE SUPERSEDED. Next deliver only NEW reference-accurate **2D** copy/paste Flow image prompts, in small stages; no video and no new image generated yet. **18 original film shots / 120s, five narration lines, Flow Pro, 9:16, text-free final remain**. Prior video source is a stylistic benchmark; do not reuse/copy its actual frame assets, storyline or exact yellow-clad figure. [NEW authoritative full video visual review and style lock](docs/short-production-runs/2026-10-19-film01-2d-shape-reference-full-video-style-lock.md). Do not call reference art 3D or assert its software/Opus method can be identified from encoded MP4.

> **2026-10-19 LATEST GOOGLE FLOW USER SEQUENCING:** User specifically requests IMAGE PROMPTS ONLY, in smaller sequential batches, each FULL detailed exact copy-paste prompt rather than entire film/video runbook at once. Batch 01 is three image-only masters: `HERO_MASTER_V3` single neutral actor, `ROOM_MASTER_V3` empty bathroom/one fixed left cup/true mirror depth, `COMPOSITION_MASTER_V3` same actor and dark sinister independent mirror reflection. Each requires named existing ChatGPT image refs uploaded by the user and strict 9:16/still-only/no letters/no brands. Full highly detailed prompts and reference inputs/acceptance tests: [image prompt Batch 01](docs/short-production-runs/2026-10-19-film01-flow-detailed-image-prompts-batch01.md). Do NOT deliver next 10 keyframe still prompts or video prompts until user shows/accepts three masters. No Flow account actions or images claimed from this chat; previous generated reference art may be downloaded/uploaded by user. 18-shot/120s Flow film plan is unchanged.

> **2026-10-19 FILM01 EXECUTION RUNBOOK NOW AUTHORED (Google Flow desktop):** User asks EXACT steps to generate every image and all 18 scene clips on Google AI Pro Flow. Follow [full current desktop Flow guide](docs/short-production-runs/2026-10-19-film01-flow-desktop-step-by-step-v1.md) FIRST: create project MIRROR THRILLER FILM 01, project Settings->Return silent videos ON, ONE output, 9:16; save/download 4 ChatGPT-generated previous reference images into computer; create reusable **@NOX** character via Flow Characters using single actor image (avoid multi-person sheet as video ingredient); create HERO_MASTER_V3, ROOM_MASTER_V3, COMPOSITION_MASTER_V3; create exact SHOT01 / SHOT14 / SHOT15 start-end stills, CUP_REAL/FUTURE and DOOR_REAL/FALSE_SHADOW; use Frames for 2-keyframe impossible actions, Ingredients for ordinary acting; pilot S01/S03/S14/S15 before all 18; 22 planned Lite requests/220 estimated credits (4 pilot 40 before rerolls); Scenebuilder trim and download; mix five original VO phrases locally. Full prompts in [Flow prompt pack](docs/short-production-runs/2026-10-19-film01-google-flow-prompt-pack-v1.md). No Flow session tool in current ChatGPT, no clips or credits falsely claimed. Google desktop docs verified Oct 19 2026. Keep no in-video text and India platform watermark caution; user owns flow execution until an authorized app control exists.

> **2026-10-19 NEWEST OWNER DECISION — STICKMAN FILM01 GOOGLE FLOW PRODUCTION:** User reports Google One Pro/Flow Pro access and authorizes Google Flow as video-generation engine. Immediate FIRST TASK is full detailed original Film01 screenplay, consistent reusable premium character/location models, references, scene prompts, sound plan and project-ready assets, BEFORE any Flow video. Earlier 'only local worker image' was the completed V1/V2 proof gate; NEW user explicitly permits ChatGPT-generated reference images for Flow. Five generated conversation image assets (original character v1, refined unbranded character model sheet, neutral hero, cinematic mirror master, empty bathroom) exist, NOT yet uploaded to Flow or GitHub. Locked ~120-sec 18-shot original mirrored-identity thriller with five existing VO lines, no on-screen text; Flow shot generation manifest 22 candidate clips / ~220 Veo Lite credits before retries at Pro non-Ultra pricing. New director source docs: [screenplay](docs/short-production-runs/2026-10-19-film01-google-flow-screenplay-v1.md), [visual model bible](docs/short-production-runs/2026-10-19-film01-google-flow-visual-model-bible-v1.md), [ready-to-paste Flow prompts/cost/runbook](docs/short-production-runs/2026-10-19-film01-google-flow-prompt-pack-v1.md), [structured manifest](stickman-renderer/films/mirror-took-my-life/flow-generation-plan-v1.json). Actual Google Flow account control/API is NOT callable in current ChatGPT session; references have not been uploaded, no Flow clips/charges, no final movie, and no video until 4 risky pilot clips validate mirror timing/hand/swap and user art approvals. This replaces Runway-first recommendation (not unrelated anime/Windows production). Do not secretly switch back to crude full-film SVG or confuse image-generation assets with rigged 3D geometry.

> **2026-10-19 FILM01 RUNWAY CONNECTION CHECK, EXTERNAL ART STILL BLOCKED:** User says they connected Runway and wants its premium image benchmark before trying Google Flow. THIS session independently checked Runway ChatGPT plugin exact catalog entry and dependency: ENABLED/AVAILABLE but **installed=false**; no Runway image-generation/credits tools exposed, so do not claim remote pixels generated or any spend. Google Flow has image+reference via Nano Banana models and Veo video, but no dedicated Flow account/action accessible here. An under-1000-character 9:16 original mirror-scene premium prompt and objective visual QA gate are saved in [Film01 V2/V3 owner run](docs/short-production-runs/2026-10-19-premium-still-v2-material-composite-and-creator-research.md). Ask user to confirm Runway is *installed AND signed in within ChatGPT Plugins* (not just logged in on runway.com); once the callable Runway app is available, generate one premium STILL, compare and only then evaluate Google Flow. No MP4, no local FLUX on 4GB Docker, no reference raster reuse, no false account claims.

> **2026-10-19 FILM01 V2 LIVE VERIFIED ART REJECTED; HIGH-FIDELITY PLATE GENERATOR BLOCKER:** Windows local-worker V2 rendered ORIGINAL 1080×1920 resvg+CPU material still, see [render #5145](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5145), independent SHA [#5146](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5146), actual worker image reviewed [#5147](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5147); final PNG SHA **2b096845d73e15776fbdbc580864476a0894a1ff5e93c15d1ee7e15796eb0c9d**. Fine cloth grain/bloom improved but shape/material/scene still significantly below user premium painted reference. **NO VIDEO** and no full Film01. User's 8GB RAM/~4GB Docker laptop is inadequate for most current premium diffusion inference (e.g. FLUX.2 klein 4B demands ~13GB GPU VRAM), and no external image-generation Runway account/service is connected; provider approval/connection or adequate GPU necessary for next high-fidelity original visual plate. All source/evidence/paths in [V2 owner run](docs/short-production-runs/2026-10-19-premium-still-v2-material-composite-and-creator-research.md). Do not loop through superficial SVG bloom tweaks, reuse user's reference pixels as final assets or infer external spend permission.

> **2026-10-19 NEXT PREMIUM STICKMAN POC V2 IN PROGRESS:** User said continue until blocker and asked to benchmark Opus 5.5 versus actual video tools. Locked: original V2 vector-led **single** media-worker-rendered still, local Pillow/Numpy deterministic materials/lighting, independent SHA/preview and honest art review before motion. Opus is the planning/coding layer, not a native video generator; documented image-to-video alternatives are Kling, Runway, LTX, with exact vendor evidence in [owner V2 ledger](docs/short-production-runs/2026-10-19-premium-still-v2-material-composite-and-creator-research.md). Existing V1 hashes/paths frozen; no arbitrary source image embedding, no video or paid services. **Source build work does not prove deployment or art approval.**

> **2026-10-19 FILM01 LOCAL WORKER SINGLE FRAME DONE; ART REJECTED:** Fixed original SVG still generated on real Windows media-worker #5106, independently PNG/SVG hash verified #5107 (1080x1920, PNG SHA 7776cf79c61f7e5162fca8ddf452ddb86797ca84857c989f65e42b971be186fb), actual worker preview #5108 visually inspected. The still is **too flat/cartoonish versus user reference**, so **do not render animation/video**; upgrade material/lighting/scene depth and rerender a new versioned one-frame POC first. [Current evidence](docs/short-production-runs/2026-10-19-stickman-reference-worker-still-poc.md).

> **2026-10-19 LATEST STICKMAN USER QUALITY GATE:** Render exactly ONE original premium over-sink mirror frame via the user's local Windows media worker BEFORE any Film01 video or animation attempt. No ChatGPT-generated images as substitutes; no reference PNG embedded in final native SVG actor rig. Physical frame must be visually judged against provided premium reference; full-film rendering is blocked. [Exact still run and actions](docs/short-production-runs/2026-10-19-stickman-reference-worker-still-poc.md).

> **2026-10-19 LATEST ORIGINAL STICKMAN QUALITY DIRECTIVE — FULL ATTACHED IQ WHAT-IF PREMIUM 2.5D ART:** User sent visible full 525.3-second 720p 60fps what-if IQ stickman video as PREMIUM character depth benchmark. Direct extracted screenshots show matte/rim-lit charcoal spherical head, expressive facial rigs, dimensional clothing with seams/cuffs/hood/pockets, joint and hands, multilevel detailed interiors, soft scene-matched lighting and parallax (NOT verified source SVG/3D software). This **UPGRADES** prior crisp-but-flat original vector look: do not run/ship 120sec Film01 with existing flat simple actor even if scene/chunk tests pass. BEFORE any full render, create and actually visually QA original reusable 2.5D character/wardrobe/face and layered lit apartment scene + 3–5 emotional pose sheet + native 1080x1920 mirror action. Keep user NO on-screen text, creative-director art autonomy, original non-copied assets, Windows real media proof, no paid GPU or YouTube uploads. Existing cinematic-scene/chunk work on unmerged feature/stickman-film01-cinematic-shot-engine-20261019 must be reconciled, NOT blindly deployed. Read [premium reference inspection](docs/short-production-runs/2026-10-19-user-uploaded-iq-what-if-premium-vector-reference-audit.md) FIRST when continuing original mini-thrillers.

> **2026-10-19 LATEST STICKMAN NICHE LOCK — SUPERSEDES 2026-10-18 'NICHE NOT SELECTED' POLICY ENTRY BELOW:** User explicitly approved **original psychological WHAT-IF MINI-THRILLERS with emotional/uncanny endings**. ChatGPT is creative director for the first approx 120sec crisp TRUE-SVG text-free film; director-selected first story 'What If Your Reflection Wanted Your Life?' has an 18-shot exact 2880-frame P04 plan and invariant validator. **Storyboard source is NOT a rendered MP4 or a ready generic 2min animation pipeline.** Read [docs/short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md](docs/short-production-runs/2026-10-19-stickman-psychological-mini-thriller-film01.md) and [docs/STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md](docs/STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md) before continuing. Next engineering goal: expressive reflected SVG hero, verified contact/mirror scenes, bounded resumable 120sec CPU resvg/FFmpeg and Kokoro+sound mastering before good FIRST full user review. No per-shot user approval required, no ZIP, paid GPU or YouTube upload. Separate from anime source owners.

> **2026-10-18 ORIGINAL STICKMAN CREATIVE DIRECTOR / NEXT ~2-MIN FILM — NEW USER INSTRUCTION:** When working on original non-anime stickman animations, first read [docs/STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md](docs/STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md) plus current [docs/PLATFORM_CAPABILITIES.md](docs/PLATFORM_CAPABILITIES.md) and latest SVG renderer/code. User accepts sharp native resvg SVG (NOT Pillow/brush) and forbids ANY words on the film screen; ChatGPT owns story, character, motion, shot/camera, palette, audio, pacing and creative iteration once niche is selected. First USER-FACING COMPLETE approximately 120-second film must target good quality after our internal storyboard/shot/AV QA—not rough experiments. **Niche NOT SELECTED; new 2min film/render NOT started.** This is a separate lane from anime, where prior ownership/publication rules remain unchanged. Use GitHub and existing Windows tools, don't ask for ZIPs or invent a deployed generic 2m renderer. No autonomous paid model or YouTube uploads. Supersedes older 4s/20s/60–90s first-delivery concepts only for the next original film.

> **2026-10-18 CHANNEL ELIGIBILITY/PUBLICATION RULE:** Anime Moment Lab channel user explicitly confirms NO YPP. For source119 JJK S03E12 six-part recap use one **ordinary ordered YouTube playlist** (Part1→6), NOT native Shorts Show, with optional advanced-features Related Video chain. Release the full already-uploaded six PRIVATE Shorts after Studio rights checks, then stagger unique Highlights. User owns playlist creation/video metadata/visibility and Studio publication; do not claim Show/playlist exists until verified, or upload duplicate MP4s. Canonical current user-approved playlist setup and video IDs in `docs/short-production-runs/2026-10-18-source119-sendai-recap-six-part-launch-package-v1.md`. Future Show eligibility should not be assumed until explicitly verified.


> **2026-10-18 MANDATORY HUMAN-READABLE EPISODE MEDIA COLLECTION FOLDERS (RECAPS + HIGHLIGHTS):** Do not name end-user File Explorer archive folders after DB/internal source IDs such as `source119`. Authoritative Windows-host collection convention is `generated/recaps/{Anime} - Season {SS} - Episode {EE}/` and `generated/highlights/{Anime} - Season {SS} - Episode {EE}/`, e.g. `generated/recaps/JJK - Season 03 - Episode 12/` and `generated/highlights/JJK - Season 03 - Episode 12/`; files inside may retain provenance filenames. This naming standard applies to ALL FUTURE recap/highlight delivery, not only source119. Derive trusted anime/season/episode from source metadata, validate with `media-worker/app/episode_collection_paths.py`, keep `generated/videos/` original versions, make only hash-proven bytes-only local copies, and store source IDs/hashes in manifests rather than end-user folder names. Separate recap and highlight release collections; don't bulk-migrate unrelated independently owned highlight files. Source119 existing six-part recap collection will be renamed via existing allowlisted local worker action after successful guarded deployment/metadata recheck, without re-encode, file rename or YouTube upload. Full policy: [docs/MEDIA_COLLECTION_FOLDER_NAMING.md](docs/MEDIA_COLLECTION_FOLDER_NAMING.md).

> **2026-10-18 SUPERSEDING USER DECISION — ANALYTICS IS A PLANNING INPUT, NOT A RENDER DEPENDENCY; BRAND CHANGES FUTURE-ONLY:** Fetch current authenticated read-only YouTube Data+Analytics when choosing a NEW Short/story/strategy, revising its editorial plan based on channel performance, or recommending publication timing (separate P07 call). Once a CreativePlan is already locked and ready, `moment.queue`, `moment.queue-all`, `moment.retry`, `media.render`, `media.render-repo-file`, local finishing, final/recap file organization and QA MUST execute without a YouTube Analytics dependency or trigger; an API 503 MUST NOT block rendering. Source fingerprint, plan validity, rights/editorial state, local worker capacity, output hash and audio/visual QA still apply. This is implemented by restricting the control agent `NEXT_SHORT_START_GUARDED_ACTIONS` to `episode.creative`, `moment.plan`, and `recap.series.register` (new planning), with separate `SCHEDULE_RECOMMENDATION` for P07. **FUTURE renders only:** channel identity `Anime Moment Lab` with the original AML emblem/monogram should be prominently CENTERED over the opening shot for approximately 3–4 seconds, with legible TEXT SHADOW and polished ease-in/entrance and ease-out/exit (e.g. short eased slide/scale+opacity), fully disappearing thereafter, without obscuring essential faces/action/captions. Permanent recap/part identity remains white-only at top left without a dark backing. The six **existing** Source119 recap MP4s MUST NOT be edited, re-encoded, rebranded or overwritten to apply this future rule. User accepted all six as visually good and requests an organized local folder for later manual Studio publication-strategy decisions; use immutable, hash-verified BYTES-ONLY copies under `generated/recaps/source119-sendai-r2/` alongside original `generated/videos`, not unrelated production's general `generated/final` promotion. No YouTube writes, scheduling, rights or YPP clearance inferred.

> **2026-10-17 USER-LOCKED AUTONOMOUS FIRST-RENDER / BRAND POLICY — NEWEST:** ChatGPT handles all routine source/shot/script/CreativePlan/queue/render/QA/source fingerprint checks, local worker jobs, GitHub edits and read-only YouTube preflights through its existing control agent, without requesting user downloads, terminal commands, clicking or manual file copies. Deliver ONLY user-accessible locally stored `generated/videos` review MP4s or an independently proven accessible remote alternative. Request user involvement ONLY for genuinely necessary preview/review/sign-off, ownership/Studio/rights choices and manual publication. **Target a presentable, high-retention, properly edited, coherent, branded, near-final output on the FIRST render** using full pre-render source/actor/shot/script/caption/grading/pacing checks; use bounded fixes when objective post-render QA warrants, not a chain of avoidable rough drafts. Same native 1:1 format. For sequential Sendai recap parts, persistent top-left `SENDAI RECAP / PART N / 6` must be **WHITE GLYPHS ONLY, NO dark/colored background boxes** (subtle legibility outline/shadow acceptable); a separate **Anime Moment Lab (AML) original monogram + channel name** animated logo identification appears in a safe unobstructed corner ONLY for first ~3–4 seconds (quick fade in and fade out), never continuously. Preserve anime faces/action and lower-third captions; no watermark covering center; original recap name/part remain visible throughout. Produce Parts4–6 autonomously in existing order and serialized worker, honor P01 fresh direct YouTube preflight per new part, preserve independent Highlights, leave full-series final polish/review until all chapters are rendered. User manual YouTube uploads remain unchanged. Monetization is a goal to validate with genuine analytics and rights-aware original commentary; no guarantee of Content ID clearance, reused-content YPP eligibility, or revenue solely from editing/branding.

> **2026-10-17 MANDATORY USER-ACCESSIBLE VIDEO DELIVERY GATE (P06/P07, ALL FUTURE SHORTS):** A ChatGPT sandbox `/mnt/data` MP4/ZIP, a container path, an untested sandbox download link, or a GitHub script commit is NOT video delivery. Every completed review/final Short must be saved and independently verified at the user's actual Windows `generated/videos/<exact-name>.mp4` path (respect `CONTENT_PLATFORM_GENERATED_HOST_PATH`) or an alternative link independently verified accessible by the user (e.g. approved private R2 signed watch/download link). Provide the real Windows File Explorer directory and exact filename, check on-disk artifact identity/size/hash through approved worker/control metadata when available, and obtain user review/upload access before declaring handoff completed. `generated/final` remains restricted to genuinely approved P06 masters; do not imply review copies are final. If ChatGPT-only output cannot be downloaded, re-create/finish from verified existing local originals in `generated/videos` rather than asking for a ZIP or pretending to have moved `/mnt/data`. No automatic YouTube upload, scheduling, publishing or permissions are inferred from delivery requests. **SOP P06 exit and P07 review handoff must fail closed if the artifact is not user-accessible.**
> **2026-10-17 NEW ACTIVE SOURCE119 RECAP LANE (latest, supersedes old “recap design only”):** User authorized source-compatible Java changes for six-part Episode Recap Series alongside unaffected independent Highlights. New **DRAFT-only** multi-part Flyway V41/JPA REST, source/P03 fingerprint, ordered coverage validation and truthful per-part channel CTA is live after guarded 185/185 Spring-test deployment SHA `d1c0b010d452b9957b39fd976d1fe5beaf421b81` [#4489](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4489). A separate control action `recap.series.register` automatically forces fresh direct P01 YouTube Data+Analytics; actual source119 [#4490](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4490) registered **seriesId=1, 6 DRAFT parts, revision sendai-recap-r1**, new API freshness passed; [#4491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4491) independently verified all12 required story beats and same narration/caption CTAs. Owner [#4477](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4477) is RECAP ONLY; do not touch source119 existing Highlights owner #3486 or their accepted outputs. Read [canonical six-part blueprint](docs/short-production-runs/2026-10-17-source119-sendai-recap-series-editorial-blueprint-v1.md). DRAFT series registration does NOT generate CreativePlans, captions, audio, video or upload; full episode audio/visual story validation, P04/P05 and rights/Studio review remain. User asked to bypass copyright via narration over music/cuts: **DO NOT implement Content ID evasion**; source rights are separate from creative transformation. User-only Studio publishing and fresh independent P01/P07 Google checks remain. The earlier paragraphs describing recap as design-only are historical snapshots.

# Content Platform Agent Instructions

> **2026-10-17 VERIFIED LATEST — LIVE GOOGLE YOUTUBE P01 AND P07 GATES PASS (historical evidence, must run again each time):** Earlier paragraph's `8105d80`/OAuth-blocked warning is historical. A corrected `maxResults=200` for top-video Analytics report was deployed in healthy SHA `fd4bd1d4bb391b082838c671fcf0da36005a562d`, 178/178 focused Spring tests PASS [#4466](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4466). Two separate live read-only API controls `NEXT_SHORT_START` [#4467](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4467) and `SCHEDULE_RECOMMENDATION` [#4468](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4468) returned HTTP200, `apiDirectResponseVerified=true` for Anime Moment Lab; production schedule advisor [#4469](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4469) made a THIRD fresh live call and included scheduled Ryu/Rika 2026-10-18T01:00Z. Critical Data API result: Kurourushi video `4HNK-tRCjpE` is PRIVATE and explicitly region-blocked in many countries including US/IN/GB, so zero views are NOT creative feedback; user alone must check Studio copyright/claim and remediate. Latest processed analytics day 2026-10-14. This verifies code/runtime, NOT Studio rights or every new Short's future call. Freshly re-run both independent triggers at every future P01 and P07 decision; no YouTube writes.

> **2026-10-17 NEW P0 USER-LOCKED LIVE YOUTUBE GATE — EVERY NEXT SHORT AND EVERY SCHEDULING RECOMMENDATION:** Before beginning the *next* highlight/recap/episode Short's P01 selection or suggesting ANY specific YouTube release date/time, make NEW authenticated **read-only direct Google YouTube API calls in this work session**. Verify recent owned-channel video inventory/status and **blocked/region-restricted/private/scheduled/failed** possibilities with Data API video-level status/contentDetails (and Studio restrictions when the API cannot see Content ID), fresh Data API statistics plus directly requested Analytics reports (acknowledge 48–72h processed-data lag), and existing manual Studio schedule collisions. **DB-only youtube.analytics.* reads, a prior sync/snapshot, or publication.scheduling-recommendations (live geography BUT DB occupancy/no restrictions) do not pass.** At each trigger record LIVE_YOUTUBE_API_PREFLIGHT with API methods/time/video IDs/restrictions/processed dates/unknowns; re-run independently for scheduling even if called at ideation. If live API access is missing, fail closed—no falsely data-backed best schedule or new generation preflight PASS; report the blocker or obtain an explicit documented user override. Blocked videos must not be rated as poor creatives based on suppressed distribution. User alone uploads, checks rights/claims, schedules and publishes in Studio; no API writes. **Binding complete procedure:** [docs/YOUTUBE_LIVE_API_PREFLIGHT.md](docs/YOUTUBE_LIVE_API_PREFLIGHT.md). As of the 2026-10-17 implementation update the active feature branch has a new direct-read `youtube.analytics.live-preflight` control mapping and Spring endpoint; known control-agent Short creative/queue/render actions automatically execute a new `NEXT_SHORT_START` preflight, and schedule recommendations invoke a separate fresh preflight; these guards are DEPLOYED locally at SHA `8105d80bc2fe` with 178 selected Spring tests PASS; however the two fresh direct Google API checks returned **HTTP503 LIVE_YOUTUBE_API_PREFLIGHT_BLOCKED** at the owned-channel Data API step, so live factual preflight remains FAILED until the user restores their read-only OAuth authorization. OAuth browser initiation works at `http://localhost:8080/api/v1/youtube/oauth/authorize` with publication=false (user must complete consent). See [actual deployment/API receipts](docs/YOUTUBE_LIVE_API_PREFLIGHT.md). Code deployment/test success is NOT a fresh video-status response, not a Studio rights clearance and not P01/P07 permission to proceed. Fail closed.


> **2026-10-16 NEW USER FORMAT — PARALLEL MULTI-PART EPISODE RECAP SERIES (DESIGN ONLY):** The user wants numbered, chronological, narrator-led episode recap Shorts that together cover the *entire meaningful episode story* from first setup through ending, in **addition to** the independent cinematic Highlights/Moment Hooks, which MUST continue. Start a series-wide beat ledger/story bible and part coverage map before planning Part 1; each part continues the last, shows important genuine anime footage/selected original dub, and every major plot beat must be accounted for. **Do not confuse with existing single-video AnimeShortMode.EPISODE_RECAP (~145–175s): that implementation does NOT yet generate serialized Part 1..N.** See [full proposed recap-series architecture](docs/EPISODE_RECAP_SERIES_PLAN_2026-10-16.md), and future planning must read it before editing or rendering recap. Existing Highlights remain independently scored; reuse episode preprocess/caption/render infrastructure. **Design plan only**, no new code, render, queue, paid GPU or automatic YouTube upload; ask for user approval before implementation. Current source119 Ryu/Uro masters unchanged.


> **2026-10-16 MANDATORY URO REVISION LESSON — ALL FUTURE ANIME SHORTS, INCLUDING THE NEXT SOURCE119 CANDIDATE:** Before P04 creative lock or P05 rendering, read and apply the **new 2026-10-16 Uro preventive preflight in [`docs/NEXT_SHORT_CREATION_SOP.md`](docs/NEXT_SHORT_CREATION_SOP.md)** alongside the complete P04/P05/P06 phase contracts and current candidate's source/evidence. Uro v1's physically reviewed 7.5 replaced premature sampled 8.5; v2's Ryu-in-Uro footage passed technical QC but failed speaker/visual truth; v3 sampled 8.5 became 8.0 on physical-file reassessment; v4's 8.5 was sampled-plus-machine-audio, **not a full uninterrupted audio/video watch**. Technical encoding, PTS, hash, captions and vibrancy are necessary but never sufficient to certify story, identities, pacing, original commentary or full viewing quality. Require pre-render story/shot/voice identity and narrator redundancy proofs; retain independent final playback evidence and distinguish full audiovisual QA from sampled-only QA. The version-specific evidence lives in `docs/short-production-runs/2026-10-16-source119-uro-v1-physical-viewer-critical-recheck.md`, `2026-10-16-source119-uro-v2-actual-production-qa.md`, `2026-10-16-source119-uro-v3-physical-upload-independent-review.md`, and `2026-10-16-source119-uro-v4-one-revision-preflight-and-final-qa.md`. **Writing a documentation rule does not prove it was read or mechanically enforced**: each run must record the actual read manifest, source checks, gaps and QA evidence. Preserve the accepted historical Uro v4 master/score and the manual-only YouTube policy; no automatic creative rerender.

> **2026-10-13 LATEST USER DECISION — RYU FIRST FINAL NATIVE 1:1, SQUARE-FIRST SHOT AUTHORING AND FINISHING (OVERRIDES EARLIER CENTER-CROP/9:16 FINISH PLANS):** User inspected the **real** `generated/videos/source119-ryu-dessert-native-square-1080x1080-review-v1.mp4` and confirms it occupies more useful central area. User directs **proceed toward the final Ryu Short using 1080×1080 native output**, with **reselected per-shot character placement/focal point/motion specifically for 1:1**, not a blind re-export of earlier 9:16 shot choices, plus **controlled anime-aware enhancement and deliberate scene-specific color grading**. Preserve the engagement-proven source-first opening and Ryu dessert/“I'm full now” payoff; no abrupt wide↔portrait mode flicker. Source119 P03 English-dub lexical READY remains accepted; P04 creator-original transformative commentary (source-only crop/grade is NOT sufficient copyright transformation), P05 real source-actor word timing/creator-caption QA and P06 full release QA must be completed, never presumed from this test. Use existing free/local finishing components and scene-level grade infrastructure, inspect real 1:1 footage/frame/character-centering evidence, benchmark bounded representative clips before one final full render. **User at laptop; no Telegram watch links or R2 uploads.** Actual successful C source render and metadata/shot QA in [native 1:1 evidence](docs/short-production-runs/2026-10-13-source119-ryu-true-1x1-reference-correction.md); active next-step work in [Ryu final square-first finishing run](docs/short-production-runs/2026-10-13-source119-ryu-square-final-finishing-plan.md). Prior assistant mistakenly claimed GitHub tools unavailable despite working connected GitHub/control-agent; this is corrected with real repository writes, not suggested paste-in instructions.


> **2026-10-13 SOURCE119 NATIVE SQUARE C ACTUALLY COMPLETED — LATEST AUTHORITATIVE RESULT:** After the user's attached 720×720 H264/AAC TRUE 1:1 Gojo reference exposed our 1080×1920 “square window” mistake, the existing post-render worker was safely extended with `native_square_review`. [Guarded deployed worker #3778](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3778) healthy SHA `b3fa48caa4826a7693c6edd65da9aac100bf9ef7` and all focused worker/Spring/bridge tests passed. [Native export #3779](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3779) **HTTP200 created genuine 1080×1080 H264/AAC output at `generated/videos/source119-ryu-dessert-native-square-1080x1080-review-v1.mp4`**, using exact 1080x1080 center crop from previous B and copying source AAC without reprocessing 28.5min episode. [Actual metadata #3780](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3780): 1080×1080,123.831seconds,122,686,300bytes,23976/1000fps nominal24000/1001, source dubbed audio present, full SHA256 `c60cbb2312e0699101ca29b0205055ed20a8f5cc2a1921cef291828297212cd3`. [Loudness #3781](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3781): −14.16LUFS/−1.38dBTP, identical A/B. 15 actual output square frames #3782–#3784 confirm the anime fills 1:1 canvas **without ANY 9:16 outer background bars**. This IS THE REQUIRED OUTPUT FORMAT, but is an **internal footage/ratio experiment, NOT transformative, caption-QA-accepted or copyright-cleared release**; P04/P05/P06 remain OPEN. User is currently at laptop and explicitly **wants NO NEW TELEGRAM WATCH LINK/R2 upload**. Full provenance [native reference correction](docs/short-production-runs/2026-10-13-source119-ryu-true-1x1-reference-correction.md) and [active Ryu ledger](docs/short-production-runs/2026-10-13-source119-first-cinematic-short-ryu-001.md). NEVER revert to calling center-square-in-vertical B the native 1:1 output.


> **2026-10-13 LATEST USER ACTUAL ATTACHMENT CLARIFIES NATIVE SQUARE — OVERRIDES ALL "SQUARE_CINEMA" 9:16 TRIAL DIRECTIONS:** User explicitly objected that the Ryu “square” version was **still 9:16** and provided actual `vidssave.com Domain Expansion - Infinite Void 🙌 720P.mp4`. ChatGPT directly probed the reference: **720×720 TRUE 1:1 OUTPUT**, 30fps, 177.333333s, H264/AAC, with source anime filling the *entire square canvas*, no top/bottom blurred bars. The prior Ryu square window B `source119-ryu-dessert-consistent-square-window-9x16-review-v2b.mp4` is verified **1080×1920 9:16** with only a central 1080×1080 window and thus **NOT WHAT USER MEANT**. Required next Ryu C is a real **1080×1080 file**; extract 1080×1080 centered content from the already-rendered B (crop x=0,y=420) without repeating expensive source re-render; source English dub audio1x, captions, timing and story unchanged for comparison. Export/inspect actual local MP4 and validate ffprobe ratio before saying done. User is now in front of laptop: **DO NOT SEND A TELEGRAM WATCH LINK**. This corrects older A/B/C priority text in source119 docs, preserves user engagement acceptance, and keeps original-commentary/copyright/source-caption release QA UNAPPROVED. [Exact actual-reference audit and FFmpeg export spec](docs/short-production-runs/2026-10-13-source119-ryu-true-1x1-reference-correction.md). The user provided only one directly accessible reference file in this turn; don't invent multiple attached URLs.


> **2026-10-13 LATEST SOURCE119 RYU USER ACTUAL VIDEO FEEDBACK — MANDATORY NEXT:** User watched the 123.811s phone-accessible English-dub source-only Ryu/Yuta clip and ACCEPTED that the opening/action/payoff are engaging, but found **abrupt widescreen-to-tight-portrait framing transitions** distracting. For the SAME clip, test a stable large **SQUARE_CINEMA** viewport on each of its eight source scenes with original audio/timing unchanged; focus on shot-specific subject integrity, no random ratio jumps, and full caption safe-area. The existing worker square framing is **1:1 active window inside 1080x1920**, NOT genuine native 1080x1080 output; these must not be conflated. The user's critical copyright requirement is separate: **simply editing/reframing/filtering/captioning copyrighted anime is NOT sufficient originality or a guarantee against Content ID/fair-use disputes**. Any publishable version needs substantial genuine original creator analysis/reaction/commentary and transformative editorial choices anchored in Ryu's fight/desire/payoff, verified source & creator caption/audio, cautious rights review and user-only manual publication. The current square comparison is INTERNAL format-only QA, not a transformed publishable final. Read [new exact user feedback and trial](docs/short-production-runs/2026-10-13-source119-ryu-square-composition-and-transformation-user-feedback.md) + [active Ryu ledger](docs/short-production-runs/2026-10-13-source119-first-cinematic-short-ryu-001.md). Square trial initial #3749 failed full-shot coverage due to 0.20s source tail padding; corrected #3750 pending. No duplicate prior render or false PASS.


> **2026-10-13 SOURCE119 FIRST RYU LOCAL WORKER VIDEO — ACTUALLY COMPLETED AND REVIEWABLE ON DESKTOP:** User cannot view sandbox chat MP4s and requested direct rendered video. Control [#3712](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3712) `media.render-repo-file` HTTP200 created **`generated/videos/source119-ryu-dessert-native-anime-internal-vertical-preview-v1.mp4`**, not a mere request. [#3715](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3715) confirmed **123.811sec,1080x1920,103,734,434 bytes,H264+source AAC**, fingerprint `f7daa5a1571315943322ab38c876b6601b628d8964437e5b77507b9f61a351c6`; [#3716](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3716) −14.16LUFS/−1.38dBTP; actual sampled frames #3717–#3721 show opening energy clash, combat, symbolic dessert plate, Ryu saying **I'M FULL NOW** near118sec and Yuta's final reaction. **Important:** Original source/auto-CC captions visibly appear even when no manually approved `sourceDialogueWords` were submitted; they are NOT native-word-timing QA approved. Current result is internal source-anime-only cinematic composition, **NOT final publication-ready Short**, P04 locked script/source-wide watch & P05 selected native captions/editorial originality still open. No further render should duplicate this exact file; source119 old jobs40/41 unchanged. Telegram completed-film INFO event**1193** independently **DELIVERED** via #3722/#3723 at09:55:46UTC (prior in-flight 1191 also delivered). Authoritative full state, visual QA and exact control refs in [Ryu active run ledger](docs/short-production-runs/2026-10-13-source119-first-cinematic-short-ryu-001.md). No paid compute or YouTube writes. Do not claim the sample frames satisfy full continuous audiovisual P02 watch.


> **2026-10-13 SOURCE119 USER VIDEO ACCESS INSTRUCTION (LATEST):** The user cannot view/download ChatGPT `sandbox:` preview links, and wants to inspect the **actual video file rendered by their connected local media worker** directly. Do not waste cycles repeatedly delivering chat-only preview MP4s. For the first Ryu vs Yuta “dessert” cinematic Short, use the already-existing GitHub control-agent `media.render-repo-file` path, putting review revisions under **`generated/videos/`**; verify issue/control completion then inspect the exact worker-local artifact by `review.metadata`/`review.frames`. Tell the user the exact generated path in the local media environment, do not claim a file exists merely because render was queued. User-approved quality gates remain: native source audio timing/captions P05, no publish until P06 final QA, no automatic YouTube writes; a separately labeled internal experiment is not a publication master. Current request and control in [new Ryu owning run](docs/short-production-runs/2026-10-13-source119-first-cinematic-short-ryu-001.md), issue #3712. Other user-facing milestones must still use mandatory Telegram `notification.send` and `notification.event` independently delivered check.


> **2026-10-13 LIVE USER-DIRECTED CHAT OWNERSHIP + FIRST CINEMATIC SHORT:** The user explicitly instructed the **current ChatGPT conversation** to "continue generating short, and also update docs and send telegram notification", following a request to continue the source119 Short here. [Source119 single-owner issue #3486](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3486) has been updated **FIRST** to mark this October 13 conversation the sole source119 writer, replacing the prior October 12 owner. The new Ryu-vs-Yuta cinematic Short run and previous + current evidence are in [2026-10-13 first cinematic Ryu run](docs/short-production-runs/2026-10-13-source119-first-cinematic-short-ryu-001.md). Preserve prior source119 P03 Spring READY/0 ambiguous (#3392/#3393), original caches and earlier rejected Domain renders. The uploaded matching 28:30 proxy exists in this chat; do not claim sampled frames equal full continuous film/native dub or that a provisional concept is P04 QUALIFIED. Consult latest read-only YouTube controls #3690–#3700 (Oct13; **recent 1.4K realtime views are not the 17/40 processed analytics sample**). No paid GPU, duplicate queue, or YouTube writes. **The user explicitly demanded both durable docs and actual Telegram milestone delivery, so send `notification.send` and verify `notification.event` in this run instead of silently skipping it.** This latest owner instruction supersedes older paragraphs below that name the prior owner.


> **2026-10-13 WHOLE-PROXY EARLY WATCH COST GATE — LATEST SINGLE-EPISODE ORDER:** See [full rule](docs/SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md). To avoid wasted full-episode WhisperX/audio correction, **P02 watches/inspects the ENTIRE moving episode proxy + synchronized original dub and records ALL possible cinematic source-backed Shorts BEFORE new expensive ASR**, whenever not already cached. After viable ideas are shown on screen, finish P02/P03 once and let P04 independently source-verify/score ALL qualified Shorts and write separate scripts; P05/P06 per candidate. Do not equate sampled frames with genuinely seeing animation or listening. This supersedes older P03-then-full-proxy-watch text for single-episode feasibility assessment, but **NOT P03 READY before P04 script lock**. Multiple candidates may reuse footage, and quiet Frieren-style aesthetic scenes are eligible. No code implementation or new processing was run with this documentation update. Source119 owner issue #3486 still binding.

> **WHOLE-EPISODE CINEMA 2026-10-13 — NEW SINGLE-EPISODE RULE, REQUIRED BEFORE IDEA/SHORT WRITING:** Read [single-episode whole-proxy cinematic discovery](docs/SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md) and updated [phase router](docs/PHASE_RULES/INDEX.md). **Select one promising EPISODE from fandom/audience context, prepare/reuse its proxy and original dubbed audio, then watch/review the ENTIRE moving episode in order and inventory ALL cinematic moments (action, Rika/Yuta/Uro, aura, emotion, quiet Frieren-like beauty, suspense, original actor dialogue, comedy, music/silence).** Independently qualify every compelling Short above the configurable preliminary source-evidenced quality threshold (recommended 8.5/10); **multiple Shorts per episode and source-window overlap are ALLOWED** when story/feeling/payoff differ. Do NOT choose one Short before full episode evidence, impose exactly 3 ideas, force action or narrator quota, invent a spectacle absent from the anime, or count still montages as an actual continuous proxy watch. Scripts ONLY after each qualified source-only spine is established; native P05 captions and per-output P06 remain mandatory. This is a documentation/phase-contract redesign: **NO automated source119 full-episode watch, new production jobs, P04 script-writer code rewrite or renderer deployment has been performed**. Owner issue #3486 is still binding for source119.

> **JJK FANDOM RESEARCH 2026-10-13 — MANDATORY BEFORE NEXT IDEATION/SCORING/SCRIPT:** Read [dated source-grounded JJK fandom study](docs/research/JJK_FANDOM_AND_SOURCE_FIRST_SHORTS_RESEARCH_2026-10-13.md), which records user direction and official awards/polls + original Reddit discussions. Distinguish fans loving actual choreography, emotion, aura/actor lines, humorous debates, and spoiler sensitivity. **Research high-concept candidates THEN inspect actual dubbed anime moving action + native sound and inventory true usable action/character payoff BEFORE title/script lock.** The failed triple-Domain Short had high premise hype but no sustained three-way fight; do not repeat source-less 9.4 visual-potential scoring. The study is research documentation only: no P04/script prompts, code, render, enhancement or YouTube action authorized by this request. Source119 owner issue #3486 remains binding.

> **2026-10-13 LATEST USER AUTHORIZATION — ONE ANIME-FIRST RAW FOOTAGE TEST IN THIS OWNER CHAT.** The earlier “documentation only / do not change script yet” instruction below was for the prior user turn. The user NOW explicitly authorized **one new experimental source119 render** emphasizing iconic moving anime + native original English dub, compact witty commentary, and **portrait subject crops except necessary three-way Domain wides**. No color grading, no CAS/Topaz, no square-format experiments for this revision. Exact bound experimental request, source timing/caption QA warning and sole in-flight direct render are in [anime-first experiment run](docs/short-production-runs/2026-10-13-source119-anime-first-raw-footage-experiment-v1.md) and control #3629. This does NOT authorize rewriting all future P04 prompts, declaring raw-actor word-clock QA passed, moving this non-final test to final/ or YouTube upload. Active source119 owner remains THIS chat under #3486; non-owners read only.

> **2026-10-13 P0 USER CREATIVE DIRECTION — ANIME MOMENT FIRST / P04 REDESIGN NOT YET AUTHORIZED:** Read [anime-first Moment Hook user decision](docs/ANIME_FIRST_MOMENT_EDITORIAL_DIRECTION_2026-10-13.md) before any future anime Short story/script/CreativeDirector changes. User approved the diagnosis from actual source119 Short: too much narrator explanation/abstract footage, too little iconic source action, native dubbed audio, character reactions and dramatic payoff. Future target is an anime-only source-and-native-audio sequence that could itself excite a viewer; add original creator narration only where it meaningfully improves that moment, not a recap replacing it. **Format correction:** source119 `SQUARE_CINEMA` is a square active area inside a **1080×1920 vertical** MP4, **NOT native 1:1 square output**; the actual square-output experiment remains separate and undone. **TODAY DOCUMENTATION ONLY:** do NOT edit existing P04 contract, scripts, prompts, production code, queued jobs or render/publish anything. Redesign script stage only after the user explicitly requests implementation. This is not an ownership transfer; check source119 owner issue #3486 before actions.

> **2026-10-12 MANDATORY SINGLE-CHAT SHORT OWNERSHIP — CHECK BEFORE ANY ACTION.** [Source119 live owner issue #3486](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3486) is the authoritative shared handoff record: **ACTIVE OWNER = the ChatGPT conversation explicitly instructed on 2026-10-12 to “Start working in this chat from the last commited checkpoint”**; previous Short Generation #26 chat is NON-OWNER. All new/continuing chats MUST FIRST read that issue and this rule, identify and explicitly state the owner before any processing. **If another chat owns this Short: READ-ONLY status checks at most; NO GitHub edits, control submissions, render, worker/code changes, Telegram notifications, or publication.** Silent/outdated chat activity or a suspected delivery timeout alone NEVER releases ownership. Only explicit USER transfer or owner release changes ownership; record transfer on issue #3486 first, then update agent/readme and relevant run. Shared GitHub owner records notify future agents but cannot interrupt a currently executing separate ChatGPT session. Distinct Shorts should maintain distinct owner records. **Current source119 checkpoint = P03/P04/P05 ACCEPTED; P06 job40 full 52.615-second video COMPLETED with zero retries and independently verified AAC integrity; P06 scene-grading/visual finishing and final QA remain OPEN.** Source119 owner run is `docs/short-production-runs/2026-10-12-source119-p06-owner-render-finishing-run.md`; optional scene grades deployed SHA `274e9d33c67b`, new preview control #3566 pending/verify actual result before accepting. No duplicate job40 or premature final promotion. The stale P03 banner below is historical. Keep no paid or YouTube writes without authorization.

> **2026-10-12 LIVE SOURCE119 SHORT-GENERATION CHECKPOINT — READ BEFORE USING OLDER FIXED COUNTS BELOW.** Same P03 Step11 original English-dub lexical correction (NOT a third/fourth pass), active `feature/engagement-bait-cross-episode-render` and [running Short](docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md). The SOURCE OF TRUTH is the **LATEST COMMIT** of [one integrated P03 draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json), NOT historical 1,990/1,994/2,002/1,955 count snapshots. At [commit `9ee9a271`](https://github.com/yatharthkatyayan/content-intelligence-platform/commit/9ee9a27175061e5ae6e663816d15049f50f5d761), actual corrections reached **1,906 source-index-backed effective actor words +54 distinct previously omitted actor words in23 supplementary utterances =1,960 chronological DRAFT words**, with the **original 1,733-word source-fingerprinted WhisperX and all 140 cached audio windows UNCHANGED**. User-excluded post27:01 credits/theme corresponds exactly to raw original indexes1683–1732 (50 index rows), which remain preserved in the immutable baseline and only excluded from current Short's ACTOR lexical text. This session positively restored missing `Okay!` near115s (source dubbed CC25 + independent original English actor Groq #3380), missing `Oh, no.` before `That was close!` near874s (dub CC162 + source Groq #3382); both were ACTUALLY inserted into the integrated lexical text, unlike older checklists. `Come on!` repetitions only in one Groq run, `Rika` against raw `We got it` near870s, `Oh, man` cue159, and the exact phonemes of Ryu's `seriously sweet` line around1295s still require source evidence; see controls #3384–#3388 and active run. Do not invent repeated words/native clocks or trust Japanese translated subtitles/fanfiction as exact English dub. Source original index/text/config/source fingerprint identity audited 1,733/1,733 zero mismatches with Spring read-only original #3364. **Spring full-episode verification is NOT SUBMITTED / NOT READY**: latest independent readback #3369 HTTP404. Until actual `episode.transcript-verification.submit` plus independent persisted `READY/0 ambiguous`, P03 is OPEN and no creative/render/publish. Direct ChatGPT auditory word-by-word listening was expressly deferred, never claim it happened. Two mandatory prior correction passes preserved, use bounded safe already-available diagnostics to CORRECT the remaining authentic lexemes within this single P03. Telegram substantive correction notices #3362 event1111 and #3370 event1116 were independently confirmed **DELIVERED** (#3363/#3374); send a consolidated new substantive milestone only when appropriate, with separate HELP/ASK/PERMISSION. 


> **2026-10-11 BINDING AUTONOMOUS HISTORY-FIRST ESCALATION RULE — READ BEFORE ANY SOURCE119 AUDIO WORK OR CREATIVE IDEA BLOCKER.** **Before asking the user to solve a source-audio, creative-idea, story, production or engineering obstacle**, first inspect ALL available relevant project history and previous conversations/user decisions, live latest GitHub branch/code, the phase contract and active Short run, past source94/source95 successful audio passes/verified Spring submissions, source119 two existing correction passes and 140 cached WhisperX windows, Groq Free and local tests already performed, source-English-dub captions/actor-audio/source visual context, canonical anime lore, web English-dub variants (Japanese-English translation is not verbatim English dub), free/OSS and already integrated services. Use those resources to **perform actual supported fixes within the owning phase**, not produce another flag-only pass, duplicate costly processing or create an arbitrary phase. Exhaust relevant **safe, in-scope, no-cost, non-redundant** avenues *before* user escalation; if truly blocked, write a compact evidence table of what was tried, why it was insufficient, exact irreplaceable input/permission and the alternatives, respect 3-loop escalation and visibly separate Telegram HELP / ASK / PERMISSION. Never ask for already-given decisions and NEVER claim you listened directly to source actor audio unless actual audio is accessible. This applies to **all work**, not only caption processing. Canonical [global history-first procedure](docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md), [P03 policy](docs/PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md), [full episode audio workflow](docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md) and [Short SOP](docs/NEXT_SHORT_CREATION_SOP.md).

> **2026-10-11 SOURCE119 USER-SPOKEN AUDIO DECISIONS OVERRIDE OLDER ASSISTANT CLAIMS.** At **23:19** the original dub nickname is **“Yuu-chan!”**, NOT “Yuta!”; old CC-guided model #3319/#3352 used different guided wording and must not outrank user's correction. **03:35–04:16**: “blinded/blinding” is **cursed-spirit mumbling**, explicitly IGNORE from normal character dialogue/caption verification; not evidence of a missing human actor speech paragraph. **18:02–18:30**: a THREE-WAY Domain Expansion scene with **Yuta Okkotsu, Takako Uro, Ryu Ishigori plus Rika**—four voices/participants, do not assume one Domain Expansion ASR output proves all individual voice coverage. **27:01+**: user directs IGNORE ending-theme/credit spoken words for now, not general future-credit policy. The authoritative source119 [corrected integrated actor draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json) updates 23:19 to “Yuu-chan!” and maintains 14 source actor sidecars/38 recovered words/1,994 chronological DRAFT candidate words with original 1,733 raw index words/140 cached windows unchanged; the Rika Domain cry “Yuu-chan, give him back!” remains. **P03 Spring VERIFIED READY has not been obtained.** Continue evidence-based speaker overlap and evacuation shout completeness, then fingerprinted Spring submission/real readback. Do not move scene-native word-clock validation into P03; that is P05 selected scenes only.


> **2026-10-11 LATEST SOURCE119 P03 NARROW ORIGINAL-AUDIO CORRECTION — SUPERSEDES HISTORICAL 73/75 / 13-UTTERANCE COUNTS BELOW.** Five new targeted Groq Free original-dub windows #3347–3351 plus three original-file English CC/audio checks #3352–3354 clarified Rika **Yuta!** at1399.908s (fresh file CC-aligned source #3352), music/word **Blinding** around218s (#3353) rather than “Blind date”, and true Domain Expansion/real Rika “Yuu-chan, give him back!” utterance at1107–1109s with original CC+local audio+Groq #3284/#3342/#3351. The FOUR missing Rika words were INSERTED in the same P03 corrected original English-dub lexeme draft. Current latest integrated actor lexical working **DRAFT** = **75/75 one-to-one indexed repairs,31/31 indexed expanded spans,14/14 genuine separate actor utterances (38 words),1,956 corrected indexed candidate words +38 omitted actor words =1,994 chronological draft words**, preserving 1,733 immutable original WhisperX indexes and140 cached windows. The stored DB CC duplicated 'I'm not going...' at215–257s and1082–1090s is unsupported as actor speech (Groq impossibly timed words; actual source CC extraction #3354 has no complete dialogue cue), and OST reference explicitly lists **Blinding 02:49–03:54** and **Yoake no Uta from27:00**, explaining possible song/ASR confusion. Actual actor audio shouts85–98s still merit targeted lexical assessment. Spring verifier **NOT READY**; last actual GET #3346 HTTP404, do not claim a completed P03 or render. [Current source P03 integrated draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json), [latest original CC evidence audit](docs/transcript-verification/source-119-all-298-cc-cue-zero-original-index-audit.json), [active run](docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md). **Telegram consolidated new Groq milestone INFO event1107 sent control #3355 and independently confirmed DELIVERED control #3356 at2026-10-11T16:50:50.429Z.** Do not resend duplicate messages. P03 real final full-episode Spring fingerprinted lexical acceptance and P05 selected-scene native caption timing remain separate.


> **2026-10-11 TELEGRAM MILESTONE OMISSION REPAIRED — EVERY FUTURE CHAT MUST CHECK.** In source119 Groq Free caption correction, ChatGPT initially **failed to send the mandatory milestone Telegram** after seven successfully completed diagnostic windows and real transcript lexical approvals, because it treated GitHub/document updates + a ChatGPT answer as sufficient; neither action triggers the bot. Root cause was skipped `notification.send` authoring, **not** established bot failure. One consolidated `ACTION_REQUIRED` notice has now been sent as **event1100** via [control #3344](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3344), independently confirmed **DELIVERED** via [#3345](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3345). On any anime audio/production working turn, before final response **evaluate important batch completion, real accepted lexical corrections, new blocker, changed help requirement or phase exit for ONE consolidated Telegram notification**; individual ASR window/review calls remain phone-silent and normal document commits alone are not phone-worthy. If a required notification is due, read [notification policy](docs/PLATFORM_NOTIFICATIONS.md) and [help visual format](docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md), actually send `notification.send` via the supported live control path and independently check `notification.event` for DELIVERED; record issue/event IDs in active run. Do not claim queued as delivered, send per-window spam, duplicate previously delivered requests without material change or invent user-action requirements. **Latest source119 evidence:** actual seven Groq Free diagnostics #3337–3343 confirmed **75/75 indexed single-word repairs, 31/31 indexed expanded phrase repairs and 12/13 unindexed actor utterances lexically adjudicated**, but remaining whole-episode real actor dialogue gaps/Rika name mean **P03 Spring NOT READY**. See [active run](docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md).


> **2026-10-11 LATEST SOURCE119 P03 LEXICAL RECONCILIATION (AFTER PRIOR 75/31/13 DRAFT SNAPSHOT).** [The authoritative integrated correction artifact](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json) now records **73/75 individual indexed draft text edits approved or superseded, 30/31 indexed expanded/suppression spans lexically approved, and 12/13 unindexed actual original actor utterances / 33 of 34 separate candidate words lexically approved** from authentic original source English dubbed CC and scoped actual source-audio evidence; *this does NOT establish direct ChatGPT by-ear actor verification*. The raw 1,733 indexed WhisperX words/timestamps/fingerprints and 140 complete cache windows remain immutable. **P03 remains OPEN, no Spring full-episode submission/READY**: unapproved raw701 hair/hand, raw841 Is/Has, expanded 1482–1484 What does he/that mean, unindexed 1399–1400s Yuta/Yuu-chan, plus source actor actual-speech gap uncertainty at 85–98, 215–256, 1082–1110 and 1621–1680s. These are genuine LEXICAL and whole-episode speech-inventory blockers, not a requirement to validate added word timestamps. P05 aligns native words only for chosen scenes. Read [latest closure plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) and [active run](docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md). No new pass, duplicate WhisperX, paid service, render or YouTube writes. This paragraph supersedes earlier preliminary snapshot counts for lexical approval, but does NOT call the entire episode verified.


> **2026-10-11 NEW PERMANENT AUDIO PHASE FIX — ALL FUTURE SHORTS.** DO NOT REPEAT SOURCE119'S CONFUSION. Read [P03 full-episode lexical acceptance](docs/PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md), [P05 selected-scene native caption timing](docs/PHASE_RULES/05_SHOT_AUDIO_AND_PLAN.md), [canonical verification workflow](docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md), and [Step11 / Steps16–20 SOP](docs/NEXT_SHORT_CREATION_SOP.md) before ANY anime audio processing. **P03 = what actors ACTUALLY said throughout the entire dubbed episode:** WhisperX is immutable baseline; two INDEPENDENT passes must actually correct indexed words and **all genuinely omitted unindexed speech**, not merely count/flag; variable-length corrected Spring `verifiedWords` may be approved on credible original-English-dub lexical evidence WITHOUT certified native timestamps for each newly inserted word; independently read real Spring `READY` / 0 ambiguous. Preserve supplementary missing-actor lexical inventory and timing pending status. **P05 = exactly when selected original-audio scene words were said and whether captions synchronize:** align ONLY all words in chosen `SOURCE_AUDIO/PLAY_SOURCE` scenes using real native source clocks, validate transport, correct cut boundaries and measured A/V sync. **An untimed but genuinely lexically verified expanded phrase is NOT a P03 blocker; unresolved spoken wording IS.** An untimed selected original-audio word IS a P05 blocker; unselected entire episode need not be word-realigned. This is strict whole-episode verification, NOT selected-clips-only bypass. Source94/95 successful workflows are precedent, not permission to invent words, clocks or Spring statuses. Current source119 P03 remains OPEN; no additional default review pass, repeat whole-episode ASR, code change, paid/publish authorization. [Actual source119 clarification](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md).


> **2026-10-11 SOURCE119 P03 LATEST REAL CAPTION CORRECTIONS — NOT SPRING READY:** Active feature branch source119 P03 now contains **75 applied one-to-one indexed effective wording edits +31 provisional multiword source repairs** reconstructing **1956 index-backed draft words**, plus **13 real original actor-audio omission candidates/34 additional words** = **1990 total chronological draft words**. Real original English dub audio alignment #3325 confirms inserted `run`, #3331 new `Come on,`, #3332 new `Nice.`, #3333 corroborates `He` and `Okkotsu`; canonical Kurourushi single-word names and narrator dialogue punctuation repaired. Original1733 raw indexes/times/fingerprints,140 cached ASR windows preserved. Other CC/audio evidence remains conflicting or missing, including213–256 and credits; local small.en zero/hallucinated words must not be invented. [Read latest source119 closure plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) and [actual draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json). Independently last Spring #3309 HTTP404, **P03 OPEN; no actual full episode verification READY**. Do NOT stop just for checkpoints; no hidden 3rd pass, paid tools or publishing.


> **2026-10-11 LATEST SOURCE119 P03 ACTUAL AUDIO CONTINUATION — READ FIRST.** Active branch `feature/engagement-bait-cross-episode-render`, owning P03 OPEN. Same-phase written original-English-dub transcript now **74 actual 1:1 indexed text repairs +23 variable-length provisional indexed speech corrections +11 separately restored original-source actor utterances (31 lexical words)**, yielding **1958 indexed candidate tokens +31 detached =1989 chronological candidate words** on the immutable raw1733 indexed words and140 windows. Eight *scoped* original CPU original English-dub CC-guided audio diagnostics #3312–#3319 have confirmed word-specific alignment evidence and explicit rejected words; do NOT confuse partial alignment with complete actor lexical approval. Both prior two reviews remain unapproved; no true Spring verification submission, latest #3309 HTTP404, P03 NOT READY. See [latest source119 closure plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) and [integrated draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json). Never stop only at checkpoints or start new pass; no video render, paid provider, unauthorized YouTube writes or invented original dub listen.


> **2026-10-11 BINDING EXECUTION CONTINUITY — DO NOT STOP AT CHECKPOINTS.** The user explicitly directed: focus on **completing the work**, not routinely stopping after a few fixes, a commit or a checkpoint. A phase ends only upon its genuine validated acceptance. While usable evidence/tools/time remain, keep correcting and validating within the same phase; interim commits preserve state but never require user to type `continue`. Stop only for completed exit, actual unavoidable blocker, truly required user permission/decision, or the response/tool execution limit (identify the precise limitation and remaining work). Do **not** label normal progress ACTION REQUIRED; do not invent micro-phase boundaries. Read [global contract](docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md). All existing P03 source119 audio validation, truthful status, authorized-operation restrictions remain unchanged.


> **2026-10-11 BINDING NEW USER RULE — PHASE-OWNED OUTCOMES / MANDATORY PHASE READING / 3-LOOP ESCALATION.** From now on EVERY Content Platform agent MUST read `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, [PHASE_RULES/INDEX.md](docs/PHASE_RULES/INDEX.md), [global execution contract](docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md), and **the ENTIRE current phase contract plus ALL its listed task-relevant original manuals and active source/run/evidence records BEFORE any work**. Use [document map](docs/DOCUMENTATION_MAP.md) to route and [full inventory](docs/DOCUMENT_INVENTORY.md) to find files. Stage ownership is exclusive P01–P07 (SOP1–27); **a phase does not finish because review coverage, issue counts, checkpoints or a partial draft exist; all corrections/QA must be performed and fully accepted inside the owning phase**. No new named phase/passes to postpone or hide unfinished work. Maintain a persistent PHASE_READ_MANIFEST, single phaseID/loopCount across chats, exact exit evidence, and **EXPLAIN TO THE USER after THREE unsuccessful loops BEFORE attempting a fourth**; do not retry identically. True help via separately highlighted Telegram HELP / ASK / PERMISSION. Source119 remains P03 OPEN: the original2 and extra2 correction reviews inspected words but did not actually finish repairs; don't repeat pass cycles, don't bypass whole-episode Spring READY. Direct ChatGPT listening to English dubbed source audio is expressly DEFERRED until future chats can genuinely hear it; not required/claimed today. No existing user permission for paid processing or YouTube API publication. The phase policy is procedurally mandatory; actual runtime read-manifest enforcement is NOT implemented by a docs change.


> **2026-10-11 SOURCE119 CURRENT IN-PHASE P03 CORRECTION (newest):** On `feature/engagement-bait-cross-episode-render` saved **69 actual 1:1 DRAFT lexical repairs +13 applied variable-length phrase / suppression candidate spans** on immutable original 1,733 indexed WhisperX words (140 cached windows). The integrated full English-dub chronological DRAFT now has **1,963 text candidates**: 1,946 indexed corrected candidate words plus **17 source-grounded missing dialogue words in four separate actor speech candidate utterances** — original source English dubbed audio Rika “You hurt Yuta!” around 915s (3/4 words independently source-timed from original audio #3306; final Yuta word unaligned), Thin Ice Breaker around 973s (Thin and Ice source-timed #3308, Breaker unaligned), Granite Blast around1193s (Blast independently aligned #3273/#3307, Granite unaligned), dessert line1416s (6/8 source-aligned #3278). Earlier narrator16 genuine omitted words1598–1604.756 have authentic original audio word-time hypotheses attached from #3114. Real source word clocks for incomplete terms and last-word speech must NOT be invented. **P03 NOT ACCEPTED; real Spring status #3309 HTTP404, no full verified transcript submitted.** Read [P03 correction contract](docs/PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md) and exact [source119 closure plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) plus [integrated word draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json). Historical 68/8/1 counts below are superseded. No additional pass invented, no stable audio worker change, render, paid service, or YouTube write. Loop attempts have exceeded three historically; explanation provided to user, don't reset loop or retry identical work.

> **2026-10-11 SOURCE119 LATEST SUBSTANTIVE CAPTION CLOSEOUT:** [Working indexed correction overlay](docs/transcript-verification/source-119-whole-episode-effective-text-working-overlay.json) now has **65 actual DRAFT indexed text edits** (added original685 Kotsu!→Okkotsu! and766 own→old, based on original English dub CC, local source small.en for old, canon; actor phonetics/clock remain uncertified). [ONE integrated complete-order draft](docs/transcript-verification/source-119-all-episode-integrated-effective-word-draft.json) covers **all1733 original indexes exactly once** and reconstructs **1943 PROVISIONAL lexical words** from 65 indexed edits and **7 expanded utterance/technique spans** (original raw239–244,314–322,378–381,519–522,536–548,1106,1672–1679), including newly recovered Kenjaku 382–393s and Ishigori 499–523s original dub lines. **Not final/approved, not executable Spring submission, not source-native word times.** [Full original dub CC low-coverage gap audit](docs/transcript-verification/source-119-post-integration-low-coverage-cc-exception-register.json) checks 298 cues, identifies 25 low co-timed raw-word-coverage cues, 19 with partial expansion coverage, and 6 still uncovered (overlapping/displaced CC cannot be auto-trusted). Original WhisperX raw1733/timings and140 cached windows IMMUTABLE. Spring remains NOT READY until all genuine lexemes/omissions corrected and two historical correcting passes reconciled; do not start creative/audio master/render/publish. Read these three files AND the [source119 execution plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) before future work. Older 61/63 counts in history superseded; current65 is **DRAFT**, not verified.


> **2026-10-11 SOURCE119 NEWEST CORRECTION SPRINT:** The [full indexed working overlay](docs/transcript-verification/source-119-whole-episode-effective-text-working-overlay.json) now has **63 applied DRAFT indexed text edits** (previously61); added raw280 Rushi→Urushi canonical spelling and raw518 Now.→out. contextual English-dub CC correction. A [separate source470s Granite Blast candidate](docs/transcript-verification/source-119-470s-granite-blast-lexical-repair-candidate.json) proposes replacing original raw519–522 misdecoded words with two lexically plausible words; **NOT confirmed original English-dub actor phonetics, no certified new word clocks**. Previous three large original-audio omission spans still provisional. Spring full-episode verification is still NOT APPROVED/READY, so no intelligence/script/render. See [current closure plan](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md) and active source119 ledger. Historical 61-edit checkpoints below are superseded in count only; all original1733 raw indexed source clocks and 140 cached windows remain untouched.


## 2026-10-11 USER TELEGRAM UI RULE — DISTINCT HELP / ASK / PERMISSION SECTION

**Every Telegram-bot milestone notification MUST follow [the visually separated help/decision format](docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md).** Put actual requests for information, help, decisions, paid/deploy/publication permissions in a dedicated visually bounded **🟧 HELP / ASK / PERMISSION** section with explicit action/request/reason; when no help is needed, display a distinct **🟩 HELP / ASK / PERMISSION — No action required** section. Do not bury user requests among progress text, invent approvals, or mistake the user's ordinary `continue` for a consequential permission. Correctly distinguish queued HTTP202 notifications from independently verified DELIVERED. This is a global rule for ALL chats and content-platform agents.

## 2026-10-11 LATEST USER REAFFIRMATION — FULL EPISODE FIRST; TWO PASSES MUST FIX WORDS WITH WEB + CANON, WHISPER FOR TIME

**CRITICAL P0 FOR EVERY ANIME AUDIO/CAPTION AGENT — READ FULL [SOURCE119 EXECUTION CONTRACT](docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md), [canonical transcript workflow](docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md) and current active run BEFORE acting.** This explicit user decision SUPERSEDES the previously considered “selected-clips-only production gate” option. **Do NOT propose or use a selected-clip-only bypass.** User intentionally requires *entire original dubbed episode* text corrected and Spring episode verifier actually `READY` with **zero ambiguous lexical spans** BEFORE candidate intelligence, script lock or Short production, so future Shorts from that episode reuse the approved transcript without repeating audio processing. Selected original-audio caption/PTS QA still happens after whole-episode READY as additive QA.

**WhisperX is the reusable timestamp/index/alignment backbone, NOT the exclusive dictionary for actor words.** The expected initial transcript has real missing and displaced words. Exactly **TWO integrated whole-episode caption correction and verification passes** must **fix** them: Pass1 actually detects AND corrects every original indexed word/true source speech omission; Pass2 independently rechecks EVERY index, every genuine missing actor utterance and every edited phrase, then repairs/reconciles missed wording errors. Do NOT substitute two review counts or successive flags for an applied complete corrected effective word overlay. **For source119 only**, prior2 original1733-word contextual reviews plus the historical2 targeted correcting passes remain on record; finish their open corrections using existing evidence; do not schedule another pair by default.

**When Whisper pronunciation/text is absent or ambiguous, LOOK UP credible alternate wording online IN THAT PHASE**, not repeatedly ask the same model to transcribe one tiny audio window. Search actual English-dub caption/transcript variants at reputable official/supporting sites, source-attached English dubbed CC, canonical spelled proper names and techniques, actual episode and speaker/scene context. Crosscheck multiple truly independent suppliers and their provenance: **English subtitles for original Japanese are often NOT the English dub script**, unofficial online subtitle mirrors can duplicate one source. Use externally corroborated context to author the **lexical correction** with source URL / variant / original index / evidence / supported confidence; context can resolve names, plausible terms and wording but is not magical direct hearing. Do not invent spoken words or pretend online CC timecodes prove exact audio word timing. WhisperX **original1,733 raw word indexes/clocks and140 cached windows remain unchanged**; corrected word text is a separate verified overlay with extra word handling where missing; for genuine supplementary words use independently real original-source WhisperX/validated forced alignment, not fabricated or globally shifted word times. Spring corrected span text can expand; it does not automatically provide newly added per-word clocks.

**Immediate priority:** execute ONE **source119 completion sprint**, combining all previously flagged/corrected/omitted source dialogue into a single deduped reconciliation + source-grounded online/canonical lexical resolution + complete correction overlay + truthful Spring full submit + independent `READY/ambiguous=0` readback. Hard production gate remains. Do not keep creating one-off “Phase59B6, Phase59B7 ...” micro-phase reports without correcting/approving actual words. If trusted sources genuinely cannot resolve an original dubbed sound, escalate only that precise snippet for human original-dub adjudication rather than rerunning nearly identical ASR. No paid tools, stable audio code changes, new full ASR or renders while this source119 gate is open. Keep original anime dub moving footage audio1.0x and no assistant YouTube publication. This block **overrides** earlier recommendation to relax episode-wide READY.


## 2026-10-11 SOURCE119 USER DECISION — square framing + Topaz-style finishing AFTER audio

**Mandatory for anime scene/render/finishing agents.** Read the current [source119 square/Topaz/scene-finish decision](docs/short-production-runs/2026-10-11-source119-square-topaz-scene-finishing-decision.md) and active source119 run before doing creative planning. The user explicitly selected **this next Yuta Triple Domain Short** for an experimentally **larger square active video frame** that better preserves broad anime Domain/group action; knowingly accepts less tall-phone fill from possible native 1:1 output. After the already mandatory source119 audio/caption gates pass, A/B/C compare existing 3:4 portrait-in-9:16 control, **1:1 active footage viewport inside native 9:16**, and actual **1:1 exported square Short**. Do not conflate those formats, switch all future Shorts to square, or promise more views.

Also prioritize **Topaz-Video-AI-inspired visual quality** (cleaner anime edges/detail/gradients, tasteful denoising/dehalo, honest upscale, temporally stable footage). Benchmark locally feasible existing open-source Real-ESRGAN AnimeVideo-v3/Anime4K and clean FFmpeg baseline; Topaz proprietary models are a **reference, not a paid or installed dependency**. Demand **scene/section-specific creative color design**, avoiding gloomy one-grade-for-every-shot presets. Current renderer has one request-wide pictureGrade; square canvas/per-shot grading/AI enhancement are **planned experiments, not deployed features**. Never alter stable audio or launch rendering/paid processing during source119 transcript correction. **Audio FIRST:** final verified lexical/omission overlay, Spring READY/zero ambiguity and safe original-actor/creator caption-TTS/PTS before visual implementations. All source actor speech stays natural1.0×. Maintain user-only manual YouTube Studio publishing. This new creative request does NOT override the caption P0 below.


## 2026-10-11 P0 SUPERSEDING RULE — TWO COMPLETE CAPTION PASSES INCLUDE CORRECTIONS

**Read this before any anime audio, captions, episode intelligence, Short planning or render.** This newer user decision **overrides** the earlier 2026-10-11 wording below that could be read as requiring two whole-episode caption reviews **plus** two routinely separate correction passes for every future episode.

**FUTURE EPISODES — EXACTLY TWO MANDATORY INTEGRATED WHOLE-EPISODE CAPTION PASSES, NOT FOUR:**
1. Finish one cached, source-fingerprinted full-episode `WHISPER_X` aligned transcript; audit and recover material missing original-dub speech with bounded existing local tools; preserve immutable raw word index/timing.
2. **CAPTION PASS 1 = exhaustive verification AND correction:** examine **every original aligned word** and every genuine omitted/unindexed speech passage from start to end; use dub CC, real source-matched diagnostics, canon/context and other corroboration; discover and actively **fix** wrong/omitted/duplicated words, names, negations, wording, punctuation/phrase boundaries and problematic timing. Persist corrected effective words, evidence/confidence and precise unsafe original-source timing gaps. Do not merely flag errors for later.
3. **CAPTION PASS 2 = independent full-episode verification AND correction:** re-evaluate the whole episode and all Pass1 corrections from **raw source/evidence rather than accepting Pass1 answers**; find anything missed; independently verify repairs, context, speaker/utterance boundaries and omitted passages. Fix newly found errors, reconcile disagreements, and re-review changed adjacent spans until both passes agree on every identified issue. Persist full ordered index coverage and omitted-speech coverage for both passes. A phase/checkpoint may divide a pass, but **no default third/fourth pass** may be substituted for incomplete correction work.
4. Apply/approve the final evidenced effective-word correction overlay; every known lexical error/omission must be resolved, with no fabricated word clock, guessed wording or false direct-listening attestation. Unanchored actor dialogue stays `SOURCE_AUDIO_CAPTION_UNSAFE` until genuine word alignment; unresolved lexical ambiguity blocks submission/production.
5. Submit the complete source-fingerprint-exact Spring full-episode verification; **independently read back `READY` and zero ambiguous spans before Episode Intelligence, locked script/FinalPlan, render or final export**. Strict actor-source-caption/utterance-boundary, measured narration/TTS-caption timing, audio mix/sync/mastering and final-MP4 QA remains separate and mandatory.
6. ChatGPT **directly listening to every source-dub word** remains a **deferred future capability only**; perform all other available checks rigorously and record exact provenance. Neither CC nor model speculation supplies precise original-source word timing.

**SOURCE119 ONE-TIME REMEDIATION EXCEPTION:** Its two earlier full 1,733-index passes were **contextual review/flagging only**, and correction decisions were not closed. Preserve them, preserve all 140 source119 cached audio windows and original clocks, **do not repeat those completed full sweeps**, then run **Correction Pass1 and independent Correction Pass2 ONLY for the union of all flagged/omitted/misaligned problems and neighboring context**, approve final corrections and obtain actual Spring `READY`. This is **not the standard future workflow**. Those two extra source119 passes are necessary solely to finish work left incomplete by its original two passes.

**MANDATORY AGENT READING:** `AGENTS.md` (this top rule), `docs/AGENT_BOOTSTRAP.md` (newest P0), `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` (newest P0), `docs/NEXT_SHORT_CREATION_SOP.md` (newest P0 and Step11), active source/pass/omission/reconciliation ledgers and live Spring status. All future agents must verify whether Pass1 **actually applied corrections** and Pass2 **actually independently verified them** before counting either as complete.

## 2026-10-11 SOURCE119 historical incomplete-review remediation — superseded for future episodes

**Binding user decision, superseding older unconditional direct-listening language:** ChatGPT cannot presently consume/hear the original dubbed episode audio word by word. **Defer only that direct-listening stage as a future capability**; never assert it was performed or use fabricated audio evidence. The approved contextual review path (source-fingerprinted `WHISPER_X` + original dubbed CC + source-matched local WhisperX audio diagnostics + credible corroboration + story/visual context) remains allowed, and all other available audio/caption safety checks become **strict mandatory gates**. This deferral is **NOT** an exception to missing-word resolution, two independent correction passes, Spring READY, or source-native caption synchronization.

**For the one-time source119 legacy remediation only; see newest P0 above for the future integrated two-pass rule:**
1. Retain the immutable full-episode aligned `WHISPER_X` raw indexes/timestamps and both original complete word-by-word contextual Pass1/Pass2 artifacts. Auditing completion is not approval.
2. **Resolve every identified ASR error, omitted spoken passage, disputed name/term, low-confidence mismatch and flagged overlap/gap.** Do substantial omissions with cached/focused source-matched local audio processing where feasible and contextual/manual lexical reconciliation for shorter residuals; log evidence/decision for each. No guesses, CC-as-word-timing, or silently discarded words.
3. **Run TWO distinct correction-verification passes** over every flagged item, recovered/omitted passage, changed token/phrase and affected neighboring context: Correction Pass1 proposes/resolves; **independent Correction Pass2 rechecks from raw/evidence rather than copying Pass1** and catches fresh errors. Reopen both passes for materially changed affected spans. For source119 the original 1,733-index contextual passes **are already complete and must NOT be repeated wholesale**; the two correction passes are additional closure on outstanding flags. Future episodes require exactly two complete correction-integrated caption passes; no routine extra pair.
4. Adjudicate final effective `verifiedWords`/suppression and exceptions, preserve original source clock and fingerprint. **Unresolved lexical ambiguities block READY.** Untimed genuine source dialogue is marked `SOURCE_AUDIO_CAPTION_UNSAFE` and must never be passed as native word-timed `PLAY_SOURCE`; this does not excuse unresolved transcript wording. If an omission cannot be safely resolved, stop at the caption gate and notify rather than claiming success.
5. Create the **complete contiguous full-episode Spring verification submission** and independently read back **`READY` with zero ambiguous spans**, not just GitHub PASS1/PASS2 counters. **No next episode-intelligence/script/final-plan/render stage until accepted READY.**
6. Independently quality-gate every selected source-audio/native-dialogue scene for truthful word coverage and actual acoustic/word-clock provenance, original actor 1.0x audio, full utterance/cut boundaries, correct source-caption transport and measured timing; every creator TTS line for correct text, measured duration, identical timed captions, no source/voiceover collisions; every assembled/audio-master for A/V sync, no abrupt/clipped speech, loudness/peaks/music/SFX and final QA. **Fail closed when a required test cannot be demonstrated.** Direct listening remains future work, not an undocumented PASS.

**Mandatory reading for every agent touching anime audio, captions, episode intelligence or Shorts production:** this P0 rule; `docs/AGENT_BOOTSTRAP.md`; **entire** `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`; `docs/NEXT_SHORT_CREATION_SOP.md` (Step11, Steps16–20); the exact active source pass/gap/correction ledgers and Spring status; and the current run ledger. Full detailed checklist and deferred scope are in the canonical docs. This is **documentation/policy**, not a deployed code change or automatic READY override. 


## 2026-10-10 CAPTION AUDIO STABILITY — one complete job, then targeted recovery, then two passes

**New binding user policy:** Complete/reuse **one source-fingerprinted, episode-wide original-English-dub WHISPER_X transcription/alignment job** first, with a persistently checkpointed local CPU supervisor. "One go" means one logically complete episode run, not a fragile single 28-minute inference or hundreds of chat-authored per-window calls. Keep its existing verified window sizing, overlap, audio stream, model and cached results; on an actual failure **resume only uncovered source audio** instead of restarting all preprocessing. Do not start word-by-word correction before the full source transcript is imported.

**Required caption order:** (1) whole-episode source-timed immutable word baseline; (2) compare original-dub CC/audio to detect **material long missing/misaligned spoken passages**, recover those using focused overlapping local original-audio transcription until only small residual omissions remain; (3) correct remaining short words/phrases manually with original CC, genuine audio, context and other reputable evidence; (4) perform **two independent, complete indexed word-by-word verification passes**, preserve raw original WhisperX timing/index identity and verify Spring READY; (5) proceed to creative/video render only after these gates. Focus on accurate finished captions, not endless ASR experimentation.

**Working-pipeline preservation:** Do **NOT change existing working audio/transcription/overlap/TTS/caption timing code just to improve a detail**. First prove a reproducible blocking defect, localize it, inspect code/runtime logs and prior accepted behavior, and prefer operational cached resume or scoped data repair. Only make a small, backward-compatible code change when it is genuinely necessary to solve a confirmed defect, with targeted regression tests, no reprocessing of healthy audio, a safe deployment boundary, documented rollback and end-to-end validation. Never change global Groq/WhisperX provider, original dub stream, overlap geometry, or any approved audio rules casually. Do not redeploy a healthy media worker while processing. Existing source119 local CPU 14s/2s cache must remain intact; if a timeout stops the supervisor, status, verify previous coverage, resume once safely, and evaluate actual new checkpoints before further changes.


## 2026-10-10 SUPERSEDING creative color-grade decision — each Short and section earns its look

**The user's newest instruction OVERRIDES old claims that G9 `PREMIUM_SDR_MAX_RICH` must be applied to every local anime Short.** The goal is the **most polished, vivid, readable and intentionally cinematic result that suits THIS Short**, not one heavy/gloomy/dark/monochromatic color formula reused on everything. AI Creative Director/editorial QA must actually inspect representative **original source frames and finished graded frames from all materially different lighting/action sections**, compare plausible treatments including natural/NONE, lighter/balanced, G3/G4/G6/G9 and custom options where technically validated, then select **a unique per-Short grading approach** based on source art and story. No fixed recipe, profile, hue bias, intensity, shot count, or forced grade comparison is mandated for every Short. G9 is a historically accepted reference/profile, **not an artistic obligation or automatic approval**.

Where a Short meaningfully changes environment, lighting or mood, a different grade per scene/shot/section is allowed and often preferable **when it looks better**, with intentional continuity across cuts. Preserve clear characters, faces and backgrounds; natural skin/cloth/palette, highlight detail and bright anime effects, line art, readable shadows and controlled saturation. Dark source moments may remain dramatic, but never make footage unnecessarily murky, overcontrasted, tinted or hard to see. Grading cannot create missing detail: if a scene is already nearly black, first fix editorial shot choice/framing or use a better authentic visual rather than blindly lifting crushed pixels. Always apply picture adjustments before burning white/orange captions; don't shift subtitle colors or original voice/audio/timing. Review graded *moving footage* as well as frames on a realistic phone/player, ensure no flicker, clipping, hue pumping, banding or jarring unmotivated shifts. **Quality and effort take precedence over throughput**; fail QA/revise if an otherwise finished Short looks unpolished.

**Code capability warning:** present worker `CreativeRenderRequest.pictureGrade` is **one request-wide profile**, and missing `pictureGrade` on a `local-media:` input still defaults to G9 in `media-worker/app/main.py`. An explicitly selected different supported profile already overrides that default, but **per-section/per-shot grade selection is not currently verified/implemented** through the authoritative Spring/worker pipeline. Future implementation must support AI-directed per-scene grade assignments, deterministic segment boundaries and grade-before-caption order with tests, without introducing universal hardcoded creative formulas. Do not pretend this documentation alters deployed behavior. Do not deploy changes mid-source119 live CPU WhisperX. Log per-Short chosen visual treatment and section exceptions in its run ledger and full-video QA score report. User-only YouTube Studio publishing remains unchanged.

## 2026-10-10 NEW FINAL-EXPORT FOLDER POLICY — no render revisions mixed with publish-ready masters

**User-selected separation:** `generated/videos/` stores all intermediate/test/rejected/accepted MP4 render revisions; `generated/final/` stores only one deliberately **post-QA-approved local export per sourceContentId/candidateIndex**, using `content-{sourceContentId}-moment-hook-candidate-{candidateIndex}-final.mp4` plus a provenance manifest. The exported file is a byte-identical copy verified against the accepted SHA; keep all original revision-suffixed files in `generated/videos/`. **Never automatically copy on FFmpeg successful completion or assume video job COMPLETED == editorial QA PASS.** Source94 Maki v1 job35 `r6f8a5886` /65.271s is rejected; correct final source94 job36 `r90e980ca`/60.062s SHA `7a68fecb7f57143757ad2f8c2e5f3e1b0a8324be17e12b2485c8200818720353`. Source95 Yuji final job39 remains approved with SHA `ac376b717f32d81b0eabec76075c8fc71472327ce2584c957b478616c3484df9`.

**Implementation in branch currently STAGED, NOT DEPLOYED / NO FILE COPIED:** `media-worker/app/final_short_promotion.py`, explicit `POST /api/v1/media/final-short/promote`, GitHub control `media.final-short.promote`, tests and docs. Requires source/candidate/media-job identity, expected actual source SHA, QA PASS scores >=8.5 overall />=8 hook/>=8 pacing, no critical defects and QA ledger, with idempotent/hash-checked stable final output; different previously approved final requires exact existing-hash match before replacing. This is **local filesystem only**, never a YouTube write. **Do not deploy/restart the media worker during active source119 local CPU WhisperX recovery**, because process/container restart can disrupt the running whole-episode ASR job; defer safety-gated updater and actual promotion/backfill until its terminal checkpoint, then verify deployed SHA/tests and copy the accepted source94 and source95 masters. User may manually copy a verified original to `generated/final/` before the feature is live if immediately uploading via Studio; do not claim copy occurred.


## 2026-10-10 LATEST USER CLARIFICATION — overlap belongs to the window size (14s → 2s; 30s → 6s)

**Binding policy for both current and future original-English-dub WHISPER_X chunking:** when using **14-second windows, overlap adjacent windows by 2 seconds**; when using **30-second windows, overlap adjacent windows by 6 seconds**. Do not convert this into a blanket six-second overlap rule for all future jobs. Neither a generic overlap ratio nor an overlap for other window sizes is specified by this user decision: inspect the full transcription docs and obtain/validate an explicit choice when switching to another size. Preserve genuine overlapping original source audio, source-absolute word timing, deterministic midpoint ownership/deduplication, source/config fingerprints and resumable caches.

**Code-versus-policy warning:** current `control-agent/whisperx_episode_job.py` hardcodes `OVERLAP_SECONDS = 2.0` regardless of its configurable 10–30s `windowDurationSeconds`, so **14s→2s is implemented**, but **30s→6s is NOT implemented in that local supervisor yet**. This is a focused future code/test/deployment item in `docs/FUTURE_SCOPE.md`, not approval to patch live CPU execution. The earlier Groq full-episode / standard chunking path separately used 6s; don't confuse its settings with the local WhisperX runner.

**SOURCE119 ACTIVE RUN UNCHANGED:** JJK S03E12 Yuta triple Domain, original dub `medium.en`, **14-second windows / 2-second overlap**, continue under existing source-fingerprinted persisted checkpoint geometry. Do not pause, restart, redeploy, invalidate or retranscribe healthy windows to apply this documentation rule. Never run concurrent local WhisperX and creative rendering or paid GPU; ChatGPT does no YouTube write.

**Mandatory future-chat reading:** after `AGENTS.md` and `docs/AGENT_BOOTSTRAP.md`, use the bootstrap **stage-specific full-document reading matrix**. Every continued Short needs the active run ledger, the complete `docs/NEXT_SHORT_CREATION_SOP.md`, current anime state, and pertinent capability manual; an audio/preprocessing/caption phase additionally requires **the full** `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`, source/pass ledgers and actual code when overlap/provider behavior matters; idea/tone stages require backlog, full creative workflow and YouTube-tone strategy; rendering/QA/notifications have their own mandatory docs. Read all documents relevant to the present stage, not just the startup pair or a summary. Record what was read and the actual source/workflow/job checkpoint in the active run.

## 2026-10-10 SUPERSEDING USER POLICY — no ChatGPT YouTube writes, manual publishing only

**Latest user instruction overrides every earlier standing upload, unlisted-review, scheduling, metadata-write, automatic release, per-video scoped upload and "reply continue to upload" authorization:** ChatGPT and Content Platform agents **MUST NOT** initiate, request or cause any YouTube upload, including PRIVATE/UNLISTED; schedule, publish, change privacy, modify existing YouTube video metadata, or activate/redeploy an upload/schedule permit. This applies even when an MP4 earns AI QA PASS or the user says "continue next Short". Never use `publication.create-media-job`, `publication.approve`, `publication.retry`, `publication.review-metadata`, `publication.schedule-review`, a YouTube videos.insert/update/delete action, or a task that would effect such actions. Do not infer permission from historical docs or once-authorized source94 releases. **The user alone uploads and releases videos using YouTube Studio.** Agents may still generate videos, prepare metadata drafts, assess creative QA, and perform genuinely READ-ONLY YouTube analytics/status checks. Keep `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`, `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID=0` and `YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID=0`; do not modify them for publishing. A change to this ban requires a fresh explicit user instruction changing the policy, not ordinary next-phase continuation.

The earlier `Shorts Release Scheduler` automation and YouTube publication queue watch were both already DISABLED; their prompts were also changed on 2026-10-10 to read-only-only, remaining disabled. The source95 job39 Yuji Short is AI-QA PASS but **NOT uploaded to YouTube**; stop the old Step19L retry instruction permanently under the current policy. An existing past API-uploaded Maki Short has *suspected* restricted distribution according to the user, **not a proven shadow-ban finding or evidence that API-upload method causes recommendation suppression**. Publishing via the backend was authenticated with OAuth; `youtube.api.key` elsewhere in configuration is not the OAuth upload mechanism.

## 2026-10-10 SUPERSEDING USER POLICY — iterative recoverable long-gap WhisperX repair

Assume one complete episode WhisperX pass will omit words. After establishing the immutable whole-episode source-fingerprinted word baseline, cross-check actual original-English-dub CC and other provenance to identify long meaningful speech omissions or timestamp-shifted passages. For every recoverable long passage, first reuse cached local-window evidence, then run **serial, targeted local WhisperX** over 10–16s original-audio windows with 1–3s overlap, adapt boundaries/model configuration only when justified, and **continue iterating through material long gaps until the residual omissions are small words/short phrases or defensibly proven unrecoverable with the available local evidence**. Do not impose an arbitrary single retry if a long passage is still recoverable; equally do not loop identical failed requests without evidence of progress. Then use original dubbed CC, contextual reasoning, independent ASR and trustworthy outside sources to **manually correct small lexical residues** during independent word-by-word Pass 1 and Pass 2. Keep raw baseline indexes/times immutable; window ASR is supporting evidence, not automatic replacement. Never invent aligned word timing: unanchored original audio remains `SOURCE_AUDIO_CAPTION_UNSAFE`, requiring targeted verified alignment or different editorial treatment. See revised `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`.

## 2026-10-10 SUPERSEDING STARTUP AND WHOLE-EPISODE PROCESSING RULE — read every task-required doc, use the existing chunk supervisor

**The two-file startup list is NOT permission to operate after only reading two files.** On every new chat, inspect the latest active branch and read `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, then **read in full** the documents required by the user's actual task. For any "continue/create next Short" request this **always** includes `docs/NEXT_SHORT_CREATION_SOP.md`, the exact current `docs/short-production-runs/*` ledger, `docs/CURRENT_ANIME_SHORTS_STATE.md`, and the operational portions of `docs/PLATFORM_CAPABILITIES.md`. Include `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` and source/pass ledgers when audio, transcription, captions, missing-dub dialogue or source timing is involved; `docs/SHORT_IDEA_BACKLOG.md`, `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` and `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md` when ideating or planning; `docs/PLATFORM_NOTIFICATIONS.md` before Telegram sending. Read the relevant production code, changed-commit evidence and the latest authoritative runtime status before operating. Explicitly record which required documents were read in the active run. **Do not skim headings or substitute the bootstrap summary for task-specific reading.** Historical documents unrelated to the active operation remain optional; this avoids a giant universal context preload without hiding the required working instructions.

**For any episode lacking a complete immutable WHISPER_X word-timing baseline, run/reuse one whole-episode, checkpointed, serial local-audio job rather than directing ChatGPT to transcribe hundreds of individual windows.** Inspect the global provider first. `episode.transcript-preprocess` / Spring `dub-transcript/preprocess` chunks the whole episode but follows the worker's global ASR provider. When that provider is Groq, Groq is NOT the authoritative aligned-word-timing engine: use **`local-media.whisperx-recovery-episode-start`** with exact source ID, local source name, SHA, duration, `medium.en` and the validated source-specific `windowDurationSeconds`. That supervisor itself walks all missing source-audio ranges, reuses durably cached overlapping windows, performs WHISPER_X locally and imports via the existing Spring endpoint after complete coverage. Observe progress with `local-media.whisperx-recovery-episode-job-status` (active thread, window count, last window, covered/uncovered seconds and error). **Never launch a duplicate whole-episode job while active**, or rerun already completed proxy/video analysis. If failed, inspect child return code and last bad section, try a materially justified smaller window locally (10–30s supported; source119 proven 14s), and resume from persisted gaps only. Full-episode *time* coverage is not proof every spoken word was captured: compare with real dubbed CC after import, iteratively repair recoverable long omissions via targeted 10–16s overlapping local WhisperX, manually verify short lexical residues in independent Pass1/Pass2, preserve raw timing/CC provenance, and mark genuinely unaligned original speech caption-unsafe. No paid GPU or automated YouTube uploads.

**Active source119 checkpoint (JJK S03E12, Yuta triple Domain)**: workflow35, original English dub stream1, CC stream3, SHA `068449ae7f6024cd5230b693a0b0462486989a0bbb0783cd26aff1521a5c53cc`, duration1710.058s. The validated 14s serial full-episode WHISPER_X recovery was already deployed and STARTED; read-only [#3056](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3056) confirmed RUNNING/active/error=null, **11 durable windows, contiguous0–166s**, last[152,166] on 2026-10-10T10:42:59Z. **Do not restart it or script/render on partial ASR.** Active continuation ledger: `docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md`. Source95 Yuji job39 is already complete QA8.6; never resume its superseded YouTube staging.

## Lightweight startup policy

For every new Content Platform chat/session, read:

1. `AGENTS.md`
2. `docs/AGENT_BOOTSTRAP.md`

Do **not** preload the old broad set of canonical/history documents on every
chat. `docs/AGENT_BOOTSTRAP.md` defines which focused documents become
required for the actual task and which lower-priority/history documents are
optional references.

This is a context-efficiency policy, not a deletion/deprecation policy. All
existing durable project knowledge remains available in the repository, and an
agent may read any optional document when it materially improves the work.

Treat the connected GitHub repository/current active branch as source of truth.
For continuation work, prefer the exact active run/source/pass ledger plus the
focused document for the current stage over re-reading chronological history.

Before asking the user to perform a manual operational step, read the relevant
parts of `docs/PLATFORM_CAPABILITIES.md` and check whether the platform already
exposes an operator/control action.

## Caption-verification correction-first clarification — 2026-10-09

The existing two-pass ChatGPT caption workflow is **designed to repair imperfect ASR**, not to require 100% word-perfect WhisperX beforehand. Once a complete source-fingerprinted WHISPER_X whole-episode baseline exists, move directly into Pass 1. Review every baseline word, use source-attached original English-dub CC, available original-dub lexical evidence, trustworthy online transcripts/canonical names, surrounding story and visual context to correct omissions, typos, garbled words and phrase errors in the verified-word **lexical overlay**. Repeat an unsuccessful narrow acoustic diagnostic only when it can plausibly change a material decision; after repeated failures, prefer defensible model/human contextual correction instead of infinite local alignment attempts. Explicitly cite recorded evidence and confidence; never blindly copy CC or claim direct listening when unavailable.

Keep immutable baseline indexes/time anchors unchanged. Corrected phrases may contain more/fewer words than the original anchored span, as already validated by source94. If a real spoken passage has **no** word-level source timing, restore its lexical/story content where adequately evidenced but classify the time region `SOURCE_AUDIO_CAPTION_UNSAFE`: it cannot drive word-timed PLAY_SOURCE captions; use narration over muted source footage, omit/replace that shot, or selectively repair *only if editorially necessary*. This separate coverage exception does **not** force a full new raw transcript or block two-pass review of the anchored baseline. READY still needs both independent complete passes, all recorded wording ambiguities resolved, and a confirmed runtime submission/readback. Source94's finalized 1,877-word Pass1/Pass2, 123-span corrected/suppressed submission and caption-unsafe ranges are the validated precedent. The newer user instruction **supersedes source95 Phase10E's requirement to acoustically recover every CC candidate before Pass1**. Preserve already staged source95 diagnostics as evidence; do not import a partial new raw transcript merely to restart work. No paid GPU, no blind guesses, no misleading word-accurate captions.

## Long missing dubbed-dialogue recovery — mandatory scoped local re-transcription (2026-10-09)

**Newest user priority for source95 and future caption passes:** whenever the authoritative full-episode WhisperX baseline omits or badly time-shifts a **substantial real English-dub passage** (typically ≥8 seconds of spoken dialogue, an entire missing caption cue/utterance, or a meaningful multi-sentence gap), do **not** immediately replace the missing text from CC alone or silently label the entire passage irreparable. First inspect and reuse existing source-matched local diagnostic/cached windows; then run **bounded original-English-dub local WhisperX** through the deployed `local-media.dub-transcript-window` control action, `localWhisperxOnly:true`, in about **10–16-second windows with 1–3 seconds of overlap**. Run expensive jobs serially on the existing local CPU media worker, not on a paid GPU. Compare recovered actual model words/times with the source-attached original-dub CC and neighboring baseline; where the re-transcription leaves shorter missing words/phrases or fails one window, **ChatGPT manually restores the lexical words from corroborated actual dubbed CC, original audio evidence, canon/scene context and optional trustworthy online source data**. Do not keep retrying the same hopeless interval without new evidence. Preserve raw full-episode baseline word indexes, timestamps and fingerprints. Treat independent window ASR as **supporting evidence only**, not a replacement authoritative transcript; record separate native source-caption `SOURCE_AUDIO_CAPTION_UNSAFE` for every unanchored part until sufficient genuine word alignment exists. This requirement **overrides older blanket language forbidding any focused ASR**, which was intended to forbid redundant full-episode second-opinion transcription, not necessary repair of a documented long dropout. It also does **not** make a perfect baseline a prerequisite to begin/finish the two independent ChatGPT passes. Record recovered/missing details in the pass ledger and active run. See `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` and `docs/NEXT_SHORT_CREATION_SOP.md`.

## Current infrastructure restriction — local media worker only (2026-10-08)

**User explicitly forbids paid GPU.** Treat the existing local media worker as the execution location for creative rendering, video/audio preprocessing, bounded transcript-window repair and WhisperX inference. **Do not launch or suggest paid GridShare, cloud GPU, or paid ASR/inference to clear a production blocker** without a newer explicit user instruction reversing this restriction. Cloud services cannot be assumed available just because previous project docs discuss optional approval. Existing valid local processing caches are reused; local CPU/8GB limitations are managed with bounded serialized work and quality-first phase checkpoints. If local inference is infeasible, report the limitation via the normal Telegram path and pause rather than silently dropping a critical source segment or reclassifying unverified transcript text as safe.

## Highest-priority quality-first Short rule — 2026-10-08

**Latest user direction overrides all older 1/day or 2–3/day targets: one excellent, fully verified Short is more important than any production volume.** There is no binding daily output quota. Do not lower source accuracy, story completeness, portrait framing, source-dialogue captions, audio, pace or the existing AI QA gate to increase throughput. Model QA still requires overall >=8.5/10, hook >=8/10, pacing/retention >=8/10 and zero critical defects; these are minimum release conditions.

When a selected episode/source **section** has a preprocessing error, identify its exact bounds and cause and **repair/reprocess that specific section before considering VO replacement or omission**. Reuse all valid caches, keep immutable WhisperX timings and full-episode word verification authoritative, validate the recovered footage/audio/captions against original source, and never claim unverified Groq timing is acceptable. After a good-faith bounded repair fails, use original, fact-checked voiceover over contextually correct visuals or omit only the irreparable local material if the full story and payoff remain strong. If the required whole-episode WhisperX baseline is missing, this is a broader prerequisite and cannot be waived by repairing just a scene. Do not misrepresent broad/stage-level preprocess calls as source-window retries. See the latest override in `docs/NEXT_SHORT_CREATION_SOP.md` and the new source95 run ledger.

## Recurring next-Short command

When the user says "create the next Short" or gives an equivalent recurring anime-Short production instruction, follow `docs/NEXT_SHORT_CREATION_SOP.md` as the canonical ordered operating procedure.

The default behavior is to execute the cycle autonomously using current
analytics, backlog, local sources, verified preprocessing state, multi-platform
public fandom research and the existing Content Platform capabilities. Do not
ask the user to choose the idea/episode/scene when the platform has enough
evidence to make that editorial decision.

Source readiness is not a creative blocker. If a needed episode is local,
advance its available free/local preprocessing through the platform directly. If
a needed source is missing or a paid/cloud GPU approval is required, send an
ACTION_REQUIRED request through the platform Telegram notification path so the
user does not need to monitor the chat.

Every blocker discovered during Content Platform work, small or large, must be
communicated through the Telegram notification path as soon as it is identified.
Use ACTION_REQUIRED/APPROVAL_REQUIRED when the user must act or approve and INFO
when the blocker is non-actionable but still important. Do not rely on active
chat monitoring. A code, renderer, model-access, media-access, caption, framing,
audio or other platform limitation that prevents the quality level ChatGPT
believes the Short should reach is itself a blocker and must be notified rather
than silently lowering the target.

All user-facing Telegram notifications must follow the canonical rich-notification
policy in `docs/PLATFORM_NOTIFICATIONS.md`. Event selection remains sparse, but
every notification that is actually sent must use a useful explicit title and a
properly structured body with the relevant source/job/result/progress/failure
context and next step or action required when applicable. Do not intentionally
collapse meaningful notifications back to the historical one-line/180-character
style now that the platform supports a 4000-visible-character message budget.
Treat notification content quality as part of the feature/task acceptance
criteria.

For caption validation, bounded phase checkpoints remain mandatory, but they
are not approval gates when the user has already authorized automatic
continuation. In that mode, checkpoint each phase, send a rich INFO notification,
and continue automatically. Stop for ACTION_REQUIRED/APPROVAL_REQUIRED only on a
real blocker/decision/approval need or a timeout-safety handoff.

After every numbered stage in `docs/NEXT_SHORT_CREATION_SOP.md`, checkpoint the
stage durably before advancing. Maintain a per-run ledger under
`docs/short-production-runs/` and update the specialized canonical documents
for ideas, caption verification, project state, creative rules and blockers as
applicable. End-of-cycle documentation does not replace this per-stage rule.


## Mandatory per-turn repository durability

This rule applies after **every meaningful Content Platform user/assistant
exchange**, not only when a task, chat or work session is ending.

Before sending the final response for a project turn, perform a durability
check. If the turn created, discovered, changed, validated, rejected or
reprioritized information that would be useful in a future chat, update the
appropriate canonical repository document **in that same turn before replying**.

Examples include:
- new source/file locations or reliable discovery methods;
- episode/source/workflow/media-job IDs or durable status changes;
- newly available episodes or artifacts;
- preprocessing/cache state;
- implementation decisions and validation results;
- important bugs, failures and lessons;
- user preferences or accepted process rules;
- creative ideas, rankings, evidence requirements or source needs;
- operational capabilities and commands;
- blockers, next steps or changed priorities.

Do not defer these updates until the end of the chat. Documentation is part of
completing the turn.

If the turn contains no new reusable project information, no documentation
commit is required, but the durability check is still mandatory.

Follow `docs/FUTURE_CHAT_HANDOFF.md` for routing information to the correct
canonical document. Never persist secrets, credentials or unverified guesses.

## GitHub source-of-truth rule

The connected GitHub repository and the active project branch are the source of
truth for Content Platform code.

- inspect the current GitHub branch before making code assumptions;
- make code/documentation changes directly in the repository;
- do not use ZIP-file handoffs for normal development work;
- only create/use a ZIP handoff if the user explicitly asks for one.

## GitHub Actions cost policy

Read `docs/GITHUB_ACTIONS_POLICY.md` before changing or running repository CI.

All GitHub-hosted Actions workflows are manual-only. They are optional remote
validation and are not part of runtime platform execution or the normal deploy
gate. Do not add automatic `push`, `pull_request`, `schedule` or other hosted
runner triggers, and do not manually dispatch a hosted workflow, without
explicit user approval. Normal development validation belongs to the local
updater/deployment gate.

## New-chat execution rule

After reading the canonical project context and relevant code, but before
starting substantive work, tell the user the concrete steps you plan to take.

The plan should be brief but explicit enough that the user can see:
- what you are going to inspect/use;
- what you are going to change or produce;
- what will be validated;
- whether any user input/access is required.

Then proceed unless the user changes the plan.

Do not begin a major implementation or creative cycle in a new chat without
first stating those steps.


## Capability-index maintenance rule

`docs/PLATFORM_CAPABILITIES.md` must stay synchronized with the real platform.

Whenever a control action, important endpoint, deployment/rebuild mechanism,
review tool, GPU control, artifact-access path, notification tool, publication
tool or other reusable operational capability is added, removed, renamed,
discovered or materially changed, update the capability index in the same work
session.

Do not consider an operational feature complete until future chats can discover
how to use it from that file.

Repository validation checks that all allowlisted control-agent actions and
media-worker HTTP routes are represented in the capability index.

## Mandatory YouTube-feedback loop for idea discovery

Every serious anime Short idea-discovery or idea-ranking cycle must use the
latest available real YouTube performance data before selecting what to make
next.

This is mandatory even when the creative session is primarily about fandom
research, a newly downloaded episode, cross-episode ideas, cross-anime ideas or
a new experimental format.

At minimum:
- check `youtube.analytics.status`;
- use the freshest persisted channel/video data and run
  `youtube.analytics.sync` when the available data is stale enough to warrant
  refresh;
- compare the strongest and weakest relevant published Shorts;
- inspect views/engaged views, average view duration, average percentage viewed,
  likes, comments, shares and subscriber conversion;
- inspect retention curves, traffic sources and reach/CTR when available and
  mature enough to interpret;
- distinguish delayed deep Analytics from near-real-time public statistics for
  newly published Shorts;
- explicitly translate the evidence into hypotheses for the next ideas, hooks,
  runtime, pacing, source-audio/narration mix, comment structure and format
  experiments.

Do not merely read the metrics. Discovery must attempt to improve on what the
channel has actually learned. Preserve important performance-driven learnings
and changed hypotheses in the repository so the next chat starts from the
latest evidence rather than restarting analysis.

Do not overfit a tiny sample or treat one successful/unsuccessful Short as a
universal rule.

## Mandatory idea-backlog checkpoint

`docs/SHORT_IDEA_BACKLOG.md` is the canonical durable record of meaningful
Short ideas.

Every serious discovery/ideation session must:
1. read it before generating new serious ideas;
2. update it whenever an idea reaches meaningful consideration;
3. record selected, deferred, rejected, experimental and source-blocked ideas;
4. preserve source/preprocessing requirements and the engagement hypothesis;
5. reconcile statuses before the session is considered complete.

Do not leave materially considered ideas only in chat history.

Repository validation requires the startup/continuity/creative-workflow docs to
reference this backlog.

## Mandatory platform-wide notification isolation

All user-facing notifications must use isolated notification delivery paths and
must not wait for unrelated processing work to finish.

This applies to:
- media-worker task notifications;
- GPU/GridShare lifecycle notifications;
- media-job/render lifecycle notifications;
- approval/action/info notifications;
- rendered-artifact notifications;
- storage/R2 warnings;
- publication/analytics notifications when added.

Required architecture:
- producers only enqueue/post a notification event; they must not perform
  blocking Telegram delivery inline with the main work;
- the media worker emits to the Spring outbox on dedicated notification threads;
- the control agent emits to the Spring outbox on dedicated notification
  threads and processes explicit notification control issues on a separate
  side-channel loop;
- Spring uses a lightweight dedicated notification poll scheduler plus a
  separate multi-thread notification delivery executor; each delivery worker
  claims one outbox row with SKIP LOCKED;
- the Spring API/control plane must be able to start independently of the media
  worker so media-worker unavailability cannot suppress notification/control
  availability;
- slow/failing Telegram delivery must not block unrelated notifications;
- notification failure must never fail the underlying media/GPU/business task.

The durable Spring outbox remains the central delivery authority.

The phone notification policy must also remain low-noise. Episode
preprocessing uses episode-level milestones rather than internal media calls:
QUEUED, first actual STARTED, CAPTION_VALIDATION waiting, terminal
COMPLETED/READY, and terminal FAILED. Do not emit phone notifications for
WhisperX transcript windows, cache checks, subtitle extraction, full-episode
WhisperX callback internals, visual/shot inspection, or review-artifact sampling.

When queueing many episodes at once, use `episode.preprocess-batch` so the
QUEUED transition is represented by one coalesced batch notification instead
of one phone message per episode. Individual later lifecycle milestones remain
per episode.


## Mandatory GPU audio auto-finalization

Paid GPU audio preprocessing must be self-cleaning.

A GPU WhisperX run is not considered complete merely because the remote process
exits. The control agent must automatically:

1. detect the real benchmark completion;
2. fetch transcript/summary/proxy artifacts back to durable local storage;
3. verify the fetched artifact bundle and write the local manifest;
4. stop the paid GPU automatically;
5. import the now-local artifacts into the normal local pipeline;
6. emit the terminal phone notification only after this lifecycle has completed.

The GPU stop is not optional for normal audio preprocessing. If artifact fetch
fails, retry it a bounded number of times; after those retries, stop the paid
GPU anyway and report the failure rather than leaving an idle billable worker.

The paid GPU lifetime must never depend on the local media worker being free.
Artifact fetch + GPU stop happen in the control agent. Local import may happen
after the GPU is already stopped.

GPU lifecycle notifications also must not depend on media-worker availability.
They are emitted by the control agent directly to the Spring notification
outbox. Observable `*-start` actions must not send a fake terminal
`COMPLETED` notification when the background process merely starts.

## Mandatory proxy-first anime GPU preprocessing

For cloud/GPU anime preprocessing, never upload the full-resolution source
episode merely to run WhisperX.

Required order:

1. create/reuse the analysis proxy **locally** first;
2. the proxy may reduce video resolution/bitrate, but it must preserve the
   selected English-dub audio bitstream with audio copy;
3. upload that small local proxy to the GPU;
4. run full-episode WhisperX on the proxy;
5. fetch/import the transcript and artifacts locally;
6. bind the imported transcript to the original episode's authoritative
   source/transcription fingerprints;
7. perform the mandatory full-episode transcript verification;
8. use the original full-resolution episode as rendering/visual authority.

Do not lossy-reencode the dubbed audio for the WhisperX proxy path. If the
selected audio cannot be copied safely into the proxy container, fail closed and
fix the proxy/container path rather than silently degrading transcription input.

## Dubbed-anime ASR provider rule

The persisted aligned preprocessing transcript is the provider-neutral
authoritative baseline for word indexes/order/timestamps.

Supported providers:
- `local_whisperx` — current timing-authoritative production baseline;
- `groq` — Groq Free `whisper-large-v3`, retained as a remote lexical ASR /
  benchmarking provider behind the same persistence contract, but **not**
  timing-authoritative until a separate alignment solution passes validation.

Do not assume every new transcript was produced by WhisperX. Read the persisted
`engine` / `modelName` and use the immutable aligned word rows from that
transcript. Caption corrections remain an overlay and must not shift those
baseline timestamps.

Groq is Free-Plan-only by explicit user decision. Never add billing, upgrade the
Groq account, silently switch to a paid STT provider, or use paid OpenAI
transcription without new explicit user approval. If the free quota is exhausted,
defer/fail safely.

Do not remove local WhisperX or its durable caches. The 2026-10-06 source-87
Groq tests found materially better lexical wording in many places but also
confirmed missing dialogue and severe timestamp outliers. Groq may remain
persisted for lexical comparison, but production caption verification must select
`WHISPER_X` timing until a later forced-alignment/timing solution is explicitly
validated.

## Mandatory anime episode preprocessing order

For anime episode preprocessing, preserve this exact persisted order:

`ANALYSIS_PROXY -> AUDIO_PREPROCESSING -> VIDEO_PREPROCESSING ->
CAPTION_VALIDATION -> EPISODE_INTELLIGENCE -> PREPROCESSING_COMPLETED`.

Caption validation is ChatGPT-owned. The persisted analysis proxy is the
audio/visual review artifact for this stage; the persisted aligned preprocessing
transcript remains authoritative for word timing/order and transcript identity,
regardless of whether its engine is local WhisperX or validated Groq. Validation must
happen only after analysis-proxy, audio and video preprocessing are complete.

When an episode reaches `WAITING_FOR_CAPTION_VALIDATION`, treat caption
validation as the immediate next operator/editorial task for that episode.
Other episodes may continue background preprocessing, but do not advance that
episode into Episode Intelligence, creative planning or rendering until the
full two-pass verification is READY.

Caption validation must prefer direct persisted-proxy audio when the active
ChatGPT connector actually delivers the MCP AudioContent to the model, not
ASR-to-ASR comparison. The persisted preprocessing transcript is the immutable
baseline for word timing and word indexes. Do not run `large-v3` or any other
local full-episode ASR model as a caption-validation pass. The 2026-10-06 tunnel
test proved the bridge emits valid AudioContent but the active ChatGPT connector
surfaced only the text descriptor. By explicit user decision, do not block or
keep re-engineering caption validation on that transport limitation. When direct
listening is unavailable, review every baseline word using the approved fallback:
full transcript/story context, online-available English CC/subtitles, canonical
names/terminology, proxy visual context and other trustworthy evidence. CC is
supporting evidence only because dub wording may differ. Apply corrections as
the immutable overlay, perform a second complete word-by-word contextual pass,
and leave unresolved wording AMBIGUOUS. Use `review.audio` for exact
English-dub listening ranges when the connector becomes model-consumable.
analysis proxy. There is no application-enforced 45-second ceiling on direct
audio delivery; choose smaller ranges when they improve lexical precision or
tool reliability, but do not treat 45 seconds as a hard transport rule. The
verification-context boundary must fail closed unless analysis proxy, audio
preprocessing and video preprocessing are all complete.

Caption validation is explicitly word-by-word and two-pass:
- every persisted aligned baseline word index must be reviewed using the
  approved evidence path, including words ultimately left unchanged;
- do not review only low-confidence or suspicious words;
- the verifier changes wording through the correction overlay, not baseline
  timing/index identity;
- perform a second complete pass over every word before submission;
- the submission must identify the exact proxy artifact, verification model,
  `reviewPassCount >= 2`, and explicitly enumerate every reviewed baseline
  word index in order;
- unresolved wording must remain AMBIGUOUS rather than being guessed;
- subtitles/CC may support names/terminology but must never override what is
  actually spoken in the English-dub proxy audio.

Do not reintroduce the older audio -> transcript verification -> video order,
and do not bypass the proxy-first stage.

## Mandatory whole-episode transcript verification

For English-dub anime production, the persisted preprocessing transcript's
aligned word timings/indexes are authoritative and embedded subtitle/closed-
caption wording is non-authoritative supporting evidence only.

Before normal editorial planning or rendering from an episode:
- fetch the complete full-episode aligned-transcript verification context;
- self-assess every aligned baseline word across the episode;
- correct misunderstood names, terms and dialogue wording while preserving
  baseline timing anchors;
- persist complete contiguous verification coverage;
- resolve or explicitly leave uncertain wording AMBIGUOUS;
- require a READY verification with zero unresolved ambiguous spans.

Existing/cached episodes are not grandfathered. If an older episode does not
yet have a READY full-episode verification, verify it once before its next new
production render.

Clip-only cleanup is forbidden as the production baseline. The verified
whole-episode transcript is reusable preprocessing state and must be reused by
all future Shorts from that episode.

Use the control actions documented in `docs/PLATFORM_CAPABILITIES.md`.
Do not begin normal anime rendering when the full-episode verification is
missing or not READY.

## Anime Short workflow

Do not jump directly from a candidate/episode to a render.

The required sequence is:

1. inspect the current codebase/capabilities;
2. find the strongest engagement idea;
3. lock script/storyline;
4. design exact scenes;
5. complete a production-quality pre-render review;
6. render and iterate only on concrete defects.

The Creative Director is allowed to use cross-episode, cross-season,
cross-anime or newly invented formats when they create a better Short.

If an input/tool/capability that could materially improve the result is not
available, ask the user for it instead of silently omitting the option.

Do not redo already validated foundations. Reuse cached/preprocessed artifacts
and existing platform functionality.




## Task-routed future-scope checkpoint

`docs/FUTURE_SCOPE.md` remains the canonical backlog for accepted/deferred
future work, but it is **not a universal startup or end-of-turn read**.

Read/update it when the current task creates, changes, activates, defers,
completes, rejects or materially depends on future scope. Agents may also
consult it when they suspect an implementation may already be planned/deferred.

Do not leave accepted future work only in chat history, but do not load the
entire future backlog for unrelated operational/caption/render work.

## Mandatory project continuity

Repository durability is part of the deliverable.

Every meaningful project change or discovery must be persisted in the
appropriate durable repository location before the work is considered complete.
This includes decisions, architecture, capabilities, validation results, failed
approaches/lessons, quality findings, operational changes, blockers,
experiments and changed next steps.

Prefer the **smallest focused canonical document or active ledger** that future
agents will naturally consult for that task. Do not append every update to
`docs/PROJECT_CONTEXT.md` merely because it exists; that file is now a
deep-history/reference document and may be updated when broader historical
context is genuinely useful.

Follow `docs/AGENT_BOOTSTRAP.md` for startup routing and
`docs/PROJECT_CONTINUITY.md` for the full durability contract.

Do not rely on chat memory as the only record of important project information.

## Local deployment access

Do not assume a scheduled host updater exists.

Before requesting a local Git/build/deploy update, check whether the manual
Content Platform update listener is running. If it is not running, ask the user
to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

The PowerShell update listener is user-managed. Do not stop it automatically at
the end of a work session. The user may keep it running across active work
periods and will usually close it manually. Only send
`control-agent.listener-stop` when the user explicitly asks you to stop it.


## Missing proxy/preprocessing permission rule

If an analysis proxy or prerequisite episode preprocessing artifact needed for
creative/editorial work is missing, surface that fact and ask the user for
permission before queueing/generating the missing proxy or preprocessing work.

After the user approves, use the existing persisted episode/preprocessing/proxy
workflow and reuse cached artifacts. Do not ask the user to manually upload the
whole episode merely because the proxy is absent when the platform can generate
what is needed.

Never enqueue preprocessing/proxy generation without the user's approval.


## Rendered Short access

Read `docs/RENDERED_SHORT_ACCESS.md` before changing the finished-Short
review bridge or remote artifact workflow.


## Platform notification rule

Read `docs/PLATFORM_NOTIFICATIONS.md` before adding or changing long-running
task execution.

Use the existing generalized notification outbox and Telegram provider.
Do not add a second per-feature notification mechanism.

Meaningful media/GPU work should surface STARTED and terminal
COMPLETED/FAILED state. Terminal notifications should include elapsed time.

If ChatGPT needs the user's attention or approval, use the existing
`notification.send` control action with INFO, APPROVAL_REQUIRED, or
ACTION_REQUIRED rather than relying on the user to keep the chat open.

When a private rendered Short becomes available in R2, use the existing
artifact-ready notification with the `Watch Short` button.


## R2 cost-safety rule

Read `docs/R2_COST_GUARD.md` before changing rendered-Short object storage.

This is a strict user requirement:
- local storage is authoritative for every file copied to R2;
- R2 is temporary access/cache storage only, never the only durable copy;
- rendered-Short R2 copies must be cleaned up within a maximum of 72 hours;
- the explicitly approved whole-analysis-proxy exception is independently
  capped at 96 hours;
- cleanup must verify the authoritative local file exists before deleting R2;
- expired remote artifacts become LOCAL_ONLY and may be explicitly re-uploaded
  when remote access is needed again;
- warn at 8,000,000,000 bytes;
- never permit Content Platform uploads to push the dedicated R2 bucket above
  9,000,000,000 bytes;
- keep rendered Short objects on R2 Standard storage;
- application configuration may lower but must never raise the 9 GB cap;
- Class A operations warn at 800,000 and hard-stop at 900,000 per UTC month;
- Class B operation capacity warns at 8,000,000 and hard-stops at 9,000,000
  per UTC month;
- configuration may lower but must never raise either operation hard cap;
- reserve R2 operation budget durably before every platform-initiated request;
- keep AWS SDK retries disabled for the guarded R2 client so one reservation
  maps to at most one platform-initiated HTTP attempt;
- reserve 100 Class B reads before issuing each raw private review URL;
- notify the user through Telegram when any warning threshold is reached or an
  R2 action is blocked;
- do not remove/bypass any storage or operation guard without explicit user
  approval.

## Mandatory phased caption-validation execution

ChatGPT full-episode caption validation must run in bounded, resumable phases rather than one unbounded chat operation. Each phase covers a deterministic contiguous WhisperX word-index/time range, reviews every word in that range against direct persisted-proxy audio, and durably records phase progress/evidence before it is complete. Never skip ranges. Honor the latest explicit continuation policy: auto-start a subsequent bounded phase only when the user has authorized automatic continuation; otherwise finish the durable current phase, notify, and await the next user request.

After each successfully persisted and quality-checked phase, send the user a readable phase notification through the generalized Telegram outbox with episode, pass, reviewed range, cumulative progress, corrections and exact next index. Send INFO and continue only under a valid automatic-continuation authorization; otherwise send ACTION_REQUIRED for a genuine handoff and stop until the user asks to continue. The current source95 session uses explicit bounded 'continue' handoffs. Both complete word-by-word passes may use multiple phases. Final READY submission is forbidden until all words have completed both passes, phase results reconcile to complete contiguous episode coverage, and no unresolved ambiguity remains. Resume interrupted validation from the last durable phase; do not restart completed phases.


## ChatGPT-owned direct-audio caption transcription

Routine caption review must not rerun Whisper `large-v3` or a redundant second **full-episode** ASR verifier as its second opinion. **Exception required by the newest user instruction:** real long omissions/misaligned source dialogue get one bounded, original-audio local CPU `dub-transcript-window` diagnostic in short overlapping windows, with manual contextual correction of any smaller remainder. Never use paid GPU. The persisted aligned preprocessing transcript remains the immutable
word-index/timing baseline.

For each validation range, prefer the selected English-dub audio from the exact
persisted analysis proxy when ChatGPT can consume it. Direct audio extraction has
no application-enforced maximum duration; range size remains an operational and
quality choice. If the active connector does not expose the returned AudioContent
to the model, use the approved contextual fallback rather than adding another
audio transport or rerunning Whisper.

Do not treat `review.audio-transcript`, `review.audio-transcript-full`, or any
second ASR transcript as a new lexical authority. Preserve existing review
endpoints/contracts for compatibility.


### Analysis-proxy R2 retention exception

By explicit user decision, whole persisted analysis proxies may be mirrored temporarily to private guarded R2 for ChatGPT review. Local proxy remains authoritative. Analysis-proxy remote TTL defaults to and is hard-capped at 96 hours (4 days), and an explicit delete operation may remove it earlier. This supersedes the generic 72-hour wording for analysis proxies only; rendered Shorts remain capped at 72 hours. Rehydrate expired/deleted proxy access from the existing local proxy and never rerun preprocessing solely to restore remote access.


## ChatGPT media bridge rule

Read `docs/CHATGPT_MEDIA_BRIDGE.md` before changing ChatGPT-facing media transport.

Do not equate an R2 signed URL, base64 string or metadata response with model-consumable media. Caption validation requires actual audio delivered to ChatGPT; rendered-Short QA requires actual video/audio delivery. The MCP bridge must never accept arbitrary filesystem paths. Its default tunnel-visible scope is ANALYSIS_PROXY only, which resolves only beneath the media worker's approved analysis-proxy root; broader artifact scopes require an explicit configuration decision. Preserve existing R2 TTL/cost guards and current endpoints additively.



## Current laptop hardware safety rule

Read `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md` before changing local anime
preprocessing concurrency, review extraction, render priority, Docker memory,
WhisperX model/batch size or worker count.

Current machine constraints are explicit:
- 8 GB host RAM;
- approximately 4 GB available to Docker;
- local `distil-large-v3` with batch size 1;
- prior real memory-exhaustion failures.

Until a controlled benchmark proves otherwise:
- run only one heavy media/ML operation at a time;
- do not overlap local WhisperX and creative rendering;
- do not launch a second concurrent ASR/model process or a new ASR service merely as a redundant caption-review opinion; sequential, bounded diagnostic **long-gap recovery** through the existing local media worker is explicitly permitted and required where real source dialogue was omitted, per the 2026-10-09 correction rule;
- treat lightweight review reads/audio delivery separately from heavy video
  decode/transcode/analysis;
- render should take heavy-lane priority over background preprocessing at safe
  persisted boundaries;
- do not increase Docker memory, WhisperX model size, batch size or heavy worker
  concurrency implicitly.

The documented review-service separation is potential architecture only. Do not
write implementation code until the user explicitly asks.



### Current-laptop benchmark-enforced concurrency boundary

The 2026-10-05 worst-case benchmark is authoritative for the current machine.

Observed:
- four minutes of sustained bounded review-audio extraction succeeded;
- 2-minute / max-sample frame review succeeded;
- 2-minute shot/face analysis succeeded but was slow/heavy;
- uncached distil-large-v3 inference succeeded;
- concurrent heavy proxy generation then hit explicit `Cannot allocate memory`.

Because source 101 also has independent media/proxy defects, do not assert strict
causality. Nevertheless fail closed on memory safety.

Until hardware changes and a new benchmark proves otherwise:
- only one heavy media/ML operation at a time;
- never overlap local WhisperX/Distil with proxy generation, creative render or
  another heavy FFmpeg operation;
- broad shot/face analysis is HEAVY_REVIEW;
- LIGHT_REVIEW may consist of metadata/transcript reads, bounded audio
  extraction and representative frame extraction;
- current-machine review concurrency target is 1;
- do not enable multiple parallel review workers.

The media bridge may eventually run on the host instead of Docker to preserve
Docker RAM, but do not move/remove it without explicit user approval.



### Idle-only preprocessing rule for current hardware

This supersedes the earlier overlap-oriented LIGHT_REVIEW rule.

On the current 8-GB / ~4-GB-Docker laptop:
- background anime preprocessing runs only while the media lane is idle;
- user-driven review/render/interactive media work has priority;
- when interactive media work arrives, stop claiming new preprocessing units,
  finish the current safe atomic unit, persist progress, and yield;
- yielding must not increment retry count or mark the workflow FAILED;
- resume background preprocessing from persisted stage/chunk after interactive
  work ends and the system is idle again;
- do not run local WhisperX/proxy generation/video preprocessing concurrently
  with user-driven review/render media work merely because a specific benchmark
  once succeeded.

Notifications, status reads, database reads and control-plane operations remain
independent unless they perform material media compute.

Do not claim the source-101 memory failure was caused by the stress benchmark;
similar memory/proxy problems existed before it.

### Review-audio phone-notification rule

Routine `REVIEW_ARTIFACT_AUDIO` tasks must be silent on Telegram/phone,
including audio fetched through the ChatGPT MCP bridge. They remain logged for
observability.

Caption-validation phase completion is a separate meaningful user milestone and
must still send its concise notification.

### Media-bridge container rule

The port-8092 `content-platform-media-bridge` is an MCP adapter, not a media
processor. It currently forwards narrow review requests to the media worker and
returns MCP media content.

Do not remove/move it merely to reduce containers. Final Docker-vs-host placement
must be decided as part of the approved media-bridge implementation design.


### Current temporary ChatGPT media handoff

Until MCP media delivery is fully connected and validated, do not block media
review on MCP.

Use the accepted phone-transfer workflow:
- local artifact remains authoritative;
- mirror rendered Shorts or explicitly approved analysis proxies to guarded
  private R2;
- provide a short-lived Telegram signed-link action;
- user downloads the actual MP4 on the phone;
- user uploads the MP4 directly into ChatGPT for full audio/video review.

Rendered Short action: existing `Watch Short`.
Analysis proxy action: desired `Download Proxy` (do not claim deployed until
validated).

Do not require third-party R2 mobile apps or expose bucket/API credentials on
the phone.

MCP remains future automation for removing the manual transfer step.



### Minimal phone-notification rule

Telegram is for actionable milestones, not observability.

Phone-worthy:
- caption validation ready;
- persisted caption-validation phase complete;
- final Short ready with Watch Short action;
- terminal Short/preprocessing failure;
- explicitly requested proxy ready with Download Proxy action;
- genuine approval/action request;
- paid GPU billable start and terminal stopped/failure state;
- R2 safety warning/block.

Keep queue/start/process/pause/retry/resume/chunk/window/review-artifact/internal storage/analytics/status details in logs/APIs.

Normal background preprocessing yield/resume and normal R2 TTL cleanup must be silent.

Rendered Shorts may remain in guarded R2 for roughly 2-3 days, never above 72 hours, and may later be re-uploaded from the authoritative local copy.


### GitHub Actions exception-only rule

Read `docs/GITHUB_ACTIONS_POLICY.md` before changing or running hosted CI.

GitHub Actions is not part of the normal Content Platform validation path.
The local deployment updater is authoritative.

Do not:
- restore automatic push/PR/schedule triggers;
- manually dispatch workflows for ordinary commits;
- run broad hosted validation merely for extra confidence;
- spend hosted-runner minutes when the local deployment gate already answers
  the validation question.

A hosted workflow may be used only when a concrete issue genuinely requires a
GitHub-hosted environment and the user explicitly approves that specific run.

Prefer zero GitHub Actions usage during normal development.



## Groq dubbed-anime ASR quality verdict — 2026-10-06

The earlier Groq-primary acceptance is **revoked**.

Source-87 evidence:
- fresh one-request Groq v2 benchmark: 306.339 seconds for 1435.039 seconds of
  audio, 2,603 persisted words;
- lexical handling improved many JJK names/terms;
- sequence-aligned timing had a dangerous outlier tail (p99 ~10.988s, observed
  maximum >57s);
- the one-request transcript omitted real dialogue around ~285-294s;
- a targeted Groq 240-300s diagnostic also failed to recover that dialogue,
  returning only sparse/noisy text;
- forced three-chunk full-episode attempts did not complete successfully.

Operational rule:
- `WHISPER_X` remains timing-authoritative for caption verification;
- Groq may be used as a Free lexical second opinion / experiment and its rows may
  remain persisted;
- do not let a newer Groq row replace an existing WhisperX timing baseline;
- if an episode has only Groq timing, production verification must fail closed
  until a validated alignment path exists;
- next engineering direction is Groq lexical ASR plus a lightweight forced
  alignment/timing layer, not another paid transcription service;
- Groq remains Free-Plan-only and paid STT must never be enabled automatically.
