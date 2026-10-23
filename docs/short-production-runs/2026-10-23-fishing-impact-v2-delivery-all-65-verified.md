# Fishing V2 action, damage and fall pickup delivery — verified on Windows, 2026-10-23

**COMPLETE:** 24/24 new action-specific JJK Season 2 pickups have been exported to the Windows media-worker generated/after transition hook collection. All 24 were independently rehashed on a second idempotent pass and their source windows, durations, file paths and SHA256 matched. All original 41 clips were rehashed again across all five episodes and matched the original frozen 41-item SHA delivery ledger exactly. **Total 65 clips (41 untouched + 24 new).**

**Deployed Windows stack:** 1fb6d889d1d73716a93d0f7b23843e75c7fff101, guarded tests 185/185 Spring PASS plus worker/control-agent tests, verified by GitHub control #6910.

## Four episode groups and independent receipts

| Episode | New clips | Windows folder | Export control | New hash readback | V1 preservation rehash |
|---|---:|---|---|---|---|
| E01 | 3 | generated/after transition hook/JJK - Season 02 - Episode 01/ | #6913 | #6915 | #6919 |
| E02 | 4 | generated/after transition hook/JJK - Season 02 - Episode 02/ | #6914 | #6916 | #6920 |
| E03 | 7 | generated/after transition hook/JJK - Season 02 - Episode 03/ | #6911 | #6917 | #6921 |
| E04 | 10 | generated/after transition hook/JJK - Season 02 - Episode 04/ | #6912 | #6918 | #6922 |
| E05 | 0 new | generated/after transition hook/JJK - Season 02 - Episode 05/ | existing clips | n/a | #6923 |

## All 24 source clip hashes

| Episode | Filename | Duration (s) | SHA256 |
|---|---|---:|---|
| E01 | e01-q-building-attack.mp4 | 17.017 | c421d4ff01f2e5f4506dd10e7ade7f369ce0a2fa245a1fafc336409623faf15a |
| E01 | e01-gojo-q-counter.mp4 | 17.016 | 2b7744b1cae01b470ae4c0c1e3bbebf3cc309338c2480d2a14c3ff13fc60e0ba |
| E01 | e01-q-enemy-faces-pressure.mp4 | 16.015 | 2cd7373c7dea4b285869457c6ea0bd5d40bb084b1950534fdce65ba38dad6ddf |
| E02 | e02-geto-spirit-opening.mp4 | 12.512 | dddfb5c6120276818e196a1cc5e6a5c1870b6b484ee837512bcef793d037e186 |
| E02 | e02-geto-hunter-counter.mp4 | 11.511 | 44d8043abffef36f03ebb3d0d391e67e55b417d62b6e63b672e512472b48719f |
| E02 | e02-gojo-clones-attack.mp4 | 12.720 | 43ca11cd8ad9ddefeca84452962a8dacd469cfab6aca4ee3cc51b28fc63ecf10 |
| E02 | e02-gojo-clone-destruction.mp4 | 11.803 | 3b06dec905dc074b2656e03a8b9b6dbb2f27ab47412f9a89254b24253641fca1 |
| E03 | e03-toji-stabs-gojo.mp4 | 11.637 | b7e5309fbfc72475251e4fe1a176155b13bd20d0f32cc2e03d21d4e13b4d382a |
| E03 | e03-toji-blue-projectile.mp4 | 10.719 | a8fe0c29f86ef22b834e0e6560352fbb7f930c27703048561243c6b156700694 |
| E03 | e03-toji-weapon-infinity.mp4 | 12.429 | e0e13875d8cc5b400909c679ed3e13fb593b505904804c8799567bdc32bdc2da |
| E03 | e03-gojo-wounded-down.mp4 | 12.720 | df6556c39564a136c5b9a0037bd324d29f6788315a235b9bba67c65439c3ef1a |
| E03 | e03-riko-bullet-strike.mp4 | 7.007 | 54b202fb6dd7050452d5b891443bbdaa95d8ded5810e9b0da1b45a2c0003f905 |
| E03 | e03-riko-shot-and-falls.mp4 | 13.513 | 68219c62dfe54583d1a10fc995fcb2c0712509b17a98054cc44d65fd3634f30f |
| E03 | e03-riko-ground-aftermath.mp4 | 7.340 | 065e9d6dbfd887d3a0a9a45f17d9ed843244aa4eedb379787a37fcd6072588d7 |
| E04 | e04-geto-dragon-attacks.mp4 | 16.225 | 5bf7b00393eddbf102cc02f913e60426a282b577e69c897ce12577198e03bc4c |
| E04 | e04-toji-counters-curse.mp4 | 13.430 | 52e9a0744a47370e4836674b08db7b59f072a69709d35ef0e77457bca11286e1 |
| E04 | e04-toji-slashes-geto.mp4 | 9.301 | 2fe75bfa0c688a2fcc1f7e3e287d220f0d84353d59d78b126613fc926957fc29 |
| E04 | e04-geto-bloody-hit.mp4 | 5.714 | b35ad1b2818afa2d59c801bd9dd7272defe2815cf9a10a3a6421d2da561db50f |
| E04 | e04-geto-defeated-floor.mp4 | 11.719 | c80fc7c38cb13b179dffc25b0bce0b29088d32b55a2d412248e662e91da5d5a4 |
| E04 | e04-gojo-red-impact.mp4 | 14.722 | efb5e6e4084f22d8ec64838e06b9437d347aa6d6354554892d901cc4cfc7ba1d |
| E04 | e04-toji-red-hit-reaction.mp4 | 21.438 | 5b2e10aed4bf8f55dceb67f9f4c93b0aef2ef6b347dc64375ef2f148e252346a |
| E04 | e04-purple-launch.mp4 | 17.017 | 1fc5637d1a110026f8e9707f35d901abfc1f872956ed9659a0b086ed7feb138f |
| E04 | e04-purple-destruction.mp4 | 13.012 | c4283af26958b130fc586b3de1ba6bd92d96bfd106379c3e8e43b7515c2e1a2f |
| E04 | e04-toji-mortal-damage.mp4 | 20.020 | 25af4f14a2c9c983a8a7b6a9af3047d7dee15f39a06fca9ce98d1f00cdf30642 |

## What this fixes and what it does NOT yet approve

**Riko being shot/falling (source88 E03):** Direct source frames from #6896/#6898 show her standing at 1265.389s and fallen at 1276.338s. Added discrete gunshot, complete shot-to-ground and aftermath pickups; precise frame/audio contact and fall motion still need final editorial QA.
**Toji slashing Geto (source89 E04):** Direct source frames #6897 show the fresh bloody injury at 468.176s and wounded Geto on floor at 501.375s. Three new isolated slash, bloody hit, and floor aftermath pickups. Do not misinterpret subsequent source509+ Gojo flashback as Geto.
Other pickups cover physical attacks, counters, damaging hits, Red blast/impact, Purple destruction and Toji's injury. Some windows are grounded by existing editorial source plans rather than freshly visually sampled, so further frame-by-frame pruning is still warranted.

**Fishing contract remains:** Viral hook → timed transition → source pickup → continued genuine anime scene/action/story → emotional payoff. The pickup materials alone are not complete post-transition Shorts. Music, caption animation and editorial effects are intentionally not baked into these RAW 1x audio/video files. External hook/anime/music rights and any YouTube publication remain separately unapproved.

**No original episode file, any of the 41 original clip MP4s/sidecars, prior accepted AMV/Highlight, queue or publication has been modified.**
