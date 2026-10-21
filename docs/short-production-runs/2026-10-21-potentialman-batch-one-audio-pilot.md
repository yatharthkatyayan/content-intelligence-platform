# PotentialMan Editz — Batch One local audio / TikTok soundtrack pilot (2026-10-21)

**Owner instruction:** Inspect `generated/audio/meme/` on the Windows host, choose one supplied soundtrack and apply it to **one** of the ten owner-approved Batch One Shorts as a distinct review-only MP4, preserving the entire original approved Batch One collection. Show the result and let the owner judge the mix. Investigate actual anime-meme TikTok audio trends, identify tracks and usage permissions, but do not copy community creator videos or unlicensed TikTok audio automatically.

## Binding baseline
- GitHub source of truth: `feature/engagement-bait-cross-episode-render` head `c45823689b142b49c40cba96a4761d17c7f129da` at preflight; `main` is stale.
- History-first: the 10 final hash-verified silent 1080-square H.264 Batch One owner-approved releases are under `generated/memes/Batch One/{Meme Type}/`; see `2026-10-21-potentialman-batch-one-release-index.json`, final QA ledger, immutable source hash receipts #5861–#5870; controlled archive SHA `4dde9db3ca46b19ce78a88a3612f492ddd45466a`. The original Mahoraga pilot r7 remains outside Batch One.
- Existing `media.render-meme-repo-file` deliberately produces **silent** original masters so audio can later be added in YouTube Shorts; do not change or broaden that invariant for Batch One.
- Render code, control action, audio inputs and retrospective runs must be inspected before adding new worker functionality. Audio inspection and test muxing must be opt-in, narrow, no render/source reprocessing, and no update to archived selected version.
- Requested `generated/audio/meme/` is on the Windows host-mounted worker `MEDIA_ROOT`, not the GitHub checkout or the `/app/local-media` root. Never pretend a file was found without an actual host listing.

## Implementation direction (pending measured host evidence)
1. Add a read-only `media.meme-audio-list` worker route and allowlisted GitHub control action for **only** `generated/audio/meme`, returning file name, bytes, SHA256, FFprobe format, duration, stream and safety checks. No user-supplied absolute/local arbitrary paths.
2. After confirmed audio list, select a strong audio-match from the ten pinned Batch One outputs. Preserve video bytes via FFmpeg stream copy; encode the selected local soundtrack to AAC, trim/fade to video duration, guard final loudness/peaks, and write a distinct review-only file under `generated/videos/` with no overwrite. Record exact audio and video hash provenance in a new local preview sidecar. This output is **NOT** promoted into `generated/memes/Batch One/`, nor uploaded/scheduled, unless the owner approves it.
3. Validate preview metadata (`1080x1080`, H.264 video, AAC present, same duration/picture/no unintended cuts), audio loudness, and sampled opening/payoff frames through existing host QA controls.
4. Treat locally present sound as **unknown licensing** until provenance or license is confirmed. A local MP3 is not evidence of YouTube usage rights. Any unauthorized track is review-only, not publish-ready.
5. TikTok-specific: discover current usage from actual accessible creator/video/sound pages or TikTok Creative Center, with date/time and region where available; do not claim live rankings if behind login/robots. Use such tracks on YouTube only when obtained through YouTube Shorts `Add sound` with eligibility checked, or independently licensed cross-platform. TikTok platform licensing is not automatically portable to YouTube.

**Status at initial commit:** exact host folder contents unknown; no soundtrack selected, preview generated or YouTube edit. Continue past this checkpoint to actual inspect and render rather than stopping for a generic audio blocker.

## TikTok anime meme audio references (verified external article/video provenance)

**Scope:** historical actual identified TikTok video/sound evidence, *not* authoritative live Oct 2026 top sound charts. Direct TikTok browsing may be blocked by login/robots; all sound rankings/availability must be rechecked before use. These are discovery candidates; none is authorized to rip/embed on YouTube.

| Meme sound or format | Evidence | Observed date | Use case |
|---|---|---|---|
| **HIT THE JACKPOT! (Hakari Dance)** — GameboyJones | Know Your Meme historical trend https://knowyourmeme.com/memes/i-just-hit-the-jackpot ; creator @gameboyjones original TikTok February 23/28 2026, meme variations @icarusthegk March 2026 | Mar 2026 | Sudden victory, improbable lucky comeback; does **not** magically fit every Gojo/Toji meme |
| **One Call** (sped-up) — Rich Amiri | Know Your Meme https://knowyourmeme.com/memes/pay-attention-edits-sensai-how-did-you-kill-the-sorcerer-killer ; Nov 30 2023 @ayoryuo, Gojo/Sukuna source and “Pay Attention” meme format | 2023–2024 | Narrated boast/reveal or stare beat (legacy), not proven fresh 2026 |
| **original sound – BN3AUDIOS** Megumi/Mahoraga inconvenience | Know Your Meme https://knowyourmeme.com/memes/with-this-treasure-i-summon ; @syrupthegoat TikTok Oct 13 2023, original sound attributed BN3AUDIOS | 2023 | Recognizable summon escalation for Minor Inconvenience; original uploader's sound may contain protected dialogue/music |
| **Anime-character hometown edits** using TikTok creator sounds | Know Your Meme Sep 2026 explainer https://trending.knowyourmeme.com/editorials/guides/what-is-the-how-i-feel-in-my-hometown-trend-why-tiktok-users-are-pairing-anime-characters-with-their-hometowns-explained ; @crux_x5 Geto and @jiminiemochioppa JJK variant | Sep 2026 | Story-caption format, not strong action beat; exact creator “original sound” not independently cleared |

Other 2026 anime edit track mentions from secondary reporting (weak direct-video trace) include `MONTAGEM ROOMLOST (Slowed)`, `INFERNO`, and `MONTAGEM ALQUIMIA (Slowed)`, see https://genz.ai/trends/anime/drops/how-naruto-feelings-and-jujutsu-edits-define-2026-anime-trends/ and https://genz.ai/trends/anime/drops/how-the-anime-face-trend-and-salesman-funk-sound-are-taking-over-tiktok/ . **Do not label these verified current TikTok chart rankings.**

### Practical rights rules
- YouTube rights-holder guidance https://support.google.com/youtube/answer/13053317 : adding copyright-protected songs outside YouTube Shorts creation tools is eligible for regular Content ID claims, unlike in-product Shorts sound selections.
- YouTube royalty-free Audio Library https://support.google.com/youtube/answer/3376882 : available safe embed candidates; confirm specific track/attribution.
- TikTok Commercial Music Library https://ads.tiktok.com/resources/help/article/commercial-music-library?lang=en : pre-cleared for **TikTok** commercial use, not a cross-platform grant to import track into YouTube.
- For any future TikTok-inspired edit: catalog the actual creator/video URL + credited audio, confirm publisher/song metadata, find the **same** eligible sound in YouTube Shorts “Add sound” (or license independently), and log sound start/drop timestamp; if unavailable, keep a royalty-free alternative and don’t bake pirated audio.
