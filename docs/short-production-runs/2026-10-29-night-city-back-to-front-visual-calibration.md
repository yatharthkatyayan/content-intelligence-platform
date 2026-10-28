## 2026-10-29 — Scenery-only first review frame S18 (USER REVIEW REQUIRED)

**Owner hold enforced:** No independently selected boy, cat, pedestrian, umbrella walker, bridge-crowd or underpass-crowd layers were placed. The source Blue hologram necessarily depicts a person *as a distant advertisement*, as in the reference. The human-bearing `Neon Rain Ramen Stall.png` was intentionally **excluded** even though its shop structure is relevant.

**Actual Windows worker result:** 19 separate source-hash-pinned image planes including the opaque skyline source:
`C:\contentplatform\contentplatform\generated\images\scene-renders\configurable-multiplane-v1\scene-night-city-layered-s18-scenery-only\opening.png`.
PNG SHA256 `a91c0c77641131e997ff8b93882f4b1c15d356bbe72d1a1de0caf2805860ebcd`; full first-person rendered preview inspected via Windows control issue [#8168](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8168); deterministic replay VERIFIED via [#8169](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8169). Exact scene config: `media-worker/assets/scene-packs/night-city/metadata/night-city-layered-s18-scenery-only.json`. This is a **review image**, not reference match, not an approved 2.5D flight; road is a temporary upright card at Z70.

| Step | New item / corrected pose | Windows PNG SHA-256 | Independent visual check |
|---|---|---|---|
| S09/S09b | Human-free right neon facade x1250→1138, Z23 | `ae8670a1ecd7c42cb4d68aab16b7a19a918e9a65b204b1808c6ca44b6e68e434` | #8150: pink sign close to original position |
| S10 | Red cat-logo flags Z20 | `89007c84f42560afe4264d3305651fba4b253c6d5487177c7a1115929f82f829` | #8152: banner size/position/bridge overlap plausible |
| S11 | Suspended power cables Z14 | `a9f2b21f26c7401bfa16d2cf462324c7904114a78167fc639e83cf86adf9aede` | #8154: top-of-frame wires, no interruption of central passage |
| S12 | Standalone orange ramen paper lantern Z12 | `3b9c73ddf1884f0e8fc4a8c5799d1427b164b0d2c57b4e00fc8ef12ce508f10d` | #8156: source-like left hanging lantern, no extra shop customer |
| S13 | Pink left vapor Z11 | `d0e7ee03d0772e92968d5c58baec18f37c66112dde823736cc147c9b70966999` | #8158: translucent plume left of gate |
| S14 | Pink right vapor Z10.8 | `5be8957f173db3c5ee8f6a003ab51f47394147fa486bd830de6116aace991f21` | #8160: translucent plume right of gate |
| S15 | Cyan delivery drone Z9.8 | `e862c8a5eb63072239f38fb7b4cf0a2e82b73a57a809dd11fa1f204d793e534d` | #8162: floating robot near original right-middle |
| S16 | Near left bicycle Z6 | `1adf51ab4d2a8627c16be03c75fb3294214c698bda3b8d3a331b61cce4c588d3` | #8164: wheel aperture and silhouette readable |
| S17 | Near right garbage/utilities Z5 | `461cae6658ecc4cac4d4a94c7ca348de35ba62d26d09c9cf0460cd4d7e0ab795` | #8166: bins and trash bag at bottom right |
| **S18** | Heavy left industrial pole Z4 | `a91c0c77641131e997ff8b93882f4b1c15d356bbe72d1a1de0caf2805860ebcd` | #8168 visually inspected; #8169 replay verified |

**What visibly does not match original yet:** The LEFT side still exposes distant towers behind a floating ramen lantern. The original has a large warm orange ramen storefront with awning, counter, noren and richer near-left lighting; existing `Neon Rain Ramen Stall.png` includes a baked-in customer and is excluded under the no-people hold. Do not claim scenery is 100% complete or that no structural correction is needed. The bottom road still has an artificial raised far edge that is partly covered by gate, and it must become a horizontally projected physical terrain before forward camera travel. Side buildings are slightly simplified/reconstructed rather than pixel-identical. Check user reaction to actual S18 image before continuing. A new **human-free** version of the left stall (via image editing, not code cropping) is a legitimate missing scenic asset if approved. Do not insert actors or cat until explicit user authorization.

**Next phase gate:** User views scenery-only S18 first; then either accepts it as scenery baseline or requests targeted missing storefront/geometry corrections. No people automatically added.

# Night City — owner-rejected V3; mandatory back-to-front single-asset visual calibration

**Owner correction 2026-10-29:** V3's initial composition is **NOT** reference-faithful and is **REJECTED AS ART PLACEMENT BASELINE** despite its technical replay pass. Do not reuse V3 pose guesses or add all 24 assets simultaneously. Keep all immutable V1–V3 files solely as history; they are not owner-approved visual matches.

## New process (must obey every incremental step)

1. Use the canonical 1672×941 reference image at `night-city/prompts/NEON_RAIN_ALLEY_NUMBERED_PROMPTS_V1/REFERENCE/Neon Rain Alley with a Cat(8).png`, SHA `97a9385f8349f7c8e1ee389aa6af3fd92264029e558ee0db232a5c788435584b`.
2. Start with the FAR backplate alone; write a source-hash-pinned single-item scene JSON. Render the actual PNG **on the Windows worker**, inspect its decoded JPEG visually and compare the visible part to the original before accepting or proceeding. Record the actual Windows output path, source SHA, depth, screen pose, frame SHA and observed discrepancies.
3. Add **exactly one** new source image with a clearly deeper-to-closer Z. Render a new immutable scene revision; inspect the full frame **before** placing another. If incorrect, change only the current item's pose in a new revision and inspect again. Previously accepted items must keep exact positions.
4. Ground is an exception to finite-Z layering: the wet road really belongs on a horizontal ground plane spanning depth; if temporarily used as an upright alpha card for visual staging, mark the result **STILL_ONLY / NOT VALID FOR CAMERA FLIGHT** and do not allow the stage to be called physically calibrated.
5. Keep built-in duplicate scenery from existing images under review. Do not add a separate hologram/lantern/people/vehicles merely because a role exists if already visible in accepted background/shop. Original hidden details can be approximate where nearer layers cover them.
6. After each inspection update this ledger and record `VISUALLY_ACCEPTABLE`, `PROVISIONAL_HIDDEN_BY_NEARER_LAYER` or `REPOSITION_REQUIRED`. No all-in-one new 24-element render or arbitrary guesswork. Use actual alpha bounding box + source screenshot to choose the next screen position.
7. No code-generated artistic cutouts; image generation/inpainting only for genuinely missing artwork. Generic renderer remains unchanged. Do not begin camera-flight/render-to-MP4 until camera-zero initial view is aesthetically accepted and road is physically correctly projected.

**Proposed far-to-near order**, with owner-controlled visibility tests at each intermediate screen: far opaque skyline → distant skyline aerial detail if independently needed (otherwise omit) → wet road/terrain (special world-ground projection) → distant pedestrians → underpass gate and bridge (their actual depth/overlap order to be derived from source) → distant side buildings → main ramen and neon shop facades → flags and power cables → warm lanterns only if independent → pink steam and walking umbrellas → cyan drone → boy/cat → near bicycle, bins and industrial pole. Exact Z will be assigned by actual visible occlusions, not only prompt-number order.

**Historical renderer:** `media.multiplane-scene.render` accepts a 1..48 layer array and optional opaque background; each source requires actual Windows-library path and SHA256; each render writes immutable `opening.png` and world JSON. `media.multiplane-scene.inspect` returns decoded JPEG and poses. `media.multiplane-scene.verify` replays pixel hash. Existing V3 is rejected based on appearance even though #8124 replay verified.

## Owner hold: scenery only before any people

**Owner interruption:** Finish ALL scenery and show the inspected scenery-only opening PNG before adding people. No human/cat sprites, bridge pedestrians, underpass/umbrella crowds, or any image asset that visibly contains a baked-in human figure during this pass. Use only subject-free architecture, gateway, bridge, road, flags, wires, signs/lanterns, drone, flying cars, steam and foreground furniture. If the left ramen-stall group includes a baked-in customer, defer it and find a human-free facade candidate; do not crop/erase the customer with code. Reuse parent shop assets only where genuinely no human image is visible. Place and inspect one physical cutout per rendered revision, far Z to near Z; a layer is not accepted based only on PNG generation or hash. After scenery is done, PRESENT the actual camera-zero scenery output and stop before any people are placed. The owner will authorize the people phase separately.

## Single-layer QA ledger

| Step | Single item added | Z | Screen alignment | Windows PNG SHA | Visual QA / remaining mismatch |
|---|---|---:|---|---|---|
| S00 | Far skyline ONLY | 100 | (screen 0,0; 1×1), original 1672×941 | `f703990109b53bbd7dba593b056d6836f45ceeb7fbd4af353678b2cacc9def11` | **PROVISIONAL_HIDDEN_BY_NEARER_LAYER** — inspected actual Windows #8126: blue girl billboard and rainy night colors coherent; city denser than original but near G3/G4 facades will cover, not worth repaint now |
| S01 | ONE far upper-center hovercar | 82 | screen (842,80), scale (0.05,0.042) | `980fa79e0c7d15bed4f8e52780430154c2e28e213203978d8298eb2347ec9754` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8128 JPEG visual inspected, single small pink-lit car near source upper-center, no other layer moved |
| S02 | ONE upper-right large hovercar | 76 | screen (1090,62), scale (0.085,0.069) | `fa32fcae5c43168ee2ed78bf810a1412dabc4d175e56fce6cdd5834abd7d8e92` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8130 JPEG: second skycar high-right, first unchanged |
| S03 | ONE mid-right third skycar | 73 | screen (1057,154), scale (0.066,0.049) | `d052a5de8178cd4ea5d64e0b6d5cc7fed3688c08aee40745b393c0d691275fce` | **PROVISIONAL_HIDDEN_BY_NEARER_LAYER** — #8132 actual JPEG inspected; car floats over upper-right edge of hologram, close but not exact; likely partly obscured by cables/signs in final composite |

| S04 | Wet street only, first | 70 | screen (-50,405), scale (1.06,0.76) | `e55e5aebee55022b82ef5a414c80741201e1ee02d2fa59140c7e4de5f54a3bfb` | **REPOSITION_REQUIRED** — #8134 road mound begins too high in skyline |
| S04b | Wet street reposition only | 70 | screen (-50,605) | `21a0c409bf182f6317b05e37d7be077020a25ee612de07d2cb8d2ea9de722db4` | **REPOSITION_REQUIRED** — #8136 almost all roadway disappears below frame |
| S04c | Wet street reposition only | 70 | screen (-50,453), scale (1.06,0.76) | `9432d60b06bb35a241e3eed3740e4a523b97bd9de221a712a31aed728fe26ee0` | **PROVISIONAL_STILL_ONLY** — #8138 road starts near source bottom, road UV not actual horizontal ground, far road border expected hidden by G4/G3 |

| S05 | Left inner building only | 46 | screen (375,-20), scale (0.305,0.69) | `aa22983d93361eed6093dc05d2899bf3deb1dd05dac0fb034c3226bd1c5b9ce2` | **PROVISIONAL_HIDDEN_BY_NEARER_LAYER** — visual #8140, tall industrial building in approximate left midplane; isolated lower edge to be covered by left ramen facade and bridge |

| S06 | Right inner building only | 42 | (1080,-32), scale (0.255,0.63) | `2856d2e728d7da332ba0eb8771443e66a7c7125c1fe1b67ab72d507853268f13` | **PROVISIONAL_HIDDEN_BY_NEARER_LAYER** — inspected #8142; right industrial facade appears independently, lower edge to be covered by nearer facades/bridge |

| S07 | Illuminated empty gateway only | 36 | screen (734,488), scale (0.249,0.408) | `1b2fed82b2e19ac444dd376826ed40559e775be86e0d8092d10c1455076ab63e` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8144 actual visual; gateway at correct center passage x~785–1090, top~495 bottom~860, open see-through interior |

| S08 | Empty elevated bridge only | 34 | screen (655,302), scale (0.355,0.42) | `c0168eaa3d0ffc846c3da5618e169517dd55e4a80bbc2eaff45424a468a4b851` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8146 visual confirms sky bridge spans x~700–1370, covers gateway top, no bridge people |

**Hold:** Existing left ramen stall contains a baked-in figure. No customer-bearing scenery art placed during scenery-only phase; preserve the asset for later review or replace through image generation if authorized.

| S09 | Right neon shop only | 23 | screen (1250,-15), scale (0.37,0.82) | `023acf6c8c64b8540d78554b0be305d039fa019d5ac4d614d1fcedc23c8cf620` | **REPOSITION_REQUIRED** — #8148 sign too far right |
| S09b | Shift ONLY neon shop left | 23 | screen (1138,-15), scale (0.37,0.82) | `ae8670a1ecd7c42cb4d68aab16b7a19a918e9a65b204b1808c6ca44b6e68e434` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8150 screenshot sign now matches original right-side screen position closely |

| S10 | ONE suspended red cat banner string | 20 | (620,138), scale (0.35,0.34) | `89007c84f42560afe4264d3305651fba4b253c6d5487177c7a1115929f82f829` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8152 JPEG: cat flag near original x~710–950, two trailing flags, correct bridge overlap |

| S11 | ONE foreground wire network | 14 | screen (160,-55), scale (0.82,0.40) | `a9f2b21f26c7401bfa16d2cf462324c7904114a78167fc639e83cf86adf9aede` | **VISUALLY_ACCEPTABLE_PROVISIONAL** — #8154 visual, overhead cable strands cross top of scene, not the main passage |

**Do not claim completed assembly for this new direction until the step ledger has actual inspected proof.**
