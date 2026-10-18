# Original Stickman Film 01: Mirror Took My Life — Psychological mini-thriller

**Date:** 2026-10-19. **Owner:** original stickman animation lane, completely independent of ongoing anime Recaps/Highlights. **P01 NICHE ACCEPTED by user; P04 story authored; P05/P06 original complete film NOT RENDERED.** This is a real project checkpoint, not proof that source compiles or film plays. **Loop 1** preproduction, zero production-render attempts.

## Explicit creative approval

User: "yes, lets do mini thrillers with stickman animations." This definitively resolves the pending recommendation from 21-niche research. **LOCKED NICHE: psychological high-concept WHAT-IF MINI-THRILLERS WITH EMOTIONAL OR UNSETTLING TWISTS.** Audience promise: "One impossible rule. One human choice. One unexpected consequence." The user delegates story/design/character/animation/scene/camera/audio choices to ChatGPT film director, with a **HIGH-QUALITY FIRST COMPLETE** user-facing approx 2min film, native clean SVG character art, and ZERO letters or captions inside image. No paid software/GPU/YouTube publication. Entire original film and soundtrack; Day One and IFVerse studied as examples, no copying.

## Director-selected first story

Working metadata title: **What If Your Reflection Wanted Your Life?** Film ID: original.stickman.mirror-took-my-life.01. A stickman notices his reflection anticipating each action, then watches it accurately foresee a cup falling. He trusts it. It feigns terror at an unseen threat, begs for his help from inside the glass, and draws him close. At the instant their palms meet, the mirror grabs him and swaps their places. Now trapped on the other side, he watches the imposter calmly walk away with his identity. Opening effect returns as a sinister full-circle ending. Core mechanics should be made readable in ACTING, not titles.

**Director visual decision:** native 1080x1920, 24fps, ~120sec/2880 frames for mobile narrative Shorts; 18 shots. Original recurring hero plus reflected counterpart with **IDENTICAL native SVG body/face proportions** and different gaze/lighting/pose timing. Only one compact apartment, bathroom mirror, door and ceramic cup. Dark navy environment #101824, cream head #f8f5ee, charcoal ink #11161e, mirror cyan #43bfc5, false-safe amber #e0af72, very rare warning crimson. Minimalist direction rather than an elaborate asset pack. Hero actions must have grounded foot plants, hand contact and neck/limb joint integrity. Use the accepted @resvg native-vector renderer, not raster-painted characters.

**Editorial sound:** restrained original atmospheric music, heartbeat-like pulses, breath/glass/ceramic/door/footstep SFX, 5 sparse first-person narrator sentences to be generated with local Kokoro only if useful after test; exact voice audio measured/synced during P05 and optional original permitted sound textures. No in-frame captions for voiceover. Measured final mastering goal roughly -16 to -14 LUFS contextually, true peak <=-1dBTP, validated in final MP4. Entire plan is director provisional until end-to-end film quality proof.

## Precise 18-shot film clock

Shot start/end in seconds (machine-readable source includes absolute 24fps frame timings):

| Shot | Range | Visual and plot |
| --- | --- | --- |
| 1 | 0–3 | Opening extreme close: mirror's eyes blink BEFORE the real hero |
| 2 | 3–8 | Hero tests it; mirrored eyes stay a beat ahead |
| 3 | 8–15 | Reflection places hand on glass BEFORE hero |
| 4 | 15–21 | In mirror cup drops before real cup falls |
| 5 | 21–25 | Actual cup starts to tip; hero lunges and catches it |
| 6 | 25–32 | Relief: reflection smiles a little early |
| 7 | 32–37 | Reflection goes rigid and points to apartment door |
| 8 | 37–43 | Hero checks empty hallway; shadow visible in mirror only |
| 9 | 43–50 | Hero locks door; mirrored lock shakes and rattles |
| 10 | 50–59 | Reflection desperately beckons hero closer |
| 11 | 59–66 | Inside mirror, dark threat approaches; double pounds on glass |
| 12 | 66–75 | For a flash, double's begging fingers become a predatory grasp |
| 13 | 75–83 | Hero hesitates, takes a compassionate step closer |
| 14 | 83–87 | Their palms touch; mirror turns liquid and reflected wrist grabs |
| 15 | 87–92 | Fast physical mirror swap with comprehensible mirrored motion |
| 16 | 92–101 | Real hero trapped, pounding glass; imposter tests his new hands |
| 17 | 101–112 | Imposter straightens the hero's jacket and offers knowing smile |
| 18 | 112–120 | Slow pullback. Imposter leaves. Hero trapped, glass waiting. |

**No generic fixed 7-second loop:** opening 3s, action 4–5s, deliberate suspense 8–11s; each scene has frame-local acting changes and intentional reactions. Machine-readable authoritative story source: stickman-renderer/films/mirror-took-my-life/film-plan-v1.json, with 18 exact contiguous shot intervals and shot lighting/camera/SFX; no audio is already rendered. Narration proposed at frame 20,480,890,2520,2650; exact measured Kokoro sync pending. No title card/caption/HUD/brand inside video.

## Program source and current state

- **New:** stickman-renderer/films/mirror-took-my-life/film-plan-v1.json. Complete but PREPRODUCTION/NOT RENDERED editorial original plan.
- **New:** stickman-renderer/films/film-plan-validator.mjs. Strict story frames, exact native geometry, no embedded SVG text policy, authorized niche, original provenance, no unsafe external source paths, fixed anticipated output; returns hasRenderedVideo:false/productionReady:false.
- **New:** stickman-renderer/test/original-film01-plan.test.mjs. Node tests staged but actual runtime execution NOT YET VERIFIED.
- **Existing:** stickman-renderer/svg-motion-v1.mjs renders native 1080x1920 real SVG for its fixed **4-second** experiment. Its hero run rig only supports time <=4 and running/shambling—not appropriate facial expressions, planted hands or 120s. Existing media-worker/app/stickman_svg_motion_v1.py similarly creates fixed silent 4s video. Existing Remotion Still/Kokoro TTS/FFmpeg/QA/control files exist but are not yet integrated into a general 120sec authored SVG film engine. Do not falsely claim a changed prompt can render film01.
- **Output target (NOT PRESENT):** generated/videos/stickman-thriller-mirror-took-my-life-director-v1.mp4, under Windows host generated mount. No SHA or link exists and do not invent one.

## First-render quality bar and engineering blockers

Before the first user-visible COMPLETE full cut, the director must internally develop and watch representative acting/mirror/cup-contact shots, maintain crisp full-resolution original SVG body shapes, ensure mirror geometry/eyelines and planted feet match across cuts, preserve readable silhouette against dark navy background, animate real facial acting and personification not rigid sliding cutouts, mix original narration/foley/music with true-peak-safe mastering, review full 120sec timeline and the weakest 5sec, verify user Windows relative path and whole output SHA/FPS/audio. No unrelated anime changes or hosted CI. Do not call a storyboard or early prototype a quality complete render.

**Operational performance gap:** 120sec ×24fps = 2,880 full-resolution frames. Do NOT blindly push them through one synchronous 15-second Node HTTP endpoint or accumulate tens of GB of intermediary frames. Build bounded per-shot CPU chunks with resumability/cache and measured progress, or direct FFmpeg stream per shot, with a persisted/observable local job lifecycle. No paid GPU. Original source/voice/scene state must be reusable without redoing expensive work. Use existing fixed-action control-agent security policy, only add scoped endpoints with versioned filenames and test/Document capability index.

### Phase acceptance

P01 niche **ACCEPTED**. P04 story **director-authored**. P05 animated shot/rigger/voice/sound/original scene builder **OPEN**. P06 video rendered/full QA/Windows delivery **OPEN**. P07 YouTube upload **USER-ONLY / NOT AUTHORIZED**. No platform redeployment or media processing was performed in this first preproduction iteration.

### PHASE_READ_MANIFEST

Observed most-current authoritative active GitHub branch feature/engagement-bait-cross-episode-render SHA 1574d71097f98ac238d2f7181fb7d5f96770c1aa. Independent work branch feature/stickman-thriller-film01-mirror-preproduction-20261019. Relevant docs actually opened/inspected: AGENTS.md, docs/AGENT_BOOTSTRAP.md, docs/PHASE_RULES/INDEX.md, docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md, docs/PHASE_RULES/01_DISCOVERY_AND_IDEA.md, docs/PHASE_RULES/04_EDITORIAL_AND_SCRIPT.md, docs/PHASE_RULES/05_SHOT_AUDIO_AND_PLAN.md, docs/PHASE_RULES/06_RENDER_FINISH_QA.md, docs/PHASE_RULES/OPERATIONS_AND_CONTROL_SAFETY.md, docs/STICKMAN_CREATIVE_DIRECTOR_TWO_MINUTE_FILM_CONTRACT.md, docs/STICKMAN_VIRAL_NICHE_RESEARCH_2026-10-18.md, docs/STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md, docs/STICKMAN_REUSABLE_ASSET_SYSTEM.md, docs/short-production-runs/2026-10-18-stickman-true-svg-motion-sample-v1.md, docs/PLATFORM_CAPABILITIES.md and docs/PROJECT_CONTINUITY.md; source stickman-renderer/svg-motion-v1.mjs, server.mjs, library/scenes.mjs, registry.mjs, Dockerfile, package.json, media-worker/app/stickman_svg_motion_v1.py, tts_engine.py, main.py, control-agent/app.py, docker-compose.yml. Past 4s SVG video QA has independent Windows receipts; not a fresh render this turn.

**Next engineering outcome:** implement narrative-safe SVG character acting and representative 8–12-second internal animation clip with a mirror reflected lead gesture; real frame/CSS/FFmpeg QA. Then add resumable shot-chunk renderer and sound, render only when good quality is plausible. Avoid arbitrary new user permissions/ZIP requests. If a genuine message/tool limit interrupts long work, record the exact incomplete gate and user-directed next phase in this run. User niche decision is complete; no further niche clarification necessary.


## P04 director-plan validation actually executed (2026-10-19)

We fetched the *actual GitHub branch code* for the JSON plan and validator and evaluated the code in an isolated JavaScript execution environment, without touching user Windows runtime. **PASS:** valid 18-shot/2880-frame contiguous plan, 13 motion shots, 5 narration lines, zero screen text and explicit NOT_RENDERED/NOT_PRODUCTION_READY. Negative-case **PASS 8/8**: onScreenText, captions, titleCard, logo, HUD toggles, timing gap, 720p resolution and false self-declared RENDERED state were each rejected. Four native Node test cases were written under stickman-renderer/test/original-film01-plan.test.mjs but were **NOT RUN BY NODE IN A DEPLOYED SIDECAR** in this turn; do not conflate in-isolate call with full npm check. Dockerfile now COPYs films/ for reproducible tests in the existing SVG sidecar build.

**Film QA truth:** these PASSes establish only storyboard structural invariants, NOT that any of the 2,880 frames, cup catch, glass effect, character foot contact, Kokoro voice/sound, FFmpeg output or full audiovisual watch exists. The next phase must build actual moving SVG storyboard compositor and verify on the user's Windows worker with a bounded progress-tracked render before first complete film. No new paid action or YouTube publication occurred.

## Phase2 ACTING BENCHMARK source prepared — deployment and media render PENDING

Source branch feature/stickman-film01-mirror-acting-svg-v1-20261019. New bounded original `stickman-renderer/films/mirror-took-my-life/acting-benchmark-v1.mjs` renders actual resvg vector **192 continuously different frames at 24fps/1080x1920 for 8sec**: same character real/inside mirror, separated facial blink events (~0.67s double vs ~1.45s hero), independent forward anticipation/reaching (~2.75s double vs ~5.15s hero), eyebrow/gaze/very subtle breathing, smooth native SVG full-resolution edges and mirror light/glass ripple. Real planted legs for stationary acting; no text. This is an INTERNAL PARTIAL SCENE test, explicitly NOT the entire two-minute film and intentionally SILENT. Node server fixed render/inspect/direct 2-frame previews; Python worker `stickman_film01_mirror_benchmark.py` validates 192 full-res original frames and creates immutable `generated/videos/stickman-film01-mirror-acting-benchmark-v1.mp4`. Sidecar still source `generated/images/stickman-film01-mirror-acting-still-v1.svg`/PNG; no new general asset pack. Control fixed action `media.stickman-film01.mirror-acting-v1.render` plus read-only `media.stickman-film01.mirror-acting-v1.preview` only, no arbitrary scripts/paths. Tests: stickman-renderer/test/film01-mirror-acting-svg.test.mjs and media-worker/app/test_stickman_film01_mirror_benchmark.py. In-isolate parse/structural check of actual GitHub JS ran PASS on frames 0,16,34,72,118,160,191: identical two actor identities, exactly two heads+forward arms, balanced SVG <g> counts, zero <text>, different SVG length/coordinates across time. This checks structure, not actual resvg pixels/character visual quality.

**OPEN until physical proof:** guarded updater tests and exact SHA, real 8s render in user's Windows generated folder, independent metadata/SHA and sampled frames + judgement about composition/gaze/joint contact. Never claim the internal sample proves the user-facing two-minute movie complete or audio-mastered. Source-only CPU benchmark first; then phase3 full multi-shot resumable film engine and original sound, native scene clocks and quality gating. Preserve all earlier videos, anime independence, no GPUs or YouTube writes.
