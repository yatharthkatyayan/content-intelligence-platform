> **DELIVERY STATUS UPDATE 2026-10-23 — COMPLETED AND HASH-VERIFIED:** Contrary to the staging status in the original body below, **all 24 new impact/action pickup MP4s were exported successfully on the Windows host** (E01 3, E02 4, E03 7, E04 10). Four independent V2 replay passes matched SHA256 of every new MP4, and five separate V1 replays matched every old one of the 41 frozen hashes. Now **65 total preserved+new Fishing pickup clips**, all local. Deployed worker SHA `1fb6d889d1d73716a93d0f7b23843e75c7fff101`. [Complete 24 file hashes and controls](2026-10-23-fishing-impact-v2-delivery-all-65-verified.md). The *exact contact-frame cut quality* remains a later creative QA decision; no final anime Fishing short rendered, no YouTube action.

# Fishing impact and fall pickup supplement — JJK S02E01–05 (2026-10-23)

**Owner finding:** Reviewing the first 41 Fishing source previews revealed a serious coverage gap: physical attacks, damage, falls and the instant reaction were often absent or hidden in a broader dialogue/story scene. Specifically, **Riko being shot and falling (E03)** and **Toji slashing Geto (E04)** need separate transition-ready pickup materials. We must select the actual instant of contact, follow through the real damage/reaction, then continue the anime into an earned story/emotional payoff. Fishing is not action-only and does not require the external viral hook's emotion to match the anime. Music/visual treatment belong to the final edit, not this source bank.

## Decoded frame evidence from actual original anime

**S02E03 source88:** Original source scene sampled at 1265.389s with Riko visibly standing; 1272.229s cuts to Geto/Toji; 1276.338s shows Riko lying on the stone floor. Earlier H04 source-backed teaser had 1268.767–1275.691. The previous bank's broad `e03-riko-tragic-reversal.mp4` did not provide action-labeled shot/fall candidates. Added three alternate windows: `e03-riko-bullet-strike` 1265–1272, `e03-riko-shot-and-falls` 1264.2–1277.7, `e03-riko-ground-aftermath` 1274.5–1281.8. **Precise bullet hit and falling animation frame/audio onset is pending fine video playback QA**; don't confuse frame bracketing with a manually watched perfect shot. GitHub source-frame controls #6896 and #6898.

**S02E04 source89:** Real decoded original at 458.750s shows Geto before contact; **468.176s shows Geto with a bloody chest wound**, 482.962s shows Toji, and **501.375s shows Geto bloody on the floor**. Earlier 41-bank `e04-toji-counters-geto` 417–436 and `e04-geto-defeat-reaction` 483–502 do not isolate the key slash. New `e04-toji-slashes-geto` source463–472.3, `e04-geto-bloody-hit` source465.2–470.9, and `e04-geto-defeated-floor` source491.5–503.2 cover direct impact and aftermath. **Do not extend beyond 509s under Geto's injury claim**: older P04 frame evidence identifies a separate Gojo flashback. GitHub source-frame control #6897.

## Other action categories recovered

- E01: 3 source-grounded Q attack, damage and Gojo counter windows.
- E02: 4 Geto/hunter cursed-spirit attack, counter and Gojo clone combat/damage windows.
- E03: 7 including Toji's stab on Gojo, Blue/Toji combat, Inverted Spear through Infinity, Gojo's defeat and Riko's gunshot/fall.
- E04: 10 including cursed-dragon attack, Toji counter, the key slash/wound, Geto injured/fallen, Red physical impact/reaction, Purple launch/destruction and Toji mortal damage.
- E05: 0; do not fabricate a good physical-hit shot from dark/ambiguous village footage simply for quota.

Exactly **24 append-only short-action candidate assets** (3+4+7+10); see [authoritative supplemental source manifest](2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json) for all ids/timings, per-scene evidence labels and payoff functions. Some additional scenes are SOURCE_PLAN_ANCHORED, not yet frame-by-frame confirmed. Save new MP4s + JSON sidecars and a NEW `fishing-action-impact-index-v2.json` under existing Windows `generated/after transition hook/JJK - Season 02 - Episode 0N/` folders.

**Preservation:** Existing original 41 V1 video bytes, sidecars, original episode sources, `scene-bank-index.json`, highlights/AMVs, source dialogue, publishing and YouTube must remain unchanged. This is an added raw-source pickup bank, not completed Fishing edits. Original 1× audio/video only, 2–25sec source windows, no baked-in music, captions, grading or transition effects. No title/beat is assumed viral or rights-cleared.

## Validation / deployment state

**Initial status: CODE STAGED IN GITHUB, NOT YET CLAIMED ON WINDOWS.** Exact-manifest GitHub control action `media.fishing-action-pickups.export` calls `POST /api/v1/media/fishing/action-pickups`. Need passing guarded updater tests + correct deployed SHA, then E01–E04 Windows terminal HTTP200 exports with actual per-file durations/hashes. Rerun independent readback on every file; verify 41 original hashes remain unmodified. Only after those receipts are collected can the V2 pickup materials be described as delivered. Even delivered raw previews require exact impact-frame/audio and actor/dialogue QA before Fishing editing. No uploads.
