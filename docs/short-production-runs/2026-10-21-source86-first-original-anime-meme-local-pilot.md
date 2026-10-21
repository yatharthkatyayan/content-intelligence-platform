# First original moving anime meme — Gojo rescues Utahime / 1-star review

**Date:** 2026-10-21. **Owner request:** create one NEW joke, **not** either uploaded Gojo 五条 example, with actual local-host moving footage, small on-video caption, square native 1080×1080 and global PREMIUM_SDR_BOLD. Do not generate static meme posters, reuse the uploaded competitor's burn-in footage/audio, or imply a ChatGPT sandbox output satisfies Windows local access.

## Proven existing source and history

- Checked branch list and source timestamps: active `feature/engagement-bait-cross-episode-render` (main stale); reviewed root `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, new [owner-locked meme isolation rule](../ANIME_MEME_SHORTS_SEPARATE_CHANNEL_EXPERIMENT_2026-10-21.md), 2026-10-20 actual AMV Black Flash video precedent, platform local action catalog, local renderer source, prior [source86 approved four-part collection](2026-10-18-source86-jjk-s02e01-recap-production-run.md), [source86 Highlights discovery](2026-10-18-source86-jjk-s02e01-independent-highlights-discovery-v1.md), actual source87 local render receipts #5513–#5517 and local control updater precedent #5505–#5512.
- Reuse cached Windows original `[Yameii] Jujutsu Kaisen - S02E01 [English Dub] [CR WEB-DL 1080p] [102AE8C4].mkv`, sourceContentId86 fingerprint `beff7bc3ad083e6b8d235351d93707010e0be344e8a8d88eeecba11c19bd5962`. **No transcription, preprocessing, proxy recomputation or ASR**. Original English-dub transcript P03 status is not being represented as verified, because no dialogue captions/ASR are used.
- Live Windows agent status [#5637](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5637) `LISTENING` HTTP200; source actual frame visual-context controls [#5638](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5638) and [#5639](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5639) HTTP200, using actual video shot contexts, not guesses.
- **Rejected** 638–663 second first candidate: scene included Japanese credits, dark indistinct vine background and JJK season title card; user explicitly prohibits unrelated intro/title scenes. **Accepted** 741.366–746.580 seconds Gojo looking at screaming Utahime (true two-character context) + 757.049–759.092 seconds Utahime full-body expressive finger-point reaction, with face on-screen. These are genuine anime moving scenes, no pre-captioned source meme reused.

## Story / first experimental joke

**Small persistent on-screen 2-line text:**
1. `POV: You save someone's life`
2. `and still get a 1-star review`

Humor mechanism: Gojo rescues Utahime and she reacts angrily rather than gratefully. This is a creator-authored humorous fan interpretation, *not* a literal canonical rating or direct dub quotation.

**Source edit:** first Gojo+Utahime `741.800–745.700` (~3.9s; square crop `focusX=0.4` keeps both), second Utahime pointed angry reaction `757.100–759.020` (~1.92s; `focusX=0.5`), total **5.82s**. No excessive cuts, no long shots, no opener/logo, no copied rival video; footage is moving in both portions. The humor is in text and expression, not fast AMV montage. Use smaller top-centered white caption with dark outline to preserve the visual expressions; always check actual decoded output before passing P06.

**Exact immutable first-review manifest:** [P05 JSON](2026-10-21-source86-gojo-utahime-meme-pilot-p05-r1.json). Output `generated/videos/meme-jjk-s02e01-gojo-utahime-one-star-review-square-bold-r1.mp4` on Windows user Content Platform generated bind mount. Independent new experimental channel, unbranded; no Anime Moment Labs identity and no YouTube write.

## Engineering

Prior `media.render-repo-file` scene types don't provide **source-muted moving video + persistent unspoken text**: `PLAY_SOURCE` cannot have creator captions, `NARRATION_OVER_SOURCE` generates VO/TTS. Do NOT abuse either to fake the result. New isolated `media-worker/app/meme_short_renderer.py` uses authoritative local-media resolution, existing exact global BOLD grade filter, FFmpeg native 1080 square full-frame crop/CAS018, ASS overlay with modest DejaVu Sans 46 text starting at t=0, plus existing local **original procedural** `generate_roast_bed_v2` music generator, no source dubbed dialogue, no transcription. Terminal renderer response includes local path and review-only status. No third-party sample MP4/music imported. Uses unique basename and rejects overwrite. API registered additively in `media-worker/app/main.py` as `POST /api/v1/media/render-meme-short`. GitHub issue command `media.render-meme-repo-file` allowlisted in `control-agent/app.py` using same existing strict GitHub JSON loader. Dedicated tests `media-worker/app/test_meme_short_renderer.py` and `control-agent/test_meme_control.py`.

## Current phase and honest exit gates

**As of initial commit:** source review DONE; P05 manifest and isolated renderer/code/tests **staged in active branch**; **NOT YET** independently verified deployed, rendered or accepted. Next steps: preflight `control-agent.update-status`, request guarded local updater ONLY with idle authorized host; require passing test/deploy SHA; then one `media.render-meme-repo-file` control issue with unique idempotencyKey to render to Windows `generated/videos/`. Verify terminal HTTP200+matching path and true MP4 with read-only `review.metadata`, `review.frames`, `review.loudness`, `review.audio-packet-timing`; if visual flaws remain, create a new revision rather than overwrite. Do not publish, assume rights cleared or copy reference meme audio.

**Improvement recommendation:** don't copy internet memes frame-for-frame. Start with short unique jokes based on *already cached, genuinely expressive source dialogue/facial reactions*, keep captions small and visible and use original/licensed music. A new channel isolates analytics, **not copyright/YPP reuse penalties**. The following artifacts remain solely an unpublished prototype until actual owner review.
