# Source94 Phase 5A — Visual-Retention / GOT-Style Test Spec

Date: 2026-10-08
Status: ACTIVE — baseline render in progress
Source: JJK S03E04 / sourceContentId 94
Candidate: `maki-three-verdicts`

## Goal

Prove or reject the following proposition with a bounded real render:

> The same ~30-second story/audio slice can become materially more watchable
> when the visual composition itself delivers stronger subject scale, hierarchy
> and frame-to-frame visual reward.

This is not a story rewrite and not an 8K test.

## Locked scene slice

Persisted final-plan scenes 5–12 inclusive, total planned source duration
**29.339s**.

The accepted final Short maps this neighborhood to approximately 32–62s.

## Direct source-frame evidence

Real source94 analysis-proxy JPEGs were consumed before authoring the treatment.

| Test scene | Source time | Review issue | Observed composition |
| ---: | ---: | ---: | --- |
| 0 / final-plan 5 | ~721.325 | #1621 | Maki, single subject against bright sea/cloud depth |
| 1 / final-plan 6 | ~725.850 | #1622 | Mai, single subject against bright sea/cloud depth |
| 2 / final-plan 7 | ~846.304 | #1623 | central speaking man with two flanking guards |
| 3 / final-plan 8 | ~854.979 | #1624 | single profile speaker, strong face silhouette |
| 4 / final-plan 9 | ~897.021 | #1625 | Maki foreground with armed group surrounding her |
| 5 / final-plan 10 | ~1061.184 / 1065.175 | #1626 / #1627 | smoke/impact then centered violent aftermath detail |
| 6 / final-plan 11 | ~1268.183 | #1628 | extreme eye close-up |
| 7 / final-plan 12 | ~1280.485 | #1629 | two-character action with debris and wide action geography |

## Current-render baseline

Materialized current renderer request came from control issue #1631.

Current shot-edit behavior:
- scene 0: 3:4 portrait center;
- scene 1: three static 3:4 face-focused shot edits;
- scene 2: 3:4 portrait with a pan and three detected faces;
- scene 3: static 3:4 face focus;
- scene 4: 3:4 portrait/pan with two detected faces;
- scene 5: three static no-face 3:4 shots;
- scene 6: static 3:4 face focus;
- scene 7: static 3:4 no-face crop.

This behavior is safe and readable but frequently leaves a smaller foreground
inside a blurred 9:16 background.

## Variant A — CURRENT_BASELINE_1080

Repository request:
`docs/short-production-runs/2026-10-08-source94-phase5a-baseline-render.json`

Output:
`source94-phase5a-A-current-baseline-1080.mp4`

Contract:
- original episode source;
- current cached videoShotEdits;
- current captions/audio behavior;
- 1080x1920;
- 24000/1001.

## Variant B — CLEAN_4K_CONTROL

Input: completed Variant A.

Treatment:
- same composition/edit as A;
- 2160x3840;
- Lanczos x2 + CAS 0.18;
- audio preserved.

Purpose: isolate technical sharpness/scale from editorial composition.

## Variant C — VISUAL_RETENTION_GOT_V1 prototype

Repository request:
`docs/short-production-runs/2026-10-08-source94-phase5a-got-v1-render.json`

The first C prototype deliberately uses **only capabilities the renderer already
supports**. This lets us test subject occupancy before adding new camera-motion
primitives.

### Scene-by-scene composition

| Scene | C framing | Reason |
| ---: | --- | --- |
| 0 | COVER_CROP | Maki is the only focal subject. Fill 9:16 instead of placing a smaller 3:4 foreground over blur; preserve sea light as depth. |
| 1 | COVER_CROP | Mai is the only focal subject. Stronger face/body occupancy and cleaner cinematic background depth. |
| 2 | COVER_CROP | Dialogue semantics belong to the central speaker. A tighter full-height portrait is more visually direct even if the side guards become secondary. |
| 3 | COVER_CROP | Single profile face; use the profile itself as the visual anchor instead of surrounding blur. |
| 4 | PORTRAIT_CENTER | Preserve Maki plus the surrounding armed group. Full 9:16 cropping would weaken the “surrounded” evidence. |
| 5 | COVER_CROP | Smoke/impact/violent aftermath is center-weighted and benefits from full-canvas energy. |
| 6 | COVER_CROP | Extreme eye detail should dominate the phone screen; maximize texture/eye impact. |
| 7 | PORTRAIT_CENTER | Preserve both fighters and debris/action geography; avoid blind full-height crop. |

Current C prototype intentionally suppresses the automated `videoShotEdits` so
scene framing is deterministic and directly attributable to this treatment.

Output:
`source94-phase5a-C-visual-retention-got-v1-1080.mp4`

After the 1080 C render passes structural QA, apply the same 4K CAS 0.18 finish
used for B so the final A/B/C comparison does not confuse composition with a
different sharpening algorithm.

## What this prototype does NOT yet include

The current renderer cannot yet express all desired GOT-style camera language
inside one scene:
- no per-shot zoomScale;
- no focusY;
- no eased punch-in;
- no smooth hysteresis-controlled subject tracking;
- shot edits always use the existing 3:4 foreground composition.

Therefore this C prototype tests the highest-value existing lever first:
**full-canvas subject occupancy versus safe 3:4 foreground framing**.

If C materially beats A/B, the next renderer change should add controlled
zoom/easing/tracking rather than assuming the visual-language hypothesis failed.

## Acceptance rubric

Score 0–10:
1. immediate visual pull;
2. subject dominance;
3. eye guidance;
4. perceived premium finish;
5. dark/gradient readability;
6. motion/crop stability;
7. caption integration;
8. watchability without story interest.

Primary decision metric:
**watchability without story interest**.

## Current execution

- A request committed at `b9b621347c9477fb7074551937b5b98f33c4cabd`.
- C request committed at `8245e23f533688bfb524a5e0aff7d5add14ea5bf`.
- A render control issue: #1637.
- Heavy renders must remain serialized; do not launch C until A is terminal.
