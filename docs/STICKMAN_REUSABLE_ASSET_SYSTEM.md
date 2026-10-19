> **2026-10-19 TECH DECISION — VECTOR CHARACTER + CINEMATIC COMPOSITING (NOT SVG-ONLY):** For premium original stickman film, use versioned editable SVG puppet head/eyes/limbs/cloth and cut-out shadows/rim highlights, `radialGradient`/ `linearGradient`/clips/masks for dimensional 2.5D shading; animate poses/lights at native 1080×1920 through resvg; use compositing (FFmpeg/Remotion where appropriate) for costly soft glows, bloom, bokeh/atmospheric haze, vignette and final color grade. Keep consistent per-shot key/rim/fill lighting with independently layered foreground/midground/background and cached static/blur passes. A raster H264 final video doesn't mean source SVG characters are raster paintings. True physical 3D illumination/complex shadow-casting isn't available from SVG alone and is not required for this initial artistic target; evaluate another renderer only if the original vector test fails actual visual QA. User-approved premium appearance still NOT accepted on basis of the verified silent four-second prototype alone. See [actual uploaded-reference audit and lighting decision](short-production-runs/2026-10-19-user-uploaded-iq-what-if-premium-vector-reference-audit.md), plus [actual POC output evidence](short-production-runs/2026-10-19-premium-actual-local-video-evidence.md). No video text; no borrowed competitor assets.

> **2026-10-19 LATEST MANDATORY ORIGINAL STICKMAN ART LEVEL (USER-ATTACHED IQ REFERENCE):** Previously accepted clean vector outlines are a BASELINE, NOT sufficient final character depth. User uploaded actual 525.3s 16:9/60fps What-if IQ animation and asked for its premium volume and finish. Direct samples show dimensional dark softly rim-lit head, emotion-specific brows/eyes/eyelids, purposeful hands, constructed clothing with shoulders/hood/cuffs/pockets/seams, layered lit environments/shadows, camera parallax/soft atmosphere. New required reusable **original 2.5D SVG puppet V2** retains addressable rig groups/material/light layers and stable body/clothing topology, not flattened raster actors or original reference's unique yellow protagonist. Before original 120sec Film01, perform high-quality layered master SVG then same actor across 3–5 expressive emotional keyposes/scene and real animated joint/contact preview; compare premium qualities with attachment; reject merely gradiented old flat torso/head. Cache/static background expensive passes, preserve editable SVG/IDs and small real needed asset scope. Existing staged feature/stickman-film01-cinematic-shot-engine-20261019 code not deployed / not visually ready. [Source-grounded reference art contract](short-production-runs/2026-10-19-user-uploaded-iq-what-if-premium-vector-reference-audit.md).

# Reusable Stickman Asset System V1 — channel-wide library

**Status:** Architectural contract approved by user; code library implementation in progress. **Owner:** original Stickman lane, separate from anime Shorts. **Owning gate:** P06 reusable visual art / animation-quality exploration. **Date:** 2026-10-18.

## Non-negotiable user directive

Every character, expression, pose, prop, effect and background built for an experimental Short MUST remain reusable for future unrelated Shorts and 16:9 long-form. A zombie-survival video is only our first test scene, **not** the module boundary. Preserve the existing approved white/off-white illustrated black-stickman style; ensure high-quality still artwork and character motion rather than a slide or pan/zoom illusion.

The approved 1080×1920 PNG `generated/images/stickman-run-reference-svg-benchmark-v1.png` and its source vector trace are **visual baselines only**. The SVG is currently ONE composite vector reference, not separated actor art. Do not treat it as interchangeable/rigged body parts, nor pretend it supports new poses.

## Architecture: reusable art → composition → deterministic render

```text
stickman-renderer/
  library/
    manifest-v1.json              # Versioned art registry; provenance + asset readiness
    schema-v1.mjs                 # Strict runtime validation (no unsafe paths; rig invariants)
    registry.mjs                  # ID/version resolution and render-readiness checks
    scenes.mjs                    # Scene-independent reuse contracts and responsive layouts
    examples/
      zombie-chase.scene.json      # One consumer of hero/zombie assets
      missed-bus.scene.json        # DIFFERENT story reusing the SAME hero identity
  art/
    run-approved.svg.zlib.b64     # ORIGINAL APPROVED COMPOSITE REFERENCE ONLY
    characters/{id}/{version}/
      layers/{head,eyes,mouth,torso,arms,legs,hands,feet}.svg
      character.json              # reference to common rig topology and pivots/slots
    props/{id}/{version}/...      # fence, phone, vehicle, bag, etc.
    effects/{id}/{version}/...    # comic bursts, dust, motion lines
  src/
    ...                           # Future Remotion scene compositor reads IDs and poses
```

**Separate these concepts:**
1. **Style pack**: white canvas, bold ink outline, black line-caps, face ratios, minimum mobile text size, letter style. One shared set of artistic tokens across characters and formats.
2. **Character archetypes**: neutral human stickman, undead stickman, animal/monster extensions, each with immutable `assetId@semanticVersion`, vector parts, optional clothing and accessories. The user can use **the same neutral hero** in a zombie chase, comedy, psychology or tutorial Short; no story-specific filename in core character assets.
3. **Skeleton topology**: parent-child bones, joint pivots (shoulders, elbows, wrists, hips, knees, ankles, neck), local transforms, draw order/occlusion groups, mouth/eye attachment slots, animator pose blending. Skeleton code is deterministic; each actor has unique art variants fitting the same topology.
4. **Facial & emotional libraries**: fear, surprise, excitement, disappointment, confidence, relief, tired, happy, neutral, blink, eye direction etc. Expression and blink states do not depend on the story or dialogue. Mouth cues become reusable for later audio-driven animation.
5. **Pose/motion libraries**: idle, panic, run, skid, look-back, throw, climb, hold prop, sit, walk, turn, react. Pose/animation are parameterized relative to actor rig and grounded prop sockets rather than baked into one scene canvas.
6. **Props & FX**: phone, smartwatch, fence, car, door, book, desk, presentation board, bag, generic particles/SFX; attached to character hand/wrist sockets and reusable in any script.
7. **Scene recipes**: story selects archetypes, positions, depth order, pose, expression, props, captions, timing and camera separately from asset definitions. Can render portrait and landscape by scaling/composing the same actors using responsive layout and safe-zone policy; no permanent 1080x1920 offsets embedded into anatomy.
8. **Voice/video production**: separately owned by existing Kokoro/FFmpeg/quality pipeline. AI authors storyboards/editorial choices; application validates asset references, timing, transformations, scenes and safe output paths.

## Versioning, safety, licensing

- Each library entry has stable ID, semantic version, asset kind, readiness state, provenance/license and source content location. Pin exact ID/version in a scene to avoid unexpected appearance drift. Once approved and used by output, old revisions remain immutable; replacements are NEW versions.
- Art assets are relative, allowlisted SVG paths within the checked-in library; reject URLs, traversal, scripts, foreignObject, external embeds/filters, unlicensed packs. Keep a provenance/source reference, transformations used, editor, and review state. No third-party character art silently imported.
- Mark `scene-reference` and `draft character` as **NOT_ANIMATABLE**. Renderer MUST fail closed if requested to animate a pack lacking approved per-part layers, rig/anchors, basic pose suite or independent visual review. PNG reference trace quality never implies actor animation quality.
- Keep editor/source SVG layers, rather than flatten to per-scene PNGs. Adopt exportable SVG/manifest folder convention compatible with standalone Remotion/React and future local editors, e.g. Inkscape; do not make Remotion the only possible loader.
- A complete rig requires independently addressable and approved `head`, `eyes`, `mouth`, `torso`, `leftUpperArm`, `leftForearm`, `rightUpperArm`, `rightForearm`, `leftThigh`, `leftShin`, `rightThigh`, `rightShin`, `leftHand`, `rightHand`, `leftFoot`, `rightFoot` plus pivots and parent graph. Optional clothing layers and controlled occlusion must share the same coordinate system. One composite picture pasted into every slot is NOT sufficient.
- Quality/version gate: approver first accepts base character SVG illustration, then several expressive **pose-sheet stills in at least TWO different story scenarios** using the same actor identity, then simple in-between motion/24fps short loop, then full scripted Short. Every promotion requires real visual review, not only passing geometry or moving-joint tests.
- Assets should be reusable across different themes (survival, daily life, educational explainers, comedy, psychology) and resolutions (9:16 Shorts, 16:9 long-form, optional square) without reauthoring.

## Current asset-state honesty / immediate rollout

**Existing approved artwork**: `run-approved.svg`, ID `stickman.reference.run-comic` V1, status `reference_only`. Its huge run illustration is not a decomposed character system. **Reusable style tokens** are ready to carry into new assets, but the hero and zombie rigs are still **DRAFT**, requiring visual asset segmentation/rebuild to preserve approved quality.

1. **Current step**: implement reusable library manifest/loader/scene reference validation + tests, explicitly blocking pose animation from reference-only assets; add two unrelated scene specs referencing the same proposed hero identity. This is actual future-compatible infrastructure, not art approval.
2. **Next art step**: create a professionally segmented reusable neutral-hero asset with separated high-quality SVG body pieces and face variants from the approved visual identity. Author first neutral hero pose and 3–5 visually distinctive poses; use off-the-shelf authoring/vector tools where they reduce effort.
3. **Comparative still sheet**: produce `generated/images/` on Windows via local worker, then rate each pose versus the approved RUN reference. Demonstrate the **same hero** in zombie and non-zombie contexts.
4. **Only after those frames pass**, implement Remotion keyframe run/climb/throw/gesture from those same parts. Keep original approved PNG and full prior V1–V4 videos immutable.

## Explicit non-goals for this change

Do not generate another zombie video, invent fake artist-made segmented parts, implement YouTube upload, replace anime pipeline, launch a paid GPU, or label the current vector trace `rigged`. Work is registry/contract/reusability infrastructure first, with art approval remaining an explicit future gate.

## Proof/continuity

- Latest live approved local still: [stickman RUN benchmark ledger](short-production-runs/2026-10-18-stickman-run-svg-remotion-static-benchmark.md).
- New reusable library code/tests and eventual deployment evidence must be appended here with commit, test, and failure truth.


## 2026-10-18 implementation and real deployment gate receipt

- **Merged code:** [PR #4842](https://github.com/yatharthkatyayan/content-intelligence-platform/pull/4842), squash commit `a1a7d8168a13e6023e2d88dcbe81681bc1ea21ee` on active `feature/engagement-bait-cross-episode-render`. Includes versioned manifest/registry, scene schema, rig approval/actual SVG layer safety gates, original neutral hero/zombie/phone/fence/FX/motion **draft** entries, and two independent story scenes using the same hero/phone pinned versions at different aspect ratios. Docker copies and tests the registry and validates it at sidecar startup. No new user image output or video was generated.
- **Source-level review:** `stickman-renderer/test/asset-library.test.mjs` covers pack version/provenance, cross-story 9:16/16:9 and square normalized layout, rejecting animation of unsegmented reference images, required 16 unique character SVG parts, pivots, non-cyclic joint topology, unsafe paths, missing files and duplicate IDs.
- **Guarded local updater requested** [#4846](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4846), HTTP202 `UPDATE_REQUESTED`. Local Windows listener was LISTENING [#4844](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4844). **Deployment BLOCKED before sidecar Node checks** by *pre-existing unrelated source86/source119 recap control-agent tests*: [#4848](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4848) showed two mock-argument errors in `control-agent/test_app.py`: `test_generic_episode_recap_archive_is_guarded_source_manifest_not_analytics` receives 3 args instead of 2 (2 decorators, method lacks one parameter), and `test_sendai_recap_archive_is_no_arg_local_write_without_analytics` expects a nonexistent `request` mock parameter (missing `@patch`). **No update of installed Windows stack was confirmed**; prior deployed SHA remained `c7f00ce92e76de30e46d3ce0bbe605c1f40fffc3`. These tests belong to separate active recap ownership; do not silently edit their code from stickman lane. This failure says nothing about final reusable-art library tests, which have **NOT yet passed a local deployed runtime gate**.
- **Independent CI safety route staged:** `.github/workflows/validate-stickman-art-library.yml` runs only on stickman renderer changes with Node22, reconstructs original approved SVG, then executes `npm run check` including new reusable-asset tests. It avoids forcing changes to a different owner's recap tests just to validate the separate stickman library. CI result must be observed before claiming this pass.
- **Next steps:** resolve unrelated recap test signatures by their owning chat; rerun guarded local updater when safe; separately validate library CI and eventually produce several actual layered hero poses in two stories. **Do not claim pose-sheet readiness, animation quality acceptance or successful local deployment on the basis of this staged infrastructure.**

## 2026-10-18 first true layered artist-controlled SVG neutral hero (draft)

Original still artwork `character.neutral-stick-hero@0.2.0` is authored in **16 separate** editable `stickman-renderer/art/characters/neutral-hero/v0_2/layers/*.svg` files, with reusable panic/thinking/happy eye/mouth variants, independent upper/lower arm and leg paths plus hands and feet. The new **draft** rig contains explicit joint points and named panic-run, lookback, throw, climb and relief poses. `library/hero-preview.mjs` builds new poses from the SAME body part files. Four local fixed prototype frames will compare the hero in zombie survival, throwing a phone, everyday missed-bus comedy (16:9) and four-pose sheet. Source preview/action file map, quality status, and delivery/checkpoint: [pose experiment v0.2](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md).

**Do not upgrade pack to `approved` or `poseRigComplete=true` on the strength of code or PNG geometry tests.** This experiment must pass art review against the approved `RUN!` reference, including expressions, consistency, pose readability and mobile framing. Temporary zombie stand-ins are not approved zombie rigs; the independent rigged-zombie asset remains future scope. Keep old composite RUN still unchanged. Deployment/quality acceptance pending.

## 2026-10-18 real pose still review and next art-quality correction

Local original editable-art proof `character.neutral-stick-hero@0.2.0` has reached **four verified Windows-host PNGs**. Full exact original V0.2 paths/hashes and independently inspected art findings are in [the pose run](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md) (worker #4919, inspect #4920, previews #4921–#4924). The actor poses and two story aspect ratios are genuinely derived from the same 16 editable vector part files. **The sampled v0.2 artwork has a critical defect: all SVG typography was invisible** despite valid PNG dimensions and bytes. In addition, expressive line character and zombie variety fall below the approved AI-generated composite reference. Do not accept as finished animation assets.

Source corrective r2 introduces explicit free local DejaVu fonts and black-pixel glyph verification to block invisible headings/bursts; writes **distinct immutable r2 PNG names** only after successful CI/updater deployment. No acceptance score improvement may be claimed until actual local r2 preview inspection. Reusable hero remains DRAFT, poseRigComplete=false; original approved RUN! image and original V0.2 files are immutable.

## 2026-10-18 corrective comic burst lettering R3

The genuinely separate neutral-hero 0.2.0 SVG pieces were confirmed in four local R2 PNGs (run, throw, bus, pose sheet), but **THROW!** text overflowed its burst. In `stickman-renderer/library/hero-preview.mjs`, `comicBurstFontSize` now sizes glyphs based on a bounded per-character width estimate, shared by every story and pose. Independent regression test rasterizes actual locally installed DejaVu `THROW!` and verifies the dark pixels stay inside the 154-pixel central safe area; input labels are constrained to uppercase/bounded length. The original R2 PNGs are immutable. R3 outputs use *new* `-v0-2-r3.png` filenames, staged for local deployment/visual QA. A successful R3 typography gate **does not approve character or zombie illustration quality or animation readiness**. Exact artifact ledger: [pose art run](short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md).
