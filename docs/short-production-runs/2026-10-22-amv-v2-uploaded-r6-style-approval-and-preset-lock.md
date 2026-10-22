# AMV V2 — source-of-truth from owner-uploaded r6 MP4

**Owner direction, 2026-10-22 18:14 IST. SUPERSEDES earlier same-day assumptions that Fredoka/r7/r8/r9 was the accepted AMV V2 font.**

## Reference identity and observed visuals

Owner explicitly uploaded **`source89-jjk-s02e04-highlight-03-r2-amv-v1-picture-v2-center-montserrat-r6-experiment.mp4`** and directed: “we will be using this caption font and style exactly for amv v2 along with the amv v1 video style for future amv v2. make the changes needed for this. also you have to check the video.”

Independent local actual MP4 inspection (uploaded bytes in current chat, not filename assumption):
- FFprobe: **75.908458 sec**, **1080×1080**, **24000/1001** frame rate, H264, AAC 48kHz, 43,982,234 bytes.
- Exact uploaded file SHA256: **`302279f6d3b5368f70ef80311b96dcf3c04fc5a916370645b35d9430d1e3ad03`**. This is a user-uploaded file; do not conflate its checksum with any historical host r6 artifact unless directly verified to be identical.
- Independently decoded real MP4 frames at **1.7, 6.5, 13.1, 24.8, 26.5, 35.4, 42.6, 49.5, 60.2, 62.7, 70.8, 71.5, 74.5 seconds**. All full-bleed 1:1. Source footage includes bright Gojo reveal and Hollow Purple, Toji reaction, extended dark Toji monologue at ~42–50s, and warm/orange ending. Branding upper-right. Captions near horizontal center and y ~52%. Phrases like “AGAINST ANYONE.”, “WORLD FEELS SO,”, “THROUGHOUT HEAVEN AND EARTH.”, “HOLLOW,”, “I WANTED TO”, “THE JUJUTSU WORLD AND” are source-visible.
- Visually identified **small-to-medium uppercase geometric white glyphs, slim charcoal outline/shadow, very subtle blur**, small center kinetic scale/fade, NOT a large thick Fredoka rounded-letter or three-layer rim-glow effect. The font cannot be recovered from MP4 metadata alone; the **exact repo r6 manifest and renderer** establish the source-specified **Montserrat ExtraBold** and its settings below.

**Code/manifest corroboration**: immutable prior [r6 manifest](2026-10-22-source89-h03-r2-amv-v1-picture-v2-center-montserrat-r6.json) explicitly has `sourceDialogueCaptionPreset="AMV_V2_KINETIC_CENTER"`, `renderProfile="NATIVE_SQUARE_1080_CAS018"`, `pictureGrade="PREMIUM_SDR_BOLD"`, `videoFramingPolicy="SCENE"`, explicit original 120 actor words over eight `PLAY_SOURCE` windows. `media-worker/app/caption_renderer.py::write_source_dialogue_ass` maps that preset to installed, validated **Montserrat ExtraBold**, **36 px at 1080×1080**, centered **(540,562)**, uppercase phrases, white fill, modest 1px character spacing, dark outline/shadow, slight **`\\blur0.55`**, entry+exit fade up to 110ms, smooth **95%→106%** glyph zoom within original actor cue timing; PIL font-based **750px** caption line wrapping; **no Fredoka soft-bloom layers**.

## Binding forward AMV V2 style definition

- **AMV V2 captions** = exactly the r6 `AMV_V2_KINETIC_CENTER` Montserrat 36px source-dialogue preset. **Do not silently adopt Fredoka Bold or the newer 44px Fredoka r9**. Those remain separately named opt-in experiments only, not approved future AMV V2 defaults.
- **AMV V2 picture** = **AMV V1 `PREMIUM_SDR_BOLD` grade** (uniform whole film) plus **`NATIVE_SQUARE_1080_CAS018`**, actor-safe meaningful 1:1 `COVER_CROP` framing. Never apply historical `AMV_V2_NEON_CRISP`; its earlier saturated glow treatment was rejected as the AMV V2 grade.
- **AMV V2 production manifests MUST explicitly set `amvStyle="AMV_V2"`**, which server-side validates the approved 1:1 render profile and global grade and selects the exact r6 Montserrat caption preset. This named style lock prevents a future change to an unrelated preset because someone assumes the most recent experiment is the reference.
- Preserve source English dub and action effects at natural 1×, actual corrected word timings, captions for source speech, and top-right Anime Moment Lab branding when relevant. Style selection does not fix bad original dialogue/caption wording or automatically clear P03.
- Do not change older experiment r6/r7/r8/r9 files or owner-approved release collection without explicit request.

## Independent quality findings — NOT caption-style changes

The **uploaded r6 edit is not automatically approved as a finished Highlight** merely because it is the typography reference. The actual 13 sampled frames show a dark/low-information original Toji scene in the ~42–50s range and centered text sometimes crossing expressive Gojo face/eye areas (around 13s); a caption at ~70.8s is faint in a bright sky during its fade/transition. Future P06 review must check *every source scene visually* and choose motivated face/action footage and verified actor words; do not copy the dark shot merely to reproduce the font. These are source editorial/contrast issues and should remain separate from the locked caption typography. The user's current task is preset stabilization only, **not new render or overwrite**.

## Verification and implementation

Check active GitHub branch/history, root AGENTS.md, existing caption renderer, actual uploaded MP4 pixels/ffprobe, and current r6 manifest before changing anything. Implement server-side named `amvStyle="AMV_V2"` validation in `media-worker/app/main.py` requiring r6's square profile, V1 SDR Bold grade, and Montserrat style; regression-test identical source cue clock/font/motion; update top-level project agent and AMV contract to state latest owner choice supersedes conflicting Fredoka-first guidance. Preserve all old manifests, do not render or publish without a separate user request. Test/deployment results must be recorded as real evidence, not guessed.

## Full-timeline spot-check extension (25 real sampled frames; approx 3-second spacing)

After the first 13 targeted frames, the uploaded MP4 was decoded again uniformly via FFmpeg over the **entire ~76-second timeline** into 25 sequential 260×260 real frame samples. The actual *chronologically sorted* contact sheet confirms the earlier audit and adds:
- Opening ~1.5–19.5s: Gojo reveal, eye/face/power, strong original footage but centered subtitle can cross face/eyes. Several closeups show yellow-white source highlights with relatively little local definition because the source scene is very bright; **not** the rejected separate V2 neon grade.
- ~25.5–40.5s: strong Hollow Purple launch/impact with Toji chain/action/payoff, including very bright/brief mostly white impact source shot ~37.5s. Preserve high-impact effects; flag visibility only if actual consecutive played frames show sustained overexposure.
- **~43.5–55.5s:** not just a few seconds — several samples show **repetitive dark circular/rear/chain closeups** under dubbed Toji dialogue, causing long low-information visual hold. This is a **P06 editorial visual clarity defect** in the reference *edit* (not in the typeface). Retain as a future source-edit improvement, do not silently re-cut reference footage in this style-only task.
- ~61.5–73.5s: Toji hand/chain, visible Toji and Gojo closeups, sunset colors, final short Gojo/Toji exchange. Some captions can be low-contrast at bright sunset transition frames, and center wording may cross face/eyes.
- The 25-frame sample is *not* a full listening or lexical/timing audit of all 120 words; do not infer perfect source caption correctness merely from sampled imagery. Preserve separate P03 source-audio alignment and QA gates.

This creates two independent owner decisions: **(1) use EXACT r6 Montserrat text + AMV V1 picture in all new AMV V2 (APPROVED as style)**; **(2) review source editing/caption coverage/face obstruction per generated video (NOT waived).**

## Code implementation committed

- `media-worker/app/main.py` now accepts explicit **`amvStyle: "AMV_V2"`**, and Pydantic after-validation normalizes to the existing original r6 `AMV_V2_KINETIC_CENTER`. It rejects incompatible Fredoka experiment, `AMV_V2_NEON_CRISP`, non-CAS native-square profiles, FIT_BLUR framing, and per-scene alternate picture grades. Commit `2e140b2ce2905332be1a01da21b3c254b4329f78`.
- `media-worker/app/test_creative_renderer.py` verifies canonical r6 style, shape/grade lock and rejection paths, while preserving old standalone Fredoka experiment manifests. Commit `fdbf7a1dd92aa8754e0a4eb451a9b6a9421a5813`.
- Binding creative style contract [`docs/AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md`](../AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md), commit `97c274cacc47d25fb4f697c1675f50742b1e7df5`; root `AGENTS.md` updated at commit `8460d8c5e7e04d1b9210ed86511ef9e45595a413`. The code intentionally does *not* modify r6 typography fields inside `media-worker/app/caption_renderer.py` because that existing path is already the actual source of its verified style; altering it would have defeated "exactly".
- Guarded host deployment requested [#6312](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6312) HTTP202; final test/deployed SHA to be appended after actual evidence. No new video render requested, scheduled, or attempted.

## Terminal guarded deployment evidence

- [Update command #6312](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6312) **HTTP202** accepted the new owner style-lock code.
- [Host update status #6317](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6317) confirms 185/185 Spring tests, media-worker image built, media-worker notification/review tests and other service checks reached deployment; no observed test/build failure.
- [Authoritative post-deploy status #6322](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6322) confirms **healthy successful deployed SHA `84520be4a66747fae163abec98cd8d92b838f7f7` at 2026-10-22 18:33:10 IST**; media-worker/control-agent containers are UP and Postgres/stickman healthy. This includes canonical AMV_V2 `amvStyle` guard, caption presets, tests, AGENTS and style contract commits before that SHA. Later documents may sit on active branch ahead of deployed SHA; not needed for renderer behavior.
- **No new render:** style-lock change verified at code/deploy level. User-uploaded r6 (actual SHA above), legacy r6/r7/r8/r9 rendered MP4s and approved Highlights remain unchanged. Future AMV V2 plans must send the explicit named field and per-video P03/P06 QA must still run.
