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

