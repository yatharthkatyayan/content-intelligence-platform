> **2026-10-29 OWNER CUTOUT EFFICIENCY ADDENDUM:** First identify the world-to-world physical opening; **inert current-world scenery behind that opening must be 1 combined backdrop by default and never more than 2, with a second permitted only for a visibly beneficial shot.** Near/interactive objects get independent artwork only for useful motion, parallax, occlusion, camera pass or composition. The next full world visible through the portal keeps independently configured XYZ/depth and is NOT counted as the current world's backdrop. [Binding exit-first minimum cutouts contract](MULTIPLANE_EXIT_FIRST_MINIMUM_MEANINGFUL_CUTOUTS_CONTRACT.md).

# Portal-relative connected illustrated worlds — binding owner geometry contract (2026-10-29)

**Status:** Owner-approved architecture/rules for all FUTURE multipane/multiworld builds. Documentation only. P2 Windows MP4 remains immutable and is not an approved demonstration of these corrected rules. See the historical P2 [depth readback](short-production-runs/2026-10-29-ancient-runes-pastoral-p2-axes.md). This contract supersedes the P2-specific `pastoralBaseZ`/`pastoralDepthSpread` world-placement policy and older wording suggesting that World B is a miniaturized distant postcard, while preserving all independently verified camera/renderer/source/Windows-worker capabilities.

## Hard rules

1. **Opening = next world's initial camera position.** For world A → B, pick one actual 3D entry point on the opening (for the current test, the Ancient Runes giant's chest *aperture center*). This entry pose is `worldB.origin` and `worldB.entryCamera` at local XYZ (0,0,0), with an explicitly authored orientation. Camera travel remains a continuous global trajectory: there is NO hidden teleport, animated iris, source-miniature morph, black-cover, fake crossfade, or mid-transition change of asset scaling.
2. **Each world is authored in its own local frame.** Every layer's depth is relative to THAT world's entrance (and not to World 1's camera zero or an arbitrary common far-plane offset). The renderer converts local positions to one global frame with ONE world transform. In the common straight-ahead orientation: `P_global = P_entry + s * R_entry * P_local`, including X, Y and Z. For an unrotated unit-scale entry, `Z_global = Z_entry + Z_local`. Preserve the original local relative Z spacing and normal perspective parallax by default; avoid P2's uniform 0.02 compression. If scale/rotation is authored, it must be applied **consistently to positions, image-plane physical widths/heights, camera transforms and portal dimensions**. The origin is attached to the hole's actual projected center, not its full card's top-left, and not the previous camera position.
3. **Opening layer + preceding world's backing almost touch.** Place the previous world's immediately trailing **ground/background support or scenic backing** approximately **1–2 positive world-Z units behind the opening host layer**, after a source-preserving reprojection of its world dimensions/XY needed to keep the approved opening composition. A's hole at Z35 → nearest A backing Z36–37 is the current illustrative target. This is a *local gateway clearance rule*, not a global requirement that ALL background art, ALL future scenery, or the sky be forced to Z36–37. The 1–2 value is configurable per edge; reject 10s-of-units fake tunnel between aperture and near backing without an editorially intentional reason.
4. **World B begins at its opening, retaining its own depth structure.** In A's frame, B's local first positive-Z foreground plane appears `Z_entry + z_B_local`, then its characters/trees/terrain/hills/sky keep meaningfully different positive local depths. Do not compress B's layers into an arbitrary 0.6 global-Z band. Retain each world's native standalone first-frame composition when viewed from its own local camera zero, including silhouette, parallax, expected foreground overlaps, perspective/scale, and camera-target framing.
5. **One physical corridor with honest transparency.** The actual chest/hole is real alpha-open source artwork or a renderer-validated physically projected aperture; the adjacent preceding-world scenery backing, terrain and sky must not cover World B along rays through that opening. Keep the full source image/cutout unchanged, and use depth/plane-dependent camera-projected occlusion/corridor geometry (not identical screen-space holes on every plane). Natural foreground cutouts remain fully opaque/occluding wherever the actual alpha artwork exists. A far backing is allowed outside the opening, but never acts as a painted patch across it.
6. **HD from genuine originals, not miniature upscale.** Use source SHA-pinned high-resolution PNG/SVG cutouts for every world; scale and perspective come from world geometry and real camera motion. Do not pass a tiny rendered copy of B's entire scene through the gateway and enlarge it in later frames; verify near-portal sharpness and source resolution at actual full HD, with native source-based pixels or higher-res sources when the path would exceed credible magnification.
7. **Generic configuration, not scene-specific code.** World IDs, opening host IDs, aperture geometry, entry transform, backplate layer IDs, backing gap, source assets/hashes, in-world placements, flight waypoints and supported camera volume belong to a versioned configuration. The renderer must use one generic `worlds[]` plus `connections[]` scene graph and deterministic compositor. NO `pastoralBaseZ`, `cyan-core-stone-giant`, `sky`, `mountains`, ID or hardwired Z magic in generic control logic. Existing single-world scene manifests and current P2 renderer must remain independently replayable and immutable.
8. **Connections can chain indefinitely by data.** A → B → C: for each edge, compute the next entry transform from the current global world transform and that world's portal-local pose. All origin/rotation/scale/plane-depth transforms compose as matrices, and the camera follows a single global smooth XYZ/yaw/pitch/roll route. Provide frame-by-frame visibility/portal clearance and valid source coverage checks at each edge.
9. **Match stills before flights.** For each edge, inspect the standalone opening frame of B from exactly B-local (0,0,0) against its accepted source reference, then source camera zero of A, then aperture/near-gate/passed-gate frames. Do NOT chase fancy movement until silhouettes, local geometry, depth ordering, alpha, backed coverage and physical portal center agree. Use source artwork reconstruction only via ImageGen/edit/inpainting; ordinary code may register, validate/project/composite, and inspect.
10. **Windows-worker only for video.** Render any requested MP4 on the owner Windows media worker through the established GitHub issue control agent. Use unique revision/flight IDs, reuse existing source-cache, preserve approved old artifacts, inspect decoded near and far frames (including passage), independently verify SHA/ffprobe and keep user artistic approval explicit. Nothing in this doc authorizes a render/deployment.

## Generic scene-graph vocabulary (DESIGN, not an implemented endpoint schema)

```json
{
  "revision": "connected-worlds-r1",
  "worlds": [
    { "id": "ancient-runes", "sceneRef": "source-hash-pinned-world-A", "origin": {"position": [0, 0, 0], "orientationDegrees": [0, 0, 0], "scale": 1} },
    { "id": "pastoral-forest", "sceneRef": "source-hash-pinned-world-B" }
  ],
  "connections": [
    {
      "fromWorld": "ancient-runes",
      "toWorld": "pastoral-forest",
      "openingHostLayerId": "cyan-core-stone-giant",
      "openingLocalGeometry": "source-relative source-pixel ellipse (current case)",
      "nextWorldCameraOrigin": "projected physical 3D center of opening",
      "nextWorldCameraOrientation": "inherit and/or author relative entry rotation",
      "behindOpeningGapZ": 1.5,
      "behindOpeningLayerIds": ["stone-approach-ground", "distant-ruin-backdrop"],
      "corridorClearance": "projection-driven; configurable"
    }
  ],
  "flight": {"camera": "one continuous global route; waypoints authored per connection"}
}
```

This deliberately demonstrates *semantics* rather than claiming that the above properties are currently accepted by the API. Exact typed schema should be implemented/validated in a reusable world-connection module. Each world can have its own sky, terrain, objects and next entrance. Note the 1.5-unit value is an example **between A's aperture and A's nearest backplate**, not the distance to all of B.

## Ancient Runes → Pastoral example and P2 correction

- Unchanged proven source: P2 giant host at World-A **Z=35**, source ellipse center (748,740), radius (59,59) in the giant image. This ellipse is an image-local aperture description; its actual `P_entry=(x,y,35)` must be computed from the generic projector and the original asset pose.
- Near backing: position the nearest affected World-A background/ground support approximately **Z=36–37** while maintaining intended initial projected framing by recalibrating its X/Y/size. The old ground Z45 and backdrop Z100 must NOT remain the default long artificial corridor for this connection. Preserve source SHA and visual integrity; author layer-specific physical depth and mask/occlusion.
- The destination's local origin `(0,0,0)` is the chest center in global space. With a straight unit entry, Pastoral source local rock Z8 → A-global Z43, meadow Z18 → Z53, hills Z38 → Z73, native sky Z80 → Z115. These are **illustrative geometry from unmodified local Z values, not accepted final P3 coordinates**. Layer X/Y must also undergo the consistent entry transform and projection: do NOT reuse `screenX/Y` as world X/Y. Choose locally meaningful Zs if source silhouettes/artistic judgment demand it, not `base=140,spread=.02`.
- At the exact chest entry, the drone should see the **same full, correctly composed, source-resolution Pastoral initial view** it would see from a standalone Pastoral camera at local (0,0,0), not a boxed/windowed miniature. Verify this objectively across the entire image, as well as correct gradual reveal before entry.
- Keep generic renderer/projector foundation `media-worker/app/multiplane_scene_config.py`, `media-worker/app/multiplane_free_flight.py` and legacy `media-worker/app/multiplane_physical_corridor.py`; **extend reusable world-transform and connection/corridor logic without breaking P1/P2 replay**. Reuse precedent #8335 P1, #8350 P2, #8356 verified, and the source-sky occlusion fix before implementing.

## Engineering/QA acceptance required before calling it implemented

1. Unit tests: portal center → world-B (0,0,0) at any X/Y/Z and rotated entry; transform inverse; correctly maintained relative depth; backing Z separation 1–2; no scale discontinuities; compare custom A/B/C edge worlds with different portal IDs and depth distributions; reject impossible geometry. Use an opening-local camera definition, not a hardcoded z35.
2. Static Windows QA: A start; B standalone local camera-zero; camera at physical portal mapped to B origin; B first view reference matched; no painted backing anywhere inside projected opening; foreground occlusion preserved; A outer backing stable when the camera turns.
3. Full-flight Windows QA: independently verified sample frames ahead of host, at throat, behind host, at A near backing and fully inside B, and then B→C when available; no iris, miniature-zoom, pixelated source magnification, sudden popped layers or accidental blank backgrounds.
4. Reusable hashes and run metadata: record per-world local frame origin, global transform, each item local XYZ/size and derived world XYZ/size, aperture backing gap, source SHA, camera keyframe global pose, all tested shots and independent readback.
5. Do not silently alter original P2 output. A corrected rerender is a new revision/flight after code tests/deployment/owner-authorized rendering. Read the *latest* active branch/agent docs before work; no auto-publish and no costs without owner approvals.

**Evidence and history checked:** active feature branch `feature/engagement-bait-cross-episode-render`; P1 #8335; P2 #8350 and independently verified #8356; 2026-10-29 P2 axes log; `media-worker/app/multiplane_physical_corridor.py` P2 static_destination/portal-geometry logic; common camera projector and generic per-layer screen→world pose registration.
