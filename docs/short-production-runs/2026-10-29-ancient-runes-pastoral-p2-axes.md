> **2026-10-29 NEW OWNER CORRECTION SUPERSEDES THIS AS A FUTURE WORLD-BUILDING DESIGN:** P2's verified actual Z values below remain an accurate historical record of that immutable MP4, NOT the desired next implementation. Each new world must start with its own local camera XYZ=(0,0,0) at the preceding real opening; an entry transform maps all B local XYZ to global camera XYZ. Giant chest old World-A Z35 becomes Pastoral local camera origin; nearest World-A backing should be Z≈36–37 (1–2 difference from opening), not Z45/100. Preserve distinct Pastoral local depths; do NOT use old Z140/0.02 global compression. Generic world IDs/configuration/connected graph only, preserving original cutouts and verified old P2. [Binding owner rule](../MULTIPLANE_PORTAL_RELATIVE_CONNECTED_WORLDS_CONTRACT.md). No revised code/MP4 was made by this note.\n\n# Ancient Runes → Pastoral Forest — P2 world-axis readback (2026-10-29)

Purpose: preserve the exact layer-depth layout used by the LAST Windows 1080p fixed-depth physical-corridor P2 video for follow-up discussion. This is an evidence readback, not a render or owner artistic acceptance.

- Canonical rendered job: GitHub control [#8350](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8350), flight `flight-ancient-runes-pastoral-physical-corridor-p2`; independent verification [#8356](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8356).
- Windows relative MP4: `videos/configurable-multiplane-v1/physical-corridors/flight-ancient-runes-pastoral-physical-corridor-p2/camera-flight.mp4`. Verified SHA-256: `91c9769313fde6edb059c54cd6f5f0743ae481c46f51c8b56b9189eafd43e91c`; 1920×1080, 15 fps, 9 seconds/135 frames. Ready for owner art review, not approved.
- Source-of-truth runtime args: issue #8350 JSON; implementation: `media-worker/app/multiplane_physical_corridor.py` (`_static_destination`, `_camera`); pose conversion: `media-worker/app/multiplane_scene_config.py` (`_layer_world`).
- Axis convention: camera initial XYZ = (0,0,0), +Z is **forward** into the image; X right/left, Y up/down. Larger Z is farther away. The source manifest `pose.screenX/screenY` uses image-pixel coordinates with **Y increasing downward**; those are **not world X/Y**. Cutouts face the camera on world-XY planes.
- P2 camera: final camera Z=131; camera X/Y move on a constant sightline through the giant's chest and yaw/pitch/roll=0. `pastoralBaseZ=140`; `pastoralDepthSpread=0.02`; `rearClearanceSlope=0.65`.
- Portal source host: World A `cyan-core-stone-giant`, Z35; ellipse in giant source pixels center (748,740), radii (59,59). Behind it the rear ground Z45 and ruin backdrop Z100 use spatial cut-through apertures; there is NO animated iris. The original artwork files are not altered.

## World 1 (Ancient Runes), actual P2 global Z from near to far

| Item | Z | screenX | screenY |
|---|---:|---:|---:|
| right-near-boulders-foliage | 2 | 770 | 520 |
| left-near-boulders-foliage | 3 | 0 | 470 |
| right-broken-arch-banner | 6 | 0 | 0 |
| giant-left-rune-stele | 7 | 0 | 0 |
| world-black-cat | 11 | 675 | 650 |
| world-wanderer-boy | 12 | 325 | 445 |
| cyan-core-stone-giant (portal host) | 35 | 250 | -80 |
| stone-approach-ground | 45 | 0 | 185 |
| distant-ruin-backdrop | 100 | 0 | 0 |

## World 2 (Pastoral Forest), actual global depth after P2 relocation

The original destination scene has its **own** local Z coordinates. P2 physically pushes it entirely behind World 1; except for the sky, `Z_global = 140 + 0.02 × Z_local`. The special sky fix pushes sky to Z=1000 so it remains behind the meadow/hills instead of blocking them. Source images, source mini-view poses and content hashes are unchanged.

| Item | Original local Z | Actual P2 global Z |
|---|---:|---:|
| rock_left_foreground | 8 | 140.16 |
| rock_right_foreground | 11 | 140.22 |
| walking_boy | 14 | 140.28 |
| meadow | 18 | 140.36 |
| pine_right_edge | 21 | 140.42 |
| pine_left_midground | 24 | 140.48 |
| far_hills | 38 | 140.76 |
| sky | 80 | 1000.00 |

The destination *mini portal* pose in P2 issue #8350 is a small fitted image in the giant chest; `destinationFull` retains the original Pastoral scene's full-size `screenX/screenY` and scale. The renderer uses the original full-size scene to construct global fixed-position planes; avoid confusing fitted mini poses with global world coordinates.

No new MP4, image, deployment, scene coordinate modification, or action request was made as part of this documentation/readback.
