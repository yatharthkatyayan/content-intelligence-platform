# Stickman script-to-video pipeline — future scope and V0 proof of concept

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
