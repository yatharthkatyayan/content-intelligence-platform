# Stickman RUN! reference → local SVG/Remotion static benchmark

**Date:** 2026-10-18 · **Work owner:** current stickman-design chat; distinct from all anime/recap owners.
**Active phase:** P06 original-art still quality gate, current work is static frames only; do NOT rerender another animation or overwrite V3/V4.
**Base:** active latest `feature/engagement-bait-cross-episode-render` at `9b37762815cd4c295b46a77a5fd08220a1952172`.
**User-authorized implementation:** Direct connected GitHub editing AND existing GitHub issue → local media-worker control. Earlier claim "repo editing unavailable" was incorrect and explicitly corrected to user in the same chat.

## Decisions carried forward

- Approved reference: ChatGPT-generated tall white-background zombie-chase **RUN!** still featuring a giant panicked wide-eyed black stickman hero in the left foreground, three individually discernible creepy/tattered zombies chasing behind, bold comic sound word RUN!, motion streaks, soft gray ground shadows, subtle red/olive details and strong negative space.
- Reject V1/V2 dark neon zombie style and V3/V4 procedural primitive-line look as **not meeting the user’s illustrated-art quality**. Codec/loudness validations do not establish visual acceptance. V4 technically rendered previously but does not become art baseline by being technically valid.
- **First make ONE real local static 1080×1920 PNG** via Windows Docker bind-mounted generated/images. Side-by-side compare to user-approved image; only once visual quality is accepted proceed to articulated animation of the **same reusable character artwork**. No replacement short/video/Kokoro/publishing in this gate.
- Strongest free engineering candidate: **Remotion + SVG scene/asset system** on a separate Node-based local renderer. Remotion's free license applies to individuals and eligible organizations ≤3 people; do not assume licensing eligibility if entity exceeds threshold. For static frames avoid Chrome/large render deps by using open-source MIT `@resvg/resvg-js`; expose same SVG assets through Remotion's `Still` for later Chrome-based animation. Node sidecar can share `generated/images` host mount. No paid GPU/API.
- Alternative free tools evaluated: Inkscape vector tracing (manual pose tooling), OpenToonz/Synfig manual 2D rigs; pure local diffusion/ComfyUI image generation requires GPUs and has consistent-character challenges; do not launch paid instances or infer commercial rights for random downloaded checkpoints.

## Benchmark scope and proof

This is a test of **art-asset fidelity and local SVG rasterization**, not autonomous generation of fresh characters from a prompt. If vector tracing the approved reference is used, it is an **asset-extraction technique**; it does not yet prove a rigged walk/run/pose animation. That limitation must be explicit rather than claiming photo-level still fidelity implies animation readiness.

Engineering deliverables:
- `stickman-renderer/` isolated Node sidecar: static SVG artwork, Remotion composition, safe fixed POST endpoint; output immutable `generated/images/stickman-run-reference-svg-benchmark-v1.png`, 1080×1920 PNG.
- Media worker narrow POST `/api/v1/media/stickman-run-reference/render` proxies only to the sidecar (no input paths, script, URLs, network image fetch, YouTube write, anime preprocessing).
- Control-agent fixed no-args action `media.stickman-run-reference.render`; idempotencyKey required. Check current render queue before deployment.
- Rendering and control tests; verify actual deployed SHA, local control HTTP200, independent local PNG dimensions, exact byte size, SHA256, and *actual decoded reference-vs-output* visual inspection, not simply a valid PNG header. Existing review.metadata supports videos; for PNG implement a separate narrow read-only verify route if necessary.
- Avoid creating a local PNG by simply copying the original raster into the worker and claiming the compositor generated the art; artwork must be in actual SVG path asset form.

**Phase status:** user authorization and design confirmed, code/deployment/actual PNG proof pending. Keep this document updated after each material outcome (success/failure, exact artifacts, score, issue references, branch/commit).

## 2026-10-18 implementation checkpoint (pre-deployment)

- **Art-source fidelity experiment:** freely traced actual user-approved `run_from_the_zombie_horde.png` at 520px base width into multi-color SVG path contours. Locally decoded with CairoSVG. Structural similarity against resized original **0.905 SSIM**, PSNR ~19.2 dB. This is a reference-tracing test, not original autonomous character design. By comparison an independent hand-authored simple SVG representation reached ~0.748 SSIM; prioritize approved trace for the first user-requested same-image local preview.
- **Art asset provenance:** `stickman-renderer/art/run-approved.svg.zlib.b64` stores compressed **text-based vector path data** derived from approved illustration, not a baked-in PNG. `scripts/materialize-art.mjs` reconstructs editable SVG under `public/run-approved.svg`.
- **Separate service:** `stickman-renderer/` Node 22 Docker sidecar, Remotion React `Still` composition, deterministic zero-Chrome static `@resvg/resvg-js`, bounded HTTP service and read-only thumbnail metadata.
- **Media integration:** Compose sidecar (no host port), worker fixed route in `media-worker/app/main.py`, bounded urllib proxy `media-worker/app/stickman_static_proxy.py`, new control-agent `media.stickman-run-reference.render` and read-only inspect/preview commands, targeted Python control and worker tests, Node still-render tests.
- **Local runtime build/PNG visual verification:** PENDING. Sandbox-side tracing comparison only, not accepted user delivery.
- **Scope truth:** successful static reference tracing is an artist-derived asset baseline. Reusable high-quality rig/segmentation/animation and new-prompt drawing remain separate future engineering steps requiring validation and the user's visual approval.
