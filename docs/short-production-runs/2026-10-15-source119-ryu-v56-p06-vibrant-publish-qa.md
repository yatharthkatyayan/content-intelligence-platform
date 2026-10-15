# Source119 Ryu × Yuta — v5.6 action-first vibrant final-candidate P06 run

Date: 2026-10-15 (IST). Current chat owner transferred by explicit user continuation in active issue [#3486](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3486). In scope: finish remaining defects, release a **verified local master** for user's manual YouTube Studio upload; **no ChatGPT YouTube writes** under current publishing policy.

## Evidence and baseline

- Direct physical user-uploaded v5.5: `source119-ryu-full-combat-story-square-release-review-v5-5.mp4`, verified 1080×1080, ~76.14sec; reviewer subjective **7.8/10**, hook7.5, pacing7.2, color6.4. It is not yet upload-ready. Earlier v5.5 direct local render #4220 HTTP200 is accepted and NEVER repeated.
- Read latest repo branch, source119 ownership, root AGENTS, bootstrap, P04/P05/P06/global and operations phase rules, capability index, latest finishing requirements, v5.4 fighting ledger and v5.5 plan. Do not redo episode preprocessing, P03 two-pass caption verification, original 19 approved selected words/clocks, prior media exports or published Shorts.
- Source first user demand is **actual greater vibrancy in distinct scene looks**, kinetic recognizable fight as opening, less jarring red 0:00 timer, retain source-authentic fighting and Ryu `I'm full now` payoff, reduce long near-white blast. Grade before ASS captions and verify actual picture by on-media tests, not preset labels.

## New versioned executable plan

`docs/short-production-runs/2026-10-15-source119-ryu-v56-vibrant-action-publish-target.json`

- Native 1080×1080, H264/AAC, 24000/1001fps, 1× original actor audio, Kokoro VO1.5×, 19 approved original actor words/clocks carried unchanged.
- Move previously approved original physical punch source1429.85–1432.08 (original scene14) from late reappearance to **opening first2.23 seconds**, then original Ryu intro, then Yuta `All right, just this once`; the physical punch is not duplicated. All shot edit records remapped to their new scene order, preserving individual 1:1 subject focus.
- Change Rika full-red countdown VO from `Rika's five minutes are up.` to shorter `Rika's time is up.` with identical caption and original Rika handfight before it, retaining original shot start; actual post-render screen time must be verified.
- Trim the light-saturated segment of original beam scene1450.407–1460 to **1450.407–1456.8** (still ~6.4sec including impact and original audio). The last square shot edit ends at1457.0 to meet normalized +0.2sec source guard; all earlier authentic 1433.015–1448.7 combat remains untouched.
- Bespoke bold/vibrant pre-caption treatment: 6 `VIVID`,6 `RICH`,3 `BOLD`,1 `WARM_DRAMA`,1 `LIGHT` (red-timer containment),3 deliberately `NONE` (high-key flashes). This is **an experimental intentional candidate**, not yet proof saturation improved faces or highlight detail. Do not globally force MAX_RICH or misrepresent unrescuable clipped whites. Square 1080 CAS018 remains.
- Unique candidate output `generated/videos/source119-ryu-vibrant-action-finish-review-v5-6.mp4`. No overwrite `v5` accepted final or v5.1–v5.5 trials. No GPU, R2 or manual uploads requested.

## Acceptance and strict next action

Run exactly one idempotent allowlisted `media.render-repo-file` request referencing plan above. It must complete HTTP200 and report the actual output. Then read actual metadata+full SHA256 if supported, packet PTS gaps/overlaps, audio loudness/peak, decoded square frames including 0–8 seconds, source Rika body blows/countdown, 40–55s unbroken fight, post-fight beam, native `I'm full now` caption, and final Yuta reaction. Perform moving scene-to-scene A/B grade comparison (v5.5 vs v5.6 where time-matched scenes exist) with attention to richer colors **without** clipped faces/white, posterization, over-strong red/cyan, flash/flicker, captions or source identity errors. Re-audition full sound perceptually if possible; machine packet/loudness metrics alone do not count as listening.

Release only if critical viewer **>=8.5 overall**, **>=8 hook**, **>=8 pacing**, **zero critical audio/caption/shot defects**, final hash and named QA evidence. Then use guarded local `media.final-short.promote` into `generated/final`, verify the exact final hash/manifest and create draft YouTube title/description/tags if useful. Otherwise retain P06 ownership, record actual defect and fix without a fake pass or duplicate job. YouTube publication/metadata mutation only user in Studio.

**Current status:** V5.6 PLAN COMMITTED; local render and actual QA PENDING.

## Live render submission — 2026-10-15

Guarded request [#4221](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4221) submitted **once** with idempotency key `source119-v56-action-first-vibrant-finish-20261015`. Independent issue/readback shows `CONTENT CONTROL PROCESSING`; not HTTP200 yet, so no v5.6 artifact, hash or quality completion may be claimed. The earlier output v5.5 remains review baseline. During this same render we prepared publication metadata for **manual YouTube Studio** in `docs/short-production-runs/2026-10-15-source119-ryu-v56-youtube-manual-upload-draft.json`, DRAFT only. No paid GPU, YouTube write, R2 upload, episode re-ASR or duplicate render was started.
