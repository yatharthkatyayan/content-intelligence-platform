# Research: Claude Opus 5.5 stickman/code-drawn animation

**Date:** 2026-10-18  
**Work type:** External technical research only; **no** renderer code changes, video rendering, API purchase, asset approval or local worker deployment.  
**Readset/source-of-truth:** Recent GitHub stickman branches and current canonical `docs/STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md`, `docs/STICKMAN_REUSABLE_ASSET_SYSTEM.md`, current RUN static ledger, reusable hero v0.2/r2 ledger, and phase router/global contract. Research isolated from ongoing P06 animation/art-quality owner and all anime Shorts.

## Finding: "made by Opus 5.5" is a role, not an output codec

Anthropic announced Claude Opus 5.5 on **2026-09-22** and lists `claude-opus-5-5` as a text-and-image-input, text-output coding/agent model. Its output is not a native MP4 or a pixel-generating video model. In verified public experiments, the model **writes a graphics program** in HTML Canvas/JavaScript/SVG/Three.js/p5.js; Chromium/headless browser and FFmpeg or a screen recorder turn playback/frames into a video. There is also a **different** workflow with Opus directing an external image/video service (e.g., Higgsfield MCP), which should not be confused with locally reproducible code animation.

### Specific public examples and evidence boundaries

1. **@notjazii action animation, 2026-09-23.** Creator explicitly described asking Opus 5.5 to make a stickman animation and receiving JavaScript in **one HTML file**. Separate customizable stickman fighter/game exists. Original HTML source, exact prompt, and reproducible timing/audio pipeline for that specific animation **not verified**. See [aggregated linked original post](https://www.bestxbuilds.com/opus) and [source-linked roundup](https://github.com/coolbat/awesome-opus-5.5-usecase).
2. **@ForwardEditor / Future Brian: tomb sword duel.** Creator described character identities, looting-labyrinth premise, music-directed brief, around **12 hours** of agent iteration and further refinements; exact rendering engine/source prompt **not disclosed**. Do not present "Canvas" as its verified actual engine. [Video + quoted creator post](https://claudevideo.org/videos/stickman-sword-duel-inside-a-torchlit-egyptian-tomb).
3. **@shfred0 sketchbook life-story video.** Creator specifically says **every frame drawn through JavaScript**, with no video model and no image assets; exact project source wasn't published in this index. [Example](https://claudevideo.org/videos/sketchbook-style-animation-of-an-ais-life-from-day-zero).
4. **JohnHeibel/ClaudeAnimationBase** is a real available **MIT** animation source project with an [animation guide](https://github.com/JohnHeibel/ClaudeAnimationBase/blob/main/ANIMATION_GUIDE.md), reusable painted character rig and 31 emotions, camera/transition helpers, browser preview, and a headless Puppeteer/FFmpeg renderer. Based on an Opus 5.5 coding experiment. p5.js + p5.brush animated drawing; per-frame deterministic `fn(t)` and snapshot/sheet/strip review. **This is a concrete reusable-engine example, not evidence of our renderer implementation.** [Repo](https://github.com/JohnHeibel/ClaudeAnimationBase).
5. [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) indexes hundreds of creator-linked animations, published prompts **where available**, and side-by-side remakes; prompt availability and engine verification differ by item.
6. [Nuli Studio tutorial](https://zolotube.com/watch?v=BbsLjhWkpaY) is a **different** outsourced workflow: Claude manages scripting/research and Higgsfield MCP handles generated visuals. Do not cite its results as proof of pure SVG/Canvas animation.

Reference release: [Anthropic announcement](https://www.anthropic.com/claude-opus-5-5); available API model `claude-opus-5-5`, **paid**. There is **no need to purchase it** to borrow/reimplement these animation techniques with our existing tools.

## What these working code animations actually do

1. **Storyboard/story beats:** A model decomposes a story into readable acts, per-shot frames, visible cause → reaction → payoff, actor emotion and camera direction; ideally a structured storyboard before coding.
2. **Persistent actor art, not a raster-per-frame generation bill:** Characters/backgrounds can be code-drawn in Canvas/p5, reusable SVG parts, or 3D meshes. Characters have stable proportions and semantic identities.
3. **Rigged movement:** Hierarchical joint transforms for head/shoulders/elbows/hands/hips/knees/ankles, key poses, interpolation/easing and optional IK foot contacts. Running includes stance/swing alternation, hip bounce/lean, arm counter-swing; fighting includes anticipation, contact and recovery. Temporary particle/line/lighting effects can be generated procedurally.
4. **Frame function:** `frame = draw(scene, t, seed)`, so each timestamp is reproducible, frames can be rendered out of order, and visual regression is possible. Optional seeded hand-drawn 'boil' makes ink subtly organic; avoid unseeded frame randomness.
5. **Camera and editing:** Per-beat pans, framing, scale, parallax, visual emphasis, hard cuts/iris wipes as intentional choices, soundtrack beat cues, and readable holds. The guides emphasize timing of audience comprehension.
6. **Verification:** Generate character model sheets and action contact sheets; inspect frame strips at ~0.1-second or finer spacing for collisions/limbs/occlusion; check at final phone size and normal playback, then headless render and FFmpeg encode. Do not call a technically valid MP4 a visually approved animation.
7. **Audio:** Mix original/local TTS, music/SFX, and captions only as appropriate. Audio is *separate* from the animation language and may use existing Kokoro+FFmpeg mastering.

These techniques do not require Opus 5.5 specifically; it acts as a code author/editorial director, not a proprietary motion runtime.

## Our implementation versus public approaches (snapshot, 2026-10-18)

| Concern | Current Content Platform | Public Opus-code approach | Recommended action |
| --- | --- | --- | --- |
| Renderer | Separate `stickman-renderer/` Remotion+SVG/`@resvg/resvg-js` for **static preview**, Node sidecar, fixed worker actions | HTML Canvas/SVG, p5.js, sometimes Three.js or Remotion | **Keep Remotion+SVG** as production-oriented reusable renderer; don't rewrite simply to imitate another model |
| Artwork | User-approved RUN vector-trace is one nonrigged composite; neutral hero v0.2 independently editable SVG parts remain DRAFT | Some examples draw every frame procedurally; others have model sheets | Prioritize user-approved illustrated quality and cross-story consistency, not single-purpose generated HTML |
| Motion | Static RUN preview complete; pose images exist; repeatability foundation exists. **High-quality articulated animation not user-accepted.** | Hierarchical rigs/pose curves/action-by-time; robust acting in strongest examples | Add reusable rig motion functions and expressive animation beats **after** art/pose quality gate |
| Handdrawn look | Current black-ink clean SVG illustration | p5.brush painted/boiling strokes | Optionally test seeded ink-boil/stroke effect or p5 layer after base SVG performance/quality comparison; expensive brush fills can be slow on CPU |
| Reusability | `assetId@version`, actor+prop+FX manifest, normalized joint/pivot contract, cross-story test plan | One HTML file can be quick but may be disposable; ClaudeAnimationBase offers reusable character helpers | Keep versioned art library and typed scene schema; avoid hard-coded story/geometry in one-off files |
| QA | Exact PNG/hash/geometry, sampled images, strict unapproved state | Contact sheets, short frame strips, model-sheet loop, full playback | Adopt **shot readability + frame strips + motion contact sheet + ground/contact assertions**, then final human visual quality approval |
| Scope/cost | CPU-local, no GPU, no paid model required, Remotion license eligibility must be checked | Browser/FFmpeg local possible; optional paid model/API or outsourced Higgsfield | Research and run **local tests** with our existing tools first, no GPU launch/purchase without authorization |

Latest on current stickman art gate from [neutral hero v0.2 ledger](../short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md): renderer typography R2 fixed, remaining comic burst fit and **unconvincing similar zombie identities** blocked art acceptance; latest R3 corrective branch was `fix/stickman-burst-text-safe-width-r3-20261018`. **Do not claim R3 has rendered or that rig-quality gating is complete** without separate actual local output and user acceptance.

## Proposed future benchmark (not authorized/executed by this research)

After currently open P06 art-quality fixes are accepted:
- Use the **same semantic hero asset version and independently layered zombie archetype assets**, across a 4-second zombie-chase **with articulated leg run cycle, counter-swinging arms, grounded feet, face acting, real depth/parallax**, plus a contrasting non-zombie scene to prove cross-story reuse.
- Produce immutable frame-strip/stills/MP4 outputs; inspect visual continuity in full-res and phone view, foot clipping, layer occlusion, motion rhythm, hold/anticipation timing, consistent line weight/actor identity, and compare viewer quality to the static approved RUN reference.
- Compare two local options only if justified: **(A) Remotion/SVG semantic joint animation** (first preference, already engineered) versus **(B) a small p5.js/p5.brush code-drawn hand-painted sample** (alternate aesthetic, CPU render-time measurement required).
- Separate metrics: **still-asset fidelity**, **character-motion quality**, **story-readability**, **art consistency**, **render time/CPU cost**. A 4-second preview can validate motion physics and asset reuse but not 30–90s narrative pipeline readiness.
- AI model choice is interchangeable. If Claude Opus 5.5 is evaluated later, compare on identical storyboard/assets/test criteria; don't equate its model name with a direct video generation feature.

**Decision:** Research supports our current architecture, and gives concrete motion/acting/verification methods to add. It **does not justify replacing** existing renderer or bypassing unaccepted character-art gate. This document changes **research knowledge only**.


---

## 2026-10-18 follow-up: user-identified IFVerse (@ifversetales), ~40–42K subscribers

**User request:** Locate/inspect IFVerse directly as the example of allegedly Claude Opus 5.5 stickman films; the user cannot download/send a video. This follow-up required **no video upload from the user**, made no GitHub production-code change, and did not download or inspect full moving MP4 footage. Public descriptions, tutorials, and two original video thumbnails were reviewed. Do not mislabel inference about motion as first-hand continuous playback.

### Verified public reference videos (video/channel material, not private source)

- [IFVerse YouTube channel](https://www.youtube.com/@ifversetales), description: “where every ‘what if’ becomes a story”. A third-party listing showed subscriber count changing from ~37.1K/40.2K to ~41.5K during source crawls. This is an **approximate non-YouTube-API observation**, not a fresh authenticated subscriber audit.
- [What If You Had 500 IQ?](https://www.youtube.com/watch?v=4kHPfx6Gy00), published 2026-10-13, Part 1/3, ~8:56 according to a video index. [Third-party metadata + timestamped chapters](https://zolotube.com/watch?v=4kHPfx6Gy00). Chapters include phone hook at 0:00, 500 IQ premise at 0:17, upside/downside at 0:47, personal stakes at 3:55, narrative twist at 4:37, and next-day cliffhanger at 8:14. View counter shown ~830K–974K across non-identical crawls, not independently verified live YouTube API.
- [What If You Used 500 IQ to Disappear?](https://www.youtube.com/watch?v=-GFNcSZYgtY), published 2026-10-15, Part 2/3, ~8:36 indexed. [Public listing](https://zolotube.com/watch?v=-GFNcSZYgtY). Recurring character Leo, antagonist consequences, stakes escalation, cliffhanger; chapters 0:00/0:32/1:37/4:41/6:52.
- [What If You Used 500 IQ to Save Your Sister?](https://www.youtube.com/watch?v=CYW8XHpodwM), Part 3/3, described as a ~40-floor tower rescue and payoff, approx 11:40 indexed. [Public listing](https://zolotube.com/watch?v=CYW8XHpodwM). 

### Directly visually observed original public thumbnails, NOT inferred video frames

- Part 1 thumbnail [actual channel video image](https://ytimg.googleusercontent.com/vi/4kHPfx6Gy00/0.jpg) shows a large **solid black round-headed 2D silhouette**, sparse white angry/sparkling face features, a saturated blue shirt/shape, dark blue-purple glow, large bold “500 IQ”, a speedometer-style UI graphic, and punchy red words “TEST BROKE.”
- Part 2 thumbnail [actual channel video image](https://ytimg.googleusercontent.com/vi/-GFNcSZYgtY/0.jpg) shows the **same black-head/white-eye silhouette**, blue clothing, luminous yellow/red background gradient, large high-contrast “500 IQ / COME GET ME.” text, red reticle brackets, and black/red antagonist silhouettes. Visual identity is consistent across a serial story.
- The proven **thumbnail design is not the same** as our approved off-white inky RUN! reference. IFVerse thumbnails use a dark cinematic / tech-dramatic *vector silhouette and HUD/comic typography* style. This is NOT proof the animated interiors look identical to the thumbnails. No full playback sample was accessible in this session, so the exact scene-by-scene animation fidelity and lip sync are unverified.

### What is and is not confirmed about the tools

- A third-party [Oct 15 tutorial titled “This Claude Plugin Automates Full 2D Videos in Minutes”](https://www.youtube.com/watch?v=IFstAP91GtY) **specifically names IFVerse** as a successful reference and demonstrates a method combining Claude, **Three.js**, custom animation/plugin orchestration, TTS, sound synchronization and MP4 assembly. [Indexed tutorial transcript/description](https://natokhd.com/video/this-claude-plugin-automates-full-2d-videos-in-minutes-full-guide/IFstAP91GtY). It does **not** constitute a creator disclosure, source code or independent proof of IFVerse's actual software stack. Claims such as “IFVerse uses Claude Opus 5.5 / Three.js / plugin X” remain **unverified** even if individual YouTube comments speculate about them.
- The tutorial advertises commercial [Heclus](https://www.heclus.com/), but Heclus’s [own product features](https://www.heclus.com/features) describe *Claude-assisted script*, **Nano Banana images**, **Seedance/Kling AI video clips**, premium TTS and editor assembly—not a demonstrated downloadable all-code Three.js animation engine. [Official pricing/FAQ](https://www.heclus.com/pricing) lists paid monthly plans starting $29.99; automatic character consistency not yet implemented, and cheapest image-only production can be static visuals rather than real rig animation. Thus the marketing tutorial's **pure code** language should not cause us to replace our free local renderer with its paid platform or confuse scene generation with jointed 2D motion.
- Genuine open-source approaches doing deterministic code animation remain [MIT nispa/stickman-video](https://github.com/nispa/stickman-video) (Remotion action/keyframe/camera/SFX workflow), [ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase) (reusable painted rig/expressions), [klsoen/opus-js-animations](https://github.com/klsoen/opus-js-animations) (scene=seek(time), browser+FFmpeg), and [mitate](https://mitate.microapp.me/) (procedural Three.js, deterministic frame-exact agent-authored video). They are **reference options, not a verified IFVerse source leak**.

### Implications for our platform (research only; original artwork/content required)

1. **Narrative format matters at least as much as animation tech:** IFVerse uses serialized `What If premise -> surprising consequences -> personal emotional stakes -> threat/escalation -> cliffhanger -> next installment/payoff`; character consistency and repeat viewers across ~9–12 minute entries are a central design signal. Long-form generation and excerpts/Shorts can reuse the same story asset library, distinct from our anime clip transformations.
2. **Our current illustrated white-ink RUN aesthetic and IFVerse's dark vector/HUD thumbnails are two distinct style packs**. Keep the approved art/reference immutable; IFVerse-like exploration should produce **original art**, not copied IFVerse exact character/trademark/thumbnail. A configurable visual style package may swap palette, actor rendering, lighting, motion FX and graphic overlays without replacing semantic rig/joints/story contracts.
3. **Build on existing Remotion/SVG project first.** The latest documented neutral hero R2 still-quality score ~6.3/10 and generic zombie identity defect remain unresolved; isolated R3 safe-width changes are not evidence of accepted motion or mature style. Don't jump directly to serial long-form until a 4s coherent original rig animation passes visual-motion review.
4. **Potential engineering bridge:** Existing typed scene registry + time-parametric action library (`run`, `look-back`, `reaction`, `pick-up`, `hand-contact`, `throw`) + camera/HUD/light effect layers + Kokoro/FFmpeg + automated frame-strip QA. For selective depth/3D sets, Three.js may be optional later; **not necessary to reproduce flat black-head silhouette rig style**.
5. **Explicit quality test when authorized:** compare our original animated scene in two styles (white illustrated RUN look versus dark graphic-noir vector look) on identical movement rig, duration, output geometry and narration, without spending on Heclus/cloud video. Full-AV viewing and user aesthetic decision precede any style-migration claim. No copyright assumption from competitor copying.

**Result:** Identified the exact requested channel, multiple videos, visually inspected two genuine promotional thumbnails and found a tutorial naming IFVerse. **Actual creator method and video-motion internals remain unproven.** Research is saved; implementation, local video render, procurement, deployment and YouTube publication are not part of this update.
