## 2026-10-22 OWNER LOCK — GLITCH SHIFT SELECTED; PRODUCTION SHARPNESS NOT YET VERIFIED

The owner reviewed the four Windows-produced previews and **selected exactly option 04, “Glitch Shift,”** as Anime Moment Lab's future video watermark. The owner observed the preview mark is visibly blurred/low quality and explicitly requires that **final rendered Highlights, AMV V2 videos and Recaps NOT share this defect**.

**Root cause verified in actual code:** the locked Windows preview asset `media-worker/app/assets/anime_moment_lab_neon_brush_preview.png` is a 280×93 paletted derivative of the approved original 2172×724 RGBA PNG, then `media-worker/app/aml_neon_brush_preview.py` pre-resizes it to 520×173 before rendering 720-square test MP4s. The 1.86× upscaling and preview CRF22 cannot guarantee sharp text. The five-pixel GaussianBlur used for the shadow is intentional background separation, **not authorization to blur the logo pixels**. These test assets are not production-grade and must NEVER be promoted or referenced as the image source for actual Shorts.

**Binding production treatment:** use the exact original owner-uploaded transparent 2172×724 source PNG (SHA256 `c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658`) or a provenance-checked high-resolution faithful derivative, staged to the actual Windows media worker; perform a single high-quality Lanczos downscale to roughly 520–600 px wide on the final 1080-square video (no low-res first pass/upscale); preserve native 3:1 aspect ratio and transparent edges. The mark sits bottom-center with dark contrast shadow behind it. Appears at 5 seconds, remains visible through 9 seconds (4-second window), with brief offset/glitch RGB separation/flicker confined to entry (~first .3s) and exit (~last .3s); the middle ~3.4 seconds must stay steady, readable, sharp, and free of full-logo Gaussian blur. Do not alter already finished Shorts. For a Short less than 9s, a separate editorial/brand timing decision is needed; never crop/end after the video runs out.

**Critical readiness qualification:** `channelBrand` on actual creative renders still uses legacy upper-right ASS `◆ AML` branding from `media-worker/app/recap_branding.py`, NOT the new Neon Brush glitch image. Choosing the glitch effect is an **editorial selection**, not proof it is production-integrated. Before using on a real Short, wire a named production style, verify the original/high-resolution logo is actually mounted on Windows, enforce a minimum asset resolution so low-res preview assets fail closed, render one new immutable 1080-square pilot locally, inspect decoded static frames at high contrast and low contrast, and require owner review before replacing the legacy brand preset. The older four previews #6376/#6377 remain immutable, not publish-ready evidence.

# Anime Moment Lab — Neon Brush watermark, four-second animation previews
Date: 2026-10-22

## Owner's current instruction
Owner uploaded **Anime Moment Lab Neon Brush Logo watermark** (actual transparent RGBA, 2172×724, SHA256 `c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658`) and selected it to supersede the earlier circular emblem **for the new test**, requesting all four existing animation variants rerendered with a four-second watermark display. Preserve original colors/shape; no crop to a square and no distortion. Start appears at **5.0 seconds** and is fully hidden by **9.0 seconds** inside a 10.0-second preview. Keep four effects: 01 Soft Fade+Scale, 02 Slide+Fade, 03 Electric Pop, 04 Glitch Shift. Bottom center; review-only; no existing Highlights/Recaps/Memes altered or publishing.

## Mandatory history-first findings
- Active GitHub branch `feature/engagement-bait-cross-episode-render`; most recent verified initial HEAD `6aca362b2f4f60099f9bb6304a8ce8bb0886562d`. Default branch is stale. Read active repo `AGENTS.md`, operational safety, existing `media-worker/app/aml_watermark_preview.py`, original run ledger `docs/short-production-runs/2026-10-22-anime-moment-lab-watermark-animation-preview-review.md`, successful terminal local render #6357 and deployed SHA `098ebbabd9edd545b50896f6a8f5190218af3e0d`.
- Existing old test renderer `media.aml-watermark-previews.render` is locked to SHA-pinned circular emblem, 5–7s and immutable files in `generated/videos/aml-watermark-previews`. **Do not overwrite or repurpose** it. New style needs a new immutable output folder/manifest, wide asset and four-second overlay.
- The user specifically wants files playable from Windows File Explorer as in prior successful #6357. Creation in ChatGPT container is not by itself Windows local-media completion.

## Current actual output — ChatGPT preview fallback produced
Four independent Windows-compatible H264 640×640/24fps/10.000s MP4s were physically rendered with the uploaded wide original PNG in the conversation container and probed using FFprobe, files under `/mnt/data/aml_neon_brush_4s_previews`. A ZIP with the MP4s is `/mnt/data/Anime_Moment_Lab_Neon_Brush_Four_Animations_4s.zip` for optional direct File Explorer extraction. Local demo is **not yet equivalent to Windows-host delivery**. Actual SHA256:
- 01 soft fade+scale `ecace5236545bf0c46c68e922eac615f51d4fc60722967d764c7140588045874`
- 02 slide+fade `1a9f8a4dbef8a92fe067d9641f4f4a7ab18cb145bc01c56390a030780b7ddd85`
- 03 energy pop `78eba0935b2dc03457887646902a3896054e6a5fa9460c3756755360b30446d1`
- 04 glitch shift `07037e6343a948a88aa84fe15ddbbcd72beded6d1c12f4822ea5491afbcd8594`
No claim of media-worker Windows delivery, host SHA or production approval until actual control endpoint HTTP200 and independent manifest readback.

## Local implementation direction
Reuse the successful no-args constrained local render endpoint/control pattern, stage an immutable SHA-pinned preview derivative of the owner-supplied wide PNG, create a new scoped `media.aml-neon-brush-previews.render` route to render under `generated/videos/aml-watermark-neon-brush-4s/` without altering old circular assets/previews, test 5–9-second timing/visible frames and all outputs, guarded deploy and terminal control. Record real receipts here when available. Do not ask owner to repeat asset or claim GPU required.

## Container preview validation and delivery — terminal

The four actual chat-runtime MP4s have ffprobe readback **10.000s, H264, 640×640**, and decoded rendered frame samples at 4.80s, 5.50s, 7.00s, 8.50s, 9.25s. Mean absolute RGB difference in the watermark region against 4.80s background for the four respective effects was:
- Fade: [0, 24.10, 24.13, 24.13, 0.37]
- Slide: [0, 24.13, 24.16, 24.16, 0.52]
- Electric: [0, 24.35, 24.35, 24.35, 0.63]
- Glitch: [0, 24.59, 24.58, 24.58, 0.56]

The after-9.0 deltas are only normal H264/background animation noise, confirming all four new logos are absent by 9.25s. The actual new brush lettering is fully legible, retains its original 3:1 aspect ratio and three-color neon treatment, and sits bottom center. Four MP4 files and `manifest.json` were packaged in `/mnt/data/Anime_Moment_Lab_Neon_Brush_Four_Animations_4s.zip` (456,987 bytes) for direct File Explorer extraction.

**Delivery distinction is intentional and important:** File creation/FFprobe frame QA completed in ChatGPT container, but no Windows-host control issue was dispatched for these *new* Neon Brush assets, and no new logo asset was transferred to the Windows media-worker bind mount in this turn. Do not reuse old circular logo #6357 as evidence these Neon Brush files are already on the user's D: drive.

## 2026-10-22 owner Windows-only delivery mandate — implementation status

Owner explicitly corrected prior mistake: **“always generate these in windows media worker, i cant access your temp memory.”** This is a permanent delivery requirement, **not merely a preference**. The new Neon Brush four-effect previews are not finished until their physical Windows-host `generated` files exist and have successful local-media terminal receipts. The old ChatGPT ZIP remains a private demo but cannot count as delivery.

Mandatory historical preflight rechecked latest feature branch/commit and the successful Windows circular-emblem render #6357, active `AGENTS.md`, global and operations rules, worker and control app. The current branch received:
- Owner mandate added to root `AGENTS.md` commit `193728bd3b914c926176ca5f1a51f6aa33fbf125`.
- New immutable SHA-pinned **owner-source-derived preview bitmap** `media-worker/app/assets/anime_moment_lab_neon_brush_preview.png` (280×93 paletted RGBA-derived, SHA256 `8b6a7d41175fc33014a5734d7b6b9887403232b93a4a07509bed606a8515244c`, Git blob `5e7de2e7ae16fb38aae6301fee30c78bdc0f0ce7`). This is a downsampled review asset, **not the original 2172×724 source**; the original SHA is preserved above.
- New `media-worker/app/aml_neon_brush_preview.py` renders four independent 720×720 H264 10s effects, 5.0–9.0 second overlay window, in new unique `generated/videos/aml-watermark-neon-brush-4s` (old circular previews remain immutable). Source helper copied from last known successful local renderer with wide 3:1 image handling, 4-second frame tracks, SHA manifest and safe no-overwrite behavior.
- New safety endpoint `media-worker/app/main.py::POST /api/v1/media/aml-neon-brush-previews/render`, allowlisted no-args action `control-agent/app.py::media.aml-neon-brush-previews.render`. Regression `media-worker/app/test_aml_neon_brush_preview.py`, control test, local updater tests and platform capability contract updated.
- Windows preflight command `control-agent.listener-status` submitted as [#6366](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6366). **NOT YET DEPLOYED / NOT YET RENDERED ON WINDOWS** as of this write. Next require live listener, guarded update SHA and test gates, then actual render + independent hash confirmation. No YouTube, source audio/captions or existing MP4s modified.

## ✅ WINDOWS MEDIA WORKER TERMINAL RENDER — ACTUAL COMPLETED

- Guarded local updater controls [#6368](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6368) and [#6374](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6374) confirm the actual Windows production stack deployed at **`fa273ea7ff58cb5564633c8bcd2da405801077d7`**, after 185 Spring tests PASS, media-worker including new Neon Brush animation regressions PASS, bridge and stickman gates PASS. API/media/control containers were healthy.
- **Actual Windows local worker** no-args action [#6376](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6376) returned **HTTP200 / COMPLETED, reusedExisting=false**. This physically rendered the files in the Windows-bound `generated/videos/aml-watermark-neon-brush-4s` folder; this is not ChatGPT `/mnt/data`.
- Exact source visual derivative SHA256 `8b6a7d41175fc33014a5734d7b6b9887403232b93a4a07509bed606a8515244c`; metadata `720×720`, `24fps`, `10.0s` MP4 H264 for each, watermark 5.0–9.0 seconds with intro/outro. Unique new assets are separate from the old circular-logo examples and don't modify finished Highlights/Recaps/Memes.
  
| Windows MP4 name | Size | SHA256 (worker actual bytes) |
|---|---:|---|
| `01-neon-brush-soft-fade-scale-10s.mp4` | 85,136 | `2723dd7728c781dbd0af9706f24bfa0d7166dabf911a9f9e5b79dd011b40053a` |
| `02-neon-brush-slide-fade-10s.mp4` | 97,687 | `02f68c34b7b5391f50b039501b46b5a748e549a992a9a7e37ddc5e07b3ba8510` |
| `03-neon-brush-energy-pop-10s.mp4` | 135,894 | `2526739711db5c1e61ff85b0520cdb7581db183fa167b627424fcf3658c532a4` |
| `04-neon-brush-glitch-shift-10s.mp4` | 102,366 | `69c180a2ab8c2c6470502a50a7a27060afee01c6dccb6ad9483769b4d2187e32` |

A no-reencode independent idempotent disk hash readback was submitted separately under [#6377](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6377). Do not claim readback verified until terminal. The initial render itself performs FFprobe and on-disk hashes and completed successfully. Permanent absolute Windows-only video-output rule is in root `AGENTS.md` and `docs/PLATFORM_CAPABILITIES.md`; do not regress to presenting ephemeral ChatGPT artifact links as delivered local files. Source asset is a 280×93 *preview derivative* of user's original 2172×724 approved transparent PNG; production Shorts should retain highest-quality original asset if one is staged and verified at full size.

## Independent Windows host disk SHA readback — PASS

[Control #6377](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6377) returned a **new HTTP200** with `status=COMPLETED` and **`reusedExisting=true`**, proving all four previously written Windows MP4 files exist and match the saved per-file SHA256 values of #6376; none was re-rendered or replaced. All four durations remain 10 seconds, 720×720, 24 FPS, watermark 5.0–9.0 seconds. **WINDOWS_HOST_DELIVERED_AND_HASH_VERIFIED: COMPLETE.** All original Shorts and previous emblem previews unchanged; no YouTube mutation. Any future chat requesting playable videos must use the same host-first workflow rather than ChatGPT's temporary file container.
