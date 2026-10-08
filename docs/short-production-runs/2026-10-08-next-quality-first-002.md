# Next Quality-First Short 002 — Yuji Convicts Himself (Source 95)

Date: 2026-10-08
Run status: **ACTIVE — source/video editorial discovery started; mandatory WHISPER_X transcript baseline BLOCKED. NO final script, render or upload.**
Repository branch: `feature/engagement-bait-cross-episode-render`

## SOP 1–4: Current state and channel evidence

- Mandatory bootstrap and current active production/docs read; current GitHub branch checked. Existing Naoya source94 Short #36 is completed and separately uploaded/scheduled per its dedicated ledger; **do not duplicate or disturb that publication**.
- Latest owned analytics from control **#1999**: 3 previously published Shorts have average percentage viewed around 34.82%, 36.62%, 37.68% respectively; newly prepared Naoya upload currently showed **zero measured public views**, so no inference of roast effectiveness. Channel feedback currently supports better first seconds and an earned story payoff, not a proven universal tone.
- Distinct new topic preferred over another Maki/Naoya re-edit: JJK Season 3 Episode 9 trial **Yuji accepts guilt for the Shibuya massacre although Higuruma's evidence points to Sukuna controlling his body**. Emotional contradiction plus striking stylized courtroom visuals offer better creative distinctness than repeating the previous Short.
- External fandom idea discovery: 2026-03-05 anime-only episode discussion https://www.reddit.com/r/JuJutsuKaisen/comments/1rlmy92/jujutsu_kaisen_season_3_episode_9_anime_only/ discusses Yuji's irrational guilt and Higuruma's system; https://www.reddit.com/r/JuJutsuKaisen/comments/1rlvrpo/one_small_detail_from_todays_episode_s3e9/ highlights Higuruma's discomfort. YouTube non-Short reaction evidence: https://www.youtube.com/watch?v=RCpZ6RubsiM and https://www.youtube.com/watch?v=smBvXtNl-lQ (reaction video interest, **not evidence of Shorts retention**). The working tone and audience-fit scores remain **hypotheses**, not analytics predictions.

## SOP 5–6: Source inventory and verification constraints

- Local library control **#2000** found all twelve JJK S03E01–S03E12 English dubbed files. This next Short specifically uses `[Yameii] Jujutsu Kaisen - S03E09 [English Dub] [CR WEB-DL 1080p H264 AAC] [BA885113].mkv`; inspected via control **#2008**, 1420.01sec, 1920×1080, 24000/1001, English AAC audio stream index 1, subtitle streams include English signs and English closed captions.
- SourceContentId **95** / workflow **#32**; video and proxy stages completed, existing analysis proxy `anime-analysis-32a4517f76de5ec4-7c80c32d4d.mp4`, source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`. Source status controls **#2001/#2007** report **FAILED at CAPTION_VALIDATION**, retries 8, precise prerequisite error: *Timing-authoritative full-episode transcript is not ready; requiredEngine=WHISPER_X*. Existing audio/video preprocessing timestamps are complete; there is no reason to trash them.
- Controls **#2005/#2006** reported HTTP 500 on transcript verification and verification-context. Root visible cause is missing full episode authoritative WHISPER_X transcript; **do not treat these generic 500s as permission to fabricate caption verification**.
- Source segments #2012 list 259 cached text segments spanning the episode, useful **only for locating story windows**. They have evident lexical errors (e.g., `Judge Mann`, `non-compost mentis`); **do not use this text as validated dub captions or authoritative word times**.
- Local media worker supports a diagnostic **window-based transcript** API and Java service already has a `getOrCreateWindow(start,end)` cache method. However the currently configured provider may be Groq; neither this window nor a Groq full-episode row counts as authoritative WHISPER_X. The current standard `episode.transcript-preprocess` accepts **chunkSeconds** and **overlapSeconds**, not a targeted source-time range, and current config can reuse Groq. Carefully inspect engine/config before running costly duplicate full-episode ASR.
- GridShare runtime inventory control **#2013** showed **no running GPU**; two prior instances stopped/errored. Any new paid GPU must have explicit approval with rate and stop plan before launch. Local CPU WhisperX dependencies exist in worker Dockerfile, but the 8GB host and whole 24-min episode are a safety/cost trade-off requiring a bounded execution plan.
- Telegram INFO notification **#593** requested via #2009 to surface the S03E09 WhisperX blocker; verify delivered state before phase close.

## SOP 7–8: Mandatory creative breadth (provisional; not source-verified final dialogue)

A. **SELECTED WORKING ANGLE — “Yuji Was Innocent. He Still Pleaded Guilty.”** A self-incrimination tragedy, not a cheap character roast. Contrast an instant confession / imminent death penalty against the evidence that Sukuna had control and Yuji could not prevent it. End on Yuji's emotional conviction rather than generic moral court jargon.

B. **“Higuruma Built a Perfect Court. It Still Condemned the Wrong Man.”** Distinct system-versus-human-inconsistency angle emphasizing Higuruma's professional crisis and choice to release his technique. More setup-heavy; stronger as an alternate only if verified source footage supplies immediate visual explanation.

C. **“Who actually caused Shibuya? Sukuna vs. Megumi vs. Yuji.”** Cross-season causal courtroom experiment needing source87 S02E17 actual caption verification and multiple chapter-source receipts, presently more complex and more likely to oversimplify blame. Preserve as alternate; do not force into A's runtime.

**Provisional source windows inferred from existing nonauthoritative cache only (all require real WhisperX + picture/audio proof):**
- ~869–894s: renewed accusation against Yuji, brief self-admission and penalty.
- ~1071–1094s: Higuruma challenges confession and indicates evidence identifying Sukuna instead of Yuji.
- ~1116–1158s: legal inability to control Sukuna, Yuji takes moral blame anyway; psychological payoff.
- ~1162–1183s: Higuruma reacts, releases technique, rethinks his path.

**Opening-first retention hypothesis:** a half-second visual Higuruma/Judgeman response followed by a short, source-accurate line explaining “He confessed to a massacre he couldn't control.” Preserve the explicit Shibuya/Sukuna twist as a later reveal rather than spoil every receipt upfront. Aim for a tight ~60–85 seconds **only if the evidence earns the runtime**.

**Tone choice:** emotionally sharp conversational American English, restrained and occasionally sardonic about courtroom procedure but **never roast Yuji's trauma**. Use first-person moral tension: court evidence versus survivor's guilt. Anime original speech drives the pivotal confession, correction and “my fault” lines when WhisperX verifies exact audio words and natural boundaries. No invented quotes. Use source94's selected G9 `PREMIUM_SDR_MAX_RICH` as starting anime grade, preserve captions before picture-grade effects, subject-safe shot framing, and only override if source95's red/white highlight detail clips.

## SOP 9–13: Current recovery action and stop gate

**Quality-first non-skipping rule:** This defect is **not a small corrupt scene**; a whole authoritative WhisperX baseline is missing. Do not isolate/voiceover the confession to evade full-episode transcript verification. Preserve complete proxy/video/Groq supporting cache, source frames, and subtitle metadata; investigate WhisperX processing/reimport with a bounded resource plan. Exact source ID, times and config must be validated and preserved. If a later specific gap appears, attempt timestamp-limited overlapping chunk recovery first; treat narration-over-source/omission as the last localized fallback only.

**Next tasks:**
1. Confirm #2014/#2015 high-density real proxy frames around Yuji's courtroom confession and innocence revelation. Additional broad frames #2010/#2011 confirm actual episode content, including stylized red and courtroom shot compositions; do not overclaim unseen visuals.
2. Determine safe/local or explicitly approved cloud WhisperX plan for missing baseline **without rerunning correct analysis-proxy/video preprocessing or consuming another Groq full-episode transcription**. This may require a separate bounded phase.
3. Once full authoritative transcript exists, run two explicit full-episode word-by-word verification passes; resolve every unsafe caption word/term and source-audio boundary. Then Episode Intelligence, story package, editor/script, scene plan, G9 render, actual-media QA >=8.5 overall / >=8 hook / >=8 pacing and zero critical defects.
4. Never queue or upload a Short with unverified original dialogue merely to make 2–3/day. Daily throughput is now explicitly **secondary** to source accuracy/story/picture/audio quality.

All previous source94 Shorts and user-authorized scheduling remain independent and unaffected.

## 2026-10-08 20:26 IST — local-only mandate and live recovery checkpoint

**User explicitly disallowed paid GPUs.** Proceed exclusively through the existing local media worker and local CPU-bound WhisperX for source95; no GridShare/paid GPU launch, queue or recommendation. User prioritizes quality over daily volume. In particular, no new render or uploaded video is warranted while source95's complete timing-authoritative `WHISPER_X` transcript is missing.

Live control issue **#2023** reconfirmed workflow 32 / source95 `FAILED/CAPTION_VALIDATION`, 8 attempts, with `requiredEngine=WHISPER_X`; valid source95 analysis-proxy and video preprocessing remain intact. The existing `episode.transcript-window-cache` action is for *localized* failures **after** the full-episode baseline is present and does not cure this missing-baseline gate. An attempted `local-media.dub-transcript-cache-key` diagnostic through #2024 was not exposed by the existing operator bridge, so it failed **before** reaching the media worker. New local-only diagnostics should explicitly inspect current provider and prove a bounded local CPU WhisperX path before attempting any full-episode recovery. Preserve no duplicate paid tasks and no unchecked re-preprocess.

Next meaningful execution stages: expose/check safe local worker provider diagnostic; verify local-only WhisperX on a bounded Yuji courtroom window; if viable, implement/use idempotent local full-episode transcript reconstruction without invalidating good cached frames/proxy, then two-pass lexical verification and AI creative editorial. Do not claim CPU memory or completion until measured. This is a safe **phase boundary** if workload becomes expensive.

## Local media worker WhisperX recovery — phase 1 implementation (2026-10-08)

Created an opt-in 30-second maximum **local CPU WhisperX** diagnostic for original episode windows on the existing `local-media.dub-transcript-window` endpoint. It bypasses global Groq *only when* `localWhisperxOnly=true` and uses an allowlisted named model, initially `medium.en`. The local inference remains an ephemeral memory-reclaiming process and returns `WHISPER_X` aligned words, engine and model; it does **not persist as a full transcript** or pass caption verification. Added a lightweight provider-cache-key bridge to inspect runtime setting without heavy inference. Scoped request validation and relevant tests added. This is the safe first local-only prerequisite check for Yuji courtroom windows ~1071–1094s and source95; do not rerun successful analysis proxy/video or use paid GPU.

Files: `media-worker/app/main.py`, `control-agent/app.py`, `media-worker/app/test_local_episode.py`, `control-agent/test_app.py`. Next: deploy via local updater; inspect runtime provider; attempt a 15–20s aligned local CPU window if feasible, and record actual memory/time/error evidence before full-episode recovery implementation. Respect user quality priority even if this takes multiple phases.

## Local runtime probe after deployment — 2026-10-08

Local updater control **#2033** verified deployed SHA **`efdc1f506dcd0d5492b9b73d6ef86efbd8472709`**, 116 Spring tests PASS (0 failures), normal local media/control gates and healthy stack. **No paid GPU/remote GPU was started.**

Control **#2034** executed new read-only `local-media.dub-transcript-cache-key` and returned HTTP 200: actual worker provider is **`groq`**, `fullEpisodePreferred=true`, source95 fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`, provider config fingerprint `eded6e12d1bbed116aa576310a8c04d49f44412d0ec63134e53bd329b07aeb3f`. This definitively explains why the unmodified global full-episode transcription route would not create the required WHISPER_X baseline. Do NOT repeat it blindly.

A 14-second diagnostic at original episode **1073–1087s** using **`localWhisperxOnly=true`** and model **`medium.en`** was requested via control **#2035**. This bypasses the global provider without changing existing cache identity or touching unrelated stages. It is a *diagnostic-only* attempt, not proof of successful transcription or caption verification until result arrives.

## 2026-10-08 — local-only Phase 1 handoff

- Local worker 14-second medium.en WhisperX diagnostic **#2035** is still **PROCESSING** at the last control check; it must not be treated as transcription success or as a finished full-episode cache. Do not start a duplicate heavy CPU task while it remains active.
- **No paid GPU** remains an explicit user-wide instruction, also now in `AGENTS.md` highest-priority execution restrictions.
- Telegram ACTION_REQUIRED notification issue **#2036**, event **#595**, verified **DELIVERED** through issue **#2037** at 2026-10-08 15:26:22 UTC, one attempt. User can ask `continue source95 local WhisperX recovery` to check diagnostic and proceed with safe local full-episode processing.
- In the meantime do not upload or publish any source95 Short, assume Groq is authoritative, claim 2-pass verification, or erase already completed episode proxy/video work.

## 2026-10-08 — Phase 2 continuation: CPU probe status and recovery-path audit

**Live check:** GitHub control **#2035** remains OPEN with only the `CONTENT CONTROL PROCESSING` acknowledgment for `local-media.dub-transcript-window`. The 1073–1087s `medium.en` test has **not** returned transcript words, success, elapsed inference time, or a failure reason. Do not interpret issue creation or the PROCESSING comment as model validation. Do not duplicate or interrupt this expensive CPU run.

**Confirmed implementation constraints from the active branch:**

- `media-worker/app/main.py` explicitly supports the opt-in `localWhisperxOnly=true` 30-second diagnostic and returns `engine=WHISPER_X` with a *diagnostic-only* config fingerprint; the request **does not persist** a reusable episode transcript.
- `media-worker/app/whisperx_transcriber.py` loads WhisperX in an isolated child, CPU `int8` when device selection resolves to CPU; model memory is reclaimed when the child exits. Its default child timeout is **7200 seconds** unless overridden. `docker-compose.yml` sets control-agent HTTP request timeout to **1800 seconds** by default. These are code defaults, not proof of actual running CPU time or memory use; a long-running probe may reach the control timeout first.
- `src/main/java/com/yatharth/contentplatform/source/anime/transcript/service/AnimeDubTranscriptCacheService.java` currently binds its standard `preprocessEpisode` and `getOrCreateWindowLocked` calls to the regular media-worker inspection/cache-key config fingerprint. Since deployed worker config is `groq`, standard `episode.transcript-preprocess` selects the Groq full-episode path. It **cannot be used** for local WhisperX recovery unchanged and does not satisfy source95's timing-authoritative requirement.
- The existing `importFullEpisode` Spring API supports persisted full-transcript import, but a valid authoritative end-to-end coverage/overlap verification and provider-specific fingerprint must precede import. Never label raw Groq timing as WHISPER_X or assign a Groq cache identity to locally aligned words.

**Prepared implementation direction, contingent on actual #2035 result:** add an explicit, source-specific `local_whisperx` recovery/profile flow without switching the global ASR provider. Keep the configured model, independent fingerprint, audio stream index, source fingerprint, persisted window checkpoints, deterministic overlap deduplication and full `0–1420.01s` coverage consistent; resume only missing windows, serialize CPU heavy subprocesses, and fail closed on gaps, mismatched identities, unexpected memory/timeout, or inadequate alignment. Reuse completed analysis proxy/video/Groq supporting evidence. Prefer short windows first and tune from measured performance; do not launch 24-minute transcription until the sample establishes feasibility.

**Next execution gate:** poll **#2035** until it reaches a terminal state; inspect actual returned engine/model, aligned words/timestamps, error, and measured elapsed/resource evidence (if available). Only then implement/deploy memory-safe resumable recovery, recover/import all required words, and perform mandatory two full word-by-word verification passes before editorial render or G9 picture QA. No paid GPU, final render, publication, replacement transcript or successful probe is claimed at this checkpoint.

**Phase 2 notification:** Telegram ACTION_REQUIRED via control **#2038**, notification event **#596**, was verified **DELIVERED** (one attempt) by read-only control **#2039**, at **2026-10-08 15:35:27 UTC**. This is a phase checkpoint, not a statement that #2035 successfully transcribed audio.

## 2026-10-08 — Phase 3: local WhisperX probe SUCCESS; resumable recovery implementation staged

1. **Probe #2035 is COMPLETED with HTTP 200**, not stuck: selected English-dub 1073.0–1087.0s returned 41 real aligned words, `WHISPER_X`, `medium.en`, audio stream 1, source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438` and local diagnostic config fingerprint `bdbbcbeb438f70b17b35596efc71d73b29f7bf2eac28a79b1df18f960a405139`. Opening line: “Why did you admit your guilt?” The name *Judgeman* appears incorrectly as “Judge Mann”; do not mark lexical verification READY from raw ASR.
2. **Second model-warm local probe #2040 is also COMPLETED, HTTP 200**: 878.0–892.0s, 12 aligned words, same source/config/engine/model/stream; original source line includes “Yeah, I killed all of them. I'm not going to deny it.” No source footage/dialogue cuts were approved by this text probe alone. First issue created 15:24:09Z and closed 15:36:21Z (~12m12s); second created 15:40:30Z and closed 15:42:24Z (~1m54s). These are control wall times, not inference-only timings. The large difference suggests model cold-start/cache overhead, but CPU full-episode runtime still needs empirical testing.
3. **Code committed to active feature branch, pending local updater deployment and tests:** `control-agent/whisperx_recovery.py` adds one-window-at-a-time durable local CPU checkpoints (<=30s), lookup/status and a fail-closed full-episode import via the existing Spring endpoint. `control-agent/app.py` exposes `local-media.whisperx-recovery-window`, `-status`, `-import`. `control-agent/Dockerfile` includes the module/tests; `control-agent/test_whisperx_recovery.py` validates cache reuse, gap failure, source/config/provider rejection, and import contract. `docs/PLATFORM_CAPABILITIES.md` explains exact operator payload and durability. Import uses a separate reproducible config identity derived from the real local probe fingerprint; it does NOT adopt Groq timing. The direct probe responses #2035/#2040 remain nonpersisted and cannot themselves clear the entire baseline.
4. **Next exact action:** confirm local update listener available, deploy/tests through host local updater, inspect real deployed SHA/status; run one new bounded `local-media.whisperx-recovery-window` for the beginning of source95, then check `-status` to confirm the durable checkpoint survives and missing coverage is reported accurately. Continue windows in small batches in later bounded phases; avoid a 24-minute monolithic CPU job. Once [0,1420.01s] coverage is complete with overlapping windows, import and run mandatory full-episode two-pass word review (including join boundaries) before any G9 creative render. No paid GPU, no source95 upload or video production is authorized at this checkpoint.

## 2026-10-08 — Phase 3 live deployment and persisted first window

- Listener status control **#2041** returned `LISTENING`. Control update request **#2042** triggered the local-only updater; final update status **#2048** confirmed deployed commit **`e70be9353a25d25844da00bcf57c244a733b5596`** with a healthy PostgreSQL/API/media-worker/control-agent stack. Local updater passed candidate control-agent unit tests, 116 Spring tests (0 failures) and media-worker/media-bridge gates. This is local Docker, no paid GPU or hosted Actions.
- New recovery operation **#2049** successfully processed exact source95 window **0.000–20.000 seconds** using persisted checkpoint mode. Returned HTTP 200, `status=CHECKPOINTED`, `engine=WHISPER_X`, `model=medium.en`, 0 aligned words (no recognized speech in this window), source identity and same checked local model config. A zero-word window is a completed media-window alignment result, NOT independent proof all audio here is truly silent; join/full verification still applies.
- Independent read-only persisted recovery status **#2050** returned HTTP 200: `windowCount=1`, `coverageMaxEndSeconds=20.0`, remaining gap **[20.0,1420.01]**, `readyForImport=false`. This confirms checkpoint survives the original worker call and the readiness gate does not advance on incomplete coverage.
- Adjacent 2-second-overlap recovery window **18.000–38.000 seconds** started through control **#2051**. It is pending terminal result and must not be described as checkpointed until its `CHECKPOINTED` response arrives.
- Do not render, mark transcript READY, use Groq as authority, or repeat the completed analysis proxy/video stages. Keep local recovery windows serialized and durable; eventual full coverage/import is followed by two complete context-aware word-by-word verification passes before anime creative planning.
