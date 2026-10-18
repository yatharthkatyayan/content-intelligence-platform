# Whiteboard stickman animation P06 — V4 visual repair of V3

**Date:** 2026-10-18. **Owner:** this stickman chat, isolated from anime. **Original P06 style gate:** open; second meaningful rendering loop. Branch `feature/stickman-whiteboard-expressive-v4` from deployed V3 `a63f050f80b62f5969861b52532374a8ae532441`.

## V3 actual proof and failure
- Render control [#4734](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4734) HTTP200: `generated/videos/stickman-zombie-whiteboard-comic-action-v3.mp4`, 29.708333s, H.264/AAC, 1080x1920 24fps, Kokoro `am_michael`, mastered **-15.66 LUFS/-4.88 dBTP**, 2,913,336 bytes, SHA `55f0c1ba9e80730e92437d74e50044bea4cdd7a58509694fb975e67459f336d3`.
- Independent artifact metadata [#4740](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4740) and loudness [#4741](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4741) match the exact values.
- Contact-sheet frames [#4742](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4742) ring; [#4743](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4743) zombies; chase [#4744](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4744) at8.197 and [#4745](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4745) at8.697 showing altered limb positions; fence [#4746](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4746), throw [#4748](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4748), climb [#4749](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4749) and [#4750](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4750) with rising actor, final [#4752](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4752). Evidence: physical animation and white background technically real, but **visually still poor/simple diagram/slideshow**.
- Critical V3 visual gate **FAIL** (not user approved): heads too small, thin lifeless stick limbs, generic non-zombie figures, uniform upright proportions and insufficient comic character personality vs four user-approved ImageGen-style reference stills. Do not promote or publish V3. Old MP4 immutable.

## V4 material corrections
- Dramatically larger outlined heads, eyes, pupils, acting brows, mouth reactions, sweat; thicker rounded limbs + drawn expressive hands/feet. Ragged zombie clothing and claws, unique crooked faces, with black primary strokes and tiny muted accents.
- Enlarge action subjects and reduce dead air without adding complex scenery; adjust throw/phone/chase/fence/climb subject prominence. No night/cyan infographics.
- Preserve nine-beat source script, physical keyframe cycles, moving phone trajectory/climbing root plus joints, Kokoro / in-job two-pass audio master; retain final V3 as accessible comparison.
- Free engine audit still stands: simple Python renderer is sufficient only if V4 art visually approaches illustrated refs; if not, escalate to true editable vector cutout/sprite engine (Remotion/npm or Synfig) rather than endlessly redrawing poor Python poses.
- Fixed output `generated/videos/stickman-zombie-whiteboard-expressive-comic-v4.mp4`; new no-input control; independent local QA before approval.
- No YouTube writes, anime queue changes, external AI cost, GPUs, or sandbox-only delivery.

**Status:** V4 code, tests, deployment and visual reviewer QA PENDING. This is loop 2 of the approved style's P06 gate, not a separate content pipeline. 
