# Cartoon Forest — Forward-Z Multilayer Depth r2 (LOCAL-ONLY prototype, 2026-10-25)

**Owner's newly accepted format:** [Multilayer Depth Videos — canonical direction](../MULTILAYER_DEPTH_VIDEO_DIRECTION.md). This ledger faithfully incorporates all useful facts from the local documents `/mnt/data/MULTILEVEL_MULTILAYER_VIDEO_DIRECTION.md`, `/mnt/data/cartoon-forest-depth-multilevel-z-r2-run.md`, the locally generated JSON manifest and actual video frame/FFprobe inspection.

## A. Why this prototype was requested

After seeing the first pastel forest walk r1 rendered on Windows, the owner corrected the camera objective: **stop primarily tracking horizontally** and instead fly **forward into the forest along Z** so the current environment's back mountains become an intentional opening into a **new scene already deeper behind them**. For every future multilayer depth film, one finished major scene should naturally open into the next with continuous camera motion.

The earlier verified Windows forest r1 is a separate completed **sideways-heavy** experiment, and does NOT set the new approved depth-video motion style. [Original Windows r1 receipt and owner image style](2026-10-25-cartoon-forest-walk-multilevel-r1.md).

## B. Local source images, originality and intended role

Reference image: `Pastoral Walk Through Rolling Hills(1).png` is an **opaque full composition**, style guide only. It is **not** used as an underlay because it already contains the person/trees/rocks.

Separately generated/downloaded original local transparent sources available to the experimental compositor:

| Original filename | Intended depth role | Used in final pruned scene? |
|---|---|---|
| `minimalist_evergreen_tree_cartoon.png` | Pine/evergreen front and back scene | Yes |
| `minimal_olive_canopy_cartoon_tree.png` | Ochre/olive canopy trees in both scenes | Yes |
| `minimalist_leafless_tree_asset.png` | Bare tree supporting prop | **Loaded but not staged** after performance pruning |
| `pensive_boy_walking_in_charcoal_hoodie.png` | Moving main figure in Scene 1 | Yes (single static pose moved in space; not a rig) |
| `minimalist_white_haired_hoodie_character.png` | Second figure in Scene 2 | Yes |
| `layered_pastel_mountain_landscape.png` | Two pieces of back mountain reveal gate and deeper valley source | Yes |
| `olive_cloud_shaped_cartoon_bush.png` | Mid-depth bushes | Yes |
| `minimalist_cartoon_rock_cluster.png` | Near rocks | Yes |

The local test cropped the existing mountain source into two internally named derivatives (`hills_left` and `hills_right`) intended to frame a central opening. Those pieces are **not new approved mountain illustrations**, and the actual split produces visible clipped edges in sampled frames. Future production should use coherently designed, individually masked left/right hill art with a believable traversable valley.

The shader/background is a separately painted pastel sky, sun/cloud shapes, multiple grassy fields and tan walking path. Distinct PNGs provide character/trees/rocks/hills; not all visible details are separate user image props. Original cutouts are composited with their source RGBA; the scene is 2.5D, not true 3D geometry.

## C. Intended two-scene staging

### Scene 1 — first forest/walking world

- Near left olive tree and near right pine tree; near gray rocks, mid forest trees and bushes.
- White-haired hoodie character staged at `worldZ ≈ 5.2`, with authored small screen-space walking translation and a subtle up/down bob. Legs are not separately animated.
- Split hill/mountain gate approximately `worldZ 11.8` (left) and `12.1` (right), intended to part visually as the camera approaches.

### Gate transition

Camera should travel up to and *past* the mountain depth, slipping through the negative-space opening. The intended design forbids a hard cut, fake image dissolve, sudden prop disappearance or per-scene camera recenter. Scene 2 must be visible **during** passage while old mountains frame the opening.

### Scene 2 — second grove/valley

- Deep hills at `worldZ≈16.8`; grove trees/rocks/bushes plus an idle white-haired figure.
- Scene 2 has separate independently staged world props roughly from Z16.8 to Z23.8.
- In a future valid render, a strong visually distinct layout should become legible through the gate; it cannot appear only as distant tiny icons or be entirely occluded by the near hills.

**Actual last local script stage count:** 16 independent named prop instances across both scenes after CPU/performance simplification. This is NOT the complete 23-instance Windows r1 scene.

## D. Forward-Z camera experiment

**Goal:** dominant positive-Z travel, minor X/Y adjustments only to clear the space and frame new scenery, preserving one global shot.

The locally executed prototype used these authored `(seconds, worldX, worldY, worldZ)` waypoints with per-segment smoothstep interpolation:

| t | Camera X | Camera Y | Camera Z |
|---:|---:|---:|---:|
| 0.0 | −0.40 | 0.00 | 0.0 |
| 3.0 | −0.25 | +0.02 | 4.5 |
| 5.0 | −0.05 | −0.02 | 8.6 |
| 6.4 | +0.10 | +0.02 | 11.2 |
| 7.4 | +0.18 | −0.01 | 14.0 |
| 8.5 | +0.12 | +0.03 | 18.0 |
| 10.0 | 0.00 | 0.00 | 21.2 |

**Critical implementation flaw:** after render timeouts, local output FPS and duration were reduced to **12fps / 6.0s**, but the **camera waypoints were left authored through 10.0s**. At final frame t≈5.917 camera Z≈10.5; at t=6.0 camera Z≈10.685, **short of both mountain gate planes (11.8 and 12.1)**. Therefore **the local MP4 never actually flies through the mountain opening or enters Scene 2**, despite the earlier local run-note's optimistic wording. This must be corrected in future production rather than being cited as a validated successful multi-world passage.

Also, per-segment `smoothstep` interpolation here was a fast experiment. It can reduce velocity at **every keyframe**, contrary to the word r4/r5 **global uninterrupted velocity** requirement; final worker implementation should use one global monotone Z trajectory plus C1+ XY spline without keyframe stop/restart.

## E. Actual local render (not a Windows player deliverable)

| Property | Verified actual value |
|---|---|
| Local runtime pathname | `/mnt/data/generated_cartoon_forest_depth_r2/cartoon-forest-depth-multilevel-z-r2.mp4` |
| Video codec | H.264 |
| Picture | **1280 × 720, 16:9** |
| Frame rate | **12/1 FPS** |
| Duration | **6.000 seconds** |
| Total frames | **72** |
| Bytes | **1,380,687** |
| SHA-256 | `9309e42918e565cda8471058d20bc7ce7df4887542e134c86d5b1fa31d29fdae` |
| Audio | No designed soundtrack |
| Local scene JSON | `/mnt/data/generated_cartoon_forest_depth_r2/cartoon-forest-depth-multilevel-z-r2.json` |
| Local original narrative note | `/mnt/data/cartoon-forest-depth-multilevel-z-r2-run.md` |
| Local creative direction note | `/mnt/data/MULTILEVEL_MULTILAYER_VIDEO_DIRECTION.md` |
| Native preview stills | `still_000.jpg`, `still_048.jpg`, `still_end.jpg` (under same local folder) |
| Windows media-worker rendering | **NOT PERFORMED** |
| Windows generated/videos delivery | **NOT AVAILABLE** |
| Visual acceptance for owner format | **NOT YET PASSED** |

Local scene manifest declares intended scene IDs `scene1_forest_walk` and `scene2_valley_reveal`, and records originally sampled visible-object names at frames 0 and 48. Those entries prove objects were staged/rendered, **not** that a true camera crossing or complete reveal occurred.

The ffprobe result was directly checked, and the preview frames were visually inspected:
- **Beginning:** sparse illustrated walking figure and smaller forest art with oversized open sky; entrance trees are not visually substantial.
- **Around 4s:** foreground character has left frame; hill halves appear as visibly clipped disjoint slivers and a bush dominates center, with no dramatically legible next world.
- **Near 5.3s:** mostly bare sky and ground, tiny trees/hill artwork; no completed gate pass and no rich Scene 2.

**Correct artistic conclusion:** this locally created experimental MP4 is an *incomplete early proof of concept*, not an accepted result and not a Windows video. The scene plan illustrates the intended grammar but the actual movie **falls short of it**. Do not describe it as a successful delivered Scene 1 → Scene 2 world transition.

## F. Next legitimate production gate, when user requests it

1. Keep **canonical creative direction** [here](../MULTILAYER_DEPTH_VIDEO_DIRECTION.md) and ensure all future scene setups follow the five-zone grammar.
2. Build a **genuine, good-looking valley gateway** instead of crude rectangle crops; independently visually check complete left/right alpha edges.
3. Author a 2.5D world where Scene 2 is unmistakably framed through Scene 1 before entering it, with strong near/mid/far image hierarchy and one meaningful event per scene.
4. Design camera timing *inside the actual final 6–10s preview duration*, crossing the mountain Z-depth and advancing enough into Scene 2. Use globally monotone forward Z and C1+ XY without stop-at-keyframe.
5. Test sampled frames at start, pre-gate, during aperture crossing and visibly inside Scene 2; assert transition occurs **inside rendered duration** and no extended empty views.
6. Render an **immutable new version on the real Windows media worker** through GitHub-backed control agent, register exact props, independently FFprobe/checksum/decoded-frame verify. Local `/mnt/data` video is **not** a deliverable to Windows Media Player.
7. Keep prior Windows forest r1, word r4/r5 and both local examples immutable. No publishing or changes to other creative formats in this documentation task.

## G. Original local direction preserved without interpretation drift

The following five-zone structure and one-line definition were present in the exact local direction document and are included verbatim in meaning:

> **Multilayer depth videos = flying through stacked illustrated worlds, where each completed layer naturally opens into the next scene behind it.**

**Foreground frame → Mid-scene content → Background reveal gate → Transition depth zone → Next-scene preload/reveal.**

**Do not default to horizontal side-scroll, scene resetting, disconnected still slides, or a dead-end background.**

The farthest layer of Scene 1 is **not** merely a backdrop; it is a transition surface. The next scene is **already staged behind** it on the same depth axis. Camera **flies into/through the current world**, primarily along Z, with smaller necessary lateral steering, without recentering at transition.
