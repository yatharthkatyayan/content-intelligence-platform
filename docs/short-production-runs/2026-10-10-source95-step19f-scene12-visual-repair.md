# Source95 Step19F — story-grounded scene12 visual replacement (in progress)

Date 2026-10-10 IST. Active feature branch `feature/engagement-bait-cross-episode-render`. Source95 Jujutsu Kaisen S03E09, workflow32, selected candidate `source95-yuji-guilt-paradox`, “Yuji Was Innocent. He Still Pleaded Guilty.”

## Baseline preserved and evidence

**Baseline protected**: video `generated/videos/content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4`, 91.988s /1080×1920 /24000/1001, SHA256 `bf48690bfaba9b1ac3ae153cc30f877b9eb1865a51cbc56499e02f51aa3c4bd1`, mediaJob37 `COMPLETED` with original renderRevision `b545c4f85bdd6fcf5a38000e4706b5fb42fe5506788cd8f912328eee6c7aa473`. Read-only live #2879 `moment.jobs` and #2880 `media.job` both show **same sole existing completed job**. Original FinalPlan current GET #2878 HTTP200 and GitHub Step19C JSON are **deep identical**. Do not forceReplan or overwrite job37.

**Step19E QA HOLD**: 32 actual decoded frames from this local baseline (primary ledger `docs/short-production-runs/2026-10-10-source95-step19e-final-mp4-quality-review.md`) reveal visually almost empty near-black reclining lawyer around output 57.9 and61.2s during Yuji/Sukuna responsibility/Article39 narration. Original scene order11 selects source 1127.3–1135.3 (8sec) whose actual source analysis proxy frames 1125.317,1130.463,1138.295 (live #2877) are very dim/distant, not a G9/caption defect. Source actor original voice remains1.0× and creator narration remains separate. Audio measured −14.72 LUFS /−1.49 dBTP. The critical visual retention/legibility issue is NOT fixed by relighting the file.

## Source-matched image alternatives reviewed before selection

Authoritative source95 episode proxy `anime-analysis-32a4517f76de5ec4-7c80c32d4d.mp4`, source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`. All probes used read-only `review.frames` of local existing 854×480 analysis proxy, no ASR, render or publication.

- [#2875](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2875), **1090.7–1100.0s**, six real JPEGs and shot boundaries:
  - `1090.715–1091.549` Yuji's intense eye close-up, authentic aftermath of existing final original Sukuna-reveal audio at1087.75–1090.60;
  - `1091.549–1092.633` wider Yuji face portrait, same reaction;
  - `1092.633–1094.176` bright blue courtroom dynamic falling Yuji / chairs composition (wide);
  - `1094.176–1095.177` Higuruma sword swing/stadium context (wide);
  - `1095.177–1099.223` bright Higuruma close-up with glowing sword, actor readable;
  - `1099.223–1100.0` Yuji fight torso/action.
  This is the first direct visual continuation after the existing original-dub `Sukuna!` sentence, and it illustrates the conflict and who is involved without asserting visually that this fight is footage of Sukuna possessing Yuji in Shibuya. Natural shot breaks available for intentional portrait/wide.
- [#2876](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2876), **1100–1108.1s**, four read-only representative frames: beautifully lit Yuji fighting and striking Higuruma with dynamic blue highlights, wide duel and flying reaction. High energy but starts further past the source reveal; first reviewed above is more directly linked to legal causality/character reaction and ends in this action.
- [#2877](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2877), **1123–1143s**, dim small original wide source at1125 and reclined tiny Higuruma at1130 (current defect), plus better medium Yuji front at1138. Yuji shot appears again as approved visual reaction insert in immediately following original-dub scene order12, so do not duplicate/hold it before the native verdict.
- Earlier read-only Step19E source stills [#2870](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2870), [#2871](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2871) independently support the same narrative selection.

## Authored exact JSON replacement

New independent frozen draft: [Step19F scene12 FinalPlan JSON](2026-10-10-source95-step19f-scene12-visual-repair-final-plan.json), commit `7e19e2d738670852e508f15dbeb18e3e05aa9c99`; do not modify Step19C original JSON.

- **ONLY scene order11 / displayed scene12 visuals** change from source1127.300–1135.300 to **1090.715–1100.715** (10 sec) right after the protected native scene11 ends1090.600. Existing narration remains **exactly**: `Sukuna took control of Yuji's body. Yuji never chose that. Citing Article 39, Higuruma argues he can't be blamed for actions he couldn't control.`. The creator caption remains identical; source audio on NARRATION_OVER_SOURCE remains muted.
- Technical scene11 planned `durationSeconds:8→10` to permit **ten moving source seconds**, avoiding two extra seconds of inevitable last-frame static hold while the actual Kokoro narration plays (renderer `media-worker/app/main.py::render_narration_over_source_scene` makes real measured TTS duration authoritative and pads only after selected video ends). No TTS text, voice, playback rate, or original dubbed dialog changed. `targetShortSeconds:78→80` only to preserve existing Java final plan planned-duration max target+5 invariant. New selected planning material **84.515s <= target80+5**; actual render remains driven by measured source/VO, not a promised target clock.
- Shot-aware visual-only source-time partitions cover the entire 10s:
  1. `1090.715–1092.633` `PORTRAIT_CENTER`, `focusX:0.50`: Yuji eye/reaction portrait.
  2. `1092.633–1095.177` `FIT_BLUR`: full source blue dynamic action and glowing sword swing; portrait crop would hide the second actor.
  3. `1095.177–1099.223` `PORTRAIT_CENTER`, `focusX:0.55`: Higuruma sword reaction and face.
  4. `1099.223–1100.715` `FIT_BLUR`: preserve Yuji action/arms at the end.
  All `motion:STATIC` shot treatments mean original motion is unchanged, just crop policy; video source itself moves. Shot breakpoints from real detected source cuts #2875 and source context #2876; contiguous exact partition and separate last window grounded visually.
- All other **15 CreativeScene records byte-identical** in parsed object comparison with original live FinalPlan and saved Step19C plan. All six `SOURCE_AUDIO` spans, 1,925 baseline word indexes, 16 approved native supplemental words, source caption lexical/timing overlay, video-only source reaction insert, remaining nine creator narrations, story title and G9 remain preserved.

## Verification gates and next

- Draft Java-equivalent checks passed before GitHub commit: 16 scenes, unchanged 15 scenes, four exact shot partitions, positive source windows, selected planning material84.515s and target80 within +5 allowance, story source range inside841.1–1168.5, original job37 still COMPLETED. This is **not yet an actual preview**.
- `moment.final-plan.submit` control [#2882](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2882) invoked for source95 using repository draft and active feature branch; **submission result must be verified**. Only after HTTP202 accept, independent `moment.final-plan.get` and no-AI `moment.final-plan.preview` HTTP200, may a single **new revision-keyed local worker** render be queued. No destructive `forceReplan`; first confirm old job37 and output identity still exist.
- If a preview rejects shot edit or source match, repair only this draft; do not re-transcribe, change the 16 selected original words, redo source95 ASR or degrade quality. After any new MP4, compare scene12 true moving exposure, any last-frame TTS hold, all source dialogues/captions, actor1.0×, G9, render loudness, story engagement, and remote R2 artifact fingerprint identity. Minimum model-led release gate overall≥8.5, hook/pacing≥8, zero critical. **No upload, publication, paid GPU or GitHub Actions.**
