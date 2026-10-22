# AMV V2 — moderately larger Fredoka caption r9 (2026-10-22)

Latest explicit owner request: continue the Highlight 03 r2 AMV experiment with the **Fredoka Bold soft-dark-shadow and brief entry glow** approved for further testing after r8, and keep the **AMV V1 video grade / sharpness**, centered phrase captions and original source dub. Improve readability by a **moderate** scale increase, but do not let captions cover the full square, run past the 1080px borders, or explode into large multi-line blocks. No approved release video overwrite or YouTube action.

Preflight: read active branch `feature/engagement-bait-cross-episode-render`, latest GitHub history, `AGENTS.md`, `media-worker/app/caption_renderer.py`, tests, and prior r8 physical QA. Prior r8 is SHA256 `c82a36624003ff95f9fb5a48eb703235e24e98d79445ee5116d89d08b4d4ccf2`, 75.908 sec, 1080×1080; independent real frames show Fredoka center text with proper shadow/glow and AMV V1 colors. Keep all scene, CC and actor timing data from r8 unchanged.

## Implementation lock

- Fredoka preset `AMV_V2_FREDOKA_GLOW` only: increase ASS/PIL base caption size **38 → 44 px** at 1080×1080 (+15.8%). The final 105% cinematic zoom reaches approximately 46px. Other source dialogue presets are unchanged.
- Tighten rendered font-width-aware wrapping to **690px** at base size for Fredoka, leaving ~150px safe margin at 105% animated scaling even after shadows/tracking. Preserve complete dialogue and actual cue timing; do not change phrase wording to squeeze text. The picture remains global `PREMIUM_SDR_BOLD` and `NATIVE_SQUARE_1080_CAS018`, with native actor audio.
- Add regression tests verifying new exact font size and that representative long phrases wrap with safe PIL-measured line widths, exact original start/end timing and three ASS visual layers, while unchanged Montserrat/DEFAULT remain unaffected.
- Create unique experimental output **r9** from the immutable r8 manifest by changing only the filename: `generated/videos/source89-jjk-s02e04-highlight-03-r2-amv-v1-picture-v2-fredoka-glow-r9-larger-experiment.mp4`. Preserve r8, r7, r6 and the selected release files.
- Guarded tested deployment; only render on verified deployed code. Independently inspect actual frame samples, bright shots 60–75sec, audio loudness / packet timing, MP4 metadata and checksum. No final quality/approval claim until proven.

**Status:** size experiment directive documented; live implementation/render evidence to follow in subsequent appendices.
