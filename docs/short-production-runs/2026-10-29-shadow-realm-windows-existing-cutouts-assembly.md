# Shadow Realm — existing Windows artwork inventory and opening-only scene assembly (2026-10-29)

## Owner scope
Discover the **actual files** under owner Windows `generated/images/shadow realm`, visually audit content + transparency, compose the approved 1672×941 camera-zero image from suitable existing cutouts, show the actual Windows opening preview and seek artistic review. **Do NOT create/activate a gateway/portal to the next world, no world connection and no camera/video flight.** Keep original flat master source `Moonlit Wizard’s Stand-Off(1).png` as immutable RGB/geometry authority (previously pinned source SHA `9945f5dbd51a41fac84045f575d95cbaf2956328d02327cf101b8cb43055670f`). One inert far background by default, max two only with visible reason, and near assets grouped when meaningful.

## Preflight (observed)
- Active owning GitHub branch checked: `feature/engagement-bait-cross-episode-render` latest docs commit `f671d45ad4f0`, default main stale.
- Read branch `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, canonical exit-first, generative source-preserving image and reference-to-scene rules.
- Historical successful control path: GitHub issue `[CONTROL]` -> `media.multiplane-scene.render` -> Windows `generated/images/scene-renders/configurable-multiplane-v1/{revision}/opening.png`, independent `.inspect` and `.verify`. Night City #8110–#8115, #8167–#8169 gave genuine Windows previews and hashes; Ancient Runes #8184–#8185 uses read-only folder image audit.
- First current inventory control request [#8382](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8382) called `media.multiplane-depth-travel.image-inventory` successfully (HTTP 200) but it lists **root** `generated/images` only, NOT its `shadow realm` subfolder. Do not guess actual child file names/hashes or pretend that listing proves asset availability.
- Existing read-only folder audit code `media-worker/app/night_city_asset_audit.py` knows only hardcoded Night City and Ancient Runes. For reusability, extend with a strictly sandboxed **single direct world-folder name** inspector, reusing the current image/hash/alpha/thumbnail code and page caps (not arbitrary file access). Guarded deploy required before actual owner Windows readback.

## Production status
PENDING actual shadow realm folder readback and visually grounded layer map, then static original-matched Windows assembly. This ledger must be updated after real receipts. Do not claim completion from code, tests or issue processing alone.


## Generic world-folder diagnostic implementation committed
- Added `media-worker/app/night_city_asset_audit.py::inspect_world_page` and `GET /api/v1/media/world-assets/{world}/page/{page}`, reusing existing checksum/alpha/thumbnail read-only utilities for a *single immediate direct child* folder. Slug is restricted, symlink/oversize/scope checks and page bounds retained.
- Registered generic control action `media.world-assets.page` in `control-agent/app.py` with `args: {"world":"shadow-realm","page":0}`; no arbitrary filesystem paths, no source mutations.
- Added tests to `media-worker/tests/test_night_city_asset_audit.py`: validates SHA/alpha, readable names rather than guessed filenames, alias normalization, no mutation, and invalid/traversal input rejection.
- Commits: `35017b46b5cb`, `d1b51ac16767`, `7ad411d98eee`, `b32f792f9477`. Code is universal for future world folders, not Shadow Realm-specific.
- Still awaiting guarded Windows deployment and actual folder content; the 8-role cutout plan is NOT evidence that files have valid matching content. Do not connect the gateway to any next world.


## Updater blocker and history-first correction

- Guarded first deploy [#8383](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8383) returned UPDATE_REQUESTED only, not deployed. Independent [#8387](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8387) / [#8388](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8388) checked Windows still at `ccaa2ce1587e`, and caught Spring Maven `185 tests, 1 failure`; deployment correctly aborted and original worker kept running.
- **Actual historical identical blocker identified**, NOT assumed transient: Ancient Runes [#8175](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8175) and projected portal [#8281](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8281) each failed `PlatformCapabilitiesDocumentationTests` after adding a control action without updating `docs/PLATFORM_CAPABILITIES.md`; successful correction was add the exact backtick control action and route and retry. Reviewed actual Java test at `src/test/java/com/yatharth/contentplatform/docs/PlatformCapabilitiesDocumentationTests.java` to verify that control action strings must be documented.
- Corrected by adding `media.world-assets.page` and `GET /api/v1/media/world-assets/{world}/page/{page}` to capabilities document commit `3f3d5b879294`. Guarded second deploy requested [#8389](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8389) with distinct idempotency key. Wait for independent deployed SHA, source inventory and per-cutout visual audit before static assembly.

## Verified corrected retry build checkpoint
- [#8392](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8392) independently confirmed all **185 Spring Maven tests pass (0 failures)** after capability index correction; Windows updater built API candidate `3f3d5b879294` and started dependency-preserving worker Python overlay.
- [#8397](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8397) confirmed worker overlay finished its image build step and advanced to worker Python tests at 17:55:52 local on 2026-10-29. **This is NOT deployed SHA/preview proof**; do not invent completion.
