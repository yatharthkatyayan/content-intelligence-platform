# Source119 Ryu — TRUE native square requirement from user's attached reference, 2026-10-13

## What user asked, and previous implementation mistake

Current user: **“isn't that video still 9X16? look at the attached videos and see the difference and what i mean. also no need to send watch link, i am in front of laptop now.”** This corrects the immediately prior ChatGPT square experiment. User specifically wants **THE OUTPUT FILE ITSELF** to be square, *not* a vertically formatted Short that depicts a square viewport inside blurred upper/lower bars. This is an explicit binding correction, not a new open ambiguity or reason to request a decision. **Do not send a Telegram watch URL for this iteration**; the user has local laptop access, and remote R2/Telegram upload is unnecessary.

## Actual uploaded video direct FFprobe and frame inspection

- Exact user-provided attachment: `vidssave.com Domain Expansion - Infinite Void 🙌 720P.mp4`. Available in THIS chat at `/mnt/data/vidssave.com Domain Expansion - Infinite Void 🙌 720P.mp4`; DO NOT assume this path exists inside their Windows/local Docker host.
- **Native frame width 720 / height 720, display aspect 1:1, SAR 1:1; duration 177.333333s, frame rate 30fps, H.264 video and AAC audio, file ~14,921,438 bytes**. These properties were verified using FFprobe, not inferred from how a mobile player crops it. The reference is a genuine square OUTPUT file.
- Inspected actual moving-video reference stills at **2,16,38,62,95,127,160,174 seconds**. Gojo, crowd, curse, wide subway, and power/face angles use **every pixel of the true 720×720 square**, **NO blurred/padded top/bottom 9:16 background canvas**. Subtitle/text occupies the same square frame, sometimes centered across the shot. There is no identical artificial 420px top and bottom margin. Wider shots require intentional square cropping/focal-subject framing; do NOT assume all 16:9 source pixels can fit inside 1:1 without letterboxing.
- Actual reference contact sheet exists in this ChatGPT analysis environment at `/mnt/data/reference_review/reference_contact_sheet.jpg` (NOT a local worker artifact). Visuals checked directly, not unrelated web images.
- Original source119 uploaded analysis proxy also directly probed: 854×480, 24000/1001, 1710.0585s, distinct from final source 1080p MKV. Sampled first Ryu action 1289, Ryu 1335, moving battle 1366, dessert 1418 and Ryu smile 1490 as genuine square center-cropped stills. Samples at `/mnt/data/reference_review/ryu_native_square_mock_*.jpg` are visual crop examples **from low-res proxy**, not final-render quality or a validated 1080×1080 MP4.

## Existing Ryu videos: distinguish outputs and never mislabel

| Variant | Actual file pixel size | Treatment | Status |
|---|---|---|---|
| A, first engagement-successful internal Short `source119-ryu-dessert-native-anime-internal-vertical-preview-v1.mp4` | **1080×1920 (9:16)** | mixed FIT_BLUR wides and final portrait | rendered, reviewed; not publishable |
| B, wrongly described as user's square goal `source119-ryu-dessert-consistent-square-window-9x16-review-v2b.mp4` | **1080×1920 (9:16)** | 1080×1080 central square surrounded by BLURRED 420px vertical padding top+bottom | rendered, reviewed, **does NOT satisfy the user's request** |
| C, now actually requested | **1080×1080 output** | moving anime fills ENTIRE output square from (0,0) to (1080,1080); **no 1080×1920 parent canvas and no blurred vertical bar padding** | **NOT RENDERED YET**, implement/execute exact native square export |

Native C should reuse B's already encoded exact centered **1080×1080** square scene imagery by **extracting the frame center** (crop x=0,y=420,w=1080,h=1080) into its own new 1080×1080 MP4. This is a **deterministic square-output export**, not an expensive re-render of the 1710-second anime. B and C have exactly the same on-screen anime pixels *inside* their central 1080x1080, but different output aspect/phone player presentation. **Hold current 8 Ryu scenes, runtime123.811s, source original 1.0× English dub, frame-rate24000/1001, already-burned source subtitles and story/quality policy** unchanged for this isolated A/B/C geometry experiment. Audio stream should be stream-copied (`-c:a copy`) and output video encoded H264 yuv420p/BT.709 with faststart, SHA/metadata/audio sync checked; verify no unexpected vertical bands and source faces, edge attacks, caption safe area all visible. No native1:1 output should be called completed until actual media output and independent metadata shows **width=height=1080**.

Local deterministic FFmpeg transformation specification (from already completed B local artifact, not from uploaded 854×480 proxy):
```bash
ffmpeg -hide_banner -i "generated/videos/source119-ryu-dessert-consistent-square-window-9x16-review-v2b.mp4" -map 0:v:0 -map 0:a:0 -vf "crop=1080:1080:0:420,setsar=1" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "generated/videos/source119-ryu-dessert-native-square-1080x1080-review-v1.mp4"
```
The command above is an **execution specification**, **NOT a claim it ran on their laptop**. The assistant must use/extend an authorized local worker export tool or have positively verified local output before claiming delivery. Do not use ChatGPT sandbox links as a substitute for working local worker generated/videos files. Do not claim that cropping/format changes alone are copyright-safe.

## Originality and QA (no change)

User explicitly approved engagement-level action/story, while calling out discontinuous camera/portrait layout and too little original transformation for release. Keep intro energy clash, Ryu hunger and actual dessert/“I'm full now” payoff; decide original commentary/reaction and editorial structure that make this a genuinely new expressive work rather than simply repackaging anime. Rights clearance/YouTube Content ID risk is independent from output ratio and cannot be guaranteed away. P04 complete original perspective, P05 actor-word clocks/creator-caption timing, P06 final editorial/technical/legal release QA, and manual YouTube publishing remain OPEN; C output is **internal review only**.

## Documented visual verification

The actual reference at t2 shows curse/crowd filling square; t16 includes Gojo full-body subway with subjects near sides, t62 full-frame Gojo eye/profile close-up, t127 shows wide ceiling/falling crowds within square crop, t174 a hand-sign close-up. In the proxy Ryu samples, the centered square crop preserves the impact t1289, Ryu figure t1335, mid-battle t1366, dessert table t1418 and Ryu smile t1490; this suggests native square can work but requires real output frame QA for other fast wide shots.

## Control and communications

Root `AGENTS.md` and active run must point to this correction so future agents **DO NOT** repeat the 9:16 square-window error. No Telegram watch link wanted now. Separate INFO milestone about a successful *native square export* only if user has not opted out of all Telegram notifications; user opted out of watch links, not routine progress notices. Never claim an actual output or Telegram delivery without independent readback.
