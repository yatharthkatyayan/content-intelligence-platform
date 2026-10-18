# Stickman six-second articulated zombie chase — motion-first experimental V1

**Date:** 2026-10-18. **Work:** Standalone original stickman experiment, separate from anime recaps/Highlights and previously unaccepted art asset pack. **User instruction:** “for this experiment, we will not create asset pack for now, i want to see the video with animation as soon as possible then we will decide based on the output what to do.” Optimize for actual video and continuous movement, do not block on artwork baseline signoff. This supersedes the earlier proposal to build/approve multiple reusable character sheets *for this single bounded experiment*, not the wider future art-rig standard.

## True first output — chat-local preview already rendered and visually reviewed

A 6.000-second original image-by-code clip exists in the **ChatGPT container** at \`/mnt/data/stickman-zombie-chase-motion-test-v1.mp4\`. Its final verified physical state was: H.264 1080x1920 24fps, AAC synthetic SFX, 1,443,352 bytes, SHA256 \`0d50a1cb3c180fbf4acc010b046de3ba7b5e08a64283d0c84c21a2eecc775245\`. Two generated artwork frames at 0.6 and 4.1 seconds were actually inspected. Initial head-neck disconnect and long text overflow were corrected before last render. Character poses update every frame, while backgrounds parallax and dust/footstep effects progress. The hero keeps the same eyes, silhouette, scarf and shirt; three pursuers are differentiated by size/garments/scars. This is a **nonfinal, deliberately simple-art motion benchmark**, not a production Short.

**Delivery truth:** That MP4 is in ChatGPT's tool container ONLY; despite its downloadable chat link, it has **not** been copied into or verified at the owner's Windows \`generated/videos/\`. Do not claim a Windows copy or user access until independent local media worker SHA/metadata confirms it. The screenshot contact sheet is also chat-local. No GitHub source for this exact 1,443,352-byte preview was claimed; the original full standalone renderer remains in this chat as a downloadable \`stickman_motion_poc.py\`.

## Windows local worker implementation — separate independently rendered variant, do not confuse files

This scoped GitHub branch adds a **second implementation** for the user's actual Windows host, reusing existing \`media-worker/app/stickman_comic_v4.py::rig\` to avoid extending the art pipeline. The host file is not byte-identical to the chat preview. It must be judged on **its own** visual results:

- \`media-worker/app/stickman_motion_benchmark.py\`: fixed deterministic 6s/24fps scene and local foley, three recurrent zombies and a sprinting hero; variable body joint poses are drawn every frame. Raster CPU drawing at 540x960, Lanczos to 1080x1920 H.264/AAC. No TTS, downloaded footage, license-sensitive assets, paid GPU, storyboard builder, prompt-to-image step or arbitrary user script.
- \`media-worker/app/test_stickman_motion_benchmark.py\`: deterministic frame variance / six-second audio / timing bounds tests.
- \`media-worker/app/main.py\`: \`POST /api/v1/media/stickman-motion-test-v1/render\`, **no parameters**.
- \`control-agent/app.py\`: exactly allowlisted \`media.stickman-motion-test-v1.render\`, mutating/idempotency key, accepts \`args={}\` only.
- Target host-relative file: \`generated/videos/stickman-zombie-chase-local-motion-v1.mp4\`. **Immutable output**, never overwrite existing outputs or accepted V0–V4 prototypes.
- Return mandatory local probe 1080x1920/24fps/6s H.264/AAC with file size/sha256; follow it with read-only \`review.metadata\` on the exact file. Rendering successfully is not equivalent to full continuous AV watch or quality acceptance.
- Safety: separate fixed experiment; no video publication, YouTube writes, source86/119 queue, paid GPU or cross-content stage modifications.

## Phase ownership and evidence

**Owner:** Independent Stickman P06 motion-preview test; prior static/hero-art gate continues separately, still unaccepted. **Current attempt:** loop 1. No new multi-character art pack. **Actual readset:** inspected latest branches and commits, root \`AGENTS.md\`, \`docs/AGENTS.md\`, \`docs/AGENT_BOOTSTRAP.md\`, \`docs/PHASE_RULES/INDEX.md\`, \`docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md\`, \`docs/PHASE_RULES/06_RENDER_FINISH_QA.md\`, \`docs/PHASE_RULES/OPERATIONS_AND_CONTROL_SAFETY.md\`, \`docs/STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md\`, \`docs/STICKMAN_REUSABLE_ASSET_SYSTEM.md\`, earlier RUN still and neutral hero pose ledgers, current renderer/control route/API mapping, GitHub Actions policy, user-accessible video delivery requirements. Current source base: \`feature/engagement-bait-cross-episode-render\` at \`a99b227ccb8f\`, modified on isolated \`experiment/stickman-six-second-motion-worker-v1-20261018\`.

**Read-only listener evidence:** [Control issue #4980](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4980) returned \`control-agent.listener-status\` HTTP200 \`LISTENING\`; this checks availability, **not deployment**.

### Acceptance before calling Windows delivery

1. GitHub branch tests, local updater healthy and explicitly reports deployed exact code SHA. If local updater/pinned-ref deployment can't reach the branch, document blocker; don't claim deployed.
2. No active creative render overwritten or interrupted; use existing serialized worker flow.
3. Call once the fixed \`media.stickman-motion-test-v1.render\` control action, provide unique idempotencyKey. Confirm real HTTP200 and local file hash.
4. Independent read-only \`review.metadata\` matches whole SHA / size / fps / resolution / audio/duration for **same basename**.
5. Review actual frames from host output; qualify head attachment, stable identity, articulated limb motion and text bounds. Only then give real verified Windows relative path for user review.

**Current result:** Chat-local demo rendered and visually spot-QA checked; Windows deployment/render **not yet verified when this note was created**. Keep open until independent evidence. The artistic motion score is not yet established by full playback; no publisher approval.


## 2026-10-18 VERIFIED Windows deployment, actual motion video and independent QA

**Status:** Windows local deploy and actual generated-video technical delivery PASS. User visual/motion acceptance OPEN; audio mastering BELOW production target. This is a six-second motion-only experiment, not an approved production Short.

- Source PR [#4981](https://github.com/yatharthkatyayan/content-intelligence-platform/pull/4981) merged SHA fb342db0af896867b5084c4a0f307bf504b71d0a into active branch, no anime source/YouTube changes.
- Windows guarded deployment [request #4982](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4982), independently [verified #4987](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4987): deployed exact SHA fb342db0af896867b5084c4a0f307bf504b71d0a, updater IDLE; Spring 185/185 tests PASS, media/control/Node renderer checks and healthy platform/media-worker/sidecar. No paid GPU.
- Fixed worker [actual render #4988](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4988) HTTP200 RENDERED, host-relative generated/videos/stickman-zombie-chase-local-motion-v1.mp4. H.264 / AAC synthetic local Foley; duration 6.0sec, 1080x1920, 24fps, 1,230,762 bytes, full SHA256 6a7ebb81d7d5c0f54b0283bb7a17c3e26dd5b2ad55c4c37a510f682b8e174fe7. TTS false; artworkApproved false, productionReady false. The Windows variant is separately rendered from the old V4 joint-code and is NOT the chat-local preview's binary; never interchange file hashes or art review.
- On-disk independent [review.metadata #4989](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4989) HTTP200, exact whole SHA/bytes verified for GENERATED_VIDEO basename, 1080x1920 24/1, video/audio both start0.0 and duration6.0.
- Physical host sampled visual reviews: [0.479s #4991](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4991) shows panicked original stickman hero, run arms/legs, three zombie pursuers and bounded RUN! comic title; [3.146s #4990](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4990) alternate joints and bounded THEY ARE GETTING CLOSER! caption; [5.467s #4992](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4992) blink and pose change plus end label. Across shots hero geometry/expression style remain consistent. Real continuous playback/user judgment still pending. Zombies overlap heavily and hero foot sometimes approaches/crosses left frame edge; simple art is intentionally not finished quality.
- Measured original [audio loudness #4993](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4993) integrated -33.59 LUFS (very quiet), LRA1.7 LU, true peak -16.59 dBTP; NOT accepted as publication sound. This does not invalidate a deliberately unapproved motion prototype; it must be fixed before any actual production baseline.
- User-accessible path is the relative configured Windows Compose project generated/videos/stickman-zombie-chase-local-motion-v1.mp4; exact absolute C:/D: host location was not observed and must not be invented.
- Motion review gate remains OPEN for the user to view on their computer. Do not generate a new asset pack or automatically overwrite/redo other videos. After feedback, consider better zombie spacing and gait smoothness, remaining without paid models or GPU.

**Integrity:** Chat-local original /mnt/data/stickman-zombie-chase-motion-test-v1.mp4 was independently 1,443,352 bytes, SHA256 0d50a1cb3c180fbf4acc010b046de3ba7b5e08a64283d0c84c21a2eecc775245; distinct from Windows file. No user-supplied animation video or image models were used in either.
