# Source95 Step19D — full-Short QA inspection map (planning clocks ONLY)

2026-10-10 Asia/Kolkata. Branch `feature/engagement-bait-cross-episode-render`. Source95 Jujutsu Kaisen Season3 Episode9, workflow32, candidate `source95-yuji-guilt-paradox`.

**Sole queued complete local render:** media job **37**, output name `content-95-moment-hook-candidate-0-source95-rb545c4f8.mp4`, revision `b545c4f85bdd6fcf5a38000e4706b5fb42fe5506788cd8f912328eee6c7aa473`. Latest confirmed state as this map was prepared: `PROCESSING`; completion, runtime, full output accessibility and QA **not established**. Never enqueue a duplicate without authoritative terminal failure + validated revision decision.

## Scene plan with selected-material planning offsets

These offsets are **not measured final MP4 cut clocks**. The AI plan budgets creator narration in integer seconds but Kokoro can yield shorter actual speech; real video may be shorter and cumulative offsets will shift. Use them to choose review windows, then discover actual visual/audio cuts from real output; never present them as rendered timecodes.

| Scene | Planned output seconds | Original episode seconds | Audio lane | Manual shot partitions | Reaction-insert | Editorial line/intent |
| --- | --- | --- | --- | ---: | --- | --- |
| 01 | 0.000–4.000 | 863.000–867.000 | Creator VO | 0 | — | Yuji demanded a retrial. Then pleaded guilty to mass murder. |
| 02 | 4.000–8.180 | 881.750–885.930 | Original dub | 0 | — | Let Yuji confess in his own source English-dub voice with stunned centered face |
| 03 | 8.180–15.305 | 888.805–895.930 | Original dub | 0 | — | Sudden canon sentence with progressive mask extreme close-ups and immediate death stakes |
| 04 | 15.305–19.305 | 895.930–900.500 | Creator VO | 0 | — | That is one way to lose a retrial. |
| 05 | 19.305–24.305 | 973.000–978.000 | Creator VO | 3 | — | And in this courtroom, a death sentence becomes an actual weapon. |
| 06 | 24.305–31.305 | 841.100–848.100 | Creator VO | 0 | — | Higuruma's technique puts opponents on trial. Yuji forced a second hearing, only to face the Shibuya massacre instead. |
| 07 | 31.305–36.305 | 979.000–984.000 | Creator VO | 0 | — | Now Higuruma holds the Executioner's Sword. One clean hit, and Yuji's dead. |
| 08 | 36.305–40.305 | 1061.200–1065.200 | Creator VO | 2 | — | But when the fight keeps going, the lawyer asks a question nobody expects. |
| 09 | 40.305–42.855 | 1072.700–1075.250 | Original dub | 0 | — | Higuruma's authentic source question reframes the confession |
| 10 | 42.855–48.855 | 1075.300–1081.300 | Creator VO | 3 | — | Turns out Higuruma already saw evidence Yuji didn't. And the answer isn't in Yuji's confession. |
| 11 | 48.855–51.705 | 1087.750–1090.600 | Original dub | 0 | — | Reveal who actually controlled the body, with real Higuruma/Yuji visual context |
| 12 | 51.705–59.705 | 1127.300–1135.300 | Creator VO | 0 | — | Sukuna took control of Yuji's body. Yuji never chose that. Citing Article 39, Higuruma argues he can't be blamed for actions he couldn't con |
| 13 | 59.705–66.615 | 1143.490–1150.400 | Original dub | 3 | YES | Let Higuruma pronounce Yuji's legal innocence (NOT a formal Judgeman overturned verdict) |
| 14 | 66.615–71.615 | 1158.300–1163.350 | Creator VO | 0 | — | That should be his way out of the blame. But listen to Yuji's answer. |
| 15 | 71.615–77.515 | 1152.250–1158.150 | Original dub | 0 | — | Essential payoff: let genuine character grief land without narrator overlap or joke |
| 16 | 77.515–82.515 | 1163.500–1168.500 | Creator VO | 0 | — | Higuruma could make the case for Yuji's innocence. He couldn't make Yuji believe it. |

**Selected material: 82.515s**, 16 scenes, **6 native dub** (original speech1.0× and authored white captions), **10 creator** (muted original with Kokoro and orange phrase captions), four shot-partitioned scenes and exactly one original-actor-audio-preserving video-only reaction insert. Source windows can be intentionally reordered and are not an error solely for chronological discontinuity. Source95 immutable full-episode words and 16 approved independent source words must not be changed.

## Review sequence once job37 is COMPLETED

1. Independently read back `media.job` 37: terminal `COMPLETED`, exact `outputFilePath`, duration, source95 candidate revision, no retry/error. Fetch generated-video `review.artifacts` inventory and compare output name/fingerprint. A `PROCESSING` state is never a reviewable Short.
2. `review.metadata` on exact resulting `GENERATED_VIDEO` filename: 1080×1920, source 24000/1001 fps, H.264 yuv420p/BT.709, 48k AAC, actual duration. Confirm no black/blank frames in early portrait, post-verdict scene4 (source 900.566–902.568 previously rejected), sword scenes5/7, the source11 reveal and final reaction.
3. For visual evidence split actual complete output into ~0–20,20–40,40–60,60–end seconds, with 15–25 `review.frames` samples per bounded range (up to60 supported/request); also target scene cuts and caption phrase midpoints explicitly, using **actual detected video times**. Review real returned JPEG images, not just service HTTP200. Look for cut face/eyes, offscreen sword, black fills, unwanted FIT_BLUR, subject swaps, duplicate frames/visual beats, reaction placement and visual coherence.
4. Mandatory dialogue-caption anchors: native Yuji confession and Judgeman verdict at beginning (12 +4 genuinely aligned supplemental approved words); Higuruma `Why did you admit your guilt?`; reveal `Sukuna! You didn't kill them!`; `And so, you're innocent. You've committed no crime.`; remorse `Regardless ... Because I was too weak to stop him.` (raw word1713 acoustically .475 with independent lexical evidence). Verify **every spoken caption word** and natural uncut actor voice1.0×. No false claims of direct listening if tool only returns image or extracted base64 audio.
5. Creator caption track: orange words match every Kokoro narration phrase, no early end, extra stale text or source-dialogue overlap. Check actor→narrator→actor transitions and native source pause as real speech. Note 16-scenes plan includes original sword source973–978 then adjacent but distinct979–984 sword closer; full output may feel duplicated despite distinct frames.
6. `review.loudness` and appropriate read-only audio timing probe: evaluate final integrated loudness and true peak against roughly −14 LUFS/−1.5dBTP, decoded sound duration/synchronization, audio cut/drop, final samples. **Do not use the <=30s packet timing action on an 80s final MP4**; use a supported full-video probe, or separate bounded clip diagnostics if actually supported.
7. Model-led score on actual output: **overall≥8.5/10, opening-hook≥8/10, pacing/retention≥8/10 and zero critical technical/editorial defects**. Record deficits concretely in this run and `docs/GENERATED_SHORT_SCORES.md` only after real evidence. No automatic YouTube review upload, schedule or publication from render success alone.

## Stop conditions

- Current state `PROCESSING`: do **not** claim render, artifact QA or user-visible finished video; continue read-only status via job37, not another `moment.queue`.
- If `FAILED`: inspect specific local-worker failure and implement a bounded fix; preserve authoritative FinalPlan, verified words, G9, actor1.0x, no paid GPU. Only requeue after evidence-based revision and duplicate checks.
- If local rendered artifact cannot be accessed for *direct* complete perceptual QA, follow platform-access-first SOP; send readable Telegram ACTION_REQUIRED with exact file identity only after exhausting direct existing access tools. Partial screenshots/metadata alone cannot substantiate a final pass.
