# Night City actual Windows 24-layer camera-zero assembly — 2026-10-29

## Execution and source

**Actual Windows media-worker output exists.** This is an assembled static 2.5D camera-zero still, not a fully calibrated 3D scene or a flight MP4. All source pixels are preserved: SHA-pinned originals from `generated/images/night-city/images/`, generated cutouts were not rewritten. Approved reference `generated/images/night-city/prompts/NEON_RAIN_ALLEY_NUMBERED_PROMPTS_V1/REFERENCE/Neon Rain Alley with a Cat(8).png`, 1672×941 source SHA `97a9385f8349f7c8e1ee389aa6af3fd92264029e558ee0db232a5c788435584b`.

**Current preferred candidate: V3**, 24 layers + 1 opaque G5 backplate at original 1672×941.

- Windows PNG: `C:\contentplatform\contentplatform\generated\images\scene-renders\configurable-multiplane-v1\scene-night-city-camera-zero-v3\opening.png`.
- SHA256 PNG: `07e91b745e33bae57f920c3c4e7286552c70d2f5e296ac8b64e47edfd4d5190b` (render #8121; read-only inspection and image preview #8123).
- **Exact replayable SHA-pinned coordinates**: `media-worker/assets/scene-packs/night-city/metadata/night-city-camera-zero-v3.json` (committed on active feature branch). Controls: `media.multiplane-scene.render`, `media.multiplane-scene.inspect`, `media.multiplane-scene.verify`.
- It includes G5 skyline/backplate, provisional road art at farther Z70, 2 flying cars, neon holographic panel, G4 bridge and gateway, underpass crowd, G3 buildings/stalls/cat banners/steam/cables/lantern/drone/umbrella walkers, G2 boy/cat and G1 bicycle/pole/bins. No separately generated artwork produced in this phase.
- G5 skyline also contains some billboard imagery; independent neon panel is positioned to restore the prominent reference-visible blue face. Before movement, inspect for any visually observable double billboard as angle changes. Other duplicate candidates remain excluded.

## Actual staged, inspected revisions

| Revision | Windows output | SHA256 | QA |
|---|---|---|---|
| V1 | `scene-night-city-camera-zero-v1/opening.png` | `79a54b92a257e73bd0bc2e50ac390a97392df8e1ffbab1055f2aa765d955d130` | 23-layer initial, #8116 render, #8117 visual inspection, #8119 replay verified. Pole too small and bicycle too far left. |
| V2 | `scene-night-city-camera-zero-v2/opening.png` | `a5149d2c7b972f678cab9402ce280856423a3a8a2633ab42412214a0f93029ee` | 23-layer refined, #8118 render, #8120 visual inspection; wider near-left pole, repositioned bike, gateway, cat, neon facade and steam. Improved initial-frame foreground depth. |
| **V3** | `scene-night-city-camera-zero-v3/opening.png` | `07e91b745e33bae57f920c3c4e7286552c70d2f5e296ac8b64e47edfd4d5190b` | 24-layer current candidate; #8121 render and #8123 visual inspection; restores blue hologram and improves flying cars. Replay independently VERIFIED #8124 (same SHA256 and 24 layer identities). |

## Visual check vs canonical reference

**Visible positives:** The single opening image convincingly depicts the original neon-night alley and correct subject relationships: central boy and cat; left warm ramen stall with paper sign; right hot-pink vertical neon shop; broad dark elevated bridge crossing the alley; orange-lit transparent central gate; hanging red cat banners and wires; vibrant wet roadway; umbrellas/steam; near bicycle, dark industrial left pole and right garbage. V3 also shows blue hologram and magenta skycars high behind foreground cables. Cutouts appear as single artworks, not a tiled asset sheet.

**Still provisional:** This is an **artistically reconstructed** initial image rather than pixel-accurate source segmentation. Generated facades, road, bridge details, billboard, character styling and scale visibly differ from the owner reference in places. No pixel difference metric has been computed; owner has not accepted it. Most scenery can be accepted provisionally where overlap makes differences inconsequential, but significant silhouette/placement mismatches at camera zero should be corrected only when observed. The V3 road is still drawn as a vertical layer at Z70 to *validate the opening still only*, not a world-horizontal ground plane. A camera-forward video from this JSON would expose wrong ground geometry. The gateway is visibly open but camera-ray-accurate World A→B portal masking and complete beyond-gate geometry are NOT implemented. The billboard is a composed extra plane; ensure no duplicate when moving.

**Depths and coordinates:** exact Z and per-image `screenX/screenY/scaleX/scaleY` are preserved in V3 JSON; do not rederive them from filenames or screenshots. Z is positive farther from camera, so nearest G1 pole/bins/bicycle ~4–6, G2 cat/boy ~9–10, G3 floating details and facades ~12–24, G4 footbridge/gateway ~34–36, G5 skycars ~28–29, hologram Z40 and skyline opaque backplate; road temporary upright at 70.

## Next execution boundary

The owner requested **assembly**, which has been physically delivered as a Windows-saved static opening frame. Do not claim that a finished flythrough MP4, accurate horizontal ground, calibrated multidirectional depth, or scene-to-scene portal exists. If owner asks for camera movement next, first upgrade road to true horizontal-world geometry or constrain camera until corrected, validate aperture and occlusion at representative viewpoints, and verify World B switching. Keep all prior output revisions and source hashes immutable. Use existing generic scene framework rather than separate one-off cutout-specific code.
