# JJK S02E04 Highlight 03 — AMV V1 picture + AMV V2 captions, r2-source experiment

**2026-10-22 owner override (latest, authoritative):** AMV V2 for this experiment means **AMV V1 video standard** (native full-bleed 1080-square, `PREMIUM_SDR_BOLD` grade, `NATIVE_SQUARE_1080_CAS018` edge clarity; no added neon-bloom pass), and **AMV V2 centered caption layout/motion**. Use **Highlight 03 r2** as the sole episode sequence source, **not r4**, with all eight original r2 `PLAY_SOURCE` scenes and native 1× original English dub and impact SFX. No narration/TTS. Do not change r2, r4, AMV V2 first r5, or the four user-selected release copies. New standalone review version only in `generated/videos/`; no YouTube write.

Verified original r2 manifest: `docs/short-production-runs/2026-10-22-source89-s02e04-highlight-03-honored-purple-toji-no-narration-native-impact-r2.json`. It has 8 PLAY_SOURCE scenes, 120 aligned actor words, 74.89s total selected source windows, and has historically rendered to a 75.908s master. Prior source r2 visual audit exposed a ~20s low-information dark source shot later removed by r3/r4, but the owner specifically selected r2 as test source: **preserve that storyline and source footage for this comparison**, do not quietly substitute r4 or delete scenes.

**Caption font target:** owner's uploaded `videoplayback.mp4` is a rasterized video and does **not** disclose an embedded subtitle font. Nearest visually matched reproducible open-licensed face is **Montserrat ExtraBold** (Gotham-like geometric sans), not DejaVu. Cannot truthfully claim forensic exact-font identity without font metadata or original edit project. Enforce actual installed font (Debian `fonts-montserrat` package, `/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf`) for ASS/libass and PIL width wrapping; **fail** when missing, not silent font fallback. Upstream license SIL OFL 1.1: https://github.com/google/fonts/blob/main/ofl/montserrat/OFL.txt.

Keep bold uppercase compact white text, soft dark 2px outline/shadow, modest 1px tracking, exact center `(540,562)`, subtle ASS 95→106% animated type zoom/fade driven by original timed cues. Video picture and all native dialogue timings remain exactly r2. Maintain small top-right `ANIME MOMENT LAB` overlay and source-native original effects. R2 known long dark Toji-monologue scene stays in this test by direct owner selection; document as visual limitation, not claim fixed.

**Expected unique output:** `generated/videos/source89-jjk-s02e04-highlight-03-r2-amv-v1-picture-v2-center-montserrat-r6-experiment.mp4`.

## Gates
1. Read live current relevant GitHub branch/history + AGENTS + renderer and previous AMV V2 ledger. Done (active `feature/engagement-bait-cross-episode-render` at `f1fe4fdd23b6958f3984d669f044e43831e9148b` when started).
2. Implement explicit Montserrat package/font enforcement in the **opt-in V2 caption path only**, keep V1 defaults intact. Add deterministic font/placement/timing tests.
3. Commit r6 JSON cloned exactly from r2 except `outputName` and `sourceDialogueCaptionPreset=AMV_V2_KINETIC_CENTER`; `pictureGrade=PREMIUM_SDR_BOLD`, `renderProfile=NATIVE_SQUARE_1080_CAS018`.
4. Guarded deploy and verify exact deployed code SHA, terminal HTTP200 render and independent frames/metadata/audio QA. If code deployment or font missing, report concrete error; no false completed claim.

**Execution status:** staging code and manifest; terminal host output evidence will be appended.
