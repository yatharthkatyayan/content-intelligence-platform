# Source95 — Step19C final 16-scene editorial plan — ACCEPTED / NO-AI PREVIEW PASS

Date: 2026-10-10 (project timezone Asia/Kolkata)
Repository branch: `feature/engagement-bait-cross-episode-render`
Episode: Jujutsu Kaisen S03E09 original English dub; sourceContentId **95**, workflow **32**
Selected short: **Yuji Was Innocent. He Still Pleaded Guilty.**
Candidate key: `source95-yuji-guilt-paradox`

## Phase result

**STEP19C COMPLETED:** Full 16-scene authoritative external-GPT FinalPlan has been authored using the latest persisted package/script, submitted and independently re-read. The deterministic **no-AI materialization preview returned HTTP200** and produced the expected 16 executable CreativeScenes. This is a **pre-render production pass, NOT a completed video or final AI quality pass**.

- Complete submitted artifact: [Step19C FinalPlan JSON](2026-10-10-source95-step19c-final-editorial-plan.json), authored as a `AnimeMomentHookFinalEditorialPlanSubmission` compatible payload. GitHub commit `aee53b1b71d63514a7253bd8b32936ce88da12ea`.
- Production control [#2789](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2789) `moment.final-plan.submit` **HTTP202**, current source/context/candidate/script all accepted, version `anime-moment-hook-final-editorial-v2`.
- Current plan verification control [#2790](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2790) `moment.final-plan.get` **HTTP200**, persisted fresh plan/keys match.
- No-AI materialization control [#2791](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2791) `moment.final-plan.preview` **HTTP200**. `creativePlan.estimatedDurationSeconds=83` (integer ceiling of exact **82.515s** planned source/creator material); `creativePlan.scenes=16`, `storyPlan.beats=16`, `script.narrationBlocks=10`.
- Authoritative production fingerprints:
  - source: `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`
  - context: `b80cd92bea8d481a850f1dacfc784228c8d970bea2e1998c0bc9ce01c6158da0`
  - candidate: `0a3400e1a85198fa80b6b2cccc34d6d4d2ce0b94b9089702f789b69190c2b59a`
  - script: `1878bf283f790ab0bd48b2ef57171c7655a22b6d85076c286a949470b48c723e`
- `targetShortSeconds=78`; planned exact runtime **82.515s**, inside Java validator's target +5s safety allowance, and the renderer's eventual actual runtime is **not yet measured** (generated Kokoro TTS timing can shorten source-budget windows).

## Editorial and caption provenance

- Original 15 source95 Step15 locked beats are fully preserved; only beat 3 was intentionally split at its approved sentence boundary into **scene 3** (t895.93–900.5 source, integer 4s narrated, intentionally excludes source 900.566–902.568 black) and **scene 4** (t973–978, integer 5s narrated, authentic Higuruma sword visual). All subsequent source beat indexes remapped +1. This produces **6 protected `SOURCE_AUDIO` original actor scenes** and **10 creator `NARRATION_OVER_SOURCE` scenes**, with every creator `voiceoverText` exactly matching its `captionText` in the materialized preview.
- Full `SOURCE_AUDIO` scenes and exact caption provenance:
  - scene 1 original Yuji confession 881.750–885.930 — **12** selected original dub words from exact approved supplemental registry clip (locally relative word indexes 0–11, *not* global WhisperX indexes)
  - scene 2 original Judgeman death sentence 888.805–895.930 — **4** original dub words from second exact approved supplemental registry clip (relative indexes 0–3)
  - scene 8 Higuruma question 1072.700–1075.250 — immutable baseline indexes **1606–1611**, six full words
  - scene 10 Higuruma Sukuna reveal 1087.750–1090.600 — immutable baseline indexes **1648–1652**, five full words; `intentionalPartialStart=true` to transparently acknowledge the source begins after earlier continuing phrase `you,` at index1647, while keeping Sukuna's reveal
  - scene 12 Higuruma innocence 1143.490–1150.400 — immutable baseline indexes **1690–1697**, eight words and original pause
  - scene 14 Yuji remorse 1152.250–1158.150 — immutable baseline indexes **1698–1713**, sixteen words, final `him.` original raw ASR confidence **0.475** and original timings1157.763–1157.843 preserved without pretending acoustic confidence increased. FinalPlan supplies a separate lexical-review confidence and explicitly documents the difference; actual prior original-dub source/CC/caption QA is preserved.
- Supplemental approved resource: `src/main/resources/anime/approved-supplemental-source-words/source95-20261009.json`; original whole-episode 1,925-word WHISPER_X baseline and verified correction overlay **unchanged**. Source caption scene windows and original word timings passed Java production validator.
- Actor/source voice rate is original **1.0×**, original words are captioned **white**, source audio never plays under original narrator. Generated Kokoro voice/captions only in muted-source narration scenes. No new ASR, no word index inventions, no additional paid service.
- Original Step17E approved shot-specific `videoShotEdits` survived persistence for scenes **4, 7, 9, 12**, with authentic reaction video insert only in scene **12** (1146.228–1150.4 source actor audio remains unbroken; video-only source 1138.0). Original scene 13 uses distinct source video **1158.3–1163.35** rather than the previous literally repeated 1137.8–1141.8. Original final shot scene15 correctly depicts centered **Yuji**, not Higuruma.
- Explicit typed G9 `pictureGrade=PREMIUM_SDR_MAX_RICH`, `renderProfile=STANDARD_1080`, 24000/1001 fps and original dub playback speed1.0x are platform-side **render-request factory** invariants accepted at prior Step17E (not user-authored fields in FinalPlan's Java DTO). **Must confirm** their actual values on the persisted media-job request after queueing; this preview by itself is not proof of grade at runtime.

## Verified preview payload behavior

No-AI preview scenes 0–15 all had nonempty source segment IDs. Source-audio CreativeScene type is `PLAY_SOURCE`; creator type is `NARRATION_OVER_SOURCE`. Creator scene voice and caption were identical in all 10. Scene 13 muted source visual is deterministically clamped to t1158.3–1163.3 from five-second narration budget despite the longer source allowance t1163.35; earlier bounded Kokoro output measured4.901s, so final actual caption/audio transition still requires whole-video QA. The reported 83s is planning ceiling, **not an MP4 runtime or YouTube duration**.

One creative review caveat: scene4 uses genuine t973–978 sword aftermath and scene6 uses t979–984 hero sword. Source shots are distinct but visually adjacent, so assess perceptual over-repetition in the final assembled render; no new source/voice compromises solely to hit nominal 78 seconds.

## NEXT: Step19D — one real complete local render + quality-first review

1. Before queueing, read-only `moment.jobs` / `media.jobs` for source95 and candidate to prevent duplicate/in-flight expensive work; reuse persisted plan/caches.
2. `moment.queue` **only this one candidate**, do not `queue-all`, do not force replan unless needed (new current FinalPlan is already validated). Existing serialized DB media queue and one local worker only; **no paid GPU, no hosted GitHub Actions**.
3. Verify actual resulting persisted `CreativeRenderRequest` carries all four authoritative manual shot partitions, exactly one original audio-preserving reaction insertion, 16 original source/creator scenes, verified native word captions, `pictureGrade=PREMIUM_SDR_MAX_RICH`, `renderProfile=STANDARD_1080`, source audio 1.0× and source/candidate/script current fingerprints.
4. Once output truly completes, inspect complete actual 1080x1920 original-source 24000/1001fps artifact (not just review metadata): frames/hook/face and sword/black source, entire actor and narrator AAC sound & words, missing/doubled captions, phrase truncation, TTS/caption alignment, all scene cuts, stage pacing, emotional self-containedness, unintended repeated visual shots and mastering; if any failure fix targeted scene and rerender, not the whole episode's expensive processing.
5. **Release AI QA:** overall >=8.5/10, opening hook >=8, pacing/retention potential >=8, and zero critical technical/editorial defects. Do **not** upload, publish, change approvals or say release-ready until actual full edit is assessed. User remains release authority.

**No complete Short has been rendered/queued in Step19C.** Source95 production FinalPlan authoring and no-AI preview are complete. This checkpoint is durable, and next continuation starts directly at Step19D (queue and full QA).

## Step19C completion notification — delivered

Readably formatted Telegram phase handoff via [control #2793](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2793), Spring notification outbox **event 875** HTTP202 accepted; independent [delivery check #2794](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2794) **HTTP200**, `deliveryStatus=DELIVERED`, one attempt, no errors, delivered at **2026-10-09T18:40:49.602542Z** (2026-10-10 Asia/Kolkata). ACTION_REQUIRED content asks user to reply `continue` for Step19D one local full render and quality QA. This notification is not a release or publication approval.
