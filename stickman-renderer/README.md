
## Text-free SVG motion-only video proof (2026-10-18)

The fixed full-resolution vector-motion experiment uses `svg-motion-v1.mjs` to create 96 independently evaluated SVG frames at 24fps, each rasterized by `@resvg/resvg-js` at 1080×1920. Two consistent original vector characters, every limb animated by deterministic math, clean filled geometry, white head and expressive face, **no text or baked PNG actor**. It writes `generated/images/stickman-svg-hero-motion-v1.svg` plus matching PNG and a fixed intermediate frame folder, then existing media worker FFmpeg outputs an immutable 4-second H264 `generated/videos/stickman-svg-vector-chase-v1.mp4`. The clip is intentionally silent and not production approved. User explicitly bypassed creation of a new reusable asset pack FOR THIS BENCHMARK; existing general asset policies apply to later production. Fixed Node `/api/v1/stickman/svg-motion-v1/render-frames` and media-worker and control-agent fixed routes only; no input paths or scripts. See [source run](../docs/short-production-runs/2026-10-18-stickman-true-svg-motion-sample-v1.md). Local rendered output must be independently hash/frame tested before claiming delivery.

# Stickman Renderer — original character-art quality track

A **separate Node/Remotion + SVG art runtime**, independent of the working
anime media pipeline. This phase produces exactly one fixed 9:16 PNG on the
**Windows-host-mounted** `generated/images/` volume; it does not create a
video, use Kokoro, upload to YouTube, call paid AI models or require a GPU.

## Why two rendering paths?

- **Present PNG benchmark:** native Rust-backed `@resvg/resvg-js` rasterizes
  the approved SVG at 1080×1920 on CPU, without Chrome. This keeps the
  comparison cheap, deterministic and reproducible.
- **Future animation:** `src/root.tsx` / `src/run-zombie-still.tsx` expose the
  very same SVG asset to a Remotion `Still` composition. Later, before
  claiming rigged character animation, extract actual separate head,
  arm, leg, expression and garment paths; simple pan/zoom of this SVG does
  **not** count as successfully animated characters.

## Provenance & limits

The approved reference is an original ChatGPT-generated image approved by the
user in the preceding conversation. The initial path data in
`art/run-approved.svg.zlib.b64` was vectorized offline from that image using
free OpenCV contours and a six-color palette, then losslessly zlib-compressed
**as source text** for a GitHub-only transfer. `scripts/materialize-art.mjs`
reconstructs the SVG at build time. The output measures **static artwork
fidelity**, not AI image generation nor decomposable actor rig quality. The
high SSIM against the source is expected from tracing the approved source.

`@resvg/resvg-js` is available under **MPL-2.0**, not MIT. Remotion has a
free license for eligible individuals and small teams (<=3 people); other
companies/licensing arrangements must check current terms. No custom copying
of third-party app art is involved.

## Local developer commands

```bash
cd stickman-renderer
npm install
npm run materialize:art
npm run check
npm run render:run
# optional future experimentation
npm run studio
```

A local sidecar exposes only `POST /api/v1/stickman/render-run-still`,
`GET /api/v1/stickman/run-still-inspect` and
`GET /api/v1/stickman/run-still-preview` on the *internal* Docker network.
All routes select the same fixed filename; there is no source file, command,
URL or script parameter. The worker and control agent expose a similarly
bounded allowlisted command and confirm SHA/size after actual rendering.

### Success criteria

Only a real host-mapped `generated/images/stickman-run-reference-svg-benchmark-v1.png`
with verified 1080×1920 geometry/hash and side-by-side visual review of the
reference can be called a passed static preview. It must not be called an
accepted **animation** until the illustration has been decomposed into
articulated SVG character assets and motion independently reviewed.

## Reusable asset system — required for all future Shorts/long form

**Do not make per-story stickman drawings as the canonical source.** Read [`library/README.md`](library/README.md) and the project [reusable-art contract](../docs/STICKMAN_REUSABLE_ASSET_SYSTEM.md) before adding any art. This versioned library separates style, editable characters, expressive poses/motions, props, FX and story scene plans.

`library/manifest-v1.json` is the art source-of-truth; `library/registry.mjs` and `library/schema-v1.mjs` enforce pinned semver, actual SVG source safety, required non-flattened humanoid layers, a non-cyclic joint hierarchy and storyboard independence. `library/examples/zombie-chase.scene.json` and `library/examples/missed-bus.scene.json` share the exact same neutral hero and phone pack identifiers across **9:16 and 16:9**. Rendering from these examples is deliberately **blocked** while rigs remain in draft.

Run `npm run check` after each library change. The original approved static reference output is unchanged. New real vector actor layers must be quality-reviewed as still poses before Remotion animates them; no pan/zoom-only substitute.

## V0.2 independently editable neutral-hero pose experiment

The first reusable hero art source is now kept in `art/characters/neutral-hero/v0_2/layers/` with individually editable anatomy, expression SVGs and strict `DRAFT_REVIEW_ONLY` metadata. The fixed review route `POST /api/v1/stickman/hero-art/render` creates four immutable Windows-host static PNGs by composing the same parts into multiple new SVG poses. Matching read-only `GET /api/v1/stickman/hero-art/inspect` and `GET /api/v1/stickman/hero-art/preview-{run,throw,bus,sheet}` expose hash and bounded visual thumbnails. `render-hero-art.mjs` / `library/hero-preview.mjs` must **never** be presented as production animation: the pack remains draft until viewer art quality approval and motion tests. No generic file parameters or source URLs accepted. The original approved `RUN!` image remains immutable. Detailed run [documentation](../docs/short-production-runs/2026-10-18-stickman-neutral-hero-pose-art-v0-2.md).
