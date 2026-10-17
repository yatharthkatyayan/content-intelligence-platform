## 2026-10-17 Recap branding and safe-area locked pre-render

For all source119 Sendai recap parts: 1080×1080 true native square. Permanent recap name and Part N/6 text appears as WHITE type only at safe top-left; remove dark backing rectangles entirely. Transient original `Anime Moment Lab` logo monogram + name fades in/out at top safe area in first 3–4s, does NOT block faces, narration captions or anime scene; no persistent channel logo. Verify visual identity and composition on opening source still + at 1s/3s/4s and throughout before first render. Plan first output as review-quality, not a rough proof. User approval after all six drafted/reviewed; no extra original-audio dialogue quota.

# P05 — Source cuts, shot/audio captions, framing and final CreativePlan

**SOP:** steps 16–20. **Entry:** source original English-dub Spring READY plus genuinely locked editorial/script P04 outcome.

## Mandatory reading
- Root/global/this phase; complete `docs/NEXT_SHORT_CREATION_SOP.md`, `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`, `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` native actor-caption rules, `docs/FINAL_VISUAL_FINISHING_PIPELINE.md` frame/shot and visual-intent requirements, `docs/PLATFORM_CAPABILITIES.md` CreativePlan, audio, shot-aware controls and source review paths.
- Actual active run, locked P04 script/story source receipts, approved Spring corrected actor words, source native word-time evidence, shot and framing map, source/analysis proxy, relevant `docs/CURRENT_ANIME_SHORTS_STATE.md` current policies.
- For source119's planned larger-square display, Topaz-like no-paid enhancement and scene-specific vivid grading, read `docs/short-production-runs/2026-10-11-source119-square-topaz-scene-finishing-decision.md` but **do not perform P06 finishing until P05 audio accepted**. Read operations contract for any control action.

## Required in-phase outcomes
## 2026-10-16 Uro lesson — character/source visual truth and full-plan pre-render gate

Apply the [binding Uro prevention checklist](../NEXT_SHORT_CREATION_SOP.md) to *each* CreativePlan scene, including NARRATION_OVER_SOURCE. The v2 Uro Short passed lexical timing and technical rendering while showing Ryu during Uro-centered narration: **source time/word-clocks are not visual actor identity evidence**. For each selected episode source interval inspect the moving shot's start/mid/end and all shot changes, record every prominent actor, actual speaker and addressee, narration's proposition, visible consequence, exact source bounds and dialogue-clause completeness. No person/context mismatch may be justified by a correct transcript or a beautiful color grade. Lock an entire-viewing-beat map, reject low-information static holds/repeated poses unless dramatically purposeful, verify target 1:1/9:16 positioning and safe actor/narrator captions, and compare intended per-shot grading to the corresponding native source. End the phase with a **pre-render evidence table** covering every scene, not just a CreativePlan schema PASS. Include the complete user-accepted prior-work/loop history and avoid generating a new paid or duplicate version for defects detectable on the source.

Select exact complete-utterance SOURCE_AUDIO anchors in story order and fit non-anchor moving footage under muted original commentary where suitable. Speaker/audio1.0x source stays natural; Kokoro/generated narration measurement, per-phrase caption equality/timing, safe-area, source-dub vs creator caption styles, no unintended source/VO overlap or mid-utterance cut; apply portrait/square-safe subject framing and per-scene deliberate grades without one blanket gloomy LUT. Resolve every source-shot problem and audio phrase disagreement HERE. Build exact versioned CreativePlan including narration, context, source timing, framing, captions and structure. Test all pre-render invariants and actual source audio/PTS evidence.

## Binding selected-scene caption timing gate — follows full-episode lexical READY (2026-10-11)

P03 delivers a **fully corrected whole-episode English-dub word inventory** and persisted Spring READY. It may legitimately contain additional or replaced source words that lack individually verified native clocks; their lexical approval is already a P03 result, and **P05 must not re-run whole-episode ASR or demand source-native clocks for every unselected episode word**.

Here in P05, for **each selected original-audio scene only**:

1. Enumerate every genuinely spoken word using the P03 approved effective wording PLUS its supplementary unindexed original-actor inventory. Compare the selected actual audio/utterance against this inventory. If speech exists but the original raw WhisperX has zero matching word rows, this is a scene-caption gap, not proof of silence and not an excuse for empty `sourceDialogueWords`.
2. Reuse verified original source clocks where real. For shifted/one-to-many/zero-index words, recover genuine source-local word timing via existing source-matched aligned evidence or a bounded local original-audio aligner, recording independent provenance and source fingerprint. Do **not** derive word clocks by evenly dividing a CC cue, duplicating a raw index clock, fabricating confidence or overwriting the immutable P03 raw baseline.
3. Verify word-for-word completeness and correctness, selected scene in/out boundaries (no accidental clipped actor utterances), caption ingestion by the actual Java/worker `sourceDialogueWords` transport or a tested equivalent, on-screen phrase coverage and proper native dialogue placement. Compare final cut runtime, audio/video PTS and first/last relevant caption onset; source anime playback remains natural 1.0x. Creator/Kokoro captions must still exactly match generated narration.
4. Mark selected-scene native-caption QA **PASS only with measured, recorded proof**. If genuine source words lack safe timings, keep that scene/phase blocked until repaired or redesign the scene while preserving honest narrative and source audio rules. An untimed **unselected** episode phrase cannot hold P03 or P05 open.

This selected-scene temporal gate is **additive** to, never a substitute for, P03 episode-wide lexical completeness and Spring READY. Should a truly incorrect original-English-dub *wording* be discovered here, reopen P03 to correct that source-level error; do not launder lexical fixes into P05 or restart accepted full-episode preprocessing.

## Exit
Final validated shot map, complete selected original-source dialogue audio and captions (with genuine source native word-clock safety), measured generated narration/caption timings, episode-specific framing and color intent, exactly reconciled approved CreativePlan, full pre-render QA PASS with listed evidence. Unverified source-caption words or uncertain narration-to-captions **block P05**, not "fix in rendering". P06 renders only the approved plan and should not reinvent scenes to compensate for unresolved creative/audio decisions. If issues surface after render, reopen this same owner phase rather than a new duplicate edit stage; loop count persists.


## Native 1:1 compact-caption safe area (source119 user decision, 2026-10-14)

For the **true 1080×1080** source119 Ryu final, the user wants the character/action center to remain visually dominant rather than covered by portrait-sized narration or original-audio subtitles. Use the tested **square-only** lower-caption specification implemented in `media-worker/app/caption_renderer.py`:

- New original creator narration: x540/y826; dynamic font NORMAL42–50, EMPHASIS46–54, IMPACT50–58, RECEIPT44–52, QUESTION46–54; maximum two wrapped lines, at least140px side safe margin and restrained outlines. Orange creator caption and Kokoro spoken words must match exactly, timed against measured final narration audio.
- Original anime English dub: x540/y960, white font42 with dark3px outline, short semantically grouped source phrases and 110px horizontal margin, below the central action/face. Preserve original native actor audio1.0x and genuinely aligned word/source-clocks; subtitle position/size never substitutes for lexical+timing P05 proof.
- These new values are **only** for actual 1080×1080 output. Keep existing 1080×1920 and2160×3840 coordinates, typography and source-dialogue visual distinctions unchanged. Never apply a late crop to a 9:16 ASS canvas. Both source and narrator captions must be checked on real decoded native-square frames for face interference, wraps, contrast, safe bottom edge, source/VO overlap and phone viewing; unit tests alone are insufficient. If P05 caption gates remain open, the bounded layout render is review-only, not P06 final acceptance.

Implementation + scenario evidence/acceptance ledgers: [active Ryu finishing plan](../short-production-runs/2026-10-13-source119-ryu-square-final-finishing-plan.md). 
