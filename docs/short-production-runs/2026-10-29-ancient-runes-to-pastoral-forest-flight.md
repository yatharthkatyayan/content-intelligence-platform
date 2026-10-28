# Ancient Runes → Pastoral Forest opening-to-world camera trial (2026-10-29)

## Owner authorizes the next flight and next-world choice
The owner accepted Ancient Runes **12-layer camera-zero positions for now** (not pixel-perfect source match) and instructed **fly the camera toward/through the cyan-framed midground gateway, with the existing Pastoral Forest as the next world**. Do NOT regenerate or move the approved camera-zero source cutouts simply to facilitate a flight. Camera+transition behavior and coverage should be tested with existing Windows media-worker, not simulated in ChatGPT.

**Source:** SHA-pinned original 12-layer scene `media-worker/assets/scene-packs/ancient-runes/metadata/ancient-runes-camera-zero-12-layer-v1.json`, independent Windows still verify #8229.
**Destination:** previously Windows-verified Pastoral Forest 8-plane scene in `media-worker/assets/scene-packs/pastoral-forest/approach-b-v2/metadata/forest-boy-leg-gap-behind-mountain-c1.json`. Do not reinvent or regenerate the forest; use exact source SHA/registered poses. The existing forest C1 film #8093/#8094 is NOT a cross-world transition.

## Real renderer inventory / technical constraints
- Existing `media.multiplane-scene.camera-flight.render` supports arbitrary XYZ yaw/pitch/roll timed 2..24 keys, 2..18s, 8..24fps and <=720p/288 frames in **one scene only**; videos must run on owner's Windows worker via [CONTROL] GitHub issues.
- The Ancient Runes gate itself is a planar PNG card with an alpha aperture and approximate original-frame centroid ~x940,y700, z27. The far background is an opaque distant plate (z100); without a projected mask the forest **cannot** be seen physically through this gate. The illustrated ground is a vertical image card, not true 3D horizontal terrain; this may expose artwork when near.
- An honest **covered cut** when the camera reaches the cyan-rimmed arch is acceptable as first two-world proof; a full projected aperture with seamless continuous compositing is an extra renderer feature, not currently validated. Preserve the same general camera motion direction before/after the covered cut.
- Do not mistake a one-scene test for a connected two-world film. The next-world change requires a single Windows worker MP4, plus independent SHA/FFprobe and frame visual inspection.
- Do not claim gate traversal until the actual inspected frames show the physical aperture path; camera positions are provisional until reviewed.

## Execution
1. Data-only Ancient Runes flight `flight-ancient-runes-gateway-approach-a1` starts at exact camera zero and steers toward the gateway (~x1.5,y~-3.3,z27), with mild XY clearance from actors; no cutout changes. Render & inspect Windows MP4. If near-plane popping or exposed unpainted edges occur, adjust route in immutable A2; do not repaint source PNGs.
2. Prepare a separate shorter Pastoral Forest arrival camera track from its already verified 8-plane scene, starting at camera zero, with natural continuous forward movement.
3. Implement a **generic** reusable ordered two-scene camera flight with a short motivated full-frame cover/black bridge or occluder matched cut (not a hardcoded Ancient Runes or forest renderer), reusing existing flight camera pose/quad methods and H264 encoding. Validate schema, immutable output, source hash provenance, same 16:9 size, max duration and no old behavior regressions.
4. Deploy guarded update and render first real connected Ancient Runes→Pastoral Forest Windows video, verify SHA+FFprobe and inspect keyframes around transition.
5. Owner visually reviews; revisit a true camera-projected gate-mask only if motivated and feasible. Never falsely claim seamless alpha portal/physical back-of-stone geometry.

**Current status:** authorization and initial plan recorded; no newly rendered Ancient-to-Pastoral video from this request at time of writing.
