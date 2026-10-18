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
