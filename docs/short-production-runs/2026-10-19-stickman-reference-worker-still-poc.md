# Film01 premium mirror reference — one-frame local worker POC

**2026-10-19 user decision:** BEFORE further video rendering, render ONE original reference-style still using the local Windows media worker. Do not substitute a ChatGPT-generated image, a warped source image, or a previous flat SVG sample. Full Film01 rendering is blocked pending actual frame quality review.

## Authoritative scope
- Film: What If Your Reflection Wanted Your Life? Existing 18-shot ~120 second story unchanged.
- New original vector source: `stickman-renderer/films/mirror-took-my-life/premium-reference-still-v1.mjs`. Distinct addressable protagonist and reflection groups; face/arm/hoodie, large over-sink framing, rectangular glass, warm/cool rim light, mirrors, condensation, sink and taps.
- Node routes: `POST /api/v1/stickman/film01/premium-reference-still-v1/render`; `GET /api/v1/stickman/film01/premium-reference-still-v1/inspect`; `GET /api/v1/stickman/film01/premium-reference-still-v1/preview`.
- Local media-worker routes: `POST /api/v1/media/stickman-film01/premium-reference-still-v1/render`; `GET /api/v1/media/stickman-film01/premium-reference-still-v1/inspect`; `GET /api/v1/media/stickman-film01/premium-reference-still-v1/preview`.
- Fixed allowlisted control actions: `media.stickman-film01.premium-reference-still-v1.render` (mutating/idempotency/empty args); `media.stickman-film01.premium-reference-still-v1.inspect`; `media.stickman-film01.premium-reference-still-v1.preview` (read-only/empty args).
- Expected ONLY local artifacts: `generated/images/stickman-film01-premium-reference-still-v1.png` (1080×1920) and `generated/images/stickman-film01-premium-reference-still-v1.svg`. Source image is NOT embedded or copied. No MP4/audio/other scenes.
- Actual independent local-worker PNG signature, size, SHA, companion SVG and source safety checked after render. A bounded thumbnail of the same original SVG is available for visual QA.

## Acceptance gate
Guarded local deployment must pass; then make ONE media-worker render. Independently inspect worker hash, native dimensions and picture thumbnail. User-supplied reference's large over-shoulder hero, sinister mirror face, believable fabric volume, sink hand contact, rectangular mirror and warm/cool lighting are required. If still schematic, mark ART NOT APPROVED and refine prior to ANY motion/video. Do not confuse source staging with deployment or Windows production.

**State at implementation:** source code staged; local deployment/render and human artistic approval unverified. Next execution requires guarded deploy, worker render, independent read and visual comparison.
