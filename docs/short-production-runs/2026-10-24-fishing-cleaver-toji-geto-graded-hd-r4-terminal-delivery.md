# Fishing first cleaver → Toji/Geto 9:16 Short — polished r4 terminal delivery (2026-10-24)

**Windows-local completed rendered MP4 (NOT yet user-approved/published):**
`generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-fullbleed-graded-hd-pilot-r4.mp4`

**Owner request:** Regenerate the last Fishing video, **grade the viral hook too**, achieve polished full-HD/mobile image while preserving the previously owner-locked 9:16 vertical, ~0.25s early action-to-anime cut, real E04 source action/impact, original dub and satisfying Geto defeat ending.

## What was actually done

- Original, real local viral hook (`generated/Hooks/Man Swings Cleaver at Fake Hand.mp4`, previously host-inventoried 720×1280 original) remained immutable. The r3 baseline graded the hook independently from anime (noise reduction, natural filmic curves, subtle color/detail lift), but independent decoded frame at video 5.333s showed **black bars baked into the source video pixels**.
- **r4 specific visual correction:** per-scene `FISHING_CLEAVER_FULLBLEED_HD` removes the source's inert baked-in top/bottom letterbox bands (original 720×1280; original-source normalized top crop ~12.5%, active height ~72%) **before** mobile 9:16 COVER_CROP, same gentle source denoise, highlight-conscious tonal curve and mild saturation/sharpening. Output remains 1080×1920 portrait; CAS 0.12 final polish. Scene's original motion/cleaver/fake hand and 9:16 visible action were **confirmed on actual Windows final MP4 frame at t4.733s** ([frame review #6987](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6987)). Do not automatically apply this highly source-specific letterbox crop to different viral hooks.
- E04 anime scenes retain preexisting original English-dub 1× footage and audio, original verified word captions and `PREMIUM_SDR_BOLD`; source actor/action/impact editorial windows and timeline unchanged from r3: hook t0–5.750; JJK source89 t463.088–473.6, t474.7–482.0, t483.69–485.93, t497.29–501.75. Hook→anime transition was **planned 0.25s before original frame-confirmed slash accent at source89 463.338s**, not after the impact. Exact original hook *physical contact frame* should still be assessed from fine video+audio review (the 0.25s is a frame-reviewed editorial planning hypothesis, not an automatically tracked exact contact algorithm).
- **Audio QA fix:** Two-pass measured source-dialogue master yielded 31.33s r3 loudness −14.42 LUFS and **+0.48 dBTP**. New `FISHING_VERTICAL_1080_HD_SAFE` profile places `alimiter=limit=0.84:attack=5:release=75:level=0` after loudnorm before AAC to protect physical-hit transient true peaks. Actual r4 independent [#6989](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6989) measures **−14.43 LUFS / −1.72 dBTP**, passing a practical less-than-0 dBTP peak acceptance; music not added, source actor audio maintained. All other AMV/Recap mastering untouched.

## Evidence and exact receipt

| Verification | Result | Evidence |
|---|---|---|
| Windows render | **HTTP 200 completed** | [render issue #6985](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6985) |
| Actual local generated path | `generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-fullbleed-graded-hd-pilot-r4.mp4` | #6985 / #6986 |
| Exact SHA256 of r4 MP4 | `e3c73280b33accd2239ce88c26e63593b32922775af3f544531a7f5def538a39` | [independent metadata #6986](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6986) |
| File size | 32,001,479 bytes | #6986 |
| Dimensions, frame rate | **1080×1920 / true 9:16 / 30/1 fps** | #6986 |
| Duration | **31.328 seconds** measured by FFprobe; actual slightly exceeds 30.262s planned scenes due normal decoding/concat/audio packet alignment | #6986 |
| Video and audio stream start/durations | Video begins ~0.021s, audio 0s; both ~31.3s | #6986 |
| Hook full-bleed check | t4.733s shows cleaver, actor and fake-hand/table on full 9:16 frame without source's black horizontal bands | [#6987](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6987) |
| Anime entry/action | Frame review t6.417 and 7.183s shows anime action, not post-fight cut; original native audio present | #6987 |
| Later payoff/ending | Frames ~24.733, 25.833, 28.173, 30.237s include Toji's lines/captions and Geto injured at floor | [#6988](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6988) |
| Integrated loudness | **−14.43 LUFS** | #6989 |
| Peak safety | **−1.72 dBTP** | #6989 |

**Preservation:** r3 remains a separate immutable verified MP4 `generated/videos/fishing-jjk-s02e04-cleaver-toji-geto-vertical-graded-hd-pilot-r3.mp4`, 1080×1920 31.328s, SHA256 `5bf8480c9a3fbf41e13fd537dc1c5d77ba7248408f11eb5a91c3c4fa7f03ed5b`. The original hook video, source89 anime MKV, all 65 existing Fishing pickup bank MP4s, prior published/approved content and channel publications have not been overwritten or modified by the r4 render. No YouTube upload.

## Creative acceptance boundaries

This is a **finished rendered preview ready for owner video review**, not proof of virality. The hook-to-anime action matching remains editorial and may need a one/two-frame adjustment after detailed full-motion and sound playback. r4 preserves the distinct higher-energy anime payoff instead of stopping at the first impact. Real-world video, anime and any future music rights must be handled separately before publication. Video was rendered and physically verified on owner's Windows bound worker, not provided as an inaccessible ChatGPT temp file.

Latest source manifest: [r4 render request](2026-10-24-fishing-cleaver-toji-geto-30s-mobile-fullbleed-safe-r4.json).
