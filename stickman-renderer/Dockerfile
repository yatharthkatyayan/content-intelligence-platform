FROM node:22-bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core chromium ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# No Chrome, GPU, remote inference or per-frame AI: static RUN! art uses resvg.
# Pin versions in package.json and cache npm dependency layer.
COPY package.json ./
RUN npm install --no-audit --no-fund

COPY art ./art
COPY scripts ./scripts
COPY src ./src
COPY test ./test
# Copy versioned narrative story plans and their validator for real image/build tests.
COPY films ./films
COPY library ./library
COPY server.mjs render-lib.mjs render-hero-art.mjs art-fonts.mjs svg-motion-v1.mjs forest-static-scene-v1.mjs forest-png-svg-compare-v1.mjs ep03-remotion-preview.mjs ep03-remotion-v3.mjs ep03-sfx-v3.mjs ./
# Prevent missing explicitly imported production modules from reaching deployment.
RUN mkdir -p public && node --check ep03-remotion-preview.mjs && node --check ep03-remotion-v3.mjs && node --check ep03-sfx-v3.mjs && node -e "require('esbuild').transformSync(require('node:fs').readFileSync('src/ep03-preview/v3.tsx','utf8'),{loader:'tsx'})" &&  node --check forest-png-svg-compare-v1.mjs && node --check forest-static-scene-v1.mjs && node --test test/forest-static-scene-v1.test.mjs && node --test test/ep03-sfx-v3.test.mjs
RUN node scripts/materialize-art.mjs

# Only internal Docker network. The user-facing action is strictly allowlisted
# in control-agent -> media-worker, never exposed on a host port.
ENV STICKMAN_ART_DIR=/app/public
ENV STICKMAN_OUTPUT_DIR=/app/generated/images
EXPOSE 8095
CMD ["node","server.mjs"]
