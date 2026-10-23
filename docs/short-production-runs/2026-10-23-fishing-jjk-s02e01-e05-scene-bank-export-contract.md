> **2026-10-23 V2 SUPPLEMENT — CRITICAL MISSING IMPACT MATERIAL:** Owner has reviewed initial 41 and found Riko shot/fall (E03), Toji slashing Geto (E04), and other attack/hit/damage pickups insufficient or hard to find. **Do not change original 41 MP4s.** Add separate shorter action-specific original-source pickup assets in the **same** per-episode Windows folders with unique names and `fishing-action-impact-index-v2.json`, based on [24-candidate supplement](2026-10-23-fishing-impact-damage-action-pickup-supplement-v2.json). Existing 41 source-preview records remain immutable. The owner wants the moment of *physical contact/violence* available for sound/motion/timing transitions, followed by **more anime source footage and story**, not whole independent 20s highlight clips. Exact source-frame probes show E03 Riko standing ~1265.389 and shot/fallen ~1276.338; E04 Geto bloody slash ~468.176 and down ~501.375. The supplement does not automatically accept quality, music usage or copyright. [Action-pickup audit and extraction evidence](2026-10-23-fishing-impact-pickup-audit-and-windows-export.md).

> **2026-10-23 OWNER CLARIFICATION — PICKUP ASSETS, NOT COMPLETE POST-HOOK SCENES:** The 41 hash-verified local `generated/after transition hook/` excerpts are explicitly **materials to LEAD INTO** the real anime portion after the external video and transition. They are not the full anime after-transition clip/payoff and their existing durations/endpoints are not binding. After choosing an external viral hook, an editor picks a suitable pickup excerpt and **CONTINUES through additional original anime source footage, acting/action/music and a genuine emotional conclusion**. Required sequence: **HOOK → TRANSITION → PICKUP → ANIME CONTINUATION → PAYOFF**. Keep all 41 Windows MP4s unchanged. See [first real viral hook options and E04 source continuation](2026-10-23-fishing-first-viral-hook-discovery-and-pickup-continuation.md), [canonical editorial rules](../FISHING_VIRAL_HOOK_ANIME_PAYOFF_2026-10-23.md).

> **2026-10-23 HOST DELIVERY VERIFIED — 41/41 CLIPS:** All five Windows episode exports returned terminal HTTP200; five separate new-idempotency integrity runs confirmed that all 41 existing MP4s matched original SHA256 hashes and durations without rerendering or changing source assets. Live deployed stack SHA `cc5da67708a085ce13918f31a2d6058e13f08563`. See [full five-episode, 41-file hashed source-bank delivery ledger](2026-10-23-fishing-jjk-s02e01-e05-windows-41-scene-bank-delivery.md). This supersedes the earlier "once code is tested/deployed" staging status below. Emotional and speech edit acceptance is *not* claimed; these are reusable raw source-preview assets, not approved finished Fishing Shorts.

# Fishing scene bank — S02E01–S02E05 extraction contract (2026-10-23)

**Owner request:** Discover emotionally effective post-hook anime moments from the first five episodes of Jujutsu Kaisen Season 2 and store original source excerpts under **Windows host** `generated/after transition hook/`. These are *assets for future hook matching*, **not finished Shorts**.

**Source catalog:** [41 editorial candidate ranges](2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json); this manifest is the immutable first discovery pass. The A/B/HOLD marks prioritize visual inspection only, never predict viewer emotions/virality. Its timestamps derive from previous repository-verified source clips, render plans and scene inspections. They are *exploration envelopes*, and exact word-safe boundaries/complete payoff still require playback and adjustment before a Fishing final render.

## Current inventory

| Source ID | Episode | Candidates | Important feelings/moments |
| --- | --- | ---: | --- |
| 86 | S02E01 | 6 | Geto's isolation, Gojo/Utahime humor, moral tension, Riko's fate, Q, Toji's threat |
| 87 | S02E02 | 7 | Toji's plan, Riko's normal life, Geto's reversal, Gojo classroom/combat humor, Kuroi's disappearance |
| 88 | S02E03 | 8 | Toji's sudden ambush, Gojo's defeat, Riko choosing to live, heartbreak and Geto's immediate grief |
| 89 | S02E04 | 11 | Toji/Geto action, Gojo returning, Red, Honored One, Purple, Toji's regret, cult morality |
| 90 | S02E05 | 9 | Geto's crisis, village trauma (HOLD), friendship rupture, Megumi/Tsumiki, Gojo's promise |

## Exact export behavior

Once **new worker + control-agent code is tested and deployed**, use **one episode per `[CONTROL]` issue**:

```json
{
  "version": 1,
  "action": "media.fishing-scene-bank.export",
  "idempotencyKey": "fishing-jjk-s02e01-discovery-v1",
  "args": {
    "repoFile": "docs/short-production-runs/2026-10-23-fishing-jjk-s02e01-e05-after-hook-scene-bank-v1.json",
    "episode": 1
  }
}
```

Repeat episode 2, 3, 4, 5 with correspondingly unique idempotency keys. The action is constrained to this exact committed manifest and five known local English-dub MKV basenames; no caller-selected paths, arbitrary media, shell, remote uploads or paid AI services. The renderer uses safe FFmpeg extraction, preserves original 1× episode video and native audio, re-encodes source-faithful H264/AAC MP4 **without music, captions, crop, AI narration, grade, added effects or baked watermark**; verifies duration, A/V, SHA256, emits independent sidecars and episode-level index. The files are candidate review assets and can be reused for multiple future hooks/music transitions.

Expected Windows folders:

```text
generated/
  after transition hook/
    JJK - Season 02 - Episode 01/  (6 MP4s + individual JSON + scene-bank-index.json)
    JJK - Season 02 - Episode 02/  (7 MP4s + individual JSON + scene-bank-index.json)
    JJK - Season 02 - Episode 03/  (8 MP4s + individual JSON + scene-bank-index.json)
    JJK - Season 02 - Episode 04/  (11 MP4s + individual JSON + scene-bank-index.json)
    JJK - Season 02 - Episode 05/  (9 MP4s + individual JSON + scene-bank-index.json)
```

**No file existence can be inferred from a commit or issue enqueue alone.** Each episode needs a terminal `httpStatus=200` local control response with actual file paths/hashes and a readback before claiming the Windows collection is present. No source source file or previously approved Short should be modified.

## Next QA after extraction

Review each clip's motion, dialogue boundaries, actual facial reaction/emotional payoff and possible music entrance; promote/tighten A candidates, repair/remap misleading or cutoff candidates and reject failing candidates. These are real audiovisual decisions; source-context alone is not sufficient. Selected final Fishing 10–15s viral hook + 15–20s anime experiment is **later scope**, not automatically authorized by exporting source assets.

**Rights reminder:** The underlying JJK footage and any viral hook or song remain separate copyright/licensing questions; excerpt creation or editing does not grant permission, remove claims or guarantee monetization. No YouTube publishing or Content ID workarounds.
