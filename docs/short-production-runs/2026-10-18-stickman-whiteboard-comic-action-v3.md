# Stickman zombie comic action V3 — white canvas / black expressive rig

**Date:** 2026-10-18. **Owner:** This conversation's standalone STICKMAN story, not any anime Short. **Phase:** original stickman experiment P06, loop1 new approved style direction. **Baseline:** local V1 and mastered V2 visual style user **REJECTED** even though technical QA passed. Previous artifact `generated/videos/stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4` must remain immutable.
**Branch start:** `feature/engagement-bait-cross-episode-render` at `9f661236375784ad8aa4cd23d77d64004be8ec1b`.

## Source and style decision
User approved four **new illustrated reference frames** in current conversation: phone ring with huge alarmed black stickman and two zombies, running chase, simple fence-climb and smartwatch panic. Mandatory style: white/warm ivory background, thick black soft-rounded limbs and big expressive black-outline faces, minimal gray shadow/ground line, phone/car/fence props only, occasional comic sound text and small readable phrase captions, ample whitespace; zombies visually differ by stance/hollow eyes, tiny muted green only optional. **No** cyan stickmen, noir night skyline, gradients, dark moody backdrops or infographic slideshow panels.

## Free software research, implementation choice
- [nispa/stickman-video](https://github.com/nispa/stickman-video), MIT, includes keyframe stickman figures, run/walk cycles, props, SFX and 9:16/16:9; written as a Claude Code skill and expects Node/Remotion, so **not a proven standalone Python media-worker service**. Prefer study/borrow concepts and consider a standalone Node sidecar in future.
- [Remotion](https://www.remotion.dev/docs/license/faq), capable parameterized React animation/video rendering, free for individuals and eligible teams <=3, larger teams need a license. Good future architecture but adds Node+Chrome install/toolchain, media integration and conditional license obligations.
- [Manim Community](https://docs.manim.community/en/stable/), MIT vector motion engine with excellent line work but primarily math/geometric animations, not authored character acting/rig presets.
- [Synfig Studio](https://github.com/synfig/synfig), powerful GPLv3 2D vector rig authoring, oriented towards editable animation scenes; automated original on-demand script-to-action adapter is a substantial integration.
- **V3 technical choice:** use existing locally deployed Python/Pillow/Kokoro/FFmpeg stack with NEW joint-controlled character rig/pose keyframes, differentiated shots, genuine limb cycles, anticipation/reaction, physical phone trajectory, fence climb and diegetic original sound. This is a quality-first **contained animation-engine trial**, not a claim that current V1/V2 vector rig is fit.
- No paid external provider or GPU. No deployment to the anime media pipeline; one fixed no-arguments local control render into verified host-mounted `generated/videos/`.

## Editorial target / storyboard
Original standalone fiction: **"The Worst Time to Answer Your Phone"**, approx 25–40 seconds, 1080×1920, 24 fps.
1. `PHONE` — "My phone rang. In the middle of a zombie outbreak." Close-up shocked hero actively recoils; ringing oscillation and zombies creep at edge.
2. `HEADS TURN` — "The street was empty. Until three heads turned." Staggered zombies physically turn, from still to alert.
3. `CHASE` — "I ran. They ran faster." Large full-body articulated run loop, speed marks, distance closing.
4. `FENCE` — "Dead end. One fence. Zero exits." Hero approaches and skids against bare chain-link fence, deliberate halt/impact pose.
5. `IDEA` — "Then I had the dumbest idea of my life." Big expressive eye-face close-up, visibly notices phone and car.
6. `DECOY` — "I hurled my phone beneath a car." Windup and thrown device physically arcs/rolls under car; zombies pivot toward it.
7. `ESCAPE` — "The ringtone pulled them away. I climbed." Zombies pursue off toward phone, hero climbs rung-by-rung (actual arms/knees articulate), foreground fence.
8. `BREATHER` — "Made it. Safe. For about two seconds." Drops down with landing squash, exhales, then smartwatch buzz begins.
9. `CLIFFHANGER` — "My watch started ringing. Would you pick up?" Sudden hero panic, watch close-up and zombies near edge; hold a question.

**No fake camera-only slideshow:** Require temporal changes in rig joint positions, world positions, facial expression, prop coordinates within and between shots, not static art with transform/zoom alone. Caption text exactly matches narration in timed chunks. Small exclamations can be different from spoken text as stylized SFX.

## Hard gates
- Kokoro `am_michael` directly, **no fallback**.
- Two-pass existing mastered audio loudness between -18.5 and -14.0 LUFS, true peak <= -1.2 dBTP; preserve original V1/V2.
- local fixed basename `generated/videos/stickman-zombie-whiteboard-comic-action-v3.mp4`, independently measured SHA/geometry/fps/audio/loudness and final image samples; actual user Windows mounted volume, not sandbox.
- no arbitrary script/path/URL/code args or YouTube writes. Worker job idempotent. Check active jobs before guarded deploy.
- **Review-ready** prototype only until full actual viewer/AV test. No automatic Youtube metadata, publish or `generated/final` promotion.

## Live status ledger
- SOURCE / DOC READ: root AGENTS.md, docs/AGENT_BOOTSTRAP.md, docs/AGENTS.md, docs/PHASE_RULES/INDEX.md, docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md, docs/PHASE_RULES/06_RENDER_FINISH_QA.md, canonical stickman roadmap and previous Kokoro zombie run evidence; active branch at SHA above.
- EDITORIAL AND STYLE CONTRACT: complete as above.
- ENGINE CODE STAGED, runtime status NOT VERIFIED: `media-worker/app/stickman_comic_v3.py` whiteboard actor rig/poses and physically keyframed scene beats; `media-worker/app/main.py` fixed route; `control-agent/app.py` allowlisted fixed no-args control command; `media-worker/app/test_stickman_comic_v3.py` + `control-agent/test_app.py` regression tests. No license-dependent addon installed; uses existing PIL, Kokoro and FFmpeg.
- Deployment/test and actual Windows MP4 review: **PENDING** until guarded updater, positive runtime SHA, safe command, exact local artifact hash, independent loudness, contact-sheet visual inspection. Loop 1 for newly approved look.
