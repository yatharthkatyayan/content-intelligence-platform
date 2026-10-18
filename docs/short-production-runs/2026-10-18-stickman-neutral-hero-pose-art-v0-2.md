## 2026-10-18 first reusable hero actual SVG pose experiment (P06, still frames only)

**User task:** Continue from accepted reusable art architecture and produce images from independently movable art parts. This is the first attempt to test illustration quality of true layer-based construction; the earlier exact image trace remains immutable and stronger visual reference. No full video/Kokoro or anime changes.

**Code branch:** `feature/stickman-hero-articulated-pose-sheets-20261018`, based on latest active content platform `1c778921daab170431d7a4edf1258f1f67d0d9a1` after prior source86/source119 recap mock-signature tests were fixed by their owner. This work touches no recap or anime source files.

**Material work:** SVG source art parts written at `stickman-renderer/art/characters/neutral-hero/v0_2/layers/{part}.svg` with 16 independent head/eyes/mouth/torso/upper and lower limbs/hands/feet source files, plus expression variants. `stickman-renderer/library/manifest-v1.json` registers this as `character.neutral-stick-hero@0.2.0`, state `draft`, `poseRigComplete:false` with links to each editable art source and a joint topology. The approved original traced `reference.run-zombie-comic@1.0.0` remains `reference_only`, not erased or repackaged as a rig.

**Separate SVG compositor:** `stickman-renderer/library/hero-preview.mjs` contains original ink-layer segmentation, pose-specific joint coordinates, reused hero construction and four fixed SVG scene variants. `stickman-renderer/render-hero-art.mjs` creates immutable PNGs using free `@resvg/resvg-js`. `stickman-renderer/server.mjs` exposes only no-input fixed render/read-only QA and `media-worker/app/stickman_pose_proxy.py` rechecks every expected filename, size, SHA and draft state. `media-worker/app/main.py` and `control-agent/app.py` expose bounded no-options routes/actions; tests added in renderer, worker, control agent.

**Exact local Windows output names (PENDING deploy/live test, DO NOT CLAIM CREATED):**
- `generated/images/stickman-neutral-hero-run-zombie-v0-2.png` 1080×1920
- `generated/images/stickman-neutral-hero-throw-v0-2.png` 1080×1920
- `generated/images/stickman-neutral-hero-missed-bus-v0-2.png` 1920×1080
- `generated/images/stickman-neutral-hero-pose-sheet-v0-2.png` 1080×1920

This is a deliberately **DRAFT_REVIEW_ONLY** art test. The bus and zombie scenes use the same neutral hero independent of genre and video orientation, but zombie stand-ins in the first review scene are TEMPORARY and must not be labeled approved zombie art/rigs. Approval requires user evaluating actual full-size PNGs alongside original approved RUN image. All art parts must remain re-editable and reusable, not flatten into frames for animation.

**Must verify:** independent GitHub and/or guarded Windows Node tests; updater latest SHA and health; fixed control `media.stickman-hero-art.render`, read-only `media.stickman-hero-art.inspect` and `media.stickman-hero-art.preview-{run,throw,bus,sheet}`; exact hash/geometry, visible art, whether movement-capable part boundaries/face composition are convincing. If weak, revise ART rather than declare video-ready. No background task promise.

**Phase status:** CODE STAGED; deploy and image review PENDING.
