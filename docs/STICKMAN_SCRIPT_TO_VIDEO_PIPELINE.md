> **2026-10-18 LATEST ACTUAL LOCAL STATIC FRAME RESULT — VERIFIED, VIEWER APPROVAL PENDING:** User-authorized separate Remotion/SVG static-art renderer was merged/deployed at `c7f00ce92e76de30e46d3ce0bbe605c1f40fffc3`. Windows-host `generated/images/stickman-run-reference-svg-benchmark-v1.png` was created through no-input `media.stickman-run-reference.render` HTTP200 [#4826](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4826) and independently verified [#4828](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4828): **1080x1920**, **101220 bytes**, SHA256 `4b0207e3d772e308129d0e573ca211dcb8e10bf83ca68e9238228fe8873e1a70`. Actual local read-only visual sample [#4829](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4829) shows white background, large frightened black stickman, three drawn zombies and `RUN!` with strong expressive artwork. Provisional sampled-static-art score **8.0/10**; user sign-off pending. **This art is a path-based VECTOR TRACE OF THE USER-APPROVED REFERENCE**, not a generative prompt-to-art model, and not a segmented/rigged actor: `poseRigComplete=false`. Do not call full stickman animation solved. **Next gate only after user approves PNG:** preserve same art quality while separating hero/zombie path groups, reusable poses/expressions, and then validate true joint/mouth/motion in Remotion; no static-slider shortcut. Full evidence [P06 still ledger](short-production-runs/2026-10-18-stickman-run-svg-remotion-static-benchmark.md). No anime or YouTube changes.

# Stickman script-to-video pipeline — future scope and V0 proof of concept

> **2026-10-18 IMPLEMENTATION IN PROGRESS — Remotion + approved SVG reference:** User explicitly confirmed that ChatGPT can and should continue direct connected GitHub and Windows media-worker control. The previous response incorrectly claimed tools were unavailable; this was corrected before implementation. New separate free Node/Remotion art renderer `stickman-renderer/` uses the **approved "RUN!" illustrated image converted into actual SVG contour-path artwork** (deterministic free OpenCV vectorization, no bitmap embed); static CPU raster is via `@resvg/resvg-js` (MPL-2.0), with the same artwork exposed as a Remotion `Still` composition for future motion work. Expected 1080×1920 output `generated/images/stickman-run-reference-svg-benchmark-v1.png`; no cloud model inference, paid GPU, new anime code or YouTube upload. *Vector tracing a reference is NOT proof of a reusable actor rig or automated generative artwork*. Only static still gate is in scope, see [current run](short-production-runs/2026-10-18-stickman-run-svg-remotion-static-benchmark.md). **CODE STAGED; local deployment, inspectable PNG and reference-quality score NOT YET VERIFIED.**


> **2026-10-18 LATEST USER-APPROVED NEXT TASK — STATIC IMAGE FIRST (OVERRIDES FURTHER FULL-VIDEO ITERATION):** User approved an expressive white-background black-stickman **“RUN!” zombie chase** image made via ChatGPT image generation, and then explicitly requested reproducing **the same visual quality using the LOCAL media worker**, with any genuinely free suitable tools. The last assistant response generated another image inside ChatGPT instead of invoking the Windows media worker. **This request remains UNFULFILLED.** Next owner action: use that approved reference image as an explicit benchmark, select/evaluate a free local image rendering route (existing Pillow/SVG character renderer, open-source vector/rig tools or legitimate locally runnable image models, based on licensing/compute), produce **ONE 1080×1920 static PNG** with recognizably matching hero/zombie silhouettes, eyes/mouth, poses, stroke character, ragged clothing, composition and “RUN!” text; deliver via a **verified Windows-host-mounted** media-worker output path; inspect/score against the reference side by side. **Do not render another video, run Kokoro, or declare the animation engine accepted until the still-image style gate passes.** A ChatGPT-generated image in this conversation is a **style reference, not proof of local production**. No new V5 video authorized here. The anime production lane is unchanged. Canonical next-step checkpoint: [short-production-runs/2026-10-18-stickman-whiteboard-expressive-v4.md](short-production-runs/2026-10-18-stickman-whiteboard-expressive-v4.md).


> **LATEST WHITEBOARD ART QUALITY GATE (2026-10-18):** V3 `generated/videos/stickman-zombie-whiteboard-comic-action-v3.mp4` independently encoded and mastered successfully (29.708s, Kokoro, -15.66 LUFS), but QA frames confirmed that its small thin figures STILL resembled a simple animated presentation, **not the user-approved hand-drawn black-stickman comic style**. V3 = TECHNICAL PASS, **VIEWER STYLE FAIL**, not accepted. Source notes [V3 ledger](short-production-runs/2026-10-18-stickman-whiteboard-comic-action-v3.md). Current active P06 loop2 [V4 expressive repair](short-production-runs/2026-10-18-stickman-whiteboard-expressive-v4.md) enlarges heads/faces, substantial stroke/hand/feet design, clearly ragged zombies, bolder action framing. The audio/animation code was preserved rather than reimplementing the anime workflow. V4 status: code/tests staged, runtime validation pending. **Do not mark a rig as high quality solely because joints move.**


> **LATEST USER DIRECTIVE 2026-10-18:** Prior verified night/cyan zombie V1 and mastered V2 are **REJECTED for visual quality**, independent of technical QA. White/warm-white backgrounds, thick **BLACK** expressive stick figures, comic faces, simple props, and short punchy text are the locked visual identity. Four illustrated phone/chase/fence/watch frames in current conversation are style references only, NOT final animation sprites. User explicitly refuses pan-and-zoom/static-slideshow stand-ins. New V3 storyboard and engineered rigged-motion trial: [short-production-runs/2026-10-18-stickman-whiteboard-comic-action-v3.md](short-production-runs/2026-10-18-stickman-whiteboard-comic-action-v3.md). Code staged, render and quality verification PENDING. Preserve every previous MP4 as history, but do NOT describe V1/V2 as accepted quality.


> **2026-10-18 REAL STICKMAN KOKORO ZOMBIE PREVIEW:** Nine-scene 31.24s vertical zombie phone-escape animation **rendered on Windows** through local worker with Kokoro voice am_michael; independent SHA and audio/video probe verified (#4703/#4704). The attached old stickman V0 was reviewed first and scored 5.8/10; new V1 demonstrably contains a moving 2D city/zombie pursuit. **One block:** original soundtrack only -27.91 LUFS (#4705). The shared existing audio-only two-pass mastering was successfully previewed to -16.81 LUFS (#4708) without video re-encode; bounded immutable V2 audio-master export **COMPLETED AND INDEPENDENTLY VERIFIED**: deployed SHA `82a0a97d3b2e77afbd0c41a5a1dc9217b4c746be`, local worker #4718 and read-only independent metadata #4719/loudness #4720, output `generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4`, 31.30s, 1080×1920 24fps, size 4,276,888 bytes and SHA256 `ddc58b2249e335430c657a5fde25b7e388499fd5fef40558c9a087653d859742`, -16.81 LUFS / -4.89 dBTP. User review pending; no YouTube publication approval inferred. See [zombie run ledger](short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md). No claim of generic script-to-Short or long-form readiness.


> **2026-10-18 NEXT VIEWER EXPERIMENT:** User uploaded and requested critical review of the existing local Windows stickman V0 before any modifications. The 30.075s V0 was inspected at 12 sampled timestamps across all six beats; viewer score **5.8/10**, particularly weak character movement (~4/10) and template-slide feeling. New explicitly authorized independent cinematic stickman zombie survival prototype uses the locked nine-beat script, real Kokoro, running/climbing and purposeful prop animation. Run ledger: [short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md](short-production-runs/2026-10-18-stickman-zombie-kokoro-cinematic-v1.md). This remains an experimental vertical Short; integrated Shorts/long-form automation is still FUTURE SCOPE until separately implemented and tested.


## 2026-10-18 VERIFIED WINDOWS MEDIA-WORKER DELIVERY — SUCCESS (newest operational truth)

**User requirement:** ChatGPT sandbox links are not usable as end-user video delivery. Actual persistent target is the Windows host path mapped to the Docker `MEDIA_ROOT/videos` volume through `CONTENT_PLATFORM_GENERATED_HOST_PATH` (default `./generated/videos` relative to the local Compose project). Future deliverables MUST use and verify the host-backed video, not internal sandbox bytes.

**Deployed code:** `3d4738b925c4a82ee4dd16c0074dfc6036b91a2b`; confirmed by direct `control-agent.update-status` [#4688](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4688). Local updater ran 185 Spring tests PASS plus control/media-worker/bridge validation and verified container replacement. Local anime `media.jobs(status=PROCESSING)` returned empty before deployment [#4680](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4680).

**Actual local media worker render:** [#4689](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4689) `media.stickman-v0.render` HTTP200 `status=RENDERED`:
- **Exact host-mapped relative file:** `generated/videos/stickman-two-minute-rule-vertical-worker-v1.mp4`
- 1080×1920, 24 fps, approximately 30.075011 sec, 1,244,832 bytes
- **Full SHA-256:** `0ab4bb70533b929da8bf92dd0036bce7f0647f6ff1e7c269aec2d4ee7621a2e2`
- Re-rendered from the same six-scene original storyboard on the Windows local worker, **NOT byte-for-byte transferred from the earlier sandbox V0**. User should review this local V1 preview.

**Independent post-render worker metadata:** [#4690](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4690) `review.metadata` HTTP200, `artifactType=GENERATED_VIDEO`, same basename and **identical fullSha256 and 1,244,832-byte file**; `width=1080`, `height=1920`, `frameRate=24/1`, `audioPresent=true`, video duration30.041667s, audio duration30.075011s. This independently verifies the mounted media-worker artifact's existence and codec-level timing. The absolute Windows host root is configurable and not exposed by this read-only endpoint, so do not invent `C:\\...`/`D:\\...` paths.

**Scope and quality:** Experimental 30-sec stickman preview and reliable local delivery **DONE**; human viewer review, realistic voice (existing prototype intentionally uses eSpeak instead of Kokoro), general script-driven production, persistent jobs, and long-form still **future scope**. No YouTube write, paid GPU or anime pipeline modification. Historical paragraphs below reporting “local delivery pending” describe the pre-deployment state and are superseded by this verified result.


**Decision date:** 2026-10-18
**Owner/content lane:** New `STICKMAN` original animation lane; not an anime episode, Highlight, or recap.
**Current status:** Future-scope architecture APPROVED; standalone vertical V0 experiment authorized; **integrated production pipeline NOT STARTED**.
**Source of truth:** latest feature branch `feature/engagement-bait-cross-episode-render` at `a18a925633f7b1e18127b32d1b980bed023befc3` when this note was opened. Work isolated on `feature/stickman-script-to-video-poc-20261018`.
**Scope / non-interference:** No modifications to currently accepted anime episode processing, existing queued media jobs, source119 recaps/highlights, YouTube uploads, GPU usage, or production contracts in this experiment.

## User intent
Add a second **automatable script-to-video production lane** alongside the working anime pipeline. Begin with simple 2-D white-background stick figures and text/props; support **9:16 Shorts** and, after V0, **16:9 long-form** videos using the same reusable scene vocabulary. Learn from real output and later real channel analytics before investing in cinematic animation.

## Target architecture, future implementation (NOT existing behavior)

`topic/script -> story strategy -> original narration script -> semantic scene/beat storyboard -> typed stickman scene instructions -> deterministic animation renderer -> narration TTS -> phrase-synced captions -> music/SFX -> MP4 QA -> manual YouTube review/publication`

- **AI owns editorial choices:** audience, hook, scene concepts, stickman character gestures, beats, narrative payoff, pacing and script.
- **Application owns invariants:** bounded scene schema, duration and voiceover/caption matching, deterministic path/motion validation, scene order, retries/state, rendering and QA.
- **Shared components to reuse:** existing Spring Boot scheduling/job orchestration, media worker FFmpeg capabilities, Kokoro TTS, captions, audio mixing, storage/artifact manifests, admin observability and manual publishing approvals. Investigate reuse against actual deployed code before implementation; do not claim a functioning adapter.
- **New components:** visual Storyboard/StickmanScene data model; character rig, expression/pose/gesture primitives, reusable props/backgrounds, scene transitions, rendering transport, static copyright/licensing checks and long-form chapter sequencing.
- **Renderer research shortlist:** `nispa/stickman-video` (Remotion skill; evaluate code quality, MIT licensing, real standalone API limitations) and Remotion itself (confirm license eligibility). Compare with deterministic Python/SVG/FFmpeg before committing to a Node sidecar. MoneyPrinterTurbo is useful for ideas about automated topic-to-media assembly but **not a native stickman animator**.
- **Compute/cost:** default all-local CPU; no paid GPU/API purchases, no expensive AI-generated footage. Free/local TTS only unless separately authorized.
- **Formats:** Shorts 1080×1920, 30–90s initially; long-form 1920×1080, first target 4–8 min. Same plan semantics, separate aspect-ratio composition and chapter-aware long-form pacing.
- **Visual V1:** flat/off-white canvas, simple black stickman line art, limited accent colors, facial expressions, pose changes, movement, everyday props, restrained kinetic type; avoid complex rigs, full image generation and busy background compositions initially.
- **Content/testing:** start with original public-domain/common-concept psychology/productivity micro-explainer, e.g. *Two-Minute Rule*; verify script originality and use an editorially useful story with a clear hook and payoff.

## V0 experiment (authorized NOW)

Make **one actual vertical 9:16 MP4**, 24/30fps, containing at least:
- A coherent original 20–45s script with hook, explanation, demonstration and payoff.
- 4+ visibly different scripted/animated character scenes and meaningful prop changes.
- Readable mobile-safe on-screen text/caption phrases.
- Voiceover and music/SFX when local offline tooling allows; plainly identify low-quality fallback narration rather than treating it as production quality.
- FFprobe dimension/fps/duration/audio checks and representative-frame review. Store source + provenance for reproducibility.
- Output is an **unapproved standalone research preview**; it must not be called a production pipeline, upload-ready, or a verified local Windows `generated/videos/` delivery unless the user can actually access that location.

## Subsequent work, NOT authorized implicitly by prototype

1. Score prototype as a viewer for hook, story, visual clarity, expressive motion, voice and overall watchability. Iterate only on concrete deficiencies.
2. Examine the actual media-worker/TTS and Spring model contracts. Choose an OSS rendering path with a documented license and hardware assessment.
3. Introduce a durable `STICKMAN` format discriminator and persistent `STICKMAN_SHORT`/long-form job state only after tests and migration review; reuse queue but do **not** enqueue through anime-specific preprocessing.
4. Add script/storyboard → scene JSON validation → renderer; shared timing/caption contracts.
5. Implement 16:9 chapterized long-form and output QA; then compare small manual YouTube trial cohorts by retention and other live accessible analytics.
6. Keep all YouTube publication actions user-owned/manual; apply a fresh live read-only YouTube preflight before any platform-governed new Short planning or date/time advice, but offline local V0 is **not** an upload or a scheduled production job.
7. Preserve separate YouTube branding/audience strategy between Anime Moment Lab and any proposed stickman channel; do not automatically add AML anime branding or assume YPP to stickman work.

## Quality/exit truth

**Documentation decision:** Done once committed and indexed in `docs/FUTURE_SCOPE.md`.
**V0 experiment:** Done only after a real, inspectable, downloadable 9:16 MP4 exists with independently checked probe metadata, and limits explicitly described.
**Integrated V1:** Not done until actual persisted, autonomous script-to-Short processing and separate long-form rendering are demonstrably running; a plan or POC is not proof.

## 2026-10-18 V0 experiment result (completed standalone; not deployed)

- **Artifact:** `stickman-two-minute-rule-vertical-v0.mp4`, generated in this chat container; approximately **1,366,014 bytes**; SHA-256 `ac3ced8d8d53024d0769538551745b59ebb5fc0ecb13ae50acc7735adcb4d38a`.
- **Probe/decoder verification:** H.264 video, AAC mono narration/music, 1080x1920 portrait, 24fps, duration **30.282993 s**, decoded with FFmpeg with no reported errors. Local stream/audio checks pass, including audio mean approx -18.9 dBFS/max approx -0.9 dBFS on preceding revision, but this is **not a full production loudness or listening acceptance**.
- **Content:** six original scenes of *The Two-Minute Rule*: overwhelming to-do list → oversized first step → two-minute timer → single task examples → momentum → challenge CTA. Animated 2D stick figures, props, soft accent colors, prominent headline and phrase-level text; inspected sample storyboard frames from each scene.
- **Implementation used:** standalone offline Python + Pillow vector-frame drawing + local eSpeak prototype narration + synthesized nonlicensed/algorithmic music and sound effect + FFmpeg H.264/AAC mux, all on CPU. Reproducible source in conversation artifact `render_stickman_v0.py`, not yet added to repository or backend. This is a deliberately minimal prototype and **not the integrated Remotion/Kokoro engine**.
- **Evidence boundary:** This conversation's downloadable sandbox MP4 is available for user review but **was not copied into or verified at user's Windows `generated/videos/` directory**. The repository cannot by itself deliver an MP4 to the owner's local machine. Do not claim handoff to that folder or producer acceptance.
- **Quality concerns / next work:** eSpeak narration is robotic compared to Kokoro; captions are static full-utterance blocks rather than word/phrase-timed chunks; some visual beats are simplistic; test actual phone Shorts UI safe-zone and listener comprehension; validate licensing if porting an external engine. No production score or YouTube upload approval yet.
- **Status:** V0 local video creation and codec verification **PASS**; integration / optimized viewer quality / user acceptance / durable Windows delivery **NOT STARTED or pending**. Keep anime workflow untouched.

## 2026-10-18 delivery correction — USER DEMANDS LOCAL WINDOWS VIDEO FOLDER

User cannot use ChatGPT internal sandbox as a delivery destination. **The intended delivery location is their Windows host's actual `generated/videos/` bind mount, not sandbox links.** This request authorizes using the local media worker and the already-running local updater workflow. Do not mark delivery complete until runtime response plus independent local worker `review.metadata` confirms matching final filename/size/SHA, resolution and duration.

Implementation staged under `feature/stickman-v0-local-media-worker-delivery`:
- `media-worker/app/stickman_preview.py`: safe fixed 6-scene 2-D CPU generator, locally installed eSpeak, Pillow, NumPy and FFmpeg. No caller-provided code, URLs, file paths, topics, or output name. Single immutable output basename `stickman-two-minute-rule-vertical-worker-v1.mp4`. This regenerates the same six-scene **concept**, not byte-identical sandbox V0; exact digest may differ.
- `media-worker/app/main.py`: independent `POST /api/v1/media/stickman-v0/render` route and observable media-task lifecycle.
- `control-agent/app.py`: exactly allowlisted `media.stickman-v0.render` requiring an idempotency key and empty `args={}`, no Google Analytics, YouTube writes or arbitrary executable transport.
- `media-worker/app/test_stickman_preview.py` and `control-agent/test_app.py`: isolated geometry/immutability/command-input tests.
- `docs/PLATFORM_CAPABILITIES.md`: transport/action index.

**Status as of staging:** Source modifications committed; local updater deployment, real local render, read-only worker metadata and Windows bind-mounted file hash all **pending**. The prior ChatGPT sandbox V0 remains a tested but not accessible final delivery. Preserve local anime jobs and require updater's render-aware gate; don't initiate a paid GPU or automatic YouTube upload.
