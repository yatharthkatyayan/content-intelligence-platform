# Mandatory rules: image-generated 2.5D sublayers, complete cutouts and transparent inter-world exits

**Status: OWNER-APPROVED RULES — 2026-10-28.** Applies to every new illustrated world in the original animation channel, not only the approved cyberpunk alley. Read this **before generating or editing any scenery sublayer, character sprite, prop, foreground element or portal/exit art**. This supplements `docs/MULTIPLANE_REFERENCE_TO_SCENE_WORKFLOW.md`. Where older cutout instructions suggest programmatic image cutting, masks, cropping or extraction as asset creation, **this owner-approved contract supersedes them**.

## 1. Image generation owns the artwork; code must not manufacture cutouts

1. **Generate/restore actual cutout art using the image-generation/editing tool.** A programmatic crop, Pillow/FFmpeg alpha mask, segmentation routine, flood fill, SVG tracing or patching together visible pixels is **NOT** an acceptable substitute for drawing/inpainting a complete layer. Hidden pixels did not exist in the flattened image and cannot be recovered by code. Never deliver cropped-only visible fragments as "complete" art.
2. Use the approved original/reference image as the visual, silhouette, placement, color and perspective anchor for EACH generated sublayer. Request an actual **standalone image asset**, not an infographic, contact sheet, art breakdown with labels, fake PNG on a printed checkerboard, or a substitute redesign of the entire scene.
3. **Every layer must be complete:** generate/inpaint its occluded and off-frame shapes where later camera motion could expose them (back of building or shop, entire body/limbs/feet/tail of OC and cat, bridge undersides and supports, backside of signs, cables/attachments, whole vehicles, streets behind props, etc.). Its visible contours must match the approved camera-zero reference; hidden areas can be plausibly reconstructed in the same style.
4. Props/characters/architecture must have true transparent background **outside the object's actual physical silhouette** and through any natural gaps. No opaque rectangular source photograph/background attached to a prop. A full far-sky plate may be opaque **as source art** but see portal rules below: it must never seal off the inter-world opening in the final composition. A generated checkerboard pattern is **not** alpha; alpha/pixel checks are mandatory for elements needing transparency.
5. Preserve the intended economic single-animator flat illustration, original-character identity and world-specific style. Avoid hallucinated extra architectural details, studio-level polishing, excessive micro-lines, unnecessary objects, or perspective drift while reconstructing missing art.

**Code IS allowed for non-art operations only:** read existing assets, inspect actual alpha/size/hash, measure bounds, compute perspective/world XYZ, compare silhouettes/registered camera-zero output, diagnose compositor gaps, build scene metadata/manifests, drive the existing Windows worker, and implement/test general-purpose depth/portal compositing when required. The ban is specifically on using code **to produce or fake the cutout artwork or unknown hidden pixels**.

## 2. Build and approve exactly one sublayer per iteration

1. Owner chooses a scene image. Preserve it as immutable source; record actual dimensions, SHA, alpha status and world orientation.
2. Plan about **five meaningful depth families** for the neon city: G1 foreground occluders; G2 separate 4D host and cat; G3 alley shops/selected moving props; G4 overpass and genuine open gate; G5 skyline/sky/street. Within these families approximately **12–15 separate, complete assets** are currently proposed, not 12–15 full-frame opaque wall images. Other worlds may need different totals.
3. Work **one sublayer/asset at a time** from back to front, beginning with a full distant background plate. **Present the actual single image for visual approval before moving to the next.** Do not batch-generate a labeled multiple-layer poster and call it cutouts.
4. Each time verify: asset is standalone, original silhouette and style match; missing details were completed; alpha is true where required; object is not prematurely cut at frame edge; future camera movements will not expose blank/duplicated shapes. Reject/refine a failed output; do not silently proceed.
5. On approval record image asset version, actual file location and SHA, initial screen-space positioning and intended world Z in the source inventory. Do not invent file paths, pretend images are on the owner's Windows machine, or label unverified artwork production-ready.

## 3. The exit is a physical 2.5D aperture through ALL current-world layers

**Desired result:** In the approved first frame the 4D host and cat visibly overlap the distant narrow city underpass; from the initial camera position the **route to it is not plainly visible**. As the drone maneuvers in XYZ past characters and other props, a physically navigable opening is revealed; the opening then expands to dominate the view and shows the **next illustrated world directly through it**.

1. Construct the gate from source-complete supports, frame, underside and surrounding world art, with a **real clear opening in the gate's world-space shape**. No fake checkerboard texture or painted "void" where the next world should be.
2. Each foreground/midground card only occludes rays at its own actual alpha-opaque pixels and fixed depth. Separate host, cat, sign, cable, nearby buildings and flying props must not carry rectangular opaque backgrounds that hide the gate. A character covering the exit at camera zero is valid real depth occlusion, not a sealed entrance.
3. **DO NOT punch the same screen-coordinate hole into every layer.** Their Z values differ; camera movement shifts their projections by different amounts. Clear rays must be determined from the actual registered world aperture and the camera pose at each frame.
4. The far-current-world G5 sky/city/road must be **completed behind removed objects**, but the *composited output* must exclude World A's otherwise-opaque backplate **on rays entering the gate aperture**. A full source-opaque backplate is allowed only if the renderer applies correct camera-dependent aperture masking. Otherwise it would block World B even when the gate PNG is fully transparent.
5. Render/compose **World B as a separate complete scene beyond the exit** and reveal B only on rays allowed through the actual aperture, while preserving all nearer opaque occluders and gate frame. Prevent World B from leaking outside the opening or being hidden by World A sky/ground pixels. Treat roadway and other surfaces crossing the gate with correct authored geometry/occlusion, not an arbitrary screen-space rectangle.
6. As the gate fills most of the frame, continue through it or make a deliberate covered/shape-matched handoff that preserves travel direction. A covered cut does **not** satisfy a request to show B visibly through the opening before the crossing unless B is composited first.
7. The current generic single-scene `media-worker/app/multiplane_scene_config.py` composes one scene, optionally places an opaque background and returns RGB frames. **It has NOT yet demonstrated this through-gate multi-world portal compositing.** Implement/test a reusable camera-dependent aperture/depth handoff rather than claiming transparent gate PNG alone makes this work; do not break the already verified forest camera and object-motion paths.

## 4. Mandatory verification / progression gates

1. **Image gate:** one real independently generated sublayer file; actual true alpha where required, no labels, baked checker texture or clipped hidden parts; matches source palette/silhouette/scale/perspective.
2. **Initial-view gate:** register source SHA and fixed world XYZ/depth, then reproduce the original approved frame at camera (0,0,0) on the owner **Windows media worker**. Inspect original-vs-recomposition **object by object**, with no floating roots/stems or invented mismatches; owner approves opening before camera work.
3. **Depth gate:** prove independent parallax and true alpha occlusion at meaningful distances; do not arbitrarily widen Z gaps or alter art to make camera movement dramatic.
4. **Portal gate:** test camera-zero overlap (4D/cat obscure gate), sideward reveal, near-gate and behind-gate view at useful intermediate frames; check silhouette, absence of black/unpainted edges, physically clear camera corridor, no object pop, no B leaks outside gate and no A-sky occlusion inside gate.
5. **Video gate:** all MP4 encoding on the **owner's Windows media worker through GitHub issue-backed control agent**; verify actual host file SHA/FFprobe, sample frames and path. Never generate videos in ChatGPT's /mnt/data sandbox.

## 5. Source-of-truth inventory and lifecycle

- Cyberpunk approved original: `Neon Rain Alley with a Cat(1).png`, 1672×941; inventory `docs/short-production-runs/2026-10-28-neon-city-cutout-inventory.json`. Original alpha entirely opaque; pictured gate checkerboard is not alpha.
- Active layer/camera plan: `docs/short-production-runs/2026-10-28-neon-rain-alley-approved-reference-cutout-plan.md`.
- Historical failed output: previous automatic image generation produced flattened labeled layout boards rather than usable individual source-complete PNGs; **zero confirmed production-ready standalone cutouts** at that point. Do not infer successful art from a diagram or filename.
- Generic camera and separately moving-source-cutout code are already working on Windows; **do not rewrite them**. The portal-aware two-world compositing and required complete source art remain pending.
- Any later change to the number/identity of layers or type of gateway requires an updated versioned manifest + matching documentation, not silent redefinition.

**Explicit user instruction:** "we will have you generate the cutouts not using code to generate the cutout as it can't fill in the missing details." This is a permanent production rule for the 2.5D source art pipeline.
