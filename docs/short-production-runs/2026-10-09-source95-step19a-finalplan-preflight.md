# Source95 Step19A — authoritative FinalPlan preflight and scene-identity reconciliation

Date: 2026-10-09
Branch: `feature/engagement-bait-cross-episode-render`
Source: JJK S03E09 / SourceContentId 95 / workflow32
State: **STEP19A PREFLIGHT RECORDED — NO FinalPlan submitted; NO full Short render queued.**

## Evidence reviewed
- Active canonical run `2026-10-08-next-quality-first-002.md` latest Step17D, 17E and Step18 checkpoints.
- `2026-10-09-source95-step17d-grounded-visual-decisions.json`, `2026-10-09-source95-step17e-authoritative-shot-preset-draft.json`, `2026-10-09-source95-step18-native-creator-audio-caption-qa.md`.
- Latest available control issues end with Step18 final event868 Telegram delivery; no newer Step19 completion found in recent-issue inspection.

## Locked editorial/render choices for FinalPlan materialization
1. **15 authored beats become exactly 16 rendered scenes**, with beat3 sentence split. Each later scene ordinal and verified SOURCE_AUDIO caption word index must be explicitly remapped; do not assume beat index equals scene index.
2. Preserve original episode/source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`, 1,925 immutable whole-episode aligned words and the 16 previously approved supplemental original-dub words. Do not retranscribe correct native lines.
3. Preserve each of the six selected actual English-dub source dialogue moments with original actor audio **1.0x**, correct exact word clocks, no generated narration underneath authentic original audio.
4. **Beat3 part2 sword**: select source973.0–978.0, apply original-source-absolute focus changes at973.0–975.4 (focusX .72),975.4–976.6 (.30),976.6–978.0 (.52). Measured local narration render is **4.776s** despite nominal 5s source allowance; center-full-face sword visual visible in actual preview at4.532s. Do not invent a 5s final rendered duration. The later 979–984 sword hero shot remains a distinct scene; assess perceptual repetition in assembled output.
5. **Beat6 mixed framing**: source1061.2–1063.271 FIT_BLUR,1063.271–1065.2 PORTRAIT_RIGHT focusX .616.
6. **Beat8 mixed framing**: source1075.3–1077.118 FIT_BLUR,1077.118–1078.578 PORTRAIT_CENTER focusX .5,1078.578–1081.3 FIT_BLUR.
7. **Beat11 native Higuruma**: source1143.49–1150.4 and indexes1690–1697; original audio unbroken. Video-only reaction insert at destination1146.228–1150.4 uses actual earlier source1138.0 and contains no reused insert audio; white original captions retained.
8. **Beat12 creator bridge**: replace previously duplicated video1137.8–1141.8 with original distinct video1158.3–1163.35, creator text exactly `That should be his way out of the blame. But listen to Yuji's answer.`; actual bounded render4.901s.
9. **Yuji native payoff**: source1152.25–1158.15, genuine indexes1698–1713 with unchanged word1713 `him.` source1157.763–1157.843 raw confidence0.475. Real 17.747s actor→Kokoro→actor proof showed final white `WEAK TO STOP HIM.` caption.
10. **Beat14 ending image**: source1163.5–1168.5, centered Yuji focusX .52.
11. Carry explicit typed `PREMIUM_SDR_MAX_RICH` G9, `STANDARD_1080` profile,24,000/1,001fps, shot edits and videoReactionInsert all the way from persisted Java FinalPlan into worker request. Step17E deployed SHA `10f4a1c36fb9560ba4c943f53c02b9d1e2e7ebef` validated 138 focused tests; Step18 actual worker tests proved corresponding media visuals and timing.
12. No paid GPU, hosted GitHub Actions, publication, upload, or user approval mutation.

## Step19B execution dependency — fail closed rather than fabricate
Before a consequential FinalPlan POST, obtain **authoritative current candidate ID, script ID and fingerprint, episode context fingerprint, production FinalPlan JSON contract, complete fifteen original locked beats and source-dialogue spans**, plus existing queued/plan state from read-only production endpoints. The two JSON shot-decision files are deliberately **non-executable partial overlays**, not complete 16-scene FinalPlan payloads. Do not fill missing scenes with invented times/lines, accidentally overwrite a newer plan, or bypass Java source/context/candidate/script validation.

**Next precise operation:** read current production/export context and candidate script/plan schema; construct exact 16 ordered scenes with all original dialogue indexes and typed per-shot edits; run no-AI final-preview/materialization validation and compare original-audio source ordering, source boundaries, calculated duration, G9, reaction insert, creator-caption equality and zero unsafe transcript references; only submit after those gates. Then enqueue **one** local serialized full Short and conduct frame/audio/caption/creative QA. Release target: AI overall≥8.5, hook≥8, pacing≥8 and zero critical defects. Audio subjective listening remains unverified by prior frame/FFprobe diagnostics.

This preflight is a documentation/decision checkpoint, **not** FinalPlan submission, video completion or quality certification.
