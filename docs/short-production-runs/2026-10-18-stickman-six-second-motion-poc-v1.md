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
