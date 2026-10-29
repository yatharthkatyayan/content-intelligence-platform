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

## Actual Windows folder inspection — VERIFIED, 13 files, three pages
- New reusable control `media.world-assets.page` HTTP200 on Windows after second guarded deployment: [page0 #8398](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8398), [page1 #8399](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8399), [page2 #8400](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/8400). Root is `generated/images/shadow realm`; total 13 readable images, untruncated.
- Exact original in nested `SHADOW_REALM_8_SOURCE_LOCKED_CUTOUT_PROMPTS_V1/SHADOW_REALM_8_SOURCE_LOCKED_CUTOUT_PROMPTS_V1/REFERENCE/Moonlit Wizard’s Stand-Off(1).png`: SHA `9945f5dbd51a41fac84045f575d95cbaf2956328d02327cf101b8cb43055670f`, 1672×941, exactly matches ChatGPT source.
- Use THESE EIGHT complete pixel sources, all under `generated/images/shadow realm`, not guessed by filename, each sha read back from real Windows:
  01 `Moonlit Castle Above the Misty Valley.png` SHA `a5d3f985dec2c44290e04904698545c36ffef6647f65991b739219f89b4481e5` RGB 1672×941 opaque backdrop.
  02 `Ancient Glowing Rune Gateway Ruins.png` SHA `7ad9c0dbfa7cdf452596464b98f39884856d4bf70612ad9ea82c40fe65732a73` RGBA 1672×941 alpha0=.7417.
  03 `Ancient Twilight Stone Pathway.png` SHA `9ed04afccca97bd2e9ee43b9bcc31e64c3e86523601f2ad308c2a58417a9711f` RGBA 1671×941 alpha0=.3792.
  04 `Hooded Trio with Glowing Purple Wands.png` SHA `6f8c99fbc3b639f5bc89760903b51e1e21e3c3c28284aceaca18c3156eb75cda` RGBA 1672×941 alpha0=.5891.
  05 `Flying Lavender Barn Owl.png` SHA `8a47cfa0c30a44078e43ddd705e23a152e4e7b1deb0f4a6941492d10aeef3cb3` RGBA 1671×941 alpha0=.7952.
  06 `Moonlit Wizard with Glowing Wand.png` SHA `4b6bbd6fcfedfd43d36c3b51f73dcc74a1d42375b5a2bd228804cce9c001317b` RGBA 1670×941 alpha0=.7778.
  07 `Gnarled Sunset Tree and Rocky Base.png` SHA `dd5f9587388f1b122474ae209668fc8bcdeda989caf30507343bba5b1cf8169e` RGBA 1670×942 alpha0=.7834.
  08 `Twilight Ruined Stone Pillar Cutout.png` SHA `d204031af326129eeee3d3b2fe85418b9ef764074d214b1971d2924e93096e15` RGBA 1672×941 alpha0=.856.
- Source/extras excluded from overlay: opaque `Moonlit Wizard’s Stand-Off.png` SHA `b72690e7be230bdec5dc251d8b00ff8e92099ab62bbb15a270c80028ec00b881` (two copies), opaque `Moonlit Ruins and Violet Guardians.png` SHA `d6dfb576f930c7cf7d9dce6e80b5e35c1583bac83d9d0f1ed35173da24471c2e` (already composite full scene), and `Ruined Neon Archway Path.png` SHA `8df0339d4f734615f04a7f3ac9439fe0213b2ef5c9dbd4f7530d746537029694` (alternative COMBINED gate/path, risks duplicating separate gate and terrain). Full-scene reference also located nested with unchanged SHA.
- Important visual audit: source cutouts were actually inspected via checker contact sheets; true alpha exists, but several graphics are recentered/oversized relative to original; do NOT assume full-canvas 1:1 registration or claim RGB perfect composite. Place/preview and correct XY/scale ONE asset at a time. No next-world stencil/connection/portal runtime enabled by this static step.

## Static composition stages S01–S03b — real Windows receipts
- S01 far only Windows render #8401, inspect #8402, SHA `13df4d7c664e6961c52bd3681cc2b892f9a481742c0272b487b4467bd6089a1f`; source castle/moon visible at expected left/upper composition.
- S02 raw arch #8403 inspect #8404 was much too big/left; corrected **DATA ONLY** S02c arch pose `{screenX:815, screenY:80, scaleX:.35, scaleY:.65}`, Z27, #8405 inspect #8406, SHA `94430ee8b7c94f1582243a5274f17ba0b2de256d28d061923482d3004188c62b`.
- S03 raw path #8407 inspect #8408 visually far too large; corrected S03b path pose `{screenX:445, screenY:573, scaleX:.55, scaleY:.39}`, Z20, #8409 inspect #8410, SHA `c3a48c634214bf0280c35851a9ead2a7288ca088e50d29e82f144fa57f9592f6`; now stone steps lead into arch and stay in bottom region. No new world opening rendered, all compositing uses current-world original alpha only. 
