# 2026-10-26 — Canonical Windows Foreground-Forest to Second Valley (r4)

## User request
Render the **latest cartoon forest forward-Z multilayer video** (historical ChatGPT-only `r3b` prototype) **on the owner's Windows local media worker using the existing GitHub-backed control agent**. The owner's Windows Player cannot read `/mnt/data`; sandbox renders are forbidden for this project. No sandbox MP4 may be created or offered.

## Existing state checked before implementation
- Active branch: `feature/engagement-bait-cross-episode-render`; top commit `33f6c886b782aa3386ae937e79817fb74cc62072` before this ledger.
- Proven Windows cartoon forest r1: `generated/videos/cartoon-forest-walk-multilevel-landscape-r1.mp4`; all eight original RGBA props + source SHA-pinned atlas already shipped by `media-worker/app/cartoon_forest_multilevel.py` with a source catalog and source registrations.
- Word camera r4/r5 and [owner canonical direction](../MULTILAYER_DEPTH_VIDEO_DIRECTION.md) demand a forward-Z flight through a complete first scene and a real mountain opening to a visibly distinct second world behind it, without horizontal side-scroll, re-centering, stop-at-waypoint, fading solid props, or end-of-film empty sky.
- **Latest LOCAL-only r3b** at `/mnt/data/generated_cartoon_forest_depth_r3b/cartoon-forest-depth-multilevel-z-r3b.mp4` used **4.0s/10fps 1280×720** with 21 independent two-scene props; actual sampled frames around 2s/3s showed giant flat hills obscuring figures and by 3.9 seconds the frame was bare grass/sky. This was NOT a Windows deliverable, NOT acceptable creative success, and must not be uploaded as the film.
- Past blocker lessons: guarded `control-agent.update` may be still running during polls; read `control-agent.update-status` until new SHA is deployed/healthy, then submit **one** idempotent fixed render action and independently check metadata + source frames.

## Windows r4 implementation contract
- Create `media-worker/app/cartoon_forest_depth_r4.py`, import verified original prop atlas, separate non-destructively named source cutouts; fixed no-custom-argument endpoint through FastAPI application and allowlisted GitHub control action.
- Render **directly on Windows** to immutable `generated/videos/cartoon-forest-forward-z-multilevel-depth-windows-r4.mp4`; 1280×720 16:9, 24fps, 10.0 seconds H264 silent. Keep all prior r1, local r2/r3/r3b and arrow tests intact.
- Scene 1 foreground trees, rocks, midground walking boy and bushes; coherent split hills arranged as near/far mountain valley **gate** with actual camera clearance around Z8–10; distinct Scene 2 trees/valley/idle character preloaded behind. Camera advances along +Z *continuously*, minor smooth steering in XY to open corridor, preserving sharp outlined RGBA solidity. Global Z must physically cross the gate inside the actual video before the end and leave sufficient time to establish Scene 2.
- QA include full 10s 24fps FFprobe, SHA, visual review of early/toward-gate/after-gate/late frames and explicit confirmation of distinct Scene 2, no large empty sky tail. Preserve receipt and scene JSON. If artistically imperfect, report limitation honestly.

## Execution receipt
**Not yet rendered at this stage.** Update this document with the verified Windows action issue and MP4 bytes/SHA once complete; never mark success from code/deployment alone.
