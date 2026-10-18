# Film01 premium SVG motion POC — local delivery checkpoint

**2026-10-19 user instruction:** Continue the 4-second 1080x1920 24fps silent proof, but do not continue the full film until the user can watch the preview on their Windows computer. Preserve the art quality gate and on-host delivery requirement.

## Verified source / limitations

- Source: unmerged PR #5069, branch `feature/stickman-film01-premium-svg-motion-poc-v1-20261019`, 14 commits ahead of `feature/engagement-bait-cross-episode-render` and no behind commits at inspection.
- Read: AGENTS, director quality contract, platform capabilities, existing mirror benchmark, and GitHub issue control-agent operations.
- Native SVG: `stickman-renderer/films/mirror-took-my-life/premium-puppet-v1.mjs`; existing fixed Node premium preview/render-frames routes. PR does NOT yet include a premium 4-second media-worker MP4 encoder or local control action.
- Historical sandbox-only H.264 SHA256 `940f9e7b0b37702a523c04f8bdd788cb3121d3a451a1945a01309eb65f99098e` is NOT proof of a Windows artifact. Prior 8s acting benchmark is a different, less detailed film.

## Required Windows delivery gate

1. Implement fixed premium media-worker FFmpeg encoding and an allowlisted GitHub issue control action, without unrelated anime changes.
2. Check updater listener, perform guarded deployment if available, issue fixed render; target immutable Windows host `generated/videos/stickman-film01-premium-mirror-motion-v1.mp4`.
3. Verify actual on-host MP4 by independent `review.metadata` and `review.frames` control issues; return exact Windows file location for user playback before extending film.
4. If listener is stopped, control unavailable, or render fails, explicitly report blocker. Never claim sandbox output is Windows delivery, never overwrite existing production files, and never use paid GPU or YouTube writes.

**Current verified gate:** Local premium MP4 delivery NOT YET PROVEN; full two-minute film NOT RENDERED.

## 2026-10-19 Windows execution receipts (work in progress)

- GitHub PR #5069 merged into active updater ref `feature/engagement-bait-cross-episode-render` as commit `2355da12211726bd3138cdf35c84841c62f58a0b`. Internal **four-second POC only**; the art/pacing/story/full-film premium approval gate remains open.
- GitHub control issue #5070 confirmed existing Windows updater listener **LISTENING**, pid 3928 at the observed heartbeat; #5071 confirmed prior deploy SHA `323ba029ad98cf127b335ba0cb12e83ed6ded578`, updater ref is `feature/engagement-bait-cross-episode-render`.
- Control issue #5072 accepted bounded `control-agent.update` action with HTTP202 `UPDATE_REQUESTED`; this is not deployment success. Status issue #5073 showed updater log advancing to `building control-agent candidate 2355da122117` after fetching origin. Next MUST validate final updater result, issue new on-host render control, then independent review metadata/frames. This paragraph is a historic intermediate checkpoint until later evidence supersedes it.

## 2026-10-19 Windows POC run — INDEPENDENTLY VERIFIED

- The user requested **to watch the existing premium 4s proof locally before any further story-film production**. Do not start the ~120s film until the user reviews this actual Windows artifact.
- PR #5069 merged internal **POC-only** routes into the configured updater branch in commit `2355da12211726bd3138cdf35c84841c62f58a0b`. First guarded update #5072 FAILED CLOSED on one Java capability-index format test; exact route indexing was corrected in `ce361301593a8e0cf72cb77bf163bbf2013191d0`.
- Retry #5076 and update-status #5082 VERIFIED full Spring **185/185 PASS**, worker unit tests, stickman SVG/PNG tests, healthy local containers, Windows deployed SHA `ce361301593a8e0cf72cb77bf163bbf2013191d0`.
- **Real Windows render #5083 HTTP200 RENDERED**, native `generated/videos/stickman-film01-premium-mirror-motion-v1.mp4`, 1080x1920 H264, 24fps, 4.000s, silent; size **393920 bytes**, whole SHA256 `0b90cfa3fe45d7ded9ce25a08ca5c950e98257524ad7b1847a65b83a3113806a`. Original source SVG `generated/images/stickman-film01-premium-master-v1.svg` SHA256 `631fbb3a4c92175f00f6228b1cad34e164e3e4de335731f479adbf3f3937fa90` and PNG SHA256 `3e47c2ca8d0110f5cf78d12738b7040ac1b2538a29376479917b1f9c29dca165`.
- **Independent on-host review.metadata #5084 HTTP200** read actual immutable Windows file: same whole SHA, byte size, 4.000s stream, 1080x1920, `24/1`, no audio. **review.frames #5085 HTTP200** decoded the actual MP4 at t=2.0s with valid original hero/reflection room frame, fingerprint `77525fbfaf2802c5de09c66dde70ca69572d0caf33d6f5ab4127dd38dec61829`; sampled frame shows reflection reaching earlier than the hero. This is sampled visual QA, not uninterrupted full playback.
- This delivery is an **INTERNAL LOW-QUALITY/UNAPPROVED 4s POC**. The body proportions/screen presence remain too small, with limited cloth dimensionality. No film soundtrack, full film, quality approval, user playback confirmation or YouTube upload has happened. Next action is **USER WATCH/REVIEW of local MP4 only**. Keep Film01 full production blocked until feedback.
