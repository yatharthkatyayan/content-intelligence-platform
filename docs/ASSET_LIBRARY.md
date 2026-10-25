> **2026-10-25 NEW CARTOON FOREST LIBRARY INSTALLED ON WINDOWS:** Eight owner-generated pastel line-art prop sources were genuinely registered into **`generated/images/props/cartoon/forest-walk/v1/`** as separate reusable RGBA images with semantic IDs and source fingerprints, and catalogued in `generated/images/_library/cartoon-forest-walk-v1.json`. Real Windows video `generated/videos/cartoon-forest-walk-multilevel-landscape-r1.mp4` has been rendered (1280×720/24fps/10 sec); verified SHA256 `6c366feb92a5084dd8c01f7047b5d8f1262e6637a15b0eea48de2dfa43fded21`. Sources: walking/standing white-haired hoodie character, olive and pine trees, bare tree, shrub, rocks, pastel mountains. Original combined screenshot is a *reference*, not prop art. [Full QA ledger](short-production-runs/2026-10-25-cartoon-forest-walk-multilevel-r1.md).

> **2026-10-25 WINDOWS PREMIUM ARROW SOURCE REGISTERED:** The SHA-pinned original 2172×724 RGBA arrow PNG is now physically registered on the Windows media-worker in `generated/images/props/ramayana/lanka-foreground-chaos/premium/arrow-singles/arrow-single-07-dark-iron-crimson-feathers-high-detail.png`, SHA256 `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`; independent searchable catalog `generated/images/_library/lanka-foreground-arrow-instances-v1.json`. It has already produced the real Windows 100-instance arrow flight MP4. **This updates the previous LOCAL-ONLY status for this specific source**; other 15 local premium images have not been transferred to Windows. [Terminal rendered evidence](short-production-runs/2026-10-25-lanka-premium-single-arrow-windows-r1-terminal.md).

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


## FINAL 2026-10-25 — 14 semantic owner image assets physically organized on Windows

**STATUS: COMPLETED / HOST VERIFIED / NON-DESTRUCTIVE.** Owner instructed reusing categorized original images and props instead of generating duplicates. Actual Windows worker inventory [#7207](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7207) verified 14 941x1672 owner-downloaded PNG sources (7 Gothic cathedral layers, 7 chrome number-word titles) with original SHA256. All source images retained byte-for-byte in their historical filenames.

**Implemented and deployed** original-image library `media-worker/app/asset_library.py` with stable descriptive catalog identifiers, named subfolders, content fingerprints, tags/descriptions, alpha/full-background metadata, layer orders and future props taxonomy. Safe organizer writes byte-identical copies and `generated/images/_library/catalog.json`; rejects corrupt/modified/missing sources, refuses collisions and uses atomic writes; does not delete, rename or replace source files. Active renderers `media-worker/app/word_multiplane.py` and `media-worker/app/cinematic_multiplane.py` prefer categorized canonical paths with exact fingerprint validation and fall back to old browser-download filenames, protecting r1–r5 videos and any nonmigrated machine. Two allowlisted no-args actions: `media.asset-library.organize` POST, `media.asset-library.catalog` GET. A new Docker `compileall` build check protects media-worker startup. Tests `media-worker/tests/test_asset_library.py` cover actual registry 14-entry schema, hash-copy safety, idempotence, read/search, rejection and compatibility.

**Runtime incident and resolution:** First candidate deployed with a missing closing parenthesis in `media-worker/app/application.py`, causing a media-worker restart loop, verified through [#7217](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7217)/[#7219](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7219). Fixed startup and added Docker full-module syntax gate; worker recovered on guarded deployment SHA `2e63a8da679787af606f4d2577fee3c12a87fc66`, catalog returned healthy HTTP200/UNINITIALIZED [#7226](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7226). First organizer refused HTTP400 [#7227](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7227) because three Gothic asset mapping rows had missing SHA256 parameters (no copied images); [#7228](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7228) reconfirmed untouched source bytes. Corrected all 14 registry records and added strict registry-schema regression. Guarded updater deployed healthy SHA **`370205fe148845160f98820460fdc3a2aa3b6619`**, readback [#7235](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7235), Spring 185 tests pass/zero failures, media-worker suite complete.

**ACTUAL FINAL SOURCE ORGANIZATION ON WINDOWS:** [#7236](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7236) returned terminal **HTTP200** with status ORGANIZED, assetCount=14, exactly 14 newly installed semantic PNG paths, zero previous copies, zero unclassified root images, legacyRootCompatibilityPreserved=true, and catalog path `_library/catalog.json`. Canonical paths under `generated/images/`:
- `scene-layers/gothic-cathedral/01-foreground-red-drapery-ivy.png`
- `scene-layers/gothic-cathedral/02-near-stone-arch-candle-lanterns.png`
- `scene-layers/gothic-cathedral/03-hanging-lanterns-chains-banners.png`
- `scene-layers/gothic-cathedral/04-hooded-stone-statues-columns.png`
- `scene-layers/gothic-cathedral/05-mid-courtyard-stairs-trees-candles.png`
- `scene-layers/gothic-cathedral/06-distant-ruined-gothic-arch.png`
- `scene-layers/gothic-cathedral/07-background-moonlit-castle-lake.png`
- `typography/number-words/chrome/one.png`
- `typography/number-words/chrome/two.png`
- `typography/number-words/chrome/three.png`
- `typography/number-words/chrome/four.png`
- `typography/number-words/chrome/five.png`
- `typography/number-words/chrome/six.png`
- `typography/number-words/chrome/seven.png`

**Independent catalog readback:** [#7237](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7237) returned HTTP200 `READY`, count14, exactly `gothic-cathedral:7` and `chrome-number-words:7`; includes original SHA256 fingerprints, meaningful IDs/paths/descriptions/search tags such as curtain/ivy/arch/lantern/chrome and alpha. Unexpected root asset list empty. Re-run idempotence [#7238](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7238) returned HTTP200, **zero new copies, all 14 previously categorized assets hash-verified**. This confirms both source preservation and destination integrity after organization.

**Repeatable future reuse policy:** Before generating any image, read/search `generated/images/_library/catalog.json` (via `media.asset-library.catalog`) and reuse a semantically suitable original by catalog ID/path; do not generate duplicates for reusable foliage, architecture, props, backgrounds, typography, etc. New image assets should be given specific names in their appropriate `props/`, `characters/`, `backgrounds/`, `scene-layers/`, `effects/` or `typography/` folder, with category, content fingerprint, aspect ratio, alpha, scene role and tags entered into manifest. **`props/foliage/falling-leaves/` is a future folder design, not an existing falling-leaves PNG.** The current organized library covers the 14 verified existing files; unknown future images require truthful inventory and semantic review before classification rather than guessing. Raw root browser-download names intentionally remain until a separately verified consumer-path cleanup is safe. No image generation, external uploads, video rerenders, GPU charges, YouTube changes or original file deletion were performed in this task.


## Post-migration continuation verification (2026-10-25)

Following the user's instruction to continue, checked the current connected GitHub feature branch and earlier guarded deployment/migration history rather than running the organizer again. Fresh **read-only** Windows catalog control [#7239](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7239) returned HTTP200 **READY**, exactly **14 indexed assets** (`gothic-cathedral:7`, `chrome-number-words:7`), **zero unclassified root images**, all canonical semantic paths present in the catalog, and `legacyRootCompatibilityPreserved=true`. Historical live organizer [#7236](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7236) had installed the 14 byte-checked canonical PNG copies; idempotence verification [#7238](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/7238) installed zero additional copies and verified all 14. No redundant write, deploy, render, or asset generation was needed in this continuation. Owner should use `generated/images/_library/catalog.json` to locate future assets by tags. Future downloaded artwork is **not auto-categorized** by this fixed baseline; inspect the new artwork and extend the catalog/semantic category appropriately before claiming it reusable. Never claim `props/foliage/falling-leaves` contains an image until one has been added. This is a truthful final handoff for the currently inventoried 14 files.

## 2026-10-25 Lanka foreground premium prop registration — local first, owner request

The user explicitly distinguished **reusable single-arrow source props** from their **independent Blender-like scene instances**: one image, many X/Y/Z, world scales, in-plane rotations, opacity and motion choices. An image containing many arrows may be retained in the library but must not replace individual instances for genuine camera flythrough depth.

**Actual inspection:** 8 eligible high-detail original single-arrow RGBA cutouts, 4 precomposed volley-cards, one cloth flag, one round shield, one fractured chariot wheel and one ochre/ember dust sprite. Six earlier arrow-single files have misleading alternative aliases with IDENTICAL SHA256 bytes; these aliases are not unique new art. Each canonical image is copied non-destructively under `generated/images/props/ramayana/lanka-foreground-chaos/premium/<family>/` **inside the ChatGPT artifact staging bundle**, with searchable semantic ID, original filename, SHA, dimensions, origin, role, tags and category in `generated/images/_library/lanka-foreground-chaos-premium.json`. There are **16 distinct registered local sources** (8 solo, 4 clusters, 4 other). The sole flight-test source is `arrow-single-07-dark-iron-crimson-feathers-high-detail.png` (2172×724 RGBA, SHA `2d6f2dd60ef7381f7e220a1d1729893bf48c5932fa4136d1e7342eb1f08f97b6`).

The first independent local 2.5D film test uses **100 independent instances of ONE arrow source** in 6 interleaved arrow depth bands, with distinct world transforms and continuous XY+Z camera flight, not a flattened group. Its scene JSON, reusable source images, two idempotent scripts and registry are in the downloadable `/mnt/data/lanka-foreground-prop-register-v1.zip`; a compact solo-arrow pack `/mnt/data/lanka-arrow-single-props-and-scene-r2.zip` is also available. Demo MP4 `/mnt/data/lanka-prop-register/generated/videos/lanka-arrow-single-instanced-multidepth-16x9-r2.mp4` is a separate file (1280×720/24 fps/9s H264, silent) and has been frame-reviewed.

**IMPORTANT: This local staged pack has NOT been installed on the user's Windows worker**; the local ZIP and ChatGPT conversation paths are not the media-worker mounted `generated/images`. Do not claim that the Windows catalog was modified or that the 9s MP4 is a Windows-host master. All accepted r4/r5 samples and prior Lankan r1/r2 outputs remain intact. [Run ledger and details](short-production-runs/2026-10-25-lanka-foreground-chaos-premium-rgba-asset-batch-plan.md).
