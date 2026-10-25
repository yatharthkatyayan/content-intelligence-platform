# Reusable image asset library — owner request 2026-10-25

## Goal and binding decisions

Owner wants **every existing image under Windows `generated/images` to be organized and named meaningfully** for later reuse instead of generating similar art repeatedly. Illustrative future category: `props/foliage/falling-leaves/`. Never claim falling leaves already exist when they do not. The library is intended for image-backed story shorts, parallax cinematics, props, atmosphere, object assets, title overlays and future creative directors, with original digital assets and provenance preserved.

**Inventory baseline:** actual Windows worker read-only [#7207](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7207) reports 14 current top-level PNGs, all 941×1672; seven original AI Gothic cathedral scene plates/cutouts, seven original AI chrome-text word layers. No other root PNGs in this inventory. Existing scene and word renderers pin file content using immutable SHA256 values and originally pointed at raw `ChatGPT Image Oct 25 ...` filenames. Never break historic rendered videos or live presets.

**Canonical category structure (under `generated/images`):**

```text
scene-layers/gothic-cathedral/01-foreground-red-drapery-ivy.png
scene-layers/gothic-cathedral/02-near-stone-arch-candle-lanterns.png
scene-layers/gothic-cathedral/03-hanging-lanterns-chains-banners.png
scene-layers/gothic-cathedral/04-hooded-stone-statues-columns.png
scene-layers/gothic-cathedral/05-mid-courtyard-stairs-trees-candles.png
scene-layers/gothic-cathedral/06-distant-ruined-gothic-arch.png
scene-layers/gothic-cathedral/07-background-moonlit-castle-lake.png
typography/number-words/chrome/one.png ... seven.png
props/foliage/falling-leaves/ (future; create when a real suitable asset exists)
_library/catalog.json
```

Each asset gets a stable ID, descriptive path, source-original basename, SHA256, dimensions, alpha/opaque status, subject/tags, relative scene/depth index, and origin/license review note. Search the manifest *before* creating new images; reuse existing semantically suitable art and avoid duplicates by hash. Keep physically useful scene groups together, while asset tags permit reuse across other scenes.

**Safe migration contract:** do not rename or delete unverified originals during the first move. Copy exact bytes to canonical category paths; verify target digest identical to original; retain the legacy root filenames as compatibility aliases for any older tools/jobs. Runtime readers prefer categorized paths if present, verify SHA, and fall back to the legacy original root files if an older environment has not yet been migrated. Unknown/extra/unclassified assets are reported rather than silently moved, deleted or guessed. Atomic writes and collision checks. These compatibility copies are intentional until all consumers can be proven to use canonical paths. Any later root cleanup is a separate reviewed migration; no broken render links.

**Operational gates:** add allowlisted fixed control action (no arbitrary path input) to create/check library on the Windows media-worker, verify live result/catalog and byte-identical hashes, then update this document with actual host output. Changes are separate from approved r4 drone, experimental r5, Gothic MP4, anime and publishing. This request does not authorize new AI image generation, cloud upload, web acquisition or destructive delete.

**Status:** source classification plan recorded, host copy/catalog creation pending guarded implementation/deploy.


## Implemented code and verification gates

- `media-worker/app/asset_library.py`: fixed 14-source SHA256/folder/name mapping, `organize_image_library()` idempotent atomic copies (not move or overwrite), read-only `read_image_library()`, `resolve_library_asset()` canonical-first/original-fallback, catalog manifest with lookup keywords. No arbitrary caller path accepted.
- `media-worker/app/application.py`: isolated `GET /api/v1/media/asset-library/catalog`, `POST /api/v1/media/asset-library/organize`.
- `control-agent/app.py`: guarded allowlisted `media.asset-library.catalog` GET and `media.asset-library.organize` POST, both strict no-args; controls tested in `control-agent/test_app.py`.
- `media-worker/app/word_multiplane.py` and `media-worker/app/cinematic_multiplane.py`: SHA pinned consumers prefer semantic category path after migration, fallback to legacy. Existing synthetic test fixtures using `verify_hash=False` / `strict_hashes=False` preserve their earlier behavior.
- `media-worker/tests/test_asset_library.py`: image-copy identity/idempotence, catalogue semantic keyword search, hash mismatch rejection, collision protection, unknown-file reporting. Live worker copy and catalog result remain pending until guarded deployment.


## 2026-10-25 startup blocker and recovery

Guarded candidate SHA `43fa4c88ece79b9bed5d80c3dce83d23b9dbe475` passed the selected Spring/media-worker tests but after Docker deployment the media-worker container entered `Restarting (1)`; read-only catalog controls [#7217](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7217) and [#7219](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7219) could not resolve `media-worker`, **so no organized asset copies or catalog were created**. Root cause identified by checking exact `media-worker/app/application.py` code: new `app.include_router(asset_library_router` line missed the final `)`, a Python import-time SyntaxError not covered by selected tests. Corrected the route declaration and added `RUN python -m compileall -q app` immediately after app source COPY in `media-worker/Dockerfile`, ensuring *future syntax errors fail the Docker build before replacing the active container*. Recovery deployment must be verified live before issuing `media.asset-library.organize`; do not confuse candidate test success with app startup health.


## Asset registry preflight integrity blocker (fixed in code; deployment pending)

After worker startup recovery, read-only catalog endpoint [#7226](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7226) returned HTTP200 / UNINITIALIZED. First organizer invocation [#7227](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7227) failed HTTP400 **before copying any assets** with `Image hash mismatch: ...01_19_31 AM.png`. A fresh source image inventory [#7228](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7228) showed all 14 original bytes unchanged. Inspection found **three misconstructed `ImageAsset` entries** (Gothic layers 05/06/07) missing their SHA256 positional argument; their remaining fields had shifted. Fixed these three SHA pins with original inventory hashes and added a `validate_registry()` preflight, plus a regression test for 14 unique full-length hashes, tuple tags and correct collection counts. Host organizer must NOT run again until guarded validation/deployment of this correction is confirmed. Prior image files still intact; no catalog yet.
