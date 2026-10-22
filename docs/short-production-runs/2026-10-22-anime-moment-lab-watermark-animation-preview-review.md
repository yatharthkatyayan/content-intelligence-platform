# Anime Moment Lab — circular emblem watermark animation previews (2026-10-22)

## Owner instructions (this chat)
- Owner selected the previously generated **circular Anime Moment Lab emblem**: white angular “A”, blue-lit thin circular ring, three-line ANIME / MOMENT / LAB type and right-side electric-blue glint. The owner's attached approved image is a transparent RGBA asset in the chat runtime `/mnt/data/anime_moment_lab_emblem.png` (1254×1254); this path is **not a durable Windows-host/media-worker or GitHub file** and must not be assumed present on the production machine.
- Use the same general **bottom-center, black-shadow/legible** watermark concept as the approved PotentialMan Editz badge, but this new brand belongs to **Anime Moment Lab**, not the PotentialMan Editz meme channel.
- It should **begin appearing at 5.0 seconds and be completely hidden after about 1–2 seconds**, with clear animations on both entrance and exit. Review previews before choosing an effect. Do not alter finished videos.
- Latest owner-approved AMV V2 captions and picture remain governed separately by `docs/short-production-runs/2026-10-22-amv-v2-uploaded-r6-style-approval-and-preset-lock.md`. This watermark evaluation does not supersede the AMV V2 approved r6 font/AMV V1 picture.

## History-first preflight and precedent
- Active production branch checked: `feature/engagement-bait-cross-episode-render`, GitHub branch HEAD at preflight `a03bf08509d989163162d1c10db871e626373313`; default `main` is stale. Checked root `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, `docs/PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md`, `docs/HISTORY_FIRST_AND_AUDIO_CAPTION_COMPLETION_CONTRACT.md`, and prior PotentialMan archive/renderer evidence.
- Historical accepted PotentialMan Editz meme R7 display uses a **300×100 bottom-center PNG** on native 1080×1080 square with clear black-shadow separation; details and actual host pass receipts in `docs/short-production-runs/2026-10-21-potentialman-meme-batch-10-ledger.md` (10 render controls #5808–#5817, metadata/frame inspections #5818–#5837) and subsequent Batch One flat release evidence #5953 / readback #5954. Proven safe approach is a watermark image overlay, preserving original source footage and avoiding re-render of finished files until expressly asked.
- Difference: AML watermark is circular, needs a **transient delayed appearance** (not PotentialMan's constant badge). Separate preview renders are deliberately local, synthetic-background and low-cost rather than invoking production video worker or consuming episode sources.

## Four delivered review-only animations

All four are real MP4s in this chat's container under `/mnt/data/aml_watermark_animation_previews/`. They are **not** stored on the Windows media worker or in the repo. Each uses the approved emblem at bottom center, ~170px diameter on a 640×640 demonstration canvas (nominal ~287px on 1080 square), black-safe contrast from transparent design, opening at 5.0s, ending by 7.0s, with the same abstract moving background. Exactly 10.000 seconds, 24fps, 640×640 H.264, no audio.

| Preview | Effect | SHA-256 of actual MP4 |
|---|---|---|
| `01-soft-fade-scale-10s.mp4` | Fade + small zoom on entry; fade/scale on exit | `a71df38a604e3ced660406afdce05b9ae50ef72cbc691a1f43b2abc577b7f9dd` |
| `02-slide-fade-10s.mp4` | Slide up+fade, ease into place; slide down+fade | `db329ff29e8b471f03f737e5494e61739b377c7a5c1c19e90714e05d0d063067` |
| `03-energy-pop-10s.mp4` | Blue ring/glint and zoom pop; ring-light exit | `cd5d469c4b4f26357d5e72508879f3a58b0472a767cd4e16a637082771448290` |
| `04-glitch-shift-10s.mp4` | Brief blue/magenta digital separation/flicker at entry/exit | `e41d0e388d5fbd51e4e58e77322367644727076485df40a5c566809c7ac22152` |

Actual metadata was read with ffprobe. Independent frame sampling of bright pixels in the watermark region at video times **4.8 / 5.5 / 6.5 / 7.25 seconds** yielded, respectively, `0 / >2100 / >2100 / 0` for every variant: emblem absent, present, present, absent. The previews were physically generated with local PIL + FFmpeg, not scripted-only or simulated previews.

## Status / future production decision
- **REVIEW_ONLY; animation selection is not yet made by the owner.** Do not declare any effect the production default, upload to YouTube, edit the approved existing Shorts, or change the separately approved AMV V2 style from this preview work.
- When owner chooses a variant, preserve its 5s trigger and 1–2s total visible window, re-render as a reusable transparent timed overlay for approved future AML Highlights/Recaps/AMV Shorts, measure actual 1080-square visual placement and logo legibility on challenging footage, validate entry/exit in real decoded frames, then save the source watermark to a durable asset path with provenance. Keep PotentialMan Editz's distinct branding and earlier videos unchanged.

## 2026-10-22 user playback correction — Windows File Explorer review package

Owner explicitly reported that the previous chat-embedded animation previews were not watchable and requested all four **real 10-second clips playable from Windows File Explorer**, without changing existing Shorts. Rechecked actual local-chat-container MP4 bytes and FFprobe: each 10.000s, 640x640, 24fps H.264 yuv420p. All four **decoded to completion** with FFmpeg `-xerror`; per-clip SHA256 remains identical to the four values above. Created ZIP `/mnt/data/Anime_Moment_Lab_Watermark_Animation_Previews.zip` (1,531,974 bytes; SHA256 `ab3b4b428b3e5cd0f3a2f0a7e71db9a7523d557d46da56cbcfe68a32fe0f72fe`) containing the four actual MP4s, the approved source watermark PNG, preview comparison JPG, SHA256 manifest, and Windows extraction instructions.

**Important transport distinction:** These video files and the ZIP are physically present in the ChatGPT artifact runtime, but **were not written into the owner's Windows D: File Explorer/production `generated` tree**. No existing allowlisted control-agent action reliably transfers these chat-container binary snapshots to the host; the control-agent is a scoped API/issue bridge, not a general remote-shell/file transfer. The honest immediate workflow is download the ZIP through the chat artifact link and use File Explorer **Extract All**; thereafter four MP4s are fully playable locally. Do not imply a GitHub documentation commit or artifact link placed files onto Windows automatically. The user's explicit local-file-access feedback is preserved for future tooling/support.

No endpoint changes, media-worker mutations, local paid resources, source reprocessing, GitHub control render issues, existing Shorts updates, or YouTube writes were necessary.
