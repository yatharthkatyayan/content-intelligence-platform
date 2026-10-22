# AMV V2 first controlled experiment — JJK S02E04 Highlight 03

**Date:** 2026-10-22. **Owner instruction:** Name this reference-inspired creative finishing/caption style **AMV V2**, and experiment using one already-rendered, narration-free Episode 4 Highlight. Do not replace, delete, recopy or modify any earlier Shorts or the four selected Episode 4 release items. No YouTube upload/scheduling.

## Historical source-of-truth and selected control

Read root `AGENTS.md`, `docs/PLATFORM_CAPABILITIES.md`, `docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md`, and Episode 4 exact-four archive instructions before changing files. Active code branch is `feature/engagement-bait-cross-episode-render`; default `main` is stale. Historical source89 H03 no-narrator revision path/QA: `docs/short-production-runs/2026-10-22-source89-e04-highlights-narration-free-review-ledger.md`.

**Selected:** H03 “Gojo Honored One → Hollow Purple → Toji aftermath / Megumi” because it stress-tests bright action/energy, cool shadow, reaction faces, native actor word timing and scene aftermath better than the shorter largely conversational H04. The immutable prior **r4** (59.183s, 1080×1080, SHA256 `f4cdd3ea9b12e00c17463c6168591be6c35ff6574d47e6d4aca9b29d9be6f52a`) supplies the eight `PLAY_SOURCE` scenes and exactly 67 already filtered, verified source-dialogue words. No narration, TTS, music or artificial dialogue is added.

Source plan: `docs/short-production-runs/2026-10-22-source89-s02e04-highlight-03-honored-purple-toji-no-narration-final-captions-r4.json`. New separate output: `generated/videos/source89-jjk-s02e04-highlight-03-honored-purple-toji-amv-v2-r5-experiment.mp4`. Unique filename: never overwrite r4 or release collection.

## AMV V2 artistic target

The user's uploaded `videoplayback.mp4` reference is a **style benchmark only**: native 640-square at 30fps, not content/watermark to copy. Create **native full-bleed 1080x1080**, existing actor-safe source crop, same exact scene windows, native 1× English dub and SFX, upper-right `ANIME MOMENT LAB` brand. No `FIT_BLUR` letterbox and no unearned shot changes.

- Source dialogue caption preset `AMV_V2_KINETIC_CENTER`: small geometric bold white **uppercase** short phrases, centered `(540,562)` (52% screen height); soft narrow dark outline/shadow, restrained white glow and ~1px letter spacing, phrase-by-phrase ~95%→106% ASS scale easing, short opacity fade in/out. Timing must remain supplied verified source word timing; no lexical or word-clock changes. Keep faces readable; future per-scene vertical offsets can be added only on evidence from real frame QA.
- Picture grade `AMV_V2_NEON_CRISP`: preserve detailed line art, cinematic controlled shadows, rich orange/red/cyan highlights, moderate saturation, restrained luminance bloom on brights and edge clarity. Grade is applied **before** ASS captions and channel watermark so text stays white and sharp, and original episode audio is untouched.
- This is an opt-in named preset; legacy `PREMIUM_SDR_BOLD` and default bottom source-dialogue captions must be unchanged.

## Execution and proof gates

1. Commit and test source changes for the two named presets plus focused compatibility/regression tests.
2. Commit the separate r5 plan derived strictly from r4: change **only** `outputName`, `pictureGrade`, and `sourceDialogueCaptionPreset`, leaving the eight scenes, verified words, source fingerprint and actor audio untouched.
3. Guarded deployment only after verifying the running local updater/listener; use allowlisted `control-agent.update`, then poll `control-agent.update-status` to a real healthy deployed SHA.
4. Render via `media.render-repo-file` referencing the committed r5 plan. Require actual terminal HTTP200 plus independent `review.metadata`, `review.frames` around 1s, 12–20s, 30–44s, 50–59s, and `review.audio` for continuity and meaningful visual grading; verify **no orphan word `LOST.`** on chain at ~43s, no clipping/face obstruction, no bars, and source effects preserved.
5. Record output SHA, actual duration, QA and comparison against r4. **Do not declare complete without local rendered MP4 and evidence.** Do not archive experimental r5 as a selected highlight, or touch the four-file collection, without a later owner decision.

**Current state:** plan recorded; implement/render/QA status to be updated with actual evidence, not presumed.

## Actual execution evidence (2026-10-22)

- New opt-in ASS source-dialogue caption code committed `24dfd2b2649aad1976a3c3e8d382bdf7df624037`; new opt-in grade/request wiring committed `2ce8a98957a9e40fa40b8317af23604c83c59685`. Existing presets unchanged. New regression tests committed `4f3103d80e9f1035f9048bfd656acbab15b8dcf8` and `101499b2a541219fc33e442b7900049c3aa11d30` (test execution not claimed until a tested checkout includes them).
- Immutable r5 manifest committed `8135c5a1f09a18093425734341b0e9577372f0aa`, with exactly eight same ordered PLAY_SOURCE windows, 67 same verified source-dialogue tokens, source identity and source audio; only outputName, pictureGrade, and sourceDialogueCaptionPreset changed relative to pinned r4.
- Local synthetic FFmpeg 7.1.5 testsrc2 filter-graph check using the full new neon-crisp split/brightpass/gblur/screen-blend chain **returned exit code 0**; this proves filter validity on test footage, not actual JJK visual quality.
- Real host guarded updater initiated by parallel Season2 caption work at [#6084](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6084). Authoritative [deployed status #6094](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6094) confirms **successful deployment of code SHA `2ce8a98957a9e40fa40b8317af23604c83c59685`** (AMV V2 code included), prior Spring 185/185 tests and guarded media-worker test step successful; note this deployment snapshot preceded separate later AMV V2 test commits and r5 manifest (manifest is loaded live from GitHub by control agent).
- Host [render-control issue #6097](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6097) `media.render-repo-file` queued and entered **PROCESSING** using the exact r5 JSON and unique outputName. Await terminal HTTP200 or reported error, then actual P06 artifact evidence before claiming completed MP4. No release archive/YouTube actions.
