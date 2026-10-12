# Source119 P05 — existing native → creator → native audio-proof read-only QA

**Actual input:** only bounded source119 P05 preview `docs/short-production-runs/2026-10-12-source119-p05-native-kokoro-native-audio-qa-preview-request.json`, not complete 10-scene Short. **Output:** `generated/videos/source119-p05-native-narrator-kokoro-ryu-audio-proof-v1.mp4` (real local completed render [#3430](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3430), HTTP200). Actor source 1.0×, creator Kokoro configured 1.5×, original audio muted under creator in middle. Immutable source119 actor transcript/caches remain unchanged.

## Empirical artifact and packet proof (no rerender)

| Check | Actual measurement / evidence |
|---|---|
| Original local media availability | [#3434](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3434), HTTP200 exact GENERATED_VIDEO artifact ID |
| Fingerprint | `4085823ac84dffec3362d9ffb6381770d411e0298098fb68787eca7275e65b76` |
| File size / canvas / fps | 9,269,173 bytes; 1080×1920; 24000/1001 fps |
| Video | container24.42s, video stream start0.021s, duration24.399375s |
| Audio | start0.0s, stream duration24.32s, 48kHz AAC |
| Decoded audio | 1,167,360 samples =24.32s, 1,140 decoded frames |
| Encoded packets |1,141, first PTS−0.021333s (AAC priming), first decoded PTS0.0, decoded end24.3200003s |
| Packet continuity | [#3435](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3435): 0 positive gaps, 0 negative overlaps, 0 duration outliers |
| Program mastering | [#3436](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3436): integrated −14.56 LUFS, LRA7.4 LU, true peak−1.64dBTP |
| Tail energy | last t24.12–24.32 mean−17.2dB, preceding200ms also−17.2dB. **Not silent**; audio ends ~0.10s before video container. Native terminal utterance `table.` occurs well before the final ~0.1s, not evidence of clipped source speech |
| Worker diagnostic limitation | `audioHandoffDiagnostics=null` in normal #3430 response because optional `diagnoseAudioHandoff` was not requested; packet continuity is independently measured but is not direct human/model auditory scene-transition approval |

## Actual displayed white/orange caption and boundary evidence

Read-only sampled real JPEG frames from the **existing** MP4: [#3437](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3437) 13 samples over t0–23.9; targeted original source-narrator → creator scene [#3442](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3442), creator → Ryu [#3443](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3443), terminal original source [#3444](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3444). All HTTP200 without a media rerender.

- t1.939 (original narrator): **white** `THEIR DOMAINS HAD BEEN`, showing timed source-native captions over the original roach-intrusion frame. t9.322: **white** `AND SO THE BARRIERS` at scene source ~1152.36; matches approved indexed source-clock envelope. t13.972 **white** `COLLAPSED.` in source narrator close to scene end, uncut factual payoff.
- t14.890 (creator started after measured native end ~14.39): **orange** `THREE DOMAINS WERE ALREADY`, no white-source overlay in this sampled frame. t18.247 **orange** `FOURTH ONE.`, clarifying Kurourushi DID NOT use a fourth Domain; t20.187 **orange** `WORST MOMENT.`. Source original audio explicitly muted for creator.
- t21.185 (original Ryu starts after measured creator end ~20.82): **white** `YOU AND THE ROACH`, no orange creator overlap in sampled frame. t23.582 **white** `MY TABLE.`, genuine terminal punctuation displayed. Real source shot shows Ryu building cursed-energy blast at end.
- Framing is **existing FIT_BLUR/portrait control**, not requested larger square/native1:1 experiment and not final grade or enhancement. Original orange/white captions appear safely legible in inspected actual frames; wide/portrait finishing comparison remains upcoming.

**Clock arithmetic:** t0–14.39 original narrator full 24 words / original actor natural1.0×; measured creator segment duration ~6.43s at generated Kokoro1.5× (original request provisional `durationSeconds=9` is not actual output duration); t20.82–24.42 Ryu original 10 words natural1.0×. Render measured actual duration24.42 matches this structure, not naive14.39+9+3.6=26.99. No fallback silence inferred.

## Decision

**Result:** `P05_SELECTED_PREVIEW_PACKET_CLOCK_MASTERING_AND_DISPLAYED_CAPTION_HANDOFF_MEASUREMENT_PASS` supported by actual local runtime evidence. This **does not** certify direct ChatGPT hearing (media bridge tool currently text/base64-only), comprehensive sample-by-sample intelligibility, exact acoustic splice waveforms, or final 10-scene Short QA. With direct listening explicitly deferred, no newly invented pass/whole-episode correction is necessary; use the real packet/caption/PTS evidence and preserve honest remaining risks. Full P05 cannot exit until producer's actual selected 10-scene persistent Java request has creator1.5× parity, measured final locked-voice timing, shot-safe layout and pre-render validation. Any newly discovered native source phrase discrepancy reopens its original owner rather than masking under white captions.

**Actual pipeline mismatch found and repaired in repository:** `src/main/java/com/yatharth/contentplatform/content/anime/moment/AnimeMomentHookPipelineService.java` used `MOMENT_HOOK_NARRATION_PLAYBACK_RATE=1.0`, contradicting this successful source119 proof `narrationPlaybackRate=1.5` and user anime policy. Updated **creator-only** constant to1.5 commit `961011d13cfd379f477d19e6d7951a5458b5cf8a`, original native clips unchanged; regression assertion in `src/test/java/com/yatharth/contentplatform/content/anime/moment/AnimeMomentHookPipelineServiceTests.java` commit `676ef5e2b455c258253601a65f6f2af81d4a4cfa`. Local updater listener #3440 LISTENING and update requested #3441 202 Accepted; independent updater terminal/deployed SHA/test results must be read, **do not claim deployed yet** or issue a duplicate update while it runs.

### Next
Read one terminal `control-agent.update-status` until candidate test/deploy exits; if succeeds, independently verify production plan `narrationPlaybackRate=1.5` from actual returned render request (not just the repo constant). Reconcile accepted 10-scene FinalPlan vs measured Kokoro duration and shot choices, target73–90s depending on real narration, full creator wording preserved, source24+Ryu10 native captions, then P05 pre-render gate. User's square active video area, Topaz-like free detail benchmark and scene-specific color are deliberately AFTER audio.
