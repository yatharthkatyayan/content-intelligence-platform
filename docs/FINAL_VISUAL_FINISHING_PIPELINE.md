> **2026-10-20 PERMANENT NEW AMV-QUALITY CROSS-REFERENCE:** The older 2026-10-15 scene-vibrancy A/B requirement is **still binding** and now paired with exact source-verified **visual-beat** selection, actor-first hard cuts, safe 1:1 push/pan engineering, low-information >4s challenge / >5s default FAIL, first-second hook, authentic source/VO-caption preservation and full finished-video QA. Read the full [AMV Shorts pacing and cinematic-grade contract](AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md) and physical [JJK source86 frame audit](short-production-runs/2026-10-20-source86-episode1-recap-amv-pacing-grading-visual-audit.md) before choosing new visual looks or approving a future Short. RICH/BOLD/VIVID labels do not prove perceptual improvement. The native-square STATIC restriction is real; documentation cannot implement a missing square zoom, pan or one-VO source montage. Preserve source86 previously accepted renders unchanged.

# Final Visual Finishing Pipeline

## 2026-10-15 — BINDING USER FINISHING REQUIREMENT: scene grades must visibly improve vibrancy (source119 v5.5 independent viewer review)

**Latest explicit user feedback:** The current Ryu × Yuta v5.5 looks plain/dull despite distinct `pictureGrade` values. For every *unique visual look/section* of future anime Shorts, choose a color treatment that makes the anime look **noticeably vibrant, rich, attractive and cinematic in the actual moving output**, not merely a nominal grade preset or barely visible LUT. Preserve recognizable original character palettes, skin, black linework, effects identity and believable continuity between neighboring shots. “Vibrant” does not mean maxing saturation everywhere, blowing highlights, crushing dark detail, applying an indiscriminate warm/cool cast or changing the scene's emotional intent. Deliberately muted moments may exist when artistically earned; accidental dullness or flatness is no longer acceptable as P06 release quality.

**Direct evidence — physical user-uploaded v5.5 MP4** `source119-ryu-full-combat-story-square-release-review-v5-5.mp4`, independent SHA256 `5df23f141b114d024dc864797203bf33ac7034f592d0268fe8540ecef60880be`: H264/AAC 1080×1080, 24000/1001fps, 76.138708 seconds, BT.709 SDR. The uploader-supplied video was actually sampled along all 76 seconds; it was not graded based only on a JSON plan. Audio analysis gave approximately −13.8 LUFS and −1.6 dBTP, but the review does **not** claim subjective uninterrupted audio audition or all caption words listened to directly. Strict **provisional visual viewer score 7.8/10**, with **color/vibrancy 6.4**, hook 7.5, combat/action 8.6, pacing 7.2, story 8.1, square framing 8.3, caption presentation 8.0, payoff 8.5. **NOT upload-ready / P06 FAIL** against the existing >=8.5 viewer, >=8 hook and >=8 pacing gate. This newer actual-upload criticism supersedes any earlier speculative sampled score for v5.5.

**Why the current named-grade implementation fell short:** Exact v5.5 plan `docs/short-production-runs/2026-10-15-source119-ryu-v55-timer-context-fight-release-plan.json` requests **10** `PREMIUM_SDR_LIGHT`, **6** `PREMIUM_SDR_CINEMATIC`, **1** `PREMIUM_SDR_COOL_DRAMA` and **3** `NONE` scene grades; **zero VIVID, RICH, BOLD, DEEP or MAX_RICH**. Current media-worker `PICTURE_GRADE_FILTERS` adjusts saturation by just **1.055×** for LIGHT and **1.085×** for CINEMATIC, compared with **1.22×** for VIVID, plus modest contrast/tone curves. Merely selecting LIGHT and CINEMATIC repeatedly is not evidence of visible premium grading. Existing BT.709 export proves color space, not source-vs-finished look improvement.

**Actual output weaknesses that grading must address without falsifying unavailable detail:**
- 0–3s nearly held Ryu opening; 4–7s repeated Yuta/Ryu eye-split. Visual motion/shot choice matter more than grade; stronger early original physical momentum is a separate P04/P05 editorial question.
- 16–20s and 59–69s effects-heavy cyan/white shots lose subject definition; near-white content is substantial at sampled 16.5s, 34–36s dessert sequence, and 59–60s. No grade can restore original source information already fully clipped; repair source choice/hold length or map any *recoverable* highlight detail, not fake information.
- 27–30s real Rika hand fighting now improves action. The red full-frame `0:00` near30.5s remains a visually jarring interruption even after the “Rika's five minutes are up” narration; redesign the contextual transition, not just turn up red.
- 40–55s character-action/fists/reactions are the strongest part; retain moving 1× original-dub native fights and correct small white/orange caption separation. A brief ~0.292-second completely black sequence was detected at 49.445–49.737s and may be intentional impact editing, not automatically a bug; inspect motion/audio before changing.
- 72–76s Ryu's “I'm full now” and Yuta reaction work as an emotional payoff, but Ryu's face is relatively dark/flat compared with the most vibrant action shots.

**Mandatory future color-finish acceptance process (P06, including this same v5.5):** Identify actual distinct lighting/color groups in the existing source and finished moving footage (skin/close-ups, saturated energy combat, shadowed Rika battle, original food montage, high-key beams, quiet payoff). For each group use *short time-matched A/B moving clips* from the real source and multiple proposed looks. Tune curves/black and white points/color balance, hue-selective vibrancy and local contrast as appropriate; consider stronger existing presets first but **do not automatically assign VIVID/MAX_RICH to every scene**. Judge visual richness **and** skin tone/line integrity, shadow readability, subject clarity, real recoverable highlight detail, flash safety, caption colors, cross-shot continuity and compression/flicker at 1:1 phone scale. Record which look wins *and why it is visibly different and better than the source/current v5.5* in the P06 run ledger, then verify the actual final rendered MP4. Where the source is largely white or monochrome, try editing to a better moving anime shot rather than increasing saturation of nothing. Always finish picture treatment before caption burn, preserve all accepted English-dub native timings/TTS/audio and source decisions, and do not redo expensive episode pre-processing.

**Ownership/execution note:** This is a cross-platform user directive and independent READ/QA documentation only; active source119 production ownership remains issue #3486. This entry neither transfers ownership nor deploys or renders any video, modifies an approved CreativePlan, launches GPUs, publishes or promotes v5.5.




> **2026-10-13 LATEST SOURCE119 USER DECISION — FINAL NATIVE 1:1 SQUARE (NOT 9:16 WITH ACTIVE SQUARE WINDOW):** Existing `generated/videos/source119-ryu-dessert-native-square-1080x1080-review-v1.mp4` was physically rendered, independently probed and approved by user as more useful central screen area. Next Ryu final production must **author EVERY source shot's focal framing and character position for destination 1080×1080**, avoid arbitrary portrait/wide jumps; apply selective no-paid anime-aware enhancement (test actual square clips before adoption), and **scene-specific intentionally matched grades** on original square output. Don't assume center crop of a 9:16 master is sufficient. The earlier B 1080×1920 square inset and the crop-only native C are **reference/review outputs, not P06-accepted master**. P04 original creator analysis/commentary and P05 actor/creator caption timing are still unresolved copyright and production gates; crop/color/enhancement **do not guarantee noninfringement or protection from YouTube Content ID**. Exact current [source119 Ryu native square final run](short-production-runs/2026-10-13-source119-ryu-square-final-finishing-plan.md). Do not R2-upload or Telegram-watch-link the local export now that user is at laptop.


> **2026-10-12 CURRENT IMPLEMENTED CAPABILITY — READ BEFORE HISTORICAL NOTES:** Optional **per-scene pictureGrade** now passes from persisted GPT final `AnimeMomentHookFinalEditorialPlanSubmission.Scene.pictureGrade` through Java `CreativeVisual.pictureGrade` to media-worker `CreativeVisual.pictureGrade`. Approved deterministic presets (`NONE`, `PREMIUM_SDR_LIGHT`, `PREMIUM_SDR_CINEMATIC`, `PREMIUM_SDR_RICH`, `PREMIUM_SDR_BOLD`, `PREMIUM_SDR_DEEP`, `PREMIUM_SDR_VIVID`, `PREMIUM_SDR_COOL_DRAMA`, `PREMIUM_SDR_WARM_DRAMA`, `PREMIUM_SDR_MAX_RICH`) apply **to moving source footage before ASS caption burn**. Missing scene choice falls back to existing request-wide grade; legacy plans remain compatible. Code deployed locally in guarded update #3561 at SHA `274e9d33c67b06ca0e41133944a269c10b328c9f`, terminal readback #3565 confirms deployed, Spring165 tests and worker/bridge suites PASS. Actual source119 scene-grade A/B preview #3566 is pending QA; do not claim visual improvement until inspecting the MP4. Historical sections below correctly describe architecture AS OF THEIR DATE, not this current implementation. See active [P06 run](short-production-runs/2026-10-12-source119-p06-owner-render-finishing-run.md).

> **2026-10-11 mandatory owning phase:** Finishing and final-master QA are P06 per [phase contract](PHASE_RULES/06_RENDER_FINISH_QA.md) and [global no-repeat / three-loop rule](PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md). Must read all P06 phase-required source/plan/QA records and relevant manuals first. Never use visual polishing to mask unresolved P03 original-dub captions or P05 audio/scene timing; those must have PASSED in their own phases. Square image presentation, free Topaz-inspired alternatives and scene-dependent vivid grades are still user-selected **AFTER** actual audio sign-off and source119 Spring READY. A render-success flag is not final quality approval, and a third failed QA loop demands a substantive user explanation before any fourth. [Phase map](DOCUMENTATION_MAP.md).


## 2026-10-11 SOURCE119 USER PRIORITY — square format and Topaz-like finishing AFTER audio

**New binding Short-specific decision:** The next JJK source119 Yuta Triple Domain Short will **try larger square-action presentation and a credible Topaz-Video-AI-inspired enhancement look**, and pursue *scene/section-dependent gorgeous, readable grading* rather than globally dark/gloomy G9. These are explicit future **benchmarks and implementation acceptance goals**, not proof currently in the renderer. See [complete user decision / phase order](short-production-runs/2026-10-11-source119-square-topaz-scene-finishing-decision.md).

**Audio first:** resolve source119 final exact lexical and missing dubbed-speech cases, approve full Spring transcript verification `READY` with zero ambiguity, then selected source-actor utterance/word-caption timing and Kokoro narration-caption/PTS QA. Preserve 1,733 immutable original words and clocks,140 local cached medium.en windows, source actor1.0× and working audio code. No format/enhancer tests, media-worker restart, render, paid API or publication until those gates pass.

**Then controlled A/B/C:** A existing 1080×1920 canvas with 3:4 foreground; B larger square **1:1 ACTIVE VIDEO region inside 1080×1920**, with shot-aware changes to portrait closeups; C native **1080×1080 true square Short** that may occupy less mobile height. Compare identical 20–30s triple-Domain source material and captions, frame/face/action clarity and phone viewer legibility. YouTube supports square Shorts <=3min, but no algorithmic distribution benefit is established. B/C require real layout/encoder/caption/export transport tests before full render.

**Topaz comparison goal (not dependency):** documented Proteus/Iris/Nyx-style selective detail recovery/denoise/upscale and texture retention; benchmark **Real-ESRGAN AnimeVideo-v3, Anime4K and clean non-AI baseline** only if a real local GPU/CPU/license/runtime test passes. Evaluate multiple moving actual source windows for flicker/temporal crawling, anime line halos, source faces/eyes/intentional grain, dark vs bright Domain color detail, cleaner gradients, memory/latency. Preserve genuine source detail; never synthesize misleading facial geometry or upscale only to claim 4K. Research reference: https://docs.topazlabs.com/topaz-video/filters/enhancement ; https://github.com/xinntao/Real-ESRGAN ; https://github.com/bloc97/Anime4K . Output grading/enhancement decisions are **scene-specific artistic selections**, with no one-color blanket formula, but current `CreativeRenderRequest.pictureGrade` is **request-wide** and scene-specific grading transport is future implementation. Enhancement/grade must not modify FPS, source or TTS audio clocks/levels, BT.709 SDR, captions or locked story. Native final caption render after picture processing. Previous square/finishing research sections below stay valid as reference; this 2026-10-11 decision controls source119's sequencing and target.


## 2026-10-10 authoritative quality-first grading policy — deliberate per-Short look and section matching

**Newer user decision supersedes Phase 5E's historical G9 lock and any G9-everywhere defaults as editorial policy.** The purpose is **maximum polished visual attractiveness and clarity**, not darkness, gloom, crushed shadows, heavy chroma, constant cool/warm casts, or enforcing the strongest preset for every title. Treat G9 `PREMIUM_SDR_MAX_RICH` as one useful reference/earlier source94 winner, never a compulsory choice. **Design the grading treatment anew for each Short** after inspecting its *actual* source frames and all meaningfully different story, location, lighting, action and VFX sections. The AI/editor should choose the best-looking approach (including neutral/no grade) for those particular images. User expressly rejects making a single universal grade formula for every Short; avoid default aesthetic decisions derived solely from codes/numeric sliders.

**Allowed creative result:** one coherent grade for a visually homogeneous Short OR separate intentional grades for different source shots/scenes/sections (for example an open bright fight vs a dim interior vs luminous Domain FX) whenever evidence suggests the combination looks better. The goal is cohesive photographic/anime color continuity, not obviously different filters at every cut. Keep original artistic identity and clarity with controlled exposure, pleasing local contrast, color separation, balanced white/neutral tones, preserved black linework, visible eyes/faces/secondary subjects, preserved highlights and readable shadow geometry. A dark canon scene may remain dark if the actual on-screen subject is visible; a murky or nearly-black frame with no meaningful picture is a *shot-selection/editing* issue first. Never fake detail by blindly over-brightening darkness. Avoid global one-color bias, oversaturated reds/yellows, black crush, clipped whites, broken skin/hair colors, posterization/banding, haloing, temporal flicker and unmotivated color jumps.

**Evidence / evaluation, not formula:** Compare original vs sensible candidate looks across real selected representative frames **and short moving sequences**, including first-second hook, brightest VFX, dimmest dialogue, close-up faces, action/complex background and payoff **as applicable to that Short**. Do not insist on a fixed set of samples or preset rankings when not relevant. Check grade transitions across cuts and view final encoded footage at phone scale; if grading fails to make the viewing experience better, use a lighter/neutral grade. Document individual per-Short grade/section decisions and any selective exceptions in its production plan and QA ledger, with visual observations. Creative Director owns selections; renderer must deterministically realize them, **before ASS caption burn**, without changing source actor1.0x/native captions/audio clocks/G9 historical tests. Quality-first correction is mandatory when dull, muddy, artificially dark or badly color-biased footage weakens retention.

**Current runtime vs vision:** present `media-worker/app/main.py` accepts `CreativeRenderRequest.pictureGrade` **per entire request**, and sets fallback G9 for a `local-media:` anime request with no explicit profile. An explicit supported alternate global profile is possible **now**, but verified section-specific `pictureGrade` controls/Java serialization/renderer boundaries/scene audio+caption parity **are not yet present**. The desired selective grading is an additive **future implementation and reproducible test task**, not a claim that documentation changed runtime. Do not deploy renderer changes while source119's local WhisperX CPU recovery runs. The existing source94 G9 approval/render remains historical evidence, not retrospectively failed merely because the new policy is different. The 1:1/square composition research below is separate and should not force identical grading across its test variants.

Updated: 2026-10-07

Status: **IN_PROGRESS — design activated; implementation not started**

## Goal

Every finished generated Short should eventually pass through one deterministic
**final polish pipeline** before the artifact is called production-final.

That pipeline has two linked but separate responsibilities:

1. **editorial polish** — shot rhythm, subject scale, punch-ins/reframes, smooth
   camera motion and avoidance of low-information static holds or jittery
   micro-cuts;
2. **technical visual finishing** — source-aware enhancement, high-quality
   scaling, conservative detail/sharpness recovery, native-resolution captions
   and final delivery encoding.

Do not expect a 4K scaler to repair weak shot selection/composition. Likewise,
do not expect tighter editing to repair soft raster quality. Both layers are
required.

The finishing stage should move the current output from a technically clean
1080x1920 render toward the visibly polished/crisp look of the high-quality
reference Short previously supplied by the user.

The intended qualities include:
- 4K-class vertical delivery where it creates a real viewer benefit;
- cleaner perceived detail and anime line work;
- conservative sharpness/detail recovery;
- cleaner gradients/banding when needed;
- consistent SDR color handling;
- high-quality final encoding;
- native-resolution captions at the final delivery resolution where practical;
- no accidental subject crop/framing regressions;
- no temporal flicker, halos or hallucinated detail from enhancement;
- no unnecessary frame interpolation or fake 60-fps conversion.

This is a **quality-first** feature. Render speed matters, but it is subordinate
to final visual quality.

## Reference calibration — 2026-10-07

The user reattached two intended quality/style references:

- `Hound feels so proud when Brienne tells him about Arya` — Game of Thrones;
- `Domain Expansion - Infinite Void` — Jujutsu Kaisen.

Important user clarification:
- the downloadable JJK copy is only 720p because of download limitations;
- the original JJK Short's apparent quality is approximately as strong as the
  GOT reference;
- the original JJK version also has very little visible jitter.

Therefore **the downloaded JJK file is not a spatial-quality ceiling**. Use it
primarily for anime editing/detail/motion-language reference. Treat the user's
statement about the original as part of the target, and use the less-degraded
GOT download as an additional spatial sharpness/finishing calibration point.

Measured downloaded-file metadata:

| Clip | Download dimensions | FPS | Video bitrate | Color metadata |
| --- | ---: | ---: | ---: | --- |
| GOT reference | 720x1280 | 60 | ~3.46 Mb/s | BT.709 |
| JJK reference download | 720x720 | 30 | ~0.54 Mb/s | mixed legacy/BT.709 tags from the downloaded transcode |
| Current source94 Maki master | 1080x1920 | 24000/1001 | ~3.09 Mb/s | BT.709 |

The JJK download's low bitrate and square 720x720 transcode mean its visible
compression/cadence artifacts must not be copied into production.

A rough bitrate-per-pixel-per-frame comparison is also useful diagnostically:
- GOT download: ~0.0626 bits/pixel/frame;
- current Maki master: ~0.0621 bits/pixel/frame.

These are nearly identical even though the GOT download appears materially
crisper in representative frames. This is evidence that the perceived-quality
gap is **not primarily solved by increasing bitrate**. Source detail, scaling,
subject occupancy, composition, sharpness and finishing matter more.

A content-dependent edge-acutance probe over representative center-frame
samples also showed the Maki render materially softer than both references.
This metric is not an acceptance score because the content differs, but it is a
useful confirmation that the softness is real rather than an illusion caused by
nominal resolution.

### Editing-rhythm calibration

A consistent scene-change detector was run across all three files. The numbers
are approximate and should be treated as editing diagnostics, not universal
rules:

| Clip | Duration | Detected shots | Mean shot | Median shot | Longest detected shot |
| --- | ---: | ---: | ---: | ---: | ---: |
| GOT | 63.18s | 28 | 2.26s | 1.79s | 5.73s |
| JJK downloaded reference | 177.33s | 104 | 1.71s | 1.08s | 11.93s |
| Current Maki Short | 86.96s | 58 | 1.50s | 0.52s | **16.02s** |

The important result is **not** that the Maki Short needs more cuts. It already
has many very short cuts. Its rhythm is uneven: clusters of sub-second edits are
followed by a very long low-change visual stretch.

The 16.02-second detected hold maps to the already-identified early
council/Ogi proof section. This confirms the viewer-score diagnosis using an
independent edit-rhythm signal.

Production implication:
- optimize for **meaningful visual-change rhythm**, not maximum cut count;
- fast action inserts may legitimately be sub-second;
- normal explanation/reaction beats should usually get enough dwell to be
  readable;
- avoid >5-6 seconds without a meaningful visual change during narration unless
  the source itself contains compelling continuous action/dialogue;
- avoid repeated sub-0.5-second crop/shot churn when it creates perceptual
  jitter rather than emphasis.

### Composition calibration

Representative frames show another major difference:
- GOT and JJK frequently place the important face/body/action at a larger
  perceptual scale;
- the current Maki renderer often keeps the subject safely visible but smaller
  inside a conservative portrait/blur composition;
- large low-information background bands reduce apparent detail even when the
  file resolution is technically higher.

Therefore the polish pipeline needs a **subject-scale/punch-in decision**, not
only a sharper scaler.

Do not replace safe framing with blind zooming. The goal is:
- larger subject occupancy when one face/body/action is the clear focus;
- preserve wider compositions when multiple characters/action geography matter;
- use smooth subject-aware motion when a crop needs to move;
- retain FIT_BLUR/full-source fallbacks for compositions that would be damaged
  by portrait cropping.

### Temporal-stability target

The downloaded references use different delivery frame rates (60 and 30 fps),
while the current anime render uses native 24000/1001. Do not infer that 60 fps
itself is the quality target.

The user's JJK target is **low visible jitter**, not synthetic high frame rate.

Achieve that by:
- keeping native anime FPS;
- smoothing subject/crop tracking;
- adding hysteresis so noisy focus detections do not cause unnecessary crop
  changes;
- using eased pans/zooms rather than abrupt coordinate jumps;
- aligning hard reframes/cuts with source-shot or semantic boundaries;
- never adding optical-flow/frame interpolation by default.

## Important distinction: 4K dimensions vs 4K quality

The current generated Shorts are 1080x1920. A vertical 2x delivery master is
2160x3840.

Simply resizing a 1080x1920 H.264 file to 2160x3840 produces 4K-class pixel
dimensions but does **not** restore detail that was never present.

The pipeline therefore separates:

1. **delivery resolution** — the final 2160x3840 canvas;
2. **restoration/enhancement** — line/detail recovery, controlled sharpening,
   optional banding cleanup and high-quality resampling;
3. **final encoding** — preserving that improvement without reintroducing
   compression damage.

The first benchmark must always include a plain high-quality 2x scaler as a
control so an AI/anime-aware enhancer is adopted only when it visibly improves
the real output.

## Current production baseline

Current creative rendering on the active branch:
- output canvas: **1080x1920**;
- normal anime frame rate: **24000/1001**;
- video: H.264 libx264;
- preset: veryfast;
- CRF: 18;
- yuv420p / BT.709 / TV range;
- audio: AAC 192 kb/s;
- final measured EBU R128 mastering around -14 LUFS / -1.5 dBTP;
- scene video is encoded at 1080x1920;
- captions are currently burned into scene video at 1080x1920;
- final creative mastering copies video and remasters/re-encodes audio only.

Relevant current code:
- `media-worker/app/main.py::_vertical_video_filter` hardcodes the 1080x1920
  canvas;
- `media-worker/app/main.py::_creative_video_encode_args` owns the current
  x264/NVENC encode contract;
- `media-worker/app/main.py::finalize_creative_video` currently copies the
  concatenated 1080 video while doing measured two-pass audio mastering;
- `media-worker/app/caption_renderer.py` currently uses a hardcoded
  1080x1920 ASS canvas and fixed pixel positions/margins.

Therefore native 4K caption rendering is not just an encoder switch; it requires
the caption/canvas contract to become resolution-aware or the captions to be
applied at a later final-resolution stage.

## External technical evidence considered

### YouTube delivery

YouTube supports adaptive playback for vertical/non-16:9 uploads and recommends
BT.709 for SDR uploads. 4K upload is a supported delivery class.

The platform should therefore keep BT.709 SDR unless a later intentional HDR
pipeline is designed. Do not create an HDR-looking grade by merely increasing
contrast/saturation.

### Anime-aware enhancement candidates

Two open-source families are worth benchmarking rather than assuming a winner:

1. **Anime4K**
   - designed specifically around anime line/detail enhancement and real-time
     upscaling;
   - offers x2 upscalers plus deblur/denoise components;
   - its own documentation warns that remaining degradation is amplified and
     that some CNN variants can introduce checkerboard artifacts;
   - for 1080p anime, lighter/Detailed/DTD-style paths may be more appropriate
     than aggressive CNN processing.

2. **Real-ESRGAN AnimeVideo-v3**
   - has an anime-video-specific model and supports x2 output;
   - can restore more perceptual detail than a normal scaler;
   - must be treated as an experiment because restoration can also hallucinate
     detail, over-sharpen outlines or create temporal instability.

Neither tool becomes production-default merely because it creates a sharper
still frame. Full-video temporal behavior is part of the acceptance gate.

## Non-negotiable finishing invariants

1. Preserve the source/creative frame rate. For anime that is normally
   **24000/1001**. Do not interpolate to 60 fps as part of this feature.
2. Preserve BT.709 SDR color metadata/range unless an explicit future color
   pipeline changes that rule.
3. Final finishing must not alter scene timing, source timing, narration timing,
   caption wording, editorial order or audio design.
4. Once the input Short has a validated final audio master, visual finishing
   should preserve that audio stream without another lossy audio generation
   where possible.
5. No aggressive default denoise. Anime grain/texture can be intentional.
6. No aggressive default saturation/contrast boost.
7. Sharpening must be conservative enough to avoid white halos/ringing around
   black anime line art and caption text.
8. AI restoration must fail the quality gate if it invents facial details,
   texture, eyes, text, edges or temporal shimmer.
9. The authoritative local base master must be kept so the finisher is
   reversible and A/B comparison remains possible.
10. Final phone/R2/artifact access must point at the finished authoritative
    artifact, not a pre-finishing copy.

## Recommended architecture

### A. Keep creative editing upstream

Story selection, cut order, reaction shots, zoom/pan/reframing, source receipts,
caption wording and pacing remain Creative Director / CreativePlan concerns.

The final visual finisher must **not** become a second editor that changes story
or timing.

This separation matters because "editing quality" in the user's reference has
two layers:

- **editorial editing**: cuts, visual changes, reactions, reframing, punch-ins;
- **visual finishing**: detail, scaling, sharpness, gradients, color integrity,
  final encode.

Both should improve, but they belong to different pipeline stages.

### B. Add one named final-quality profile

Introduce a versioned finishing profile rather than dozens of free-form knobs.

Initial planned production profile:

`ANIME_CLEAN_4K_V1`

Benchmark contract for the already-finished source94 Short:
- input: the accepted 1080x1920 job #30 master;
- output: 2160x3840 derived comparison variants;
- input/output FPS identical;
- BT.709 SDR preserved;
- audio unchanged.

**Production contract after the benchmark is different and higher quality:**
do not normally upscale the already-compressed 1080 final MP4 as the source of
the production 4K master.

Instead:
- reuse the locked CreativePlan, source clips, cached narration and caption cues;
- render/composite from the original source assets directly at the final target
  canvas where practical;
- apply source-aware restoration/upscaling before final caption burn;
- render captions natively at final resolution;
- perform only the required final encode/mux.

This avoids needlessly encoding at 1080 and then enlarging that compressed
raster. The 1080 MP4 remains useful as a cheap editorial-review/base artifact,
but the final delivery render should recover as much detail as the original
source permits.

The profile implementation may change during the benchmark. The name should not
be marked production-stable until the visual comparison is accepted.

### C. Separate a base master from the final master

Do not overwrite the only generated file in place.

Desired artifacts:

1. **BASE_CREATIVE_MASTER**
   - current accepted 1080x1920 creative render;
   - story/timing/audio authority;
   - kept locally.

2. **FINAL_FINISHED_MASTER**
   - visually enhanced delivery artifact;
   - normally 2160x3840 once the profile is accepted;
   - becomes the R2/review/publication artifact.

This avoids the stale-object identity class of bug already seen during source94
mastering and gives an exact rollback/A-B source.

### D. Production caption architecture

The highest-quality production architecture should avoid running an AI/sharpness
filter over already-burned caption glyphs.

Preferred long-term flow:

`scene rendering -> clean 1080 picture master -> final visual enhancement/upscale
-> final-resolution caption burn -> audio mux/master -> final artifact`

Implementation detail:
- preserve/aggregate deterministic per-scene caption cues into a final timeline;
- make ASS canvas dimensions, positions, margins, outline sizes and font sizes
  resolution-aware;
- render captions natively for 2160x3840 instead of merely enlarging 1080 text;
- source-dialogue and creator-caption timing remains unchanged.

A single FFmpeg final encode may combine the deterministic FFmpeg finishing
filters + final ASS overlay when the selected enhancement path is FFmpeg-native.

An external AI SR engine may require an intermediate visually enhanced video,
after which captions are burned and the mastered audio is muxed.

### E. Persist finishing as part of render completion

Once validated, every normal Short should go through finishing automatically.

The persistent render should not be considered artifact-ready until:
1. creative base render succeeds;
2. visual finishing succeeds;
3. finished-output validation succeeds;
4. final loudness/audio identity remains valid;
5. artifact identity is persisted.

Do not silently fall back to the 1080 base after finishing failure once the
feature becomes mandatory. A failed mandatory finish is a quality blocker.

Implementation should reuse the existing DB-backed media processing path and
serialized heavy lane. Do not create a second ad-hoc background queue.

The exact persistence choice (new child job type versus resumable finishing
stage within CREATIVE_RENDER) should preserve this invariant:

> A finishing retry must reuse the already-valid base master instead of
> rerendering the entire CreativePlan.

### F. Add a deterministic editorial-polish pass before final raster finishing

The reference comparison shows that "high quality" also depends on how much of
the available frame is spent on the thing the viewer should look at.

Before final 4K raster finishing, the locked edit should receive a final
deterministic polish evaluation:

1. **visual-beat coverage**
   - detect long narration spans with no meaningful picture change;
   - require either a stronger source cut, reaction insert, detail insert or one
     intentional smooth reframing beat.

2. **subject occupancy**
   - where one subject is clearly dominant, prefer a tighter safe portrait crop
     or punch-in so the subject carries more of the phone screen;
   - do not tighten multi-subject/action geography shots blindly.

3. **crop stability**
   - smooth focusX/zoom decisions across adjacent frames;
   - use hysteresis/thresholds so detector noise cannot create jitter;
   - ease pans/zooms.

4. **micro-cut control**
   - preserve genuinely energetic rapid cuts;
   - collapse redundant sub-0.5-second edits when they do not add information.

5. **semantic cadence**
   - visual changes should follow argument/reaction/source-action beats rather
     than an arbitrary timer.

This pass changes only visual presentation decisions. It must not rewrite the
story, source-dialogue wording, verified timings or narration thesis.

## Concrete implementation plan from current code

### 1. Add a versioned render-quality profile

Extend Java and Python `CreativeRenderRequest` with a backward-compatible
`qualityProfile`.

Initial values:
- `STANDARD_1080_V1` — current behavior;
- `ANIME_CLEAN_4K_V1` — experimental final-quality profile.

Null/missing remains `STANDARD_1080_V1` for old persisted requests. Include
`qualityProfile` in Java `creativeRenderRevision(...)` so an otherwise
identical 4K render becomes a distinct persisted revision.

### 2. Make the render canvas resolution-aware

Replace hardcoded 1080x1920 values in video composition and captions with a
resolved profile/canvas.

For `ANIME_CLEAN_4K_V1`:
- canvas: 2160x3840;
- existing 3:4 portrait foreground target: 2160x2880;
- blur radii, caption positions, margins, outlines and fonts scale from the
  current 1080 baseline;
- frame rate remains the original request/native anime frame rate.

Production should render from original source pixels at the final canvas rather
than enlarge the already-compressed 1080 final MP4.

### 3. Add subject-scale controls and stable camera motion

Current `VideoShotEdit` only moves a fixed 3:4 crop horizontally. Add bounded
optional `focusY` and `zoomScale` values so a single important subject can
receive a safe punch-in.

Application invariants:
- clamp crop to source bounds;
- preserve portrait aspect ratio;
- use smooth easing for pans/zooms;
- suppress near-identical crop changes with hysteresis/thresholding;
- do not animate wide/multi-subject shots merely to create movement;
- do not use optical-flow/frame interpolation as a jitter fix.

### 4. Apply picture finishing before ASS captions

Refactor the visual filter path to:

`source crop/scale -> optional cleanup/detail filter -> picture -> ASS captions`.

The local FFmpeg build exposes `cas`, `deband`, `gradfun`, `unsharp`,
`zscale` and `libplacebo`. Benchmark a lightweight deterministic path first,
starting with high-quality scaling plus mild CAS/detail recovery and optional
deband only where gradients actually need it.

Do not sharpen already-burned caption glyphs in the final production design.

### 5. Keep the existing audio master independent

Visual finishing must preserve the accepted audio design/timing. The existing
measured two-pass audio mastering remains authoritative and should not be
resped/resampled because of a 4K visual profile.

### 6. Separate preview/benchmark from final delivery

Before normal production uses cheap previews and premium final renders, add an
explicit render purpose such as:
- `EDITORIAL_PREVIEW`;
- `QUALITY_BENCHMARK`;
- `FINAL_DELIVERY`.

Existing persisted requests default to FINAL_DELIVERY. Only FINAL_DELIVERY should
become the authoritative R2/phone/publication artifact once this split is live.

### 7. Start with a bounded benchmark path

Before changing normal production rendering, create short source94 comparison
ranges from the accepted MP4:
- plain high-quality x2 scale;
- x2 + mild CAS/detail recovery;
- x2 + optional deband where useful;
- later an anime-aware SR candidate if runtime support is practical.

This selects parameters cheaply before a full 86.959-second render.

### 8. Production integration after the benchmark

After a winning profile is accepted:
- render final delivery from original source assets at the final target canvas;
- preserve the accepted 1080 render as a local comparison/base artifact;
- persist quality profile/profile fingerprint in the render identity;
- make final artifact/R2 identity point only at the final-quality file;
- reuse existing CREATIVE_RENDER revision/idempotency semantics rather than
  creating a second queue architecture;
- cache reusable inputs/intermediates so retries do not repeat unrelated
  preprocessing or AI work.

## Enhancement benchmark candidates

The first source94 comparison should use identical story/timing/audio and vary
only the video finishing.

### Candidate 0 — current 1080 control

The exact accepted source94 final MP4.

Purpose:
- establishes the real baseline;
- prevents a larger file/resolution from being mistaken for an improvement.

### Candidate 1 — high-quality deterministic 4K scaler

Planned characteristics:
- 1080x1920 -> 2160x3840;
- high-quality Lanczos/Spline-class scale;
- no AI restoration;
- no color change;
- conservative final encode;
- source FPS preserved;
- existing final audio stream preserved.

Purpose:
- isolates the benefit/cost of 4K delivery dimensions alone.

### Candidate 2 — deterministic anime-clean 4K

Start from Candidate 1 and benchmark only conservative additions such as:
- optional mild debanding where it materially helps gradients;
- mild luma/detail sharpening or contrast-adaptive sharpening;
- no broad denoise by default;
- no saturation/contrast "pop" filter by default.

Exact values must be chosen from visual A/B evidence, not aesthetics guessed in
code.

### Candidate 3 — anime-aware super-resolution experiment

Benchmark at least one anime-aware x2 restoration path:
- Real-ESRGAN AnimeVideo-v3 x2; and/or
- Anime4K x2/DTD-style path if the local runtime supports it safely.

Selection criteria:
- line art;
- hair/eye detail;
- fine textures;
- dark gradients;
- bright gradients;
- motion stability;
- fast action;
- background blur;
- caption/text integrity;
- absence of ringing;
- absence of fake detail;
- absence of frame-to-frame shimmer.

The winner must beat Candidate 1/2 visibly enough to justify dependency and
compute complexity.

## Source94 first validation target

Use the accepted source94 Short:

- source: JJK S03E04 / sourceContentId 94;
- media job: #30;
- artifact:
  `content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4`;
- duration: 86.959s;
- current delivery: 1080x1920, 24000/1001;
- final content SHA-256:
  `28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d`;
- accepted audio: -14.51 LUFS, -1.72 dBTP, 5.8 LU LRA.

Why this is the right benchmark:
- it is already editorially/factually accepted;
- it contains anime line art, action, dark/light material, portrait crops,
  blurred backgrounds, white source captions and orange creator captions;
- its audio can remain identical;
- any perceived difference can be attributed to the finishing stage rather than
  a changed story/render.

Do **not** overwrite job #30 for the experiment.

Generate derived benchmark names/profile identities so each variant remains
independently inspectable.

## Benchmark sequence

### Phase 1 — reference calibration

Before final parameter selection, reattach the user's high-quality reference
Short to the active chat.

Measure/inspect:
- actual resolution and frame rate;
- codec/bitrate/color metadata;
- line-art sharpness;
- edge/ringing behavior;
- local contrast;
- gradient cleanliness;
- saturation/black levels;
- caption sharpness;
- editing/punch/reframe language;
- motion behavior.

The reference is not required to design the architecture, but it **is** required
before claiming that a chosen finish profile matches the intended visual look.

### Phase 2 — representative-range benchmark

Do not process the full 86.959s source94 Short through every expensive
experimental method first.

Choose several representative ranges covering:
- opening action + captions;
- static proof/dialogue;
- portrait face/detail;
- fast action;
- dark gradient;
- bright/high-contrast scene;
- blurred-background composition;
- orange creator captions;
- final question.

Generate short A/B clips or same-frame outputs for Candidate 0/1/2/3.

This dramatically reduces iteration cost while preserving useful evidence.

### Phase 3 — visual quality gate

For identical timestamps compare:
- full-frame view;
- 100%/200% crops around eyes/hair/line art;
- caption edges;
- flat anime gradients;
- dark backgrounds;
- high-motion edges.

Reject any profile with:
- halos/ringing;
- oversharpened eyelashes/hair;
- false texture;
- flicker/shimmer;
- color shift;
- crushed blacks/highlights;
- visible new banding;
- damaged captions;
- subject/framing change.

### Phase 4 — full source94 finish

Only the winning profile is run over the entire Short.

Validate:
- output dimensions;
- duration equality/tolerance;
- frame-rate equality;
- audio stream/loudness unchanged;
- color metadata;
- representative full-timeline frames;
- final file size;
- runtime/resource use;
- R2 implications;
- content/fingerprint identity.

### Phase 5 — production integration

After the source94 result is accepted:
- make the finish profile part of normal creative-render completion;
- persist base/final identities;
- make retries resume from the base master;
- integrate stage/status observability;
- make final artifact access/Telegram point to the finished master;
- add focused tests;
- deploy through the local updater, not GitHub-hosted Actions;
- update the capability index and production SOP.

## Current-laptop resource constraints

The current laptop has 8 GB total RAM and approximately 4 GB allocated to
Docker. Existing creative rendering already belongs to the serialized heavy
compute lane.

4K contains four times the pixels of 1080 vertical output. Therefore:
- 4K finishing must stay serialized with other heavy local media work;
- do not run it concurrently with local WhisperX/video preprocessing;
- keep temporary/intermediate disk use bounded;
- test short representative ranges first;
- do not assume a PyTorch AI SR model can safely coexist inside the current
  media-worker memory envelope.

A lightweight FFmpeg-only finisher is the safest first implementation.

If anime-aware AI SR is materially better, prefer an isolated/runtime-bounded
implementation (for example a portable/NCNN/Vulkan path when validated) rather
than loading another large persistent ML stack into the 4-GB Docker worker.

Paid/cloud GPU is not required for the design and must not be launched without
explicit user approval.

## Encoding direction

First test should keep the current compatibility philosophy:
- H.264/libx264;
- BT.709 / yuv420p;
- native anime FPS;
- quality-oriented CRF/preset benchmark rather than blindly reusing the
  1080-speed preset.

The final 4K CRF/preset is intentionally not locked yet. It should be chosen
after source94 A/B comparison by:
- visible preservation;
- file size;
- wall time;
- YouTube upload practicality;
- R2 temporary-review cost envelope.

Do not increase resolution and then erase the benefit with an unnecessarily
lossy final encode.

## QA / acceptance score

The production finisher is accepted only when all of the following are true:

1. visual improvement is obvious at relevant frames/crops;
2. no meaningful full-motion regression appears;
3. captions are at least as readable as the 1080 baseline;
4. no framing/timing/audio changes occur;
5. no temporal artifacts are introduced;
6. the output is stable on the current hardware path;
7. the final artifact remains inside storage/cost guards;
8. the user's reference-Short visual target is materially closer;
9. source94 viewer-quality score is re-evaluated after finishing rather than
   assuming 4K automatically improves the score.

## Decisions intentionally deferred until the source94 benchmark

Do not lock these before evidence:
- exact sharpening strength;
- exact deband amount;
- Anime4K versus Real-ESRGAN versus deterministic-only production default;
- exact x264 4K preset/CRF;
- whether a separate AI-restored picture master is worth its disk/runtime cost;
- whether post-finish native 4K caption refactor is mandatory based on the first
  prototype's actual text quality;
- whether any color-look adjustment from the reference should become a profile
  parameter.

## Next action

1. retain this design as the accepted implementation direction;
2. before visual-profile tuning, obtain the user's reference Short again in the
   active chat;
3. implement a bounded, local source94 finishing benchmark path that produces
   immutable comparison variants without changing job #30;
4. compare representative ranges first;
5. run the full 86.959s Short only with the selected winner;
6. after acceptance, integrate the finish stage into every generated Short.


## Phase 2 deterministic source94 benchmark — COMPLETE — 2026-10-07

The exact accepted source94 master was used as the immutable control:
- SHA-256:
  `28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d`;
- 1080x1920;
- 24000/1001;
- BT.709 / TV range.

Five 2-second representative windows were selected:
- **hook:** 1.0-3.0s;
- **proof:** 16.0-18.0s;
- **action:** 43.0-45.0s;
- **late:** 75.0-77.0s;
- **end:** 83.0-85.0s.

The deterministic 4K candidates were rendered at:
- 2160x3840;
- source frame rate preserved at 24000/1001;
- BT.709 / TV range preserved;
- yuv420p;
- libx264;
- benchmark encode: veryfast / CRF 15;
- audio disabled intentionally for visual isolation.

Validated candidates:
1. plain Lanczos x2;
2. Lanczos + CAS 0.18;
3. Lanczos + CAS 0.28;
4. Lanczos + light deband + CAS 0.18.

### Measured result

Across representative midpoint frames, normalized edge/acutance measurement
showed the following mean change relative to plain Lanczos:

- CAS 0.18: **+8.68%**;
- CAS 0.28: **+9.36%**;
- deband + CAS 0.18: **+8.42%**.

This metric is not a perceptual quality score, but it agrees with direct frame
inspection:
- CAS 0.18 visibly improves hair, face and anime-line definition over plain
  Lanczos;
- CAS 0.28 adds only a small extra edge increase beyond CAS 0.18 and therefore
  has a worse benefit/ringing-risk tradeoff;
- global debanding does not improve line definition beyond CAS 0.18 and visibly
  smooths texture in some material, so it should not be part of the default
  profile.

Temporal frame-delta measurements on the same two-second windows were nearly
unchanged between Lanczos, CAS 0.18 and CAS 0.28. This is consistent with the
filters being frame-local and did not expose added finishing-induced jitter in
these samples.

The remaining visible jitter target is therefore primarily an **editorial crop /
reframe stability** problem, not a reason to increase frame rate or use a
temporal interpolation filter.

### Deterministic Phase 2 decision

**Preferred deterministic baseline:**

`Lanczos x2 -> CAS strength 0.18`

Keep:
- CAS 0.18 as the lead deterministic final-finishing candidate;
- plain Lanczos as the control;
- CAS 0.28 only as an upper-bound comparison, not the preferred default.

Change:
- remove global debanding from the default profile;
- keep debanding available only when a specific flat-gradient scene proves it
  needs correction.

Do not interpret this result as proof that upscaling the completed 1080 MP4 is
the final production architecture. Phase 2 intentionally tests an already
finished master cheaply. Production remains targeted at direct final-resolution
rendering from the original source/CreativePlan once the finish profile is
accepted.

### Repository implementation

A bounded benchmark endpoint has been added on the active branch:

`POST /api/v1/media/visual-finish-benchmark`

Repository commits:
- endpoint + safety bounds:
  `539d597c81f9a67c2819e61a6b646cc3787cdf58`;
- focused guard tests:
  `43df8572adb38f5898f073ab0240302f54a9d026`.

The endpoint:
- restricts input to generated videos beneath VIDEO_DIR;
- caps one range at 12s and combined source duration at 60s;
- writes outputs outside the authoritative generated-video directory;
- is phone-silent;
- exposes the four deterministic comparison candidates.

**Deployment state:** repository-only. Do not claim this endpoint is live until
the local updater gate has built/tested/deployed it.

### Next phase

Phase 3 should:
1. run the repository implementation through the normal local updater/test gate;
2. use the deployed bounded endpoint on source94 so the real platform path
   matches this prototype evidence;
3. inspect 100% crops and motion for Lanczos versus CAS 0.18;
4. add one anime-aware SR candidate only after checking local runtime feasibility;
5. decide whether the neural/anime-aware candidate beats CAS 0.18 enough to
   justify production complexity.

Do **not** render the full 86.959-second Short in 4K yet.


## Phase 3 deployed runtime validation — COMPLETE — 2026-10-08

Phase 3 moved the bounded finishing benchmark from prototype evidence into the
real deployed Content Platform path and then checked whether anime-aware neural
super-resolution is safe enough to add on the current laptop.

### Deployment validation

The benchmark endpoint/control action was deployed through the normal local
updater gate.

First Phase 3 deployed SHA:
`f209b269d17f48d2c2d5ded726c9869c34d12579`.

Updater evidence:
- 96 Spring tests;
- 0 failures;
- 0 errors;
- control-agent candidate tests passed;
- media-worker notification/review tests passed;
- media-bridge tests passed;
- deployed API, control agent, media worker and PostgreSQL were healthy.

No GitHub-hosted Actions were used.

### Real platform benchmark

Control issue **#1549** called:

`media.visual-finish-benchmark`

against the accepted source94 master using the same five representative
two-second windows and only the two deterministic finalists:
- `lanczos`;
- `cas018`.

The runtime produced 10 real 2160x3840 H.264 clips beneath:

`finish-benchmarks/content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b-f262f56262/`

Lanczos total size across the five clips:
**14,637,523 bytes**.

CAS 0.18 total size across the five clips:
**21,941,677 bytes**.

CAS 0.18 size increase at the same benchmark encode:
**+49.90% total**.

Per-window increases:
- hook: +36.70%;
- proof: +94.87%;
- action: +43.09%;
- late: +67.22%;
- end: +40.01%.

Interpretation:
- CAS materially increases high-frequency information and therefore encoder
  cost;
- the final production CRF/preset/codec decision matters and must not blindly
  reuse the benchmark encode;
- sharper filtering is not free even when the filter itself is computationally
  lightweight.

### Runtime review bridge

The first benchmark outputs lived under an isolated nested benchmark root that
the existing generated-video review resolver could not safely inspect.

Phase 3 added a first-class review artifact type:

`FINISH_BENCHMARK`

with safe nested relative paths confined beneath
`MEDIA_ROOT/finish-benchmarks`.

Repository commits:
- benchmark review root/type:
  `617fad58bcf8751e109c014624089a4af0f4c6d3`;
- control-agent review artifact support:
  `9b4d5ca91a7cdee50ad2c8d350bf3ea8c8b5665d`;
- root/path escape test:
  `bd81fa305b0cbf28ddd502aa16c952b732608214`;
- control review-frame test:
  `7ad42d0ba9a6ee9832d1b4e69ed239410efab79e`.

The follow-up local updater deployment completed at:

`7ad42d0ba9a6ee9832d1b4e69ed239410efab79e`

with the same 96/96 Spring gate and healthy runtime stack.

### Direct inspection of deployed benchmark frames

Real JPEG frames returned by the deployed `review.frames` path were consumed
for:
- Lanczos hook — issue #1553;
- CAS 0.18 hook — issue #1554;
- Lanczos proof — issue #1555;
- CAS 0.18 proof — issue #1556.

Observed result:
- CAS 0.18 provides a modest but visible improvement in character/line-edge
  definition over plain Lanczos;
- creator/source caption glyphs remain clean in the inspected frames;
- no new obvious white halo/ringing defect was seen at the inspected hook/proof
  frames;
- dark material did not show an obvious new crushed-black/color-shift defect;
- the improvement is evolutionary rather than transformative, which is expected
  because both candidates start from the already-compressed 1080 master.

A deployed CAS 0.18 action clip was independently checked with
`review.metadata` through issue #1559:
- 2160x3840;
- 24000/1001;
- 2.002 seconds;
- audio absent by benchmark design;
- size 6,004,029 bytes;
- artifact fingerprint:
  `de3560c9ae7b40f20294bc443a632075d3064da19ccf57694eeba033244d365a`.

Large high-detail 4K frame payloads can exceed the GitHub control-comment
transport/parser comfort zone. This is a review transport limitation, not a
video-generation failure. The hook/proof runtime frames plus the Phase 2 direct
action-frame inspection provide sufficient evidence for the deterministic
decision.

### Anime-aware SR feasibility on the current laptop

Phase 3 did **not** run Real-ESRGAN or Anime4K locally.

That is an intentional current-machine NO-GO, not an untested assumption that
neural SR is inferior.

Current runtime facts:
- laptop RAM: 8 GB;
- Docker allocation: approximately 4 GB;
- normal media-worker image installs CPU-only PyTorch;
- no production Vulkan/Anime4K runtime is currently installed;
- previous heavy-overlap testing has produced real `Cannot allocate memory`
  failures;
- platform policy already requires one serialized heavy media lane.

Forcing Real-ESRGAN CPU inference into the current Docker worker would add
another memory-intensive model path and likely make full-video 4K finishing
impractically slow. Adding Anime4K would require a new Vulkan/runtime dependency
that is absent today.

Decision:
- **do not add neural/anime-aware SR to the current local production worker**;
- do not spend a paid cloud GPU merely to satisfy this benchmark;
- reconsider anime-aware SR on materially stronger local hardware or during a
  separately approved GPU experiment;
- CAS 0.18 remains the accepted current-machine deterministic winner.

No paid/cloud GPU was launched in Phase 3.

### Phase 3 winner

For the current hardware and current source94 experiment:

`Lanczos x2 -> CAS 0.18`

is the accepted technical finishing profile to take into the first full-length
derived source94 test.

This does **not** make “upscale the completed 1080 MP4” the final production
architecture. It only chooses the finishing behavior for the controlled
full-length validation.

The intended eventual production path remains:
- locked CreativePlan;
- original source assets;
- final-resolution composition;
- stable subject-aware editorial reframing;
- conservative CAS-style finishing;
- native final-resolution captions;
- accepted audio master;
- final encode.

### Next phase

Phase 4 should create exactly one separate full-length derived source94 finish:
- input remains immutable job #30;
- output is a new non-authoritative comparison artifact;
- 2160x3840;
- native 24000/1001;
- Lanczos x2 + CAS 0.18;
- accepted source94 audio preserved/muxed without changing editorial timing;
- no overwrite of job #30;
- no R2/publication promotion until the result passes QA.

Phase 4 validation must compare:
- duration/timestamp equality;
- frame-rate/color contract;
- final audio identity/loudness;
- representative full-timeline frames;
- file size and wall time;
- caption integrity;
- any visible halos/shimmer;
- perceived improvement versus the 1080 control and the supplied reference
  quality target.

The editorial-polish work (subject scale, crop/reframe stability, static-beat
compression) remains a separate required layer and is **not** considered solved
by CAS/upscaling.



### Phase 4 first full-master attempt: valid media, post-encode control failure — 2026-10-08

The first full-length source94 CAS 0.18 pass produced a valid isolated 4K media
artifact but the HTTP action returned 500 after the encode.

Validated artifact:
- 2160x3840;
- 24000/1001;
- 86.959s exactly;
- audio present;
- 197,026,883 bytes;
- accepted loudness unchanged exactly at -14.51 LUFS / -1.72 dBTP /
  5.8 LU LRA / -25.12 LUFS threshold.

Representative hook/proof/late/end frames were consumed from the actual
FINISH_MASTER artifact and pass visual inspection for caption integrity,
expected composition, color/black behavior and conservative CAS detail
recovery. The high-detail action frame hit the known GitHub comment payload
transport ceiling; Phase 2/3 had already validated that same action range under
the same filter.

Therefore do **not** rerun the expensive 4K encode merely because the first
control response failed.

Recovery contract:
- revalidate the immutable source SHA first;
- if an isolated finish master already exists, validate its duration, native
  frame rate, 2160x3840 resolution and audio presence;
- hash it;
- return it as `reusedExisting=true`;
- never overwrite it automatically;
- post-encode probe/hash gets bounded retries for transient host/bind-mount
  settling.

Recovery implementation:
- `5f25a10f7f2d1f989ad200cfc6952da1b5cf94ab`;
- focused tests:
  `29a200640d31856c93b1a6c1809463f3201e24aa`.

This recovery patch must pass deployment before Phase 4 can be called complete.


## Phase 4 full-length source94 finishing validation — COMPLETE — 2026-10-08

Phase 4 is complete. The accepted deterministic finishing profile was exercised
over the entire source94 Short and the resulting isolated master passed the
technical quality gate.

### Authoritative control input

The input remained the accepted job #30 1080 master:

`content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4`

Input SHA-256:

`28e30272f806ea3a36f42e6bb089170ce228de0896701ef9d20d956225a65b2d`

The input/job #30 file was not overwritten or mutated.

### Phase 4 comparison master

Output:

`finish-masters/content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b-4k-cas018-phase4.mp4`

Profile:
- 2160x3840;
- Lanczos x2;
- CAS strength 0.18;
- libx264;
- CRF 15;
- veryfast;
- yuv420p;
- BT.709 / TV range;
- native 24000/1001 cadence;
- accepted AAC audio stream copied without re-encoding.

Final output SHA-256:

`acf2058100d1bfb95ea3541f349992b32aa24ed2b4e7782a9bcdac8e0f1f29ef`

Review-artifact fingerprint:

`0845817ef7630c2e31917bc9add01f6e912ae51c2485a6687ac2b6282c4257b7`

Validated metadata:
- duration: **86.959s** — exactly the accepted source94 duration;
- resolution: **2160x3840**;
- frame rate: **24000/1001**;
- audio present: **yes**;
- size: **197,026,883 bytes** (~187.90 MiB);
- source accepted master size: 35,698,219 bytes (~34.04 MiB);
- size ratio: ~**5.52x**;
- size increase: ~**451.9%**;
- average total file bitrate: ~**18.13 Mb/s**.

The large size is a benchmark/mastering-quality result, not yet the final
production delivery target. Encoder/preset/CRF optimization remains required
before this profile becomes the default for every Short.

### Audio preservation

Final Phase 4 loudness review returned exactly the accepted source94 values:

- integrated loudness: **-14.51 LUFS**;
- true peak: **-1.72 dBTP**;
- loudness range: **5.8 LU**;
- threshold: **-25.12 LUFS**.

This matches the accepted source94 master because Phase 4 uses `-c:a copy`.
No audio remaster, respeed, resample or lossy second-generation AAC encode was
introduced.

### Full-timeline visual QA

Real FINISH_MASTER frames were consumed from the generated full master at:
- hook;
- proof/verdict-one material;
- late verdict material;
- ending.

They preserve:
- caption integrity;
- expected composition;
- expected black/color behavior;
- conservative line/detail recovery;
- no obvious new halo/ringing defect in the consumed frames.

The high-detail action-frame control response exceeded the known GitHub
control-comment payload/parser comfort zone. This was a transport limitation,
not a media failure. The same action region and CAS 0.18 behavior had already
passed direct Phase 2/3 bounded visual inspection.

Technical conclusion:
- CAS 0.18 remains an acceptable conservative current-machine finish;
- the gain is real but not transformational when applied to an already-compressed
  1080 master;
- this validates the filter behavior, not the final production architecture.

### Runtime and recovery result

The first full encode control issue #1570 began processing at approximately
18:53:13Z and returned its post-encode failure at approximately 18:57:49Z:
about **4m36s end-to-end control wall time** for the first complete 86.959s 4K
pass plus failed post-encode finalization.

The media artifact itself was already complete and valid. The first failure was
therefore correctly treated as a post-encode control/finalization problem rather
than a reason to waste another full 4K encode.

Recovery hardening now:
- validates the immutable input SHA;
- recognizes an existing isolated finish master;
- validates duration, native frame rate, 2160x3840 resolution and audio;
- hashes the existing output;
- returns `reusedExisting=true`;
- never silently overwrites or re-encodes an existing valid finish master;
- retries transient post-encode probe/hash settling.

A second bug was found after recovery deployment: the route supplied
`elapsedSeconds` to `complete_media_task()` even though the task helper already
generates that field. This caused a post-validation TypeError only; the media
remained valid.

Fixes:
- recovery implementation:
  `5f25a10f7f2d1f989ad200cfc6952da1b5cf94ab`;
- recovery tests:
  `29a200640d31856c93b1a6c1809463f3201e24aa`;
- safe finalization error detail:
  `a09c66f8d08ad6b0c827af21e159d17df30bd61d`;
- duplicate elapsedSeconds fix:
  `62e75f8ba8221c8f84b74bf162ff448739471413`;
- completion-metadata regression test:
  `05cf6d476535a8dafd4f909b267934dd6f6e8954`.

Final deployed SHA:

`05cf6d476535a8dafd4f909b267934dd6f6e8954`

The normal local updater gate passed again:
- **96 Spring tests**;
- **0 failures**;
- **0 errors**;
- control-agent tests;
- media-worker notification/review/visual-finishing tests;
- media-bridge tests;
- healthy deployed stack.

Final recovery control issue #1599 returned HTTP 200 in **1.247s** with
`reusedExisting=true` and the exact output SHA-256 above. This proves the
expensive 4K work is not repeated after a post-encode control failure.

Final repeat QA:
- loudness issue #1601: PASS;
- metadata issue #1602: PASS;
- an earlier metadata attempt #1600 failed only because the control-agent
  GitHub-comment transport received a transient connection-refused error.

### Phase 4 acceptance

**PASS as a technical finishing experiment.**

Do not yet promote this file into the authoritative rendered-Short/R2/publication
identity. It remains an isolated local comparison master.

Do not change the existing 8.0 viewer score solely because the raster is now 4K.
The existing editorial weaknesses are still present because Phase 4 intentionally
did not alter cuts, subject scale, crop tracking, captions, story or runtime.

### Phase 5 direction

The next work should turn the successful experiment into reusable production
architecture rather than repeatedly post-upscaling completed 1080 MP4s.

Phase 5 should:
1. add safe temporary user/review access for FINISH_MASTER when a full-file A/B
   is needed without making it authoritative;
2. introduce a versioned final-quality profile such as `ANIME_CLEAN_4K_V1`
   into the normal creative-render identity;
3. render the final delivery from the locked CreativePlan and original source
   assets at the final target canvas where practical;
4. make captions resolution-aware/native at 2160x3840 instead of relying on
   enlarged 1080 glyphs;
5. keep accepted audio mastering independent and preserve it through final mux;
6. persist base-master versus finished-master identity and make retries resume
   from the latest valid expensive stage;
7. integrate the separate editorial-polish layer: subject occupancy/punch-ins,
   stable crop/reframe motion with hysteresis/easing, and repair of
   low-information static stretches;
8. benchmark encoder settings so the ~188 MiB Phase 4 experiment is not adopted
   blindly as the normal delivery footprint;
9. only after a production-path source94 render passes viewer QA should final
   artifact/R2/publication identity switch to the new finished master.



## Further-than-4K versus GOT-like perceived finish — 2026-10-08

User goal clarification: the target is not merely a higher nominal resolution.
The desired result is for the generated Short to have the same **perceived
crispness/polish** as the Game of Thrones reference.

Current evidence already proves those are different problems:
- the GOT reference download is only 720x1280 yet appears materially crisper
  than the current Maki output;
- source94 Phase 4 is already 2160x3840 and still does not fully reach that
  perceived finish;
- therefore another blind 2x enlargement to 4320x7680/8K is not expected to
  close the gap by itself.

### Decision

Do **not** make 8K delivery the next default target.

Technically, the renderer can be extended to create an 8K-class vertical raster,
but doing that from the already-compressed 1080 or derived 4K master would
mostly:
- multiply file size and encode cost;
- enlarge existing softness/compression artifacts;
- sharpen already-burned 1080 captions rather than create new source detail;
- offer little additional phone-viewing benefit.

The preferred path toward the GOT-like finish is:

1. **Return to original source assets.**
   Re-render the locked CreativePlan from the original episode clips rather than
   enlarging the finished 1080 MP4.
2. **Perform source-aware enhancement before composition/caption burn.**
   Benchmark anime-oriented restoration/upscaling on source footage itself
   (e.g. Anime4K/Real-ESRGAN AnimeVideo-v3 or another validated equivalent)
   rather than after captions/background/compositing are baked together.
3. **Compose directly at 2160x3840.**
   Source crop/reframe, blur background, overlays and effects should be produced
   at the final canvas resolution.
4. **Render captions natively at 2160x3840.**
   Do not upscale burned 1080 glyphs.
5. **Improve subject occupancy/editorial framing.**
   The GOT/JJK references often make the important face/body/action occupy more
   useful screen area. This perceived-detail gain is as important as the scaler.
6. **Use conservative local-detail finishing.**
   CAS/sharpness, deblock/deband and local contrast should be source/shot-aware;
   avoid global saturation/contrast changes that damage anime line art or SDR
   color.
7. **Use a higher-quality final encode rather than bitrate alone.**
   Benchmark slower encode settings and delivery bitrate/codec so recovered
   detail survives YouTube recompression.
8. **Keep native anime cadence.**
   Do not copy the GOT download's 60 fps; low visible jitter must come from
   stable crop tracking and editorial motion, not synthetic interpolation.

### Optional >4K use

8K can still be useful as a **bounded supersampling experiment**, especially for
vector/text/effect layers:
- render selected ranges or graphics at 4320x7680;
- downsample once to the 2160x3840 delivery master;
- compare against native 4K for edge cleanliness.

This is not intended as an 8K upload target and should be accepted only if the
downsampled 4K result is visibly better.

### Next quality experiment

For source94, the most informative comparison is now:

A. current Phase 4 post-upscaled 4K master;
B. direct-from-original-source 2160x3840 render with native 4K captions and
   CAS 0.18;
C. the same direct 4K render with one anime-aware source-restoration candidate
   on representative source clips;
D. optionally, one short 8K-supersampled -> 4K-downsampled range if B/C still
   show aliasing/softness.

Judge the candidates against the GOT/JJK references on:
- face/line acutance;
- subject occupancy;
- caption edge quality;
- temporal stability;
- halo/ringing/shimmer;
- gradients/banding;
- source-detail preservation;
- file size and render cost.

The success criterion is **GOT-like perceived polish at 4K delivery**, not the
largest output dimensions.


## Phase 5A — bounded visual-retention / GOT-style scene test — ACTIVE — 2026-10-08

The next quality milestone is intentionally **not** another whole-Short or
whole-episode render.

User goal:
> even when the underlying story beat is only moderately interesting, the anime
> shot should remain visually capturing enough that composition/finish itself
> helps retain the viewer.

This makes **visual retention** a first-class target alongside story retention.

### Locked source94 test slice

Use the existing authoritative source94 / `maki-three-verdicts` final-plan
**scenes 5–12 inclusive**.

These scenes total **29.339 seconds**, giving an approximately 30-second test
without cutting any source-audio utterance or narration beat in half.

| Plan scene | Type | Original source window | Planned duration | Test purpose |
| ---: | --- | --- | ---: | --- |
| 5 | SOURCE_AUDIO | 719.660–722.642 | 2.982s | Mai final request / emotional close material |
| 6 | NARRATION_OVER_SOURCE | 723.182–728.182 | 5.000s | Maki/Mai aftermath / portrait subject emphasis |
| 7 | SOURCE_AUDIO | 845.443–846.824 | 1.381s | capture-order dialogue / speaker framing |
| 8 | SOURCE_AUDIO | 853.409–856.203 | 2.794s | Naoya threat / face emphasis |
| 9 | NARRATION_OVER_SOURCE | 894.353–899.353 | 5.000s | armed Kukuru surround / multi-subject composition |
| 10 | NARRATION_OVER_SOURCE | 1059.600–1066.600 | 7.000s | Hei attack / high-motion framing stress test |
| 11 | NARRATION_OVER_SOURCE | 1266.016–1270.016 | 4.000s | Naoya setup / premium portrait treatment |
| 12 | SOURCE_AUDIO | 1279.703–1280.885 | 1.182s | “Ain’t no Toji!” close/punch-in payoff |

The corresponding accepted final-Short window is approximately **32–62
seconds**, confirmed by direct final-video frame inspection:
- ~32s: Maki portrait / creator caption;
- ~38s: source-dialogue speaker portrait;
- ~50s: impact/smoke action;
- ~56s: extreme-eye detail;
- ~62s: active Maki/Naoya fight composition.

This is a stronger test than an arbitrary contiguous episode range because it
contains:
- face close-ups;
- emotional material;
- original source dialogue;
- creator narration/captions;
- dark/warm interiors;
- smoke/impact detail;
- extreme close detail;
- multi-character action;
- large framing changes.

### Three required comparison variants

**A — CURRENT_BASELINE_1080**
- same eight locked scenes;
- original source assets;
- current renderer/framing/caption behavior;
- 1080x1920;
- native 24000/1001;
- existing narration/source-audio design.

**B — CLEAN_4K_CONTROL**
- identical story/timing/framing to A;
- 2160x3840 target;
- native final-resolution composition/captions where implemented;
- Lanczos/CAS 0.18 remains the deterministic finishing control;
- no GOT-style editorial reframing.

**C — VISUAL_RETENTION_GOT_V1**
- identical story, dialogue, narration and semantic scene order;
- direct-from-source 2160x3840 render;
- deliberately stronger portrait composition;
- subject occupancy increased when one person is clearly dominant;
- reaction/action shots reframed around the semantic focal subject;
- multi-character action preserved with shot splitting or controlled
  pan/reframe rather than blind crop;
- stable/eased crop motion with no detector-driven jitter;
- premium local contrast/detail separation without fake HDR or global
  saturation boost;
- native-resolution caption treatment;
- no fake 60 fps.

Optional neural restoration remains a **fourth** candidate only if Variant C
still lacks source detail. It is not required to prove the visual-language
concept.

### Visual-retention acceptance rubric

Score each version independently on 0–10 for:
1. immediate visual pull;
2. subject dominance / useful screen occupancy;
3. eye guidance / visual hierarchy;
4. perceived sharpness and premium finish;
5. dark/gradient readability;
6. motion/crop stability;
7. caption integration;
8. **watchability without relying on story interest**.

The last metric is the primary Phase 5A decision criterion.

A successful C variant should make the viewer feel that simply watching the
frames/motion is rewarding, even if they are not yet emotionally invested in
the argument.

### Non-goals

This test does not:
- rewrite the Short;
- change the thesis;
- change the verified transcript;
- change source timing;
- require a full 86.959-second rerender;
- require 8K delivery;
- require a paid GPU.

If the 30-second C variant materially beats A/B, then the corresponding
composition/framing/finishing rules become candidates for normal production
integration.


## Phase 5A composition proof — A vs C rendered and visually validated — 2026-10-08

The first bounded visual-retention comparison has now been rendered from the
**original source episode**, not from the completed 1080 Short.

### Variant A — current renderer baseline

Output:
`generated/videos/source94-phase5a-A-current-baseline-1080.mp4`

Control render:
- issue #1637;
- HTTP 200;
- actual duration: **33.709s**;
- 1080x1920;
- 24000/1001;
- size: **16,138,564 bytes**.

A keeps the current materialized `videoShotEdits`, which means the shot-aware
path normally places a 3:4 portrait foreground over a blurred 9:16 background.

### Variant C — first visual-retention / GOT-style composition prototype

Output:
`generated/videos/source94-phase5a-C-visual-retention-got-v1-1080.mp4`

Control render:
- issue #1640;
- HTTP 200;
- actual duration: **33.709s**;
- 1080x1920;
- 24000/1001;
- size: **17,393,034 bytes**.

C preserves the same story/audio semantics and source windows but suppresses the
automated shot-edit list so scene-level framing is deterministic:
- COVER_CROP on single-subject/detail/impact scenes;
- PORTRAIT_CENTER only where the surrounding group or two-character action
  geography materially matters.

The C file is only ~7.8% larger than A at the same renderer/encode settings.
That size difference is incidental; the important change is composition.

### Matched visual evidence

Real JPEGs from the generated A and C files were compared at identical output
timestamps.

**~7s — Mai portrait**
- A (#1643): Mai appears inside the existing 3:4 foreground composition with
  blurred fill above/below.
- C (#1651): Mai and the ocean/cloud background occupy the complete phone
  canvas; her face/body become the unmistakable focal subject.
- Result: **C materially stronger** for visual pull and subject dominance.

**~10.6s — capture-order speaker**
- A (#1657): safe medium framing retains part of a side guard and leaves the
  speaker less dominant.
- C (#1661): the speaker fills far more of the vertical canvas and the face
  becomes the immediate visual anchor.
- Result: **C materially stronger** when dialogue semantics belong to the
  central speaker. The loss of some side-character context is acceptable for
  this beat.

**~18.6s — Maki surrounded**
- A (#1659) and C (#1663) intentionally remain effectively the same
  PORTRAIT_CENTER composition.
- Reason: the armed people surrounding Maki are factual/visual context. Blindly
  tightening this shot would weaken the evidence.
- Result: **wide-safe treatment correctly preserved**.

**~21.6s — smoke/impact**
- A (#1660): impact is shown in the 3:4 foreground with blurred fill.
- C (#1664): the impact texture fills the 9:16 canvas.
- Result: **C more immersive** and less template-like.

**~24s — violent aftermath/structure**
- A (#1646): clear but visibly presented inside the blurred-fill composition.
- C (#1654): source imagery fills the display.
- Result: **C stronger visual presence**.

**~29s — extreme eye detail**
- A (#1647): eye detail is already strong but still embedded inside the
  foreground/blur treatment.
- C (#1655): the eye becomes full-canvas visual texture.
- Result: **C materially stronger** as an attention-holding detail shot.

**~32.6s — two-character debris action**
- A (#1648) and C (#1656) intentionally retain the same wide-safe portrait
  treatment.
- Reason: both fighters and debris/action geography matter.
- Result: **do not force tighter crop** merely for subject size.

The same-content matched-frame evidence validates the main creative hypothesis:

> **Subject occupancy and deliberate composition can make the exact same
> anime/story beat materially more visually rewarding without changing its
> story or timing.**

### Important limitation

This is **not yet the final GOT-quality proof**.

Variant C currently changes only the visual-language lever that the existing
renderer can express safely:
- full-canvas COVER_CROP vs safe 3:4 blurred-fill portrait;
- scene-specific preservation of wider context.

It does not yet include:
- 2160x3840 native composition;
- native 4K captions;
- per-shot zoomScale/focusY;
- eased punch-ins;
- hysteresis-controlled crop tracking;
- source-aware anime restoration;
- slower/final delivery encode tuning.

The current result therefore proves **the direction**, not the final ceiling.

### Phase 5A decision

**PASS — continue.**

Do not revert to one global safe framing policy for every anime shot.

Future visual-retention logic should choose among at least:
- dominant-subject full-canvas portrait;
- group/context-preserving portrait;
- wide/action-geography preservation;
- detail/impact full-canvas treatment.

The strongest next comparison is the same A/C pair at the accepted 4K finishing
level, followed by controlled zoom/easing only if the 4K composition still
needs more visual momentum.

### Next operational need

The test files are local GENERATED_VIDEO artifacts, not authoritative media-job
outputs. Current R2 `media.rendered-access` is tied to completed rendered jobs,
so there is no approved whole-file temporary access path for these ad-hoc A/C
comparison outputs yet.

Next phase should add one guarded temporary review-access capability for
explicitly selected local comparison artifacts, preserving:
- local authority;
- private R2;
- short TTL;
- storage/operation cost guards;
- no publication/R2-authoritative promotion.

That will let the user watch A and C directly before the production renderer is
changed globally.


## Phase 5B — bounded anime color-grading experiment — PLANNED — 2026-10-08

The user explicitly wants to test whether the successful ~30-second
visual-retention composition can gain additional **premium perceived quality**
through color/tonal finishing.

The target is not to copy the Game of Thrones live-action color palette.
The target is to reach a similarly deliberate/premium **finish quality** while
preserving the authored anime palette and line art.

### Test source

Use the already-rendered source94 Phase 5A C composition as the editorial
reference:

`source94-phase5a-C-visual-retention-got-v1-1080.mp4`

For the production-accurate test, rebuild the same locked scenes 5–12 from the
original episode source and apply the picture grade **before caption burn**.

Do not grade the final burned-caption raster as the preferred production path,
because that would also alter the intended caption yellow/orange/white colors.

### Required grade variants

**G0 — UNGRADED_CONTROL**
- current C composition;
- authored source color unchanged;
- establishes the visual baseline.

**G1 — PREMIUM_SDR_LIGHT**
- restrained luma S-curve;
- slightly deeper blacks without crush;
- slight midtone/subject lift;
- gentle highlight shoulder;
- modest saturation/vibrance increase;
- no global hue shift;
- no fake HDR.

**G2 — PREMIUM_SDR_CINEMATIC**
- same safety rules as G1;
- somewhat stronger local tonal separation;
- slightly richer color density;
- optional very subtle cool-shadow / warm-highlight bias only where the scene
  supports it;
- still preserves anime black line work and authored character colors.

The exact numeric filter values are intentionally not production-locked until
the bounded visual A/B is reviewed.

### Guardrails

Color grading must:
- preserve BT.709 SDR;
- preserve TV-range output;
- avoid black crush;
- avoid clipped highlights;
- avoid oversaturated reds/yellows/skin/hair colors;
- avoid frame-to-frame auto-level or auto-contrast behavior that could flicker;
- avoid per-frame white-balance changes;
- preserve line-art edge contrast;
- preserve caption colors by grading picture before captions;
- preserve native 24000/1001 cadence;
- not change audio/timing/story/framing.

### What to judge

Score G0/G1/G2 on:
1. subject/background separation;
2. face/eye visual pop;
3. shadow readability;
4. highlight cleanliness;
5. color richness without oversaturation;
6. anime line-art integrity;
7. temporal stability;
8. premium/GOT-like perceived finish;
9. whether the grade makes an otherwise ordinary beat more enjoyable to watch.

### Acceptance rule

The winning grade must look clearly better than G0 in motion, not merely in one
hero frame.

If G1/G2 only look "more processed" rather than more premium, keep G0 and do not
force a production color grade.

After a winner is selected at 1080, apply that same grade logic in the native-4K
pipeline before captions and final encode.


## Phase 5B color-grading result — G3 RICH wins bounded test — 2026-10-08

The bounded source94 visual-retention scene now has a validated picture-grade
comparison on the already-accepted Phase 5A C composition.

### Grade implementation

CreativeRenderRequest now supports:

`pictureGrade`

Accepted deterministic profiles:

- `NONE`;
- `PREMIUM_SDR_LIGHT`;
- `PREMIUM_SDR_CINEMATIC`;
- `PREMIUM_SDR_RICH`.

The grade is applied to the anime/source picture **before framing/composition and
before ASS caption burn**. Caption colors therefore remain authoritative and are
not recolored by the picture grade.

Current deterministic filters:

`PREMIUM_SDR_LIGHT`
- luma curve: 0/0, 0.18/0.15, 0.50/0.52, 0.82/0.86, 1/1;
- saturation: 1.055.

`PREMIUM_SDR_CINEMATIC`
- luma curve: 0/0, 0.18/0.13, 0.50/0.525, 0.82/0.885, 1/1;
- saturation: 1.085.

`PREMIUM_SDR_RICH`
- luma curve: 0/0, 0.18/0.11, 0.50/0.535, 0.82/0.900, 1/1;
- saturation: 1.110.

All profiles preserve the existing SDR BT.709 / TV-range encode contract and do
not introduce frame-adaptive grading, fake HDR, synthetic frame-rate conversion
or automatic white-balance behavior.

### Bounded artifacts

G0 control:
- `source94-phase5a-C-visual-retention-got-v1-1080.mp4`;
- 33.709s;
- 1080x1920;
- 24000/1001;
- 17,393,034 bytes;
- fingerprint:
  `a577a0c745a1194bca54f9c98370642c19a8389fed28910336a64e784ffda12e`.

G1 light:
- `source94-phase5b-G1-premium-sdr-light-1080.mp4`;
- 33.709s;
- 1080x1920;
- 24000/1001;
- 19,817,032 bytes;
- fingerprint:
  `5912f26cb46ed30df804651794625e97a9284af96b058262dd62a58d6429bd5a`.

G2 cinematic:
- `source94-phase5b-G2-premium-sdr-cinematic-1080.mp4`;
- 33.709s;
- 1080x1920;
- 24000/1001;
- 20,607,514 bytes;
- fingerprint:
  `0cab8063c5148ba4ae952808dbe7ccace80acba4c138b11b6fa2bfd8bf0e4364`.

G3 rich:
- `source94-phase5b-G3-premium-sdr-rich-1080.mp4`;
- 33.709s;
- 1080x1920;
- 24000/1001;
- 21,178,862 bytes;
- fingerprint:
  `cf1682eeefd35d14bc9c7c032e5e2603423633aac3668bb9ae278910a44a8e33`.

### Visual review result

Matched real generated frames were inspected at identical timestamps.

At ~7.1s (Mai portrait):
- G1 is only a small change over G0;
- G2 adds useful depth/color density;
- G3 gives the strongest subject/background separation and richer clothing/hair
  color while preserving facial line work.

At ~10.6s (central dialogue portrait / darker interior):
- G3 deepens the warm interior and increases face/uniform separation without
  visibly losing the anime facial line structure or white-uniform detail.

At ~21.6s (smoke/impact):
- G2/G3 increase tonal separation in the beige smoke structure;
- G3 remains readable and does not visibly crush the black debris marks.

At ~29.1s (extreme eye):
- G3 gives the iris more density and the sclera/background more contrast while
  preserving the eye line art.

At ~32.6s (two-character debris action):
- G3 gives the brown debris/wall and clothing stronger separation while both
  fighters/action geography remain readable.

The higher-detail Maki-surrounded frame exceeded the GitHub comment-payload
comfort limit during review, but the grading filter is deterministic/global
rather than adaptive. No frame-to-frame automatic exposure/contrast behavior
exists, so that transport limit does not introduce a temporal-grade uncertainty.

### Phase 5B decision

**PASS — `PREMIUM_SDR_RICH` is the current bounded winner.**

Why:
- G1 is too subtle to justify a dedicated production profile;
- G2 is clearly better than control;
- G3 provides the strongest visual-retention gain in the tested portrait,
  impact, eye-detail, dark-dialogue and action frames without an obvious
  line-art or readability failure.

G3 is still bounded/experimental. Do **not** apply it to the full source94 Short
yet.

The next visual-retention work should continue on this same ~33.7s test artifact
and focus on:
1. controlled punch-ins / zoom scale;
2. eased camera movement;
3. focusY / vertical subject positioning;
4. stable subject tracking with hysteresis;
5. native 4K composition/captions;
6. CAS/detail finishing;
7. temporary whole-file review access so the user can watch the complete
   variants directly.

Only after those improvements plateau should the winning stack be considered for
the full Short.

### Deployment/recovery note

The first Phase 5B deployment attempt was interrupted by an updater-log
concurrency race while a status read and the old updater both accessed
`updater.log`.

Fix:
- updater log writes now open with read/write sharing;
- commit:
  `69a67349ce76e3fda7fca2693191487c81a63921`.

Current deployed head:
`e5a04bd1a9a4314bf0f86cc75cb9210465e2fb31`.

The local updater gate again passed:
- 96 Spring tests;
- 0 failures/errors;
- focused media-worker grading tests;
- media-worker notification/review tests;
- media-bridge tests;
- healthy deployed stack.



## Phase 5C — selective eased camera motion PASS — 2026-10-08

The next bounded visual-retention layer has been validated on the same source94
~33.7-second test scene.

The starting point remained the Phase 5B winner:
- composition: `VISUAL_RETENTION_GOT_V1`;
- grade: `PREMIUM_SDR_RICH`;
- 1080x1920;
- 24000/1001;
- identical story/audio/caption semantics.

### New camera contract

The media worker now supports bounded scene-level VIDEO camera metadata:

- `focusX`: normalized 0.0–1.0;
- `focusY`: normalized 0.0–1.0;
- `zoomScale`: 1.0–1.15;
- VIDEO motion:
  - `STATIC`;
  - existing `PAN_LEFT` / `PAN_RIGHT` for portrait framing;
  - new `PUSH_IN`;
  - new `PULL_OUT`.

`PUSH_IN` and `PULL_OUT` are intentionally restricted to
`COVER_CROP` scenes and require `zoomScale > 1.0`.

The scale motion uses a deterministic smoothstep easing curve rather than a
linear or detector-per-frame zoom:

`p * p * (3 - 2p)`

This means the camera starts and settles gently instead of snapping into motion.

No optical flow, fake 60-fps interpolation, or frame-adaptive detector tracking
is involved.

### Phase 5C D variant

Request:
`docs/short-production-runs/2026-10-08-source94-phase5c-eased-camera-render.json`

Output:
`source94-phase5c-D-g3-eased-camera-1080.mp4`

Metadata:
- duration: **33.709s**;
- resolution: **1080x1920**;
- frame rate: **24000/1001**;
- size: **22,348,525 bytes**;
- review fingerprint:
  `af0c2aac4880f2c6afbf86716b7c842362a43f46af0bf3ccf60d9c166bbc2388`.

Control render issue: **#1750** — HTTP 200.

### Selective treatment

The rule is deliberately **not** “zoom every shot”.

Selective PUSH_IN treatment:
- scene 0: 1.045x target;
- scene 1: 1.075x target;
- scene 2: 1.055x target;
- scene 3: 1.060x target;
- scene 5: 1.035x target;
- scene 6: 1.045x target.

Untouched wide/context scenes:
- scene 4 — Maki surrounded by the armed group;
- scene 7 — two-character debris/action geography.

This preserves factual/action context while giving single-subject/detail beats
more visual momentum.

### Matched-frame comparison against G3

Real generated G3/D frames were inspected at identical output times.

**~7.1s — Mai portrait**
- G3 issue #1752;
- D issue #1757.
- D moves the face/body materially closer without clipping hair, jaw, clothing
  or the useful sea/cloud depth.
- Result: **D stronger visual pull**.

**~10.6s — capture-order speaker**
- G3 #1753;
- D #1758.
- D increases face/torso dominance while source-dialogue caption placement
  remains readable.
- Result: **D stronger subject authority**.

**~21.6s — smoke/impact**
- G3 #1754;
- D #1759.
- The deliberately smaller 1.035x motion remains subtle; impact structure stays
  readable.
- Result: safe / no over-zoom.

**~29.1s — extreme eye detail**
- G3 #1755;
- D #1760.
- D adds a small additional eye-scale increase without visibly clipping the
  eyelid/iris structure.
- Result: **D stronger attention detail** without an obvious overcrop.

**~32.6s — two-character debris action**
- G3 #1756;
- D #1761.
- Composition is intentionally unchanged because scene 7 remains
  PORTRAIT_CENTER / STATIC.
- Result: action geography preserved.

No inspected D frame showed:
- subject clipping caused by the new bounded zoom;
- caption-color damage;
- new black crush;
- obvious line-art breakage;
- accidental zoom on context-critical wide shots.

The motion itself is deterministic/eased from one stable focus point per scene,
so it does not contain frame-to-frame detector jitter.

### Phase 5C decision

**PASS — keep selective eased camera motion as part of the bounded winner.**

Current best bounded visual stack:

`VISUAL_RETENTION_GOT_V1 composition`
→ `PREMIUM_SDR_RICH`
→ selective smoothstep `PUSH_IN` on dominant-subject/detail beats.

Do not yet apply it to the full 86.959-second source94 Short.

### Deployment

Implementation:
- bounded scene camera motion:
  `b215be862444008ed55f25338fc54978af2110cc`;
- focused visual-camera tests:
  `813103c209baa0ec448b2f6cb674a71f13213362`;
- local-updater test gate:
  `1d9af4972ea4d6e46f66b68373e3a4277f3278a1`;
- D request:
  `9da2117a2a5a95a342ba741756501941d117fbca`.

Deployed SHA:
`9da2117a2a5a95a342ba741756501941d117fbca`.

The normal local updater gate passed and the deployed stack is healthy.

### Next bounded quality phase

Continue on this same 33.709s scene.

Next highest-value work:
1. native 2160x3840 composition rather than 1080 composition followed by
   post-upscale;
2. resolution-aware/native 4K captions;
3. preserve G3 grade before caption burn;
4. preserve selective eased camera treatment;
5. CAS 0.18/detail finishing at the final canvas;
6. benchmark final encoder settings;
7. guarded whole-file review access so the user can directly watch the
   comparison variants.

Only after the bounded 4K stack is visually accepted should any of these
changes be promoted to the full Short.

## Phase 5D — native 4K bounded finishing implementation — 2026-10-08

Phase 5D keeps the accepted source94 Phase 5C editorial content unchanged and
changes only the technical render profile.

Bounded request:
`docs/short-production-runs/2026-10-08-source94-phase5d-native4k-render.json`

Target artifact:
`source94-phase5d-E-g3-eased-native4k-cas018.mp4`

The request preserves:
- the same eight source94 scenes;
- the same scene/source timestamps;
- the same story, narration, source audio and captions;
- `PREMIUM_SDR_RICH`;
- the Phase 5C selective smoothstep PUSH_IN values;
- the intentional static/wide group/action scenes.

The additive render profile `PREMIUM_4K_CAS018` adds:
- native 2160x3840 final composition directly from source;
- resolution-aware ASS PlayRes/typography/outline/shadow/margins/positions;
- CAS 0.18 at the final picture canvas **before** caption burn;
- BT.709 / TV-range / yuv420p output;
- an x264 CRF 17 local profile.

The first native-4K render attempt, control issue #1769, failed during the first
scene after only about 2.8 seconds of encoded output at roughly 0.03x realtime.
The captured stderr contained no filter/codec syntax failure. The original 4K
x264 `medium` profile was therefore treated as too aggressive for the local
8 GB machine.

The bounded profile was revised to:
- x264 `veryfast`;
- CRF 17 unchanged;
- two x264 encoder threads;
- FFmpeg return-code reporting on failure.

This deliberately reduces encoder complexity/memory pressure rather than
reducing source or canvas resolution.

The same phase also adds guarded whole-file review support for direct generated
comparison artifacts through `REVIEW_ARTIFACT` media jobs. This reuses the
existing private R2 access/retention/fingerprint/budget/cleanup machinery rather
than assigning production creative-render identity to bounded experiments.

Deployment notes:
- the first redeploy was correctly blocked by a documentation capability test
  because the new control action had not yet been documented;
- the capability/R2/access docs were updated;
- the corrected updater gate passed **97 Spring tests, 0 failures/errors** plus
  control-agent, media-worker and media-bridge gates;
- deployed Phase 5D implementation SHA:
  `188f705c856e025d80251e63588e91207c267f25`.

The bounded native-4K retry is control issue #1788. Do not promote this profile
to the full source94 Short until that artifact is rendered and visually
validated against Phase 5C.


## Phase 5E — expanded 1080 color-grade search — ACTIVE — 2026-10-08

User review of the first graded source94 variants is strongly positive: the
graded versions show a large perceived-quality improvement. For the next
bounded experiment, **1080x1920 is an acceptable production target** if the
picture treatment is strong; native 4K is no longer a prerequisite for moving
forward.

The completed Phase 5D artifact is:
`source94-phase5d-E-g3-eased-native4k-cas018.mp4`

Validated metadata:
- 33.709s;
- 2160x3840;
- 24000/1001;
- audio present;
- 102,444,492 bytes;
- review fingerprint:
  `17729d98962688bb4ff0f6b3e1c1d7cf3ec32455f53353f703ca517f1f0aa25a`.

Matched 4K/1080 generated frames at 8.267s, 10.531s, 21.855s, 28.966s and
32.447s show that the 4K path is clean: no caption-scale regression, framing
change, obvious black crush, line-art damage or CAS halo failure. At normal
preview scale the 4K improvement is materially smaller than the file-size and
render-cost increase, so 4K remains an optional premium delivery path rather
than the default target for the current quality search.

The next controlled search keeps the accepted Phase 5C composition/camera stack
at 1080 and varies only picture grading. In addition to G3
`PREMIUM_SDR_RICH`, the bounded palette now includes:
- `PREMIUM_SDR_BOLD` — stronger neutral contrast/color density;
- `PREMIUM_SDR_DEEP` — deeper dramatic shadows with controlled highlights;
- `PREMIUM_SDR_VIVID` — higher chroma/color density with a milder tonal curve;
- `PREMIUM_SDR_COOL_DRAMA` — subtle cooler-shadow / warmer-highlight bias;
- `PREMIUM_SDR_WARM_DRAMA` — subtle warm dramatic bias;
- `PREMIUM_SDR_MAX_RICH` — deliberately strong upper-bound candidate to find
  the point where grading stops helping.

All profiles remain deterministic BT.709 SDR and run **before caption burn**.
The purpose of the MAX_RICH candidate is not to force maximum saturation into
production; it is to establish the useful grading ceiling through direct A/B
review.

Production promotion rule:
choose the grade that maximizes perceived richness/visual retention while still
preserving skin/face readability, white clothing, anime line art, shadow
detail, highlight separation and caption colors. Stronger grading is preferred
when those invariants remain intact.


## Phase 5E — expanded 1080 grade search rendered — 2026-10-08

The user explicitly reports that the earlier color-graded outputs look
substantially better and prefers continuing to explore stronger grading at
1080 before making 4K the default.

All six new variants rendered successfully from the exact accepted Phase 5C
composition/camera/audio/caption timeline. Only `pictureGrade` changes.

Artifacts:
- G4 `PREMIUM_SDR_BOLD`:
  `source94-phase5e-G4-bold-1080.mp4`
  — 33.709s, 1080x1920, 23,369,010 bytes,
  fingerprint `60d5bbb740e42f4393be3320f5f075d56ac8258821ebaca8b5096ff0df726619`;
- G5 `PREMIUM_SDR_DEEP`:
  `source94-phase5e-G5-deep-1080.mp4`
  — 23,008,584 bytes,
  fingerprint `f7ad5f3a9c2693fe21d309a24aa2779c73d5f4d45a153118ff61184d79d908ac`;
- G6 `PREMIUM_SDR_VIVID`:
  `source94-phase5e-G6-vivid-1080.mp4`
  — 23,010,505 bytes,
  fingerprint `d34be92a1d4dee85cd093f128fd252d512e32038f8dde851b516fbda90fe2250`;
- G7 `PREMIUM_SDR_COOL_DRAMA`:
  `source94-phase5e-G7-cool-drama-1080.mp4`
  — 24,989,034 bytes,
  fingerprint `0706099e860da1bec8d40af5920920200a704dd159a4fa172fd9c85016d2244e`;
- G8 `PREMIUM_SDR_WARM_DRAMA`:
  `source94-phase5e-G8-warm-drama-1080.mp4`
  — 26,036,533 bytes,
  fingerprint `7d2fcaa0d44d7f1f3f0fa7cac6af76c0636909ef970b1c4a1f2919fceca945f8`;
- G9 `PREMIUM_SDR_MAX_RICH`:
  `source94-phase5e-G9-max-rich-1080.mp4`
  — 24,298,267 bytes,
  fingerprint `44dd68580d6e87b73885699e02bfef094f1c0e343d5ae5a133bc8c50e0cfecde`.

All retain 24000/1001 cadence and 33.709s duration.

Matched generated-frame review at 8.267s, 10.531s, 19.811s, 21.855s,
28.966s and 32.447s gives this current engineering shortlist:

1. **G4 BOLD** — strongest balanced/punchy candidate; materially deeper and
   richer than G3 without an obvious white-clothing or line-art failure.
2. **G6 VIVID** — best high-color-density alternative; stronger chroma with
   somewhat less aggressive shadow compression than G4/G9.
3. **G9 MAX_RICH** — useful upper-bound candidate; strongest visual pop while
   still readable in the inspected frames, but closest to the point where
   whites/shadows could become too aggressive in other scenes.
4. G5 DEEP is valid but overlaps G4 while pushing shadows darker, so it is not
   the primary shortlist.
5. G7/G8 mood-biased colorbalance variants visibly alter authored hues too
   much on the tested orange-interior beat and are not recommended for
   production promotion.

No final winner is declared until the user watches the shortlisted MP4s in
motion.

The native-4K Phase 5D proof also completed cleanly:
`source94-phase5d-E-g3-eased-native4k-cas018.mp4`,
33.709s, 2160x3840, 102,444,492 bytes,
fingerprint `17729d98962688bb4ff0f6b3e1c1d7cf3ec32455f53353f703ca517f1f0aa25a`.
Matched 4K/1080 frames show no regression, but the visible improvement at normal
preview scale is modest relative to its ~4.6x file size, supporting 1080 as the
current default quality-search canvas.

### Whole-file access blocker

The new guarded `media.generated-video-access-ensure` path was attempted for
G3/G4/G6/G9 after successful local rendering. The Spring endpoint
`/api/v1/admin/anime/generated-videos/rendered-access` returned HTTP 500 for
the attempted review-artifact registrations. This is an **access-layer bug
only**; the local MP4s, metadata and frame review are healthy.

Do not rerender any grade because of this access failure. Fix/revalidate the
review-artifact bridge separately if private remote watch links are required.


## Historical Phase 5E source94 G9 decision — 2026-10-08 (superseded as a global rule 2026-10-10)

**HISTORICAL BOUNDED BENCHMARK BELOW — NOT THE CURRENT UNIVERSAL GRADING REQUIREMENT.** On 2026-10-10 the user explicitly replaced the always-G9 approach with a fresh source-frame-reviewed grading decision for every Short and selective scene grades where technically supported. Read the binding `2026-10-10 authoritative quality-first grading policy` at this document's top. Preserve these old source94 G9 notes as evidence only; any line that says to default all new Shorts to G9 is superseded.

**Decision: G9 `PREMIUM_SDR_MAX_RICH` is the selected, user-approved
picture grade for the current anime Shorts finishing workflow and the default
starting preset for future anime Shorts.** This supersedes the earlier G3
bounded winner and the G4/G6/G9 review shortlist; the alternative grades remain
available for controlled fallback or later comparisons.

Approved visual finishing direction:
- **1080x1920** is the normal/current delivery target. Native 4K remains
  optional when a specific Short justifies its render/storage cost.
- Preserve the accepted `VISUAL_RETENTION_GOT_V1` selective composition and
  scene-specific smoothstep `PUSH_IN` treatment; do not zoom shots where
  characters, choreography or wide/action context would be cropped.
- Use `pictureGrade: "PREMIUM_SDR_MAX_RICH"` for the approved G9 grade.
  Reference: `source94-phase5e-G9-max-rich-1080.mp4` (33.709s;
  1080x1920; 24,298,267 bytes; fingerprint
  `44dd68580d6e87b73885699e02bfef094f1c0e343d5ae5a133bc8c50e0cfecde`).
- Prefer G9's visual punch while checking each new episode for crushed shadows,
  clipped whites, faces/eyes, action readability, authored anime colors, and
  yellow/white caption contrast. A shot-specific lighter grade or exemption is
  allowed if G9 demonstrably damages that shot.
- This decision is validated on **anime** source94 footage; do not silently
  assume that the exact same grade is appropriate for unrelated image/news
  pipelines without visual QA.

### When to grade relative to Short completion and captions

The user is comfortable **deciding/applying color grading after the creative
Short is ready**, because caption colors appeared largely stable in the tests.
That is an *editorial/production scheduling choice*, not a requirement to
filter an already caption-burned MP4.

**Preferred final-quality execution:** lock story, footage, cuts, framing,
narration and caption content/timing first; then, in the final render,
apply G9 to the **picture only** before burning ASS captions, followed by
final output encoding. This preserves exact intentional caption colors and
avoids grading the caption pixels while still letting grading be a late
finishing decision:

`approved edit/timeline -> composed picture + G9 -> caption burn -> final encode`

The present media-worker grade-before-caption pipeline already supports this
ordering. Post-grading an already rendered/caption-burned MP4 is permitted only
as a quick experimental/convenience fallback; it also alters caption colors,
adds a lossy encode, and should **not** become the normal best-quality path
without a matched visual/caption QA proving equivalent or better results.
There is no proven image-quality benefit to degrading captions post-burn.

### Scope of this checkpoint

This is a **documented production policy / preset selection**, not a new code
default, deployment, publication, full-source94 render or existing-artifact
replacement. G9 is implemented and selectable through the renderer's explicit
`pictureGrade` field; future request-building/production orchestration must
use that value to apply it consistently. If an automatic default is desired
across all entry points, verify and implement that separately rather than
claiming the documentation alone has changed runtime defaults.

The full source94 Short and all earlier comparison artifacts remain unchanged.


## Future viewing-format benchmark — square/cinematic window in a 9:16 Short (2026-10-10)

**Documentation only; DO NOT IMPLEMENT OR RENDER THIS PHASE YET.** Full rationale and user desktop reference image comparison: [`docs/FUTURE_SCOPE.md` § Square/wide-cinema composition for anime Shorts](FUTURE_SCOPE.md#squarewide-cinema-composition-for-anime-shorts--phone-first-controlled-experiment-2026-10-10). Actual video in screenshot A uses an approx. **1:1 player**, while our current Maki Short uses a tall **9:16 player**; no actual on-phone capture or measured audience metric was provided. Square is valid as a YouTube Short under current upload rules, but mobile player's exact surround, control collisions and apparent scale must be empirically tested.

**Required future comparison:** 20–30s source-exact A/B/C local previews: existing 9:16 shot-aware 3:4 baseline; 9:16 full canvas containing a **shot-selective 1:1 cinematic action window** over intentionally treated background with portrait close-ups between wide action shots; optional true 1:1 output (and 4:5 intermediary) for real phone app evaluation. For 1920×1080 source, native 1:1 square crop retains ~56.25% horizontal source versus ~42.2% with the 3:4 shot-aware foreground, ~45% at 4:5, and ~31.6% at full 9:16 cover crop. Match scene order, original dub 1.0×, captions and the **same deliberately chosen Short-specific** picture/color/audio master to isolate framing. Keep critical characters/hands/attacks in frame, caption chunks sized/safely placed for mobile, no giant dead/black margins or permanent top banner that conflicts with Shorts UI. Do not confuse desktop players with the native mobile presentation. Judge both subjective phone viewing and actual later (user-managed) reach/retention data; no guarantee of increased views. Scene-specific AI editorial choice continues to own the creative decision, while deterministic renderer preserves geometry and exact caption/source timing.

**No code, no media-worker restart, no production artifact change, no YouTube upload or Google API write in this request.** Current source119 CPU transcription stays untouched. Promote this design only after the prototype is explicitly undertaken and the phone-form-factor checks pass.
