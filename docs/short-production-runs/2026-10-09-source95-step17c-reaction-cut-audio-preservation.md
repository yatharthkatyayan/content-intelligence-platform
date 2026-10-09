# Source95 Step17C — original dub visual-only reaction proof

Date: 2026-10-09
Active branch: `feature/engagement-bait-cross-episode-render`
Anime: Jujutsu Kaisen S03E09 English dub, sourceContentId95 / workflow32
Story: Yuji Was Innocent. He Still Pleaded Guilty.

**Phase status: original-audio visual replacement path VALIDATED in bounded local render; remaining whole-Short Step17 source-shot QA is NOT COMPLETE.** This is NOT the full Short / YouTube approval.

## Immutable invariants

- Episode video source SHA-256 `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`, original audio only at 1.0x.
- 1,925 two-pass verified whole-episode words remain authoritative. Existing 16 supplemental original-dub aligned words retained unchanged; no re-transcription.
- Higuruma test line `And so, you're innocent. You've committed no crime.` uses original WHISPER_X native indexes **1690–1697** and exact confirmed word clocks (1143.790–1150.055); confidence never increased artificially.
- Approved G9 `PREMIUM_SDR_MAX_RICH`, 1080×1920 at 24000/1001, caption track applied AFTER compositing. No paid GPU, hosted GitHub Actions, complete final-plan render, publication, YouTube privacy change or paid service.

## Code and operational verification

- `media-worker/app/main.py`: Pydantic `SourceVideoReactionInsert`, optional `CreativeRenderRequest.videoReactionInserts` (max one for now), fail-closed PLAY_SOURCE scene/interval/framing validation, original-source second muted moving picture decoded independently, source-absolute insert timing converted to local FFmpeg clocks. `PLAY_SOURCE` original audio is mapped exclusively from input 0 and trimmed once with `atrim`, maintaining 1.0× native actor audio with original PTS/caption timing. Source picture-grade and caption treatment are unchanged.
- `media-worker/app/test_creative_renderer.py`: regression tests for original actor stream mapping, source clipping and caption burn after image composite, reaction offset clock and rejected out-of-bounds/unapproved frames.
- Local updater [#2662](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2662) requested deployment and healthy terminal [#2671](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2671) confirmed deployed SHA **`b126e9cb2cc73afcc19d91998f16a9851d886641`**, Spring 130 tests PASS, media-worker creative tests, media-bridge and control tests finished without rollback; API/control/media worker UP/Postgres healthy.

## Actual bounded native original-audio comparison

| Evidence | Result |
| --- | --- |
| Render control [#2672](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2672) | HTTP200, output `generated/videos/source95-step17c-higuruma-innocence-original-audio-yuji-reaction-v1-1080.mp4` |
| Payload | [Actual test request](2026-10-09-source95-step17c-native-yuji-reaction-visual-only.json) |
| Metadata [#2673](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2673) | fingerprint `2710013bc618a0bc5023abd127a1e8f7c5a42da2ba3ffe081dc10a1f631dc9f5`; 1080×1920, 24000/1001, **6.945s MP4, 6.923583s video, 6.912s audio**, exactly the duration of the prior original-audio no-insert control #2651 |
| AAC sample/packet clock [#2675](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2675) | codec AAC48k, **331776 decoded samples = 6.912s**, zero duration outliers, zero gaps, zero overlaps, first decoded PTS0, last decoded end6.912s, unchanged relative to the same native scene without visual insert (#2653) |
| Real output frames [#2674](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2674) | original t0.417 frame shows source Yuji with white `AND SO,`; t1.773 shows Higuruma close; t4.776 after source shot transition contains larger attentive Yuji rather than previous nearly-black overhead |
| Final caption [#2676](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2676) | original 6.05s rendered frame shows Yuji with **white `YOU'VE COMMITTED NO CRIME.`**, correct word track survives picture replacement |
| Difference from Step17B source control | Original base after1146.228 was nearly black distant overhead; new moving Yuji reaction uses actual source `1138.0–1142.172` VIDEO over output source `1146.228–1150.4`; Higuruma's genuine English dub and captions stay fixed |

**Result:** Actual moving reaction insert/actor audio/captions/packet clock capability PROVEN without fabricated words or native speech replacement. This is visual and technical source evidence, not a claim ChatGPT listened to the whole audio waveform, and it does NOT certify a complete original episode Short. Renderer request property is worker-side; normal persisted Java FinalPlan materialization must be checked in the next phase before promoting this insert to full production.

## Remaining Step17 decisions

1. **Sword beat3**: [source-prep manifest](2026-10-09-source95-step17c-weapon-wide-before-closeup-preview.json) chooses authentic source973.0–977.85 wide sword fight under exactly the existing narration. This intentionally ends before source 978.019 Higuruma glowing sword closeup, reserved for locked beat5 source979–984, avoiding repetitive footage. Pending render [#2677](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2677) still PROCESSING at this checkpoint; do not duplicate.
2. Review actual weapon v3 MP4 and verify original scene timing against final voiceover duration, no hard-black, distracting portrait crops or missing requested sword visibility.
3. Java final-plan transport and authoritative 15-beat creative-plan scene arrangement remain to be checked; no unintended step17B demo scene/corridor may enter final.
4. Then Step18 (caption/narration/audio intent), Step19 (authoritative FinalPlan), full pre-render QA and quality-first score gate overall>=8.5, hook/pacing>=8.0, zero critical defects. Publication approval unchanged.


## Step17C additional sword image A/B from actual source and final cut-in-flight

Sword scene has the **same locked text** `And in this courtroom, a death sentence becomes an actual weapon.`, Kokoro TTS, G9, no source dialogue. Beat5 separately keeps original sword closeup source979–984.

- First replacement [#2677](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2677): genuine sword/both fighters source973–977.85, FIT_BLUR. Real output `source95-step17c-weapon-wide-before-closeup-v1-1080.mp4`, 4.776s 1080×1920 24000/1001, audio4.757s, SHA256 `3012a19fbae38b168a724ed64382861957c6502388dd048e6ba9fea9f9f3e0ea` [metadata #2679](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2679); actual frame #2680 @2.35 seconds shows both fighters plus glowing sword with `DEATH SENTENCE` orange creator subtitle. Loudness #2681 −14.31 LUFS/true peak −1.99dBTP. Semantically beats prior irrelevant corridor, but objects were comparatively small.
- Second editorial hard-reframe [#2682](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2682) same 4.776s scene using right-focused Yuji until975.4 then left-focused sword through977.85. Metadata [#2683](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2683) exact source audio/video duration unchanged. Real frames [#2684](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2684) @1.314 show much larger Yuji, @3.316 center glowing sword, **BUT @4.372 original Higuruma sword close-up loses the RIGHT HALF OF HIS FACE AND BLADE** due to stale left focusX .30 across a source shot boundary. **REJECTED, not suitable for final Short**. No artificial crop acceptance based on metadata tests.
- Independent actual original source [#2685](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2685) shows centered Higuruma and complete glowing blade @977.313. Third focused candidate manifest [Step17C sword subject cut v3](2026-10-09-source95-step17c-weapon-subject-cut-v3.json) uses grounded subject edits: Yuji focusX .72 @973–975.4; left glowing sword focusX .30 @975.4–976.6; centered Higuruma focusX .52 @976.6–977.85. Source and caption/TTS unchanged, source 979–984 hero sword remains separate beat5. Render control [#2686](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2686) processing when this was written. **Do NOT claim v3 framing pass without independently seeing the actual rendered closeup.**

**New forward-quality issue:** The successful original-audio Yuji reaction insert uses scene-visual source `1138.0–1142.172`, while original Step16B beat12 `yuji-remorse-lead` separately chooses `1137.8–1141.8`. The two use nearly identical frames. This may look like accidental footage repetition in the complete Short; next Step17D or final-plan scene review must remove/reselect the beat12 visual or explicitly justify the deliberate replay. Do **not** silently reuse both and call the visual retention gate PASS.

## 2026-10-09 Step17C terminal: REAL VO sword subject-cut v3 technical/visual PASS; next Step17D

Local third sword attempt [#2686](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2686) **HTTP200**, output `generated/videos/source95-step17c-weapon-subject-cut-v3-1080.mp4` from exact reproducible [v3 JSON](2026-10-09-source95-step17c-weapon-subject-cut-v3.json). Independent [metadata #2688](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2688): SHA-256 `c20b5af4a6f631f499abbca3a7d9a55aaf4cd0bc2db7e01cfa5743cd2403819e`, 1080×1920, 24000/1001, MP4 **4.776s** with 4.75475s video/4.757s audio, exactly same measured narration duration as sword FIT_BLUR/v2 A/B. G9 `PREMIUM_SDR_MAX_RICH` explicit.

**Real source-rendered frame QA [#2689](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2689):** frame1 @1.314s captures Yuji enlarged at right focusX .72; frame2 @3.212s shows bright sword and owner clearly at left focusX .30 with original orange `BECOMES AN ACTUAL WEAPON.` caption; final frame3 @4.268s shows centered Higuruma and ENTIRE face, hands, and glowing Executioner's Sword under corrected focusX .52. Contrast failed v2 [#2684](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2684), whose final .30 crop cut half the face/blade. Editorial focus change exactly at intended bounded source shot range 976.6, under one unchanged narrator recording; no missing black interval or face-cut in sampled shots. Source original sword hero closeup at `979–984` remains reserved for later beat5, so source frames from973–977.85 are not repeated verbatim, but adjacent sword shots must still be judged for perceptual repetition in full Short.

**Phase Step17C: COMPLETE for original actor reaction-insert engineering proof, source-caption PTS safety, and sword shot-specific bounded visual QA.** Actor native audio remains 1.0x, 1,925 indexed verified whole episode +16 previously approved native supplemental words intact; no full Short, no Java FinalPlan submission, no paid GPU, no publication. Source-reaction visuals + pure shot edits have now passed *actual source frame inspection*, not just FFmpeg HTTP200.

**Next Step17D (not yet started):** review 15-beat assembled edit for accidental identical Yuji shot reuse—new original-dub visual-only insert video source1138–1142.172 overlaps original beat12 narration video source1137.8–1141.8, must resolve via revised visually matched source or remove/retime redundant beat12 in editorial approval. Inspect/implement/test persistent Java FinalPlan → worker `videoReactionInserts` propagation with source-bound safety; current proven API is a direct media-worker diagnostic, NOT Java FinalPlan contract. Review shot14 finale, re-evaluate technical/audio intent, and only then Step18/Step19 and one full video. Release model QA overall>=8.5, hook/pacing>=8, no critical defects remains future gate.

**Step17C phase-complete Telegram delivered:** Rich ACTION_REQUIRED notification [#2690](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2690) created durable outbox event **848**. Independent [#2691](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2691) confirmed provider status **DELIVERED** on first attempt at **2026-10-09T16:55:49.089921Z**, no delivery error. Notification identifies source95/JJK S03E09/workflow32, 6.945s actual original 1.0x audio reaction render + immutable indexes1690–1697 with captions, the final verified 4.776s Higuruma sword subject cut and rejected crop, G9/local-only safeguards, and explicitly requests the user to reply **continue** for Step17D duplicate-Yuji-source shot/final-plan transport/15-beat edit QA. Do not confuse phase proof with the final Short or YouTube approval.
