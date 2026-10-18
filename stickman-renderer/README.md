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
