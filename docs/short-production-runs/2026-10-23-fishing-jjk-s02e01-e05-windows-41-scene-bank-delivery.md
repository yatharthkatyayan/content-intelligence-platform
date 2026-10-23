# Fishing JJK Season 2 Episodes 1–5 — actual Windows source-bank delivery (2026-10-23)

**DELIVERED / INTEGRITY VERIFIED:** The Windows-local media worker exported **41/41 source-preview MP4s** beneath `generated/after transition hook/`; all five episode-specific export requests returned terminal HTTP200 with source-file preservation and no YouTube writes. A second independent control request for **each episode** re-read existing files and recomputed hashes; all 41 file paths, durations and SHA256 digests matched. The second pass reused bytes and did **not** render new files.

**Scope:** sourceContentIds 86,87,88,89,90 (JJK S02E01–05), 6+7+8+11+9 candidates. 41 candidate windows total 792.48 seconds of preview footage. Sources are pinned episode-filename entries; original audio/video retained at 1×, no hook/music/crop/captions/grade/AI-generated narration are applied. This is a reusable **scene asset bank**, not 41 finished Fishing Shorts. These cuts come from prior source-grounded editorial evidence; they have **not** been individually adjudicated for complete utterances or emotional effect in the exported MP4, and may require re-trimming after visual/audio review.

## Windows folders and execution evidence

| Episode | Files | Windows-generated collection | Export receipt | Independent full-hash readback |
|---|---:|---|---|---|
| S02E01 | 6 | `generated/after transition hook/JJK - Season 02 - Episode 01` | [#6886](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6886) | [#6891](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6891) |
| S02E02 | 7 | `generated/after transition hook/JJK - Season 02 - Episode 02` | [#6887](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6887) | [#6892](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6892) |
| S02E03 | 8 | `generated/after transition hook/JJK - Season 02 - Episode 03` | [#6888](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6888) | [#6893](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6893) |
| S02E04 | 11 | `generated/after transition hook/JJK - Season 02 - Episode 04` | [#6889](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6889) | [#6894](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6894) |
| S02E05 | 9 | `generated/after transition hook/JJK - Season 02 - Episode 05` | [#6890](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6890) | [#6895](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6895) |

## All 41 exact verified MP4 asset hashes

| Episode | Scene asset ID / MP4 filename | Duration (s) | SHA256 | Discovery tier |
|---|---|---:|---|---|
| E01 | `e01-geto-curse-absorption.mp4` | 18.018 | `529a238dde10e265f7a252fba9fad048d86864f6ae39b0b13605ca518d506dfa` | B |
| E01 | `e01-gojo-utahime-chaos.mp4` | 19.018 | `5625da91a6bcde3fab362eeffe630f1d560eaaad7c2e4dc4b7ed64130a74d384` | A |
| E01 | `e01-gojo-geto-beliefs.mp4` | 19.018 | `b07fa5014d0b2f34c8badbea757ab9a4589b268449ca5633d5a74813ed312c39` | A |
| E01 | `e01-riko-fate.mp4` | 18.017 | `f5cd7d94dc23e4778304b0076ac4d7bb0ecf8cb384df25b51c09d8a0cd9fba38` | B |
| E01 | `e01-gojo-strongest-q.mp4` | 19.019 | `3ff12f5a9d159449ab44cebeac18b6c40d47d331332e6bac99027735f6713aa1` | A |
| E01 | `e01-toji-assassin-reveal.mp4` | 20.020 | `f5fe56eb4244e6eabd6f7fc49f225a263f648dc1645fb6acdec1fd5acd78452c` | A |
| E02 | `e02-toji-bounty-strategy.mp4` | 17.016 | `9977599bd371dede392094336510497490bd9c0d4489f8542fb593b6678fd143` | A |
| E02 | `e02-riko-school-life.mp4` | 18.017 | `04f446246f93fa7d6d312a7d98d21ed12bead0fcf0669fec67a14c431cf4ab77` | A |
| E02 | `e02-riko-farewell-day.mp4` | 18.017 | `ae151e5476fbe18ef700192a1f3c52dacd7f202f2b85c66d13db128695de0e1c` | A |
| E02 | `e02-geto-trap-reversal.mp4` | 20.019 | `b200856a8a4a51120da72971e3df2ca70f758be0b1317c4cb3febfbd75ea2328` | A |
| E02 | `e02-gojo-classroom-chaos.mp4` | 19.019 | `99a68818bb70d09f322383b580d713555967127ae885e0b8eecdf1a9e1925df0` | A |
| E02 | `e02-gojo-clone-battle.mp4` | 21.020 | `b011538d1999e4efef1838883861d99cbecfe2d92fb9171aa0d275c8f2dacd00` | A |
| E02 | `e02-kuroi-missing.mp4` | 19.019 | `72c3204e333a05b35722480c9ac1895b61f9c66d69db3a3291787fe7ddf984e6` | B |
| E03 | `e03-gojo-exhausted-smile.mp4` | 18.518 | `56cbf0a943b7c9e0e88668994131052ca811cfc00748048cc3e87f95a1e970d9` | A |
| E03 | `e03-toji-surprise-ambush.mp4` | 18.017 | `c2fb1d225e79c5f1240e7fb1a2aadb869d206b0e3f737d043a69b80077b37c0c` | A |
| E03 | `e03-gojo-stands-ground.mp4` | 22.022 | `de69388476fa26f5ff0c677225522520183749a5ac715d79c3a440e61bf38414` | A |
| E03 | `e03-toji-infinity-break.mp4` | 18.017 | `a653fde4e34fb4281b8262e21fcd19d57fedfff3322cb79dbbdb61f1a0483f00` | A |
| E03 | `e03-gojo-first-defeat.mp4` | 18.017 | `3a29c4891239ce598df9823db11080f2f89087c4bfcba9170a2618e1645e808b` | A |
| E03 | `e03-riko-chooses-living.mp4` | 21.020 | `71489c58a60b262ce545009258ba017afdcc9cfc8217b77bfd19f917bb076098` | A |
| E03 | `e03-riko-tragic-reversal.mp4` | 19.019 | `70c5b42bb90fbcc395d8de5cb5d51c4ef50f775882d8467b64e82a7675bdc6d3` | A |
| E03 | `e03-geto-grief-shock.mp4` | 21.020 | `52de2bd73bb25e2cd4fbd3aa093b41db1b9a709082ec90cdfc7b5a0432758ef6` | A |
| E04 | `e04-geto-dragon-vs-toji.mp4` | 19.018 | `20f4d24afd1e822f178fdb268639eb92fda888c7a5035780f3cd8e4ab23b4d17` | A |
| E04 | `e04-toji-counters-geto.mp4` | 19.019 | `721a0b4b49851b85eca1bddbfcb1b3a3d6ae054aab3a01c1d14fb22f2ae6c4b0` | A |
| E04 | `e04-geto-defeat-reaction.mp4` | 19.018 | `570e58f8aa5c2cabe54f29749649457a6883932e6df5545f69321c5e1732e9ec` | A |
| E04 | `e04-gojo-back-from-dead.mp4` | 18.017 | `960894c11aa13108a0a4eb59900772521c6aa25791c4e4186610e3112cdcefbe` | A |
| E04 | `e04-gojo-red-reversal.mp4` | 22.021 | `b015a31eff664f276279f62ee5c14bc850adf8e312904bc17b460fe2237c61ba` | A |
| E04 | `e04-throughout-honored-one.mp4` | 19.228 | `49abc1385addc33012b756a905a4a34f268ecce2f39d44bb0bc8dad1f7010a2f` | A |
| E04 | `e04-gojo-hollow-purple.mp4` | 21.021 | `7fc278de94e4748fa510602e915248ed726f6b9bf5681a24f122c7d4b7831ddb` | A |
| E04 | `e04-toji-last-regret.mp4` | 20.020 | `75b4bfe95afc695b70bc8699815c32f8890ae3ca4f73b121d7a2643bd32c7dbe` | A |
| E04 | `e04-toji-megumi-farewell.mp4` | 19.019 | `645a53882d299f28439323cbad391b31122d279e8dc53e3054ec35aaccc5452f` | A |
| E04 | `e04-gojo-kill-the-cult.mp4` | 19.018 | `ac8af8aafc9b19a1fe92edb49944052042b09f69e651afd70133fbf2966be16c` | A |
| E04 | `e04-geto-rejects-killing.mp4` | 23.023 | `0c630e674fda08408810be03dd72abf5446c256e962baddda5449bd11f9ac09a` | B |
| E05 | `e05-yuki-geto-hatred.mp4` | 19.019 | `680fd0e4ac9f5bb98e6b908a03e55c10562280865d19d94dd52723af05833b9e` | A |
| E05 | `e05-geto-losing-faith.mp4` | 20.019 | `87d99f6078d453588182415cdc836d421b84f55879772f4542f0b4d7d5b0c66f` | B |
| E05 | `e05-village-girls-trauma.mp4` | 20.019 | `8b4fa39d33f3d297773950906d11d09844a5d3d5cfe6c3815ec3f33c5470af38` | HOLD |
| E05 | `e05-gojo-geto-confront.mp4` | 19.019 | `3f1166eec4368270658d768a309c9dac396615cafb72d55a2b061ae74138daa1` | A |
| E05 | `e05-geto-strongest-question.mp4` | 20.020 | `4c10722494d5712201a33fd71664457affe41da300eaae0b546fe1d1979900c5` | A |
| E05 | `e05-geto-kill-me.mp4` | 18.017 | `af2277e83d1ac6f57fbce9fa0037c9ac1e234decd4774cba21fabdd6d3020578` | B |
| E05 | `e05-gojo-meets-megumi.mp4` | 20.020 | `98ca0c745ca81b9391e21bab8754ba1801b02b72e473503599cc64e81593e6c2` | A |
| E05 | `e05-megumi-tsumiki-happiness.mp4` | 19.019 | `04daa9ad15e592c6fa8a38c80f3e2ec25fa4e34c599338ce67ceafeb1659b962` | A |
| E05 | `e05-gojo-promise-to-megumi.mp4` | 18.017 | `036b41fbeb611a9ccc1aa6c88d73e9310e03d0f9aea9cf6faf40a6b7955e31a6` | A |

## Operational boundaries

- Source collection created by worker route `POST /api/v1/media/fishing/scene-bank` using the exact versioned [41-candidate manifest](2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json); each episode folder also includes per-asset JSON sidecars and `scene-bank-index.json` with paths/provenance/hashes.
- Guarded updater: first run failed safely on missing `docs/PLATFORM_CAPABILITIES.md` coverage; fixed and redeployed the active branch SHA `cc5da67708a085ce13918f31a2d6058e13f08563` with 185 Spring tests PASS and media-worker/control-agent tests before export. [Update command #6876](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6876), [deployed SHA readback #6885](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6885).
- **No existing video or episode was rewritten**; music remains separate so editors can test any emotional match or contrast; no FFmpeg obfuscation, watermark removal, YouTube upload or publication.
- **Next editorial stage is NOT DONE:** independently watch each original-clipped source, verify source speech cut boundaries, subjects and reactions, make the 15–20s after-hook payoff satisfying, then select/generate a compatible viral hook and choose song/lyric cue deliberately. A/B/HOLD are source-review priorities, not measured emotional audience scores or production approvals.
- Do not infer permission to publish copyrighted anime footage or soundtrack from the success of clip extraction.

