# 2026-10-20 — Geto AMV portrait-only editorial directive and V5 review experiment

**Owner's new requirement:** In the preceding 70.091s V3 Geto AMV, the user identified extended *visible widescreen/full-anime panels* (FIT_BLUR showing the original nearly complete landscape frame), an undesirable claimed/copyright result, and wants **only portrait-framed shots**, purposeful punch/zoom/pan and a better attention-grabbing edit. This is direct owner feedback. Do not infer claimant, content type, claim reason, match timestamps, actual YouTube restriction type, fair use or monetization status from the report; Studio evidence must distinguish audio vs visual and claim vs takedown. Owner has not authorized any YouTube upload/write.

**Absolute legal/operational distinction:** Reframing does NOT prevent YouTube Content ID and is NOT a copyright clearance or fair-use guarantee. Do not recommend or implement mirroring, distorting, unlicensed music replacement, audio pitch shifting, filters, speed changes or cropping specifically to fool automated matching. Even a heavily edited anime video or accurate original commentary may be claimed. Improve **substantive transformation**: more original editorial point of view, less uninterrupted licensed footage, tightly relevant source evidence, authentic short clips, footage selected only as needed to support claims. If the matching music/source audio is claimed, examine the exact Studio restriction; use the Studio trim/replace/erase-claimed-audio workflow or proper licensing where applicable. Copyright strikes/removal require distinct handling; do not dispute claims without a good-faith rights/legal basis. Relevant official sources: https://support.google.com/youtube/answer/2797370 , https://support.google.com/youtube/answer/2902117 , https://support.google.com/youtube/answer/6013276 .

## Production-mode scope and relationship to earlier baseline

This **portrait-only** instruction applies to the **new anime AMV-style independent Short experiment and future AMV pilot planning by default**, not an automatic retroactive rewrite of previously accepted episode recap parts or a demand to drop source context. Earlier Black Flash 160.341s pacing review STILL applies: purposeful long expressive shots, slower acting, concentrated action, no arbitrary cut count; only composition and reliance on copyrighted unaltered material shift. `SQUARE_CINEMA` and `FIT_BLUR` now explicitly DISALLOWED for THIS AMV test, even though older source87 V3 preserved naturally wide panels and its final few seconds remained source-bound.

### Actual renderer capability checked (from `media-worker/app/main.py`)

- `STANDARD_1080` yields true **1080×1920 portrait** output. Its existing **VIDEO COVER_CROP** renders true full-bleed source footage without an inset or blurred widescreen background.
- `COVER_CROP` accepts STATIC and slight smooth PUSH_IN/PULL_OUT when `zoomScale` (1.0–1.15) and positive video duration are provided. `focusX/focusY` are available and crop must be actor-verified. COVER_CROP does NOT support PAN_LEFT/PAN_RIGHT. No fictional `COVER_CROP PAN_LEFT`.
- The available PORTRAIT_LEFT/CENTER/RIGHT framing does allow PAN_LEFT/PAN_RIGHT, **but** it uses a narrower 3:4 foreground overlay with a blurred source background. Because the owner explicitly wants **no widescreen source appearance at all**, V5 deliberately chooses only 1080×1920 full-bleed `COVER_CROP`. Subject-change hard cuts across actual source shot/motion boundaries supply editorial panning/reframing effect without trying unsupported camera motion.
- Full frame 16:9 source crop into 9:16 may cut actors, attacks or visible event evidence; QA requires per-scene source frames at start/mid/end, first and last 3s and all important original source audio actor shots. If full action is genuinely unreadable in portrait (two opposing people far apart), prefer a different close source shot or truthful narrated explanation; do not silently switch to FIT_BLUR or invent a source shot.

## Why not merely recrop V3?

**V3**: 70.091s, 1080×1080 square, roughly 63.025s original native dub/audio and only three brief Kokoro commentary passages, numerous scenes explicitly FIT_BLUR/SQUARE_CINEMA. Real V3 frame review GitHub issues #5412–#5416 proved repeated full-source wide panel source beats. Copyright claim reported by the owner. It is **not** evidence that wide view *caused* the claim rather than anime content itself or soundtrack.

**V5**: Brand-new, independent review master designed around a source-specific story. 14 separate source-true visual editing units, all `visual.framing: COVER_CROP`, 1080×1920 output and `videoFramingPolicy: SCENE` with `imageFramingPolicy: COVER_CROP`, original dub PLAY_SOURCE totaling **31.799 seconds** (vs V3 63.025s), and **five** concise original narration/commentary passages (not just relabeling/cropping the same anime). Original native source audio remains natural 1x on selected evidence/action, source dialogue uses previously validated timestamps (**51 selected verified word tokens**). Kokoro commentary source audio muted, matching orange captions; original source dialogue native white captions. Source fingerprint unchanged, zero ASR/transcript reprocessing, no user-uploaded music, no YouTube upload.

### Planned actual focal positions and meaning (1920×1080 original source coordinates normalized)

| Scene | Original episode seconds | Portrait crop focusX | Meaning/why shot is worth keeping |
|---:|---|---:|---|
| 0 | 818.609–826.034 | .50 with 1.06x PUSH_IN | Actor-first actual Geto eyes/raised hand; original angle hook with short claim; finishes before unrelated corgi |
| 1 | 753.878–756.589 | .52 | Hunter and nearby summoned curse visible, original exposition hook |
| 2 | 756.589–764.750 | .61 | Geto in right-center, unbroken meaningful real source interpretation/dub |
| 3 | 765.515–767.392 | .50 1.05x PUSH_IN | Elder's live shocked eyes, real words 'What? No catalyst?' |
| 4 | 772.897–777.277 | .55 | Actual Geto medium shot, commentary explains why his analysis matters |
| 5 | 797.429–800.258 | .22 | Opponent's expression in left multi-panel, source dialogue 'never step forward' |
| 6 | 800.258–802.180 | .50 | Original old man's source close-up, real 'Close combat is his weakness' |
| 7 | 802.760–806.306 | .50 | Man and shikigami from genuine source, concise original commentary |
| 8 | 815.148–820.570 | .50 | Geto advances and delivers source dub response untouched |
| 9 | 821.070–825.150 | .50 | Four-second original action/audio beat as earned impact, no added artificial rapid cuts |
| 10 | 826.034–828.786 | .55 | Giant green curse / hunter in danger, narrator interprets the reversal |
| 11 | 831.914–836.294 | .50 | Geto and huge swirling curse, portrait center, natural source sound |
| 12 | 836.294–837.650 | .25 | Source-original left subject: actual hunter sent flying |
| 13 | 837.650–839.422 | .82 | Meaningful reaction/eye cut to Geto foreground right, ends before corgi and empty credits |

**What to reject:** any active 16:9 strip/inset, blurred full-source wallpaper, portrait crop containing mostly environment, actor clipped out, one long dead visual under narration, incoherent random pan, reusing entire V3 source timeline, false 'copyright safe' promise, original actor sound sped up or source-dialogue captions missing.

### Quality / ownership controls

- Prior source87 V1, V2, V3, existing V4 final-frame repair, already uploaded user videos, source89 ongoing transcript/caption pipeline untouched.
- Independent output name `source87-jjk-s02e02-geto-amv-portrait-cinematic-v5.mp4`, exact request [portrait-only P05 JSON](2026-10-20-source87-geto-amv-portrait-only-cinematic-p05-v5.json).
- Before approval, inspect actual decoded 0–3s, each original source PLAY_SOURCE, scene 5 source portrait-left, scene 12+13 opposite actors, final caption, crop safe framing, no side pillar/letter box wide picture. Count meaningful changes without enforcing 1.5–3s or mandatory cuts. Compare selected scene-specific RICH/BOLD/VIVID finishing to same timestamp source instead of asserting stronger color because of a preset string.
- Technical gate: actual duration, true 1080×1920 SAR1, 24000/1001, audio packets/no gaps, LUFS/true peak and 0 critical errors; full uninterrupted by-ear and real YouTube rights status must be recorded honestly as not verified if impossible. The user alone can upload/test rights. V5 is an **experimental editorial review**, not cleared/publish-ready until all gates and Studio rights resolve.


## Actual V5 render and independent P06 readbacks — 2026-10-20

- Immutable render submission [#5422](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5422) `media.render-repo-file` terminal **HTTP200**, local actual `generated/videos/source87-jjk-s02e02-geto-amv-portrait-cinematic-v5.mp4` (returned nominal 43s). **This is REAL video, not merely a JSON storyboard.**
- Independent [metadata #5423](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5423): **43.231 seconds, 1080×1920 true 9:16, 24000/1001, 26,765,793 bytes**, SHA256 **`ec24640c867225bcb4c317b9d01cd94efb066eee601268787da8d33dafd52118`**.
- Independent [AAC timing #5424](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5424): **0 gaps / 0 overlaps**; [loudness #5425](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5425): **−14.08 LUFS / −1.60 dBTP**. Full uninterrupted by-ear listening is **not** established from these signal metrics and decoded frame samples.
- Direct physical final MP4 decoded frames from [0–13.5s #5426](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5426), [13.6–28.4s #5427](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5427), [28.6–37.7s #5428](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5428), [37.8–43.18s #5429](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5429) confirm **true portrait FULL-CROP without any visible preserved wide/16:9 band**, source character readability for most crucial shots, distinct properly colored close Geto at 1.385/9.19/27.76s, Hunter at 3.11/4.21/22.90s, authentic old man's answer at 14.29/18.54s, active giant green curse at31.09, and Geto plus swirling white curse at36.58/38.82s.
- **Aesthetic issue, not global failure:** t14.29s crop of original extreme actor nose/eyes is very tight, edges of both eyes disappear (portrait close crop exaggerates anime's original widescreen extreme close-up); close source is still nonblank and white caption `NO CATALYST?` readable. Could change focus from middle to selected eye in a later iteration, or choose a different source moment.
- **Potential P06 finale failure needs verification:** t40.625 and42.293 show Geto's EXTREME close-up eye filling screen; this may be a valid cinematic reaction but does **not directly prove the intended prior old man's airborne action survived the narrow crop**. Compare original source t837.858 shows small airborne old man on LEFT and giant Geto eye on RIGHT; V5 scene12 currently crops source836.294–837.65 at focusX .25, scene13 crops837.65–839.422 at focusX .82. It may switch before the airborne moment is visible. Targeted actual V5 frames [#5430](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5430) requested at output39.05–40.54s; review before grading as final or proposing separate V6.
- Status **LOCAL EDITORIAL REVIEW, TECHNICAL PASS, COPYRIGHT-CLEARANCE UNKNOWN**. No automatic YouTube upload or rights claim/dispute. If the original Studio claim is audio-only, changing aspect ratio may have no bearing whatsoever. User's original copyright report remains a live separate rights risk and can only be evaluated from the claimant, track, timestamps, restrictions and scope in Studio.
- All source P03, existing original 1.0x dubbed timing and caption decisions preserved; prior native-square accepted recaps and V1–V4 masters unchanged. Next step: complete last reaction check and compare actual portrait footage with owner for **visual quality**; do not misstate that `pictureGrade` presets imply strong objectively validated time-matched A/B color enhancement.
