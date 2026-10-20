# Source87 Geto AMV V8 — owner-directed all-scene PREMIUM_SDR_BOLD

**Date:** 2026-10-20. **Status:** owner approved grading-only version; precise immutable P05 V8 request committed; **single render control [#5446](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5446) submitted and PROCESSING at last check**. No physical V8 artifact or quality claims yet. Update with real control and physical QA results, not guesses.

## Direct owner instruction

"lets render the whole v8 with sdr_bold, don't change the storyline, storyline is good enough"

This supersedes the 2026-10-20 V7 review note's earlier recommendation to run selective per-scene A/B `before` assigning BOLD globally. This is an explicit isolated grading experiment, not authorization to modify source story, replace V7, publish on YouTube or assert rights clearance. Respect owner's acceptance of **V7 story/pacing**.

## Exact historical execution precedent

- Relevant active feature branch `feature/engagement-bait-cross-episode-render`; do not implement from old `main`. Read `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, P05/P06 and `docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md`.
- Original V7 immutable approved request: [V7 P05 manifest](2026-10-20-source87-geto-amv-square-fullbleed-p05-v7.json); actual render control [#5437](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5437) returned HTTP200. Independently validated V7 42.022s / 1080×1080 full-bleed in [#5438](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5438), AAC [#5439](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5439), mastering [#5440](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5440), physical opening/middle/ending in [#5441](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5441) through [#5445](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5445).
- V7 used scene grade counts BOLD 7 / RICH 5 / VIVID 2, with its Geto opening already BOLD. Original square geometry `NATIVE_SQUARE_1080_CAS018` with `COVER_CROP` for all scenes is accepted. Renderer `PREMIUM_SDR_BOLD`: `curves=all='0/0 0.18/0.085 0.50/0.550 0.82/0.920 1/1',eq=contrast=1.025:saturation=1.165`. CAS018 sharpening and opening PUSH_IN 1.06 remain unchanged.

## Exact V8 P05 locked request

[**Version-pinned V8 render manifest**](2026-10-20-source87-geto-amv-square-fullbleed-p05-v8-all-bold.json) is a verified deterministic deep copy of V7 with **only** these differences:
1. New unique `outputName` = `source87-jjk-s02e02-geto-amv-square-fullbleed-cinematic-v8-all-bold.mp4`.
2. Root `pictureGrade` changed from `NONE` to `PREMIUM_SDR_BOLD`, making default explicit.
3. All 14 `scenes[*].visual.pictureGrade` explicitly set to `PREMIUM_SDR_BOLD`; 7 previously BOLD remain BOLD, 5 RICH and 2 VIVID become BOLD.

**Programmatic invariants verified before committing:** remove the two pictureGrade locations and outputName from each V7/V8 manifest and their JSON structures match exactly; unchanged 14 scene counts / order / types / source intervals, 51 validated source-dialogue timing tokens, narrator script and captions, frame rate, 1.5× narration only, native source audio 1×, 1080×1080 full-bleed crop, focusX, motion/zoom, source fingerprint, root rendering/CAS018 policy. **Storyline is frozen.** No script/caption regeneration or source reprocessing.

## Execution and independent QA contract

Submit exactly **ONE** issue-control action `media.render-repo-file` with unique idempotency key `source87-geto-square-v8-every-scene-premium-sdr-bold-20261020-01`, ref `feature/engagement-bait-cross-episode-render`, repoFile as the V8 JSON above. This follows the proven V7 local media-worker control, not unverified background work. Check the terminal control comment for actual HTTP status and output path, then independently run `review.metadata`, `review.audio-packet-timing`, `review.loudness`, and actual decoded `review.frames` sampling including first Geto close-up, weaker prior RICH/VIVID beats, light/energy effects, airborne hunter and final Geto eye. Verify 1080×1080, 1:1 SAR, 42s neighborhood, no FIT_BLUR/padding, actor and motion unaffected, source dub and white captions, Kokoro/orange captions, audio packet continuity and mastering. Compare shadow detail, source actor tone, saturated greens and highlight clipping, especially the seven converted beats. `PREMIUM_SDR_BOLD` does not certify every scene automatically.

Do not overwrite the original V7 or older masters, perform any upload or claim that grading/cropping avoids Content ID. Record actual physical result after execution. If control remains processing, report **submitted/in flight** and never claim the MP4 exists; no duplicate render.

## Actual submission / live readback — 2026-10-20

- [#5446](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5446) created with action `media.render-repo-file`, exact V8 P05 path/ref and the unique idempotency key above. Local control agent posted `CONTENT CONTROL PROCESSING`; issue open at first readback. No duplicate request. Await terminal local render receipt before P06 controls. This is an actual submitted request, **not** proof of successful MP4 completion.


## 2026-10-20 render-controller completion and owner-wide grade-standard follow-up

- The independent issue-control render [#5446](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5446) **subsequently reported terminal HTTP200**, with reported file path `generated/videos/source87-jjk-s02e02-geto-amv-square-fullbleed-cinematic-v8-all-bold.mp4` and request body `durationSeconds:42`. Issue closed. This supersedes only the older PROCESSING status above. **No independent post-render metadata, frame-visual audit, actual LUFS or full audible QA is implied**; preserve prior production evidence as historical.
- New explicit owner decision: use `PREMIUM_SDR_BOLD` as the **single uniform grade on the entire Short**, for **all future** Highlights, Moment Hooks, anime AMVs and Recaps, rather than choosing per-scene RICH/VIVID/BOLD. [Updated permanent policy](../SOURCE_FIRST_NATIVE_AUDIO_AND_EDITORIAL_RETENTION_CONTRACT.md#owner-locked-uniform-color-finish--2026-10-20-newest-rule).
- Current V8 **already uses BOLD on all 14 scenes** through its own explicit scene overrides plus root BOLD; it remains a valid immutable all-BOLD experiment and **must not be rewritten/requeued**. The cleaner **future** policy sets `request.pictureGrade="PREMIUM_SDR_BOLD"` and omits/nulls every scene-level `visual.pictureGrade` so the worker's fallback applies the SAME filter to every scene. This is a uniform look, not proof of a single post-concatenation FFmpeg color pass. No storyboard, source audio, narration, captions, scene cuts, square format or approved output is changed.
