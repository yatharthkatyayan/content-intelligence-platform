# Multiplane worlds — exit-first, minimum meaningful cutouts contract

**Owner decision:** 2026-10-29. **Status:** binding for all *new or revised* connected-world illustration/cutout plans. Applies to fantasy, forest, ruins, city and every subsequent world; no scene-specific renderer implementations, and no retroactive rewriting of accepted original source art/videos.

## 1. Find the next-world exit FIRST

Before counting or generating any cutouts, examine the original reference, identify an actual **physical opening / path / aperture** that could lead from this world to the next, and document:

- Proposed host geometry and visible screen-space throat plus prospective camera clearance;
- relative camera-zero depth/occlusion: which things lie **behind** the exit and which lie **before** it;
- whether the camera will actually approach/pass through/around any of those things;
- candidate entry/origin for the following world and approximate planned drone trajectory.

If the exit is ambiguous, record the choice as **PROPOSED, NOT OWNER-APPROVED** and resolve it before irreversible world-link/cutout assumptions. The next-world theme need not already be known to identify a candidate physical opening. The following world's **local (0,0,0)** is placed at the preceding world's approved aperture during the eventual link; every destination has its own meaningful independent internal depth. An opening is NOT equivalent to its static background painting.

## 2. Hard budget for non-interactive scenery BEHIND the exit

For scenery belonging to the **current world** beyond the proposed exit, which the planned camera neither interacts with nor passes around in a way that adds useful parallax:

- **Default exactly ONE combined background artwork** containing sky, moon/sun, distant hills, castle/buildings, skyline, cliffs, clouds and other non-interactive far dressing. It can be one opaque source plate. Include hidden art/continuations that are necessary for a believable initial image.
- Allow **a second** background cutout **ONLY** if it has a concrete, visible and meaningful benefit for the actual camera journey (e.g., clearly better depth/atmosphere/reveal) that cannot be achieved acceptably with one. Record the expected shot/benefit and inspect it; if not visibly better, merge back to one.
- **Never more than TWO** non-interactive behind-exit background assets. A different noun, prominent castle, separate moon, nice-to-have mountains or convenient editing workflow does NOT justify a separate layer.
- If something behind the exit truly becomes independently acted on, flown around, dynamically occludes, or forms navigable geometry, it is **interactive/structural** and must be documented outside the inert-background category; this is not a loophole for splitting static scenery into many decorative layers.

**Crucial scope:** The 1–2 cap belongs only to *this world's inert scenery behind its exit*. It does **not** flatten, reduce or cap the actual **next world** seen through that opening. The connected-world compositor must mask any otherwise opaque current-world background on valid camera-projected rays through the actual gateway, preserving physical gate/foreground occlusion.

## 3. MINIMUM useful cutouts BEFORE the exit

Only split a near/midground element into an independently authored image when its independence materially improves **one or more** of:

1. **Parallax/depth:** noticeable and desirable relative displacement on the intended flight (not hypothetical movement with no useful shot).
2. **Occlusion/3D staging:** a foreground item must genuinely hide/reveal another at different physical depth, or the camera must pass between/behind them.
3. **Independent movement/interaction:** character/object animation, response, timing, reaction, passing the camera, or changing its relationship to the opening.
4. **Traversable structure:** gate frame with genuine open throat, bridge/ground/path with coherent world-space geometry and camera clearance.
5. **Composition fidelity:** splitting is *actually needed* to preserve the approved initial artwork, silhouette, perspective or useful camera framing and cannot be achieved with a grouped asset.

**Otherwise MERGE** items into one complete image even if they have different names, are visually far apart or would traditionally be listed as separate objects. Examples: three identical-depth stationary cloaked figures can share one transparent layer; a tree and attached nearby rocks can be one foreground silhouette if no useful relative motion is planned; a right-side pillar and its boulders can be one occluder group. Do not fragment distant castle, viaduct, hills, moon, isolated windows or runes simply for identification. Tiny glows/feathers/decals ordinarily travel with the parent artwork.

A group is valid only if its shared position/depth will not cause visibly incorrect occlusion, perspective or parallax in planned shots. If a genuinely valuable independently moving actor/action is later required, split that ONE group with a documented shot-level reason and update the count; do not pre-emptively generate speculative variants.

**Default optimization:** start at the smallest coherent scene stack; merge candidates before generating; minimize **image-generation requests, texture loads, layers and art QA** while preserving the target visual experience. There is **no fixed universal number of total cutouts**; the count follows justified motion/occlusion and differs by world.

## 4. Planning and approval algorithm (mandatory)

1. Mark the exit on the approved flattened reference, identify its host aperture and probable flight path, and map what is in front/behind.
2. Build ONE behind-exit background proposal and a shortlist of visually significant nearer grouped assets; for every proposed extra image, write **what shot breaks or becomes materially worse without this split?** If there is no answer, **merge it**.
3. Record one meaningful depth value/plane or mapped ground/geometry role per grouped asset and its overlap order. Preserve compact yet useful local Z; use the aperture-relative connected-world transform, not a far hardcoded global-Z tunnel.
4. Image-generate/inpaint only the selected complete pieces, **one at a time back to front**, source-lock visible near details, complete obscured parts using image editing, and verify real transparency where required. No programmatic cropping/masking/segmentation/tracing to create artwork.
5. Assemble/check the actual initial camera view incrementally on the existing Windows media-worker generic renderer; fix meaningful errors, reuse satisfactory art and inspect representative camera views when allowed. Before creating any **second** distant backdrop, verify it improves the intended flight enough to offset additional cost and complexity.
6. Keep the physically clear gate aperture and projected current-world background/ground masking; the next world must appear *through* the opening only, never as a painted overlay or iris. Preserve actual nearest occluders. Do not initiate camera/video tests before owner acceptance of the initial scene image.
7. Update the scene manifest/document with **final minimal count, why each group exists, which grouping was rejected/merged, actual image files and hashes after creation, reference source SHA, depth registration and QA evidence**. Avoid implying art/render exists from a plan.

## 5. Shadow Realm calibration example (2026-10-29; PROPOSED)

Approved source illustration: `Moonlit Wizard’s Stand-Off(1).png`. **Proposed** next-world exit: purple-rune ruined stone arch near center/right behind the three cloaked figures. A subsequent owner approval is needed to lock the physical throat and destination. The distant castle, viaduct, mountains/rock spires, moon, clouds and sky appear behind that gateway and need **ONE combined inactive background**; separating these named elements adds no justified current-camera interaction.

**Starting minimal plan: EIGHT total artwork assets = ONE inert background + SEVEN useful nearer/structural groups:**

1. Far complete sky + moon + cloud + mountains + castle/viaduct + distant cliff **single background**;
2. Real alpha-open rune stone gateway frame;
3. Traversable/visually continuous stone bridge, stairs and pathway;
4. All three cloaked figures as **one** static-depth transparent group (split only if independently acting/occluding materially benefits a specific shot);
5. Flying owl as an independently positioned/animated sprite;
6. Boy + scarf + wand/glow as one independently positioned/animated sprite;
7. Left foreground twisted tree **with nearby left boulder/ledge silhouette** grouped at useful left-occluder depth;
8. Right-edge foreground broken pillar **with right boulder group** at useful right-occluder depth.

A single artwork file may need geometry mapping rather than a simple upright billboard (the stone path). Keep asset count separate from physical mesh/plane count. The precise Z, camera route, path geometry, portal connection and object motion are not approved/implemented by this document. If the foreground grouping fails visual QA or independently moving figures are later desired, add only proven beneficial cutout(s). Existing prior **16-cutout Shadow Realm idea is superseded as a production plan**, retained in version history for context, not produced assets.

## Precedence and precedents

This optimization supersedes older recommendations to allocate one cutout per object name or use 12–28 numbered PNGs by default. It does **not** alter the requirement for true source-faithful complete cutout art, real RGBA, near silhouette fidelity, genuine exit transparency, camera-zero approval, historical immutable content, and the Windows-only video execution route.

Read with:
- `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md`
- `docs/MULTIPLANE_GENERATIVE_SUBLAYER_AND_PORTAL_RULES.md`
- `docs/MULTIPLANE_PORTAL_RELATIVE_CONNECTED_WORLDS_CONTRACT.md`
- `docs/short-production-runs/2026-10-29-shadow-realm-approved-reference-cutout-plan.md`

Historic examples: Ancient Runes 12-asset prompt index; Pastoral Forest compact eight-plane scene; Night City S18 scenery-only incremental visual calibration. These are **precedents for exact initial-view QA and real occlusion**, not mandatory layer counts. Latest verified P3 connected-world Windows render ledger is `docs/short-production-runs/2026-10-29-p3-portal-relative-implementation.md`.
