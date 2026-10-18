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
