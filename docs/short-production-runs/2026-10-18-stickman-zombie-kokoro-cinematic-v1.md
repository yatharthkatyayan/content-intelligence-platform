# Stickman zombie survival — cinematic V1 test

**Date:** 2026-10-18
**Owner:** Current stickman experiment (distinct from all anime Shorts).
**Source:** The actual uploaded `stickman-two-minute-rule-vertical-worker-v1.mp4` was inspected first; 30.075011s, 1080x1920, 24fps, and contact-sheet samples from 0.6s through 29.9s.
**Previous original proof:** control issue #4689 and independent output metadata #4690.
**Stage:** Viewer critique completed; user requested next original zombie-survival prototype with Kokoro and distinctly improved animation; no YouTube publication.

## Viewer critique of uploaded prior video (5.8 / 10)
- Hook 5/10: clarity but little immediate visual jeopardy; fixed header.
- Character acting/animation 4/10: repeated static poses, floating changes in shapes rather than purposeful character movement.
- Narrative 7/10: logical and understandable; insufficient visual story beats.
- Visual variety 5/10: six template panels and small repeated character.
- Pacing 6/10: slow/static holds; near-full narration transcript always appears as one fixed block rather than timed phrase changes.
- Overall viewer appeal 5.8/10. Audio uses intentionally low-fidelity eSpeak according to current worker source, so voice quality is a known structural limitation (not a claim of independent audition of uploaded audio).
- Priority repair: visible character acting and cinematic visual cause/effect, then natural Kokoro voice, concise readable narration-synchronized captions, foreground/background motion, better sound staging.

## Locked original V1 script and nine visual beats
Working title: **The Phone That Almost Got Me Eaten**. Original fictional zombie survival; no third-party anime/source video.
Format: vertical 1080x1920, approximate 30–48 seconds, 24fps, H.264/AAC. Stylized illustrated *stick figures*, never photorealistic or gory.

1. **THE WRONG RING** — “The worst sound in a zombie outbreak? Your phone ringing.” Close phone and silhouetted infected; hook immediately with danger and neon ring.
2. **EMPTY STREET** — “Mine went off in a street that looked completely empty.” Pan reveals infected gathering.
3. **THE CHASE** — “Three heads snapped toward me. I ran.” Actual survivor/zombie run cycles, background parallax and pursuit speed.
4. **DEAD END** — “A fence blocked the alley. Dead end.” Survivor skids at a chain-link fence, visible physical obstacle.
5. **DISTRACTION** — “I slid my phone under a car and triggered its alarm.” Low-angle prop throw/slide with car alarm causality.
6. **ESCAPE** — “The zombies chased the noise. I climbed.” Zombies move toward car, survivor climbs fence with animated arms/legs.
7. **SAFE?** — “I dropped safely onto the other side.” Brief success and the fence separates threats.
8. **ANOTHER RING** — “Then my smartwatch lit up. Incoming call.” Wrist reveal, sharp ringing visual, new zombie eyes across street.
9. **CLIFFHANGER** — “Would you answer it?” Character freeze/tense look; question generates discussion without misleading factual claims.

## Engineering constraints
- **Use real Kokoro** `KokoroTtsEngine` from existing `media-worker/app/tts_engine.py`; fail closed on Kokoro error, never silently switch to eSpeak. Explicit voice such as `am_michael`; phrase-level audio measured before rendering; no raw arbitrary model/provider command passed via control.
- Exactly matching on-screen captions per spoken beat. Timing derived from generated segment audio durations; one scene per phrase as a controlled V1 experiment.
- Layered 2-D vector environment, expressive stick figure rigs, keyframed running, panic, climbing, fall and reaction, foreground props, camera parallax, phone/police-light effects, and no excessive static full-screen lecture panels.
- Only one narrow allowlisted local control command `media.stickman-zombie-v1.render` accepting `{}`, fixed output `generated/videos/stickman-zombie-survival-kokoro-cinematic-v1.mp4`. No URL/path input, YouTube write, paid GPU or anime job changes.
- Strict QA: FFprobe 1080x1920/24fps, actual audio, exact basename, strong header safe zone and captions, no source clip/third-party footage; independent `review.metadata` identical hash/size, sample frames and worker audio/render checks before claiming delivered.
- Existing worker CPU Kokoro may load cached models; GPU use is not authorized. Do not deploy over an active serialized anime render.
- This is a prototype, **not** automatically upload-ready. Preserve the previous V0 preview as immutable.

## Status / history
- Critical visual review **COMPLETE** before this plan.
- Editorial/script **LOCKED FOR V1** as above.
- **Implementation staged, NOT deployed:** `media-worker/app/stickman_zombie.py`, `media-worker/app/test_stickman_zombie.py`, local worker route `media-worker/app/main.py`, allowlisted `control-agent/app.py` and its unit test; docs capability index. Uses Kokoro direct, no fallback, and measured per-scene narration/caption windows.
- **P06 tests/deployment:** PENDING until guarded local updater finishes with healthy SHA. Render output, review.metadata full SHA and viewer sample frames also PENDING. Do not mark accepted ahead of evidence.
- **Phase read manifest:** 2026-10-18 active branch at initial `b27f51c8d1f42db74670e23117f2ccf2cb751881`; inspected root `AGENTS.md`, `docs/AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, `docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md`, current `docs/STICKMAN_SCRIPT_TO_VIDEO_PIPELINE.md`, `docs/PLATFORM_CAPABILITIES.md`, and `docs/PHASE_RULES/06_RENDER_FINISH_QA.md`. Standalone separate non-anime experiment, owner=current chat, loop 1.


## 2026-10-18 V1 actual worker render and P06 audio repair

**Validated deployment:** `b1d175be89834376c05bb46e4ef258a2c7171ee7` after guarded local updater with 185/185 Spring tests and Python worker/control tests; [control #4702](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4702).
**V1 actual saved file:** [control #4703](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4703) HTTP200 `status=RENDERED`, exact host-backed relative file `generated/videos/stickman-zombie-survival-kokoro-cinematic-v1.mp4`, 31.24 seconds, 1080×1920 at 24fps, nine beats, AAC track produced with Kokoro `am_michael`; bytes **4,081,457**; full SHA-256 `be7c3c8cbc81d18b35ec8251ffac4583a5ac6578cd741d8f0bbdf4e19d9298d8`.
**Independent metadata:** [control #4704](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4704) HTTP200, matching exact full SHA and bytes; video 31.208333 seconds, audio 31.24 seconds, no stream start drift; audioPresent=true.
**Viewer visual sample evidence:** [control #4706](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4706) returned on-disk local frame at 8.0s with street-zombies reveal, dark 2D city skyline, rainy framing, mobile-safe caption; [control #4707](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4707) at 23.542s shows fence barrier, escaping survivor and zombie pursuers; both prove genuine different non-template visual compositions, but these few stills are not a full-motion final-viewer score.
**Audio QA defect:** [control #4705](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4705) measured **-27.91 integrated LUFS**, true peak -7.58 dBTP, too quiet for practical Shorts playback. **P06 not accepted yet**.
**Remediation validated without modifying V1:** existing proven local [two-pass mastering preview #4708](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4708) measured output **-16.81 LUFS, -4.89 dBTP** while stream-copying H.264 video and re-encoding ONLY AAC audio. It is transient, not persisted; therefore a fixed one-off V2 local exporter will reuse `main.remaster_video_audio_two_pass` to persist a separate SHA-pinned version, target `generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4` with source V1 hash guard, independent metadata and loudness QA. No paid GPU, no new animation/Kokoro inference, no anime/YouTube writes.
**V2 status when this paragraph was authored:** exact one-off code and regression tests staged, local deployment/actual render/hashes **PENDING**. Do not call v1 audio-complete or v2 delivered until measured.

## 2026-10-18 V2 audio-mastered USER-ACCESSIBLE Windows Short — INDEPENDENT PASS

**Deployed commit:** [local control #4717](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4717) confirms worker/control/Spring stack successfully deployed at `82a0a97d3b2e77afbd0c41a5a1dc9217b4c746be`; 185/185 Spring tests PASS plus local worker/control/media tests. V1 was unchanged.
**V2 actual output:** [local control #4718](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4718) HTTP200 `status=MASTERED` with source SHA hard-pin matching verified V1; user-host mounted **`generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4`**.
**V2 final metadata:** H.264 original moving animation copied with `-c:v copy` by existing shared two-pass mastering helper; AAC remastered only; 31.30s, 1080×1920, 24fps, audioPresent true, `sizeBytes=4,276,888`, **SHA256 `ddc58b2249e335430c657a5fde25b7e388499fd5fef40558c9a087653d859742`**, Kokoro voice `am_michael`. V1 source remained immutable `be7c3c8cbc81d18b35ec8251ffac4583a5ac6578cd741d8f0bbdf4e19d9298d8`.
**Independent completed metadata:** [local control #4719](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4719) HTTP200, exact same V2 SHA + 4,276,888 bytes, 31.30s, video starts at 0.0s and lasts 31.208333s; audio starts 0.0s and lasts 31.30s.
**Independent completed loudness:** [local control #4720](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4720) HTTP200: integrated **-16.81 LUFS**, loudness range 2.1 LU, true peak **-4.89 dBTP**. The -27.91 LUFS source-level defect has been addressed.
**Independent closing visual:** [local control #4721](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4721) extracted actual 29.146s V2 frame showing illustrated survivor, encroaching glow-eyed zombie silhouettes and synchronized `Would you answer it?` onscreen sentence. Earlier verified V1 visual reviews #4706 (8.0s city encounter) and #4707 (23.542s fence/zombie escape) are applicable because V2 video bytes are codec-stream-copied from V1.
**QA conclusion:** **Media render, local Windows mounted-file delivery, geometry, Kokoro presence, media stream metadata and measured audio loudness PASS.** Audio has not been independently auditioned by the model, and still samples are not whole moving-video retention analytics; this is a **REVIEWABLE EXPERIMENTAL SHORT, NOT YOUTUBE PUBLICATION-APPROVED**. User should watch the actual local file and provide creative feedback. No automatic YouTube upload, no paid GPU, no anime pipeline change. Full general stickman automation/long-form remain future-scope.
**Initial uploaded V0 critical reviewer score:** 5.8/10 before writing zombie script; do not confuse with a full viewer score of the newly rendered zombie V2.
