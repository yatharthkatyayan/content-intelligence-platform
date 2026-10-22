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
