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
