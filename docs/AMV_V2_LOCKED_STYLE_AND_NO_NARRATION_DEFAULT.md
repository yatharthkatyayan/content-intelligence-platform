# AMV V2 — owner-locked style, source dialogue, and narration policy

**Owner approval:** 2026-10-23 after watching the actual Windows Episode 2 Highlight 05 r2. **Status: production creative defaults LOCKED** for new AMV V2 Highlights (and new AMV V2-branded edits only). The approved reference is `generated/videos/source87-jjk-s02e02-highlight-05-amvv2-novo-smaller-transparent-logo-larger-captions-pilot-r2.mp4`, SHA256 `8c6f68390ca463f38a59c781ca0c6edf6a524d957b5707b62eec4930134209a2`, 64.523 seconds, 1080×1080. Terminal render #6438; independent host metadata/audio/frames #6439–#6443. The owner explicitly said **r2 looks good**. Do not continue calling it provisional.

## Locked production settings

| Setting | Owner-approved AMV V2 |
| --- | --- |
| Request `amvStyle` | `AMV_V2` |
| Picture grade | Whole-film `PREMIUM_SDR_BOLD` (same as AMV V1), no conflicting per-scene grade |
| Format | `NATIVE_SQUARE_1080_CAS018`, native full-bleed 1080×1080, shot-aware `COVER_CROP` |
| Dub audio | Preserve natural source 1.0×, all meaningful lines, battles, reactions, impacts and aftermath |
| Caption preset | `AMV_V2_KINETIC_CENTER` |
| Caption font | **Montserrat ExtraBold, 40px**, uppercase original English dub, x=540/y=562, restrained dark outline/shadow, 95→106% glyph zoom and brief fade; pixel-width wrapping/safe area |
| Caption clocks | Verified source-aligned word times only; CC text reconciled against native dubbed English and actual phonetics (CC alone is not word timing authority). Never silently omit audible dialogue |
| Watermark style | `AML_NEON_BRUSH_GLITCH`, original approved **2172×724** transparent PNG (SHA256 `c7ae595fc9798c832cea2d9d64712ed8aae415aeb55d7eebeef7e1d75cb4e658`) |
| Watermark size and alpha | **390px wide, 60% total composited alpha** (including shadow/glitch), positioned bottom-center 42px above bottom |
| Watermark timing | Enter **5.0s**, brief ~0.31s Glitch Shift entry, remains stable/sharp and subdued until exit, disappears at **9.0s**, total presence 4 seconds; no persistent older `channelBrand` top-right logo simultaneously |
| Narration | **OFF BY DEFAULT** for all new Highlights. Use only when essential context cannot be conveyed by the selected original-dub dialogue and motivated source video. No filler narration, scene-by-scene recap voice, or narration over meaningful source performance |
| Release | Review source masters separately in Windows `generated/videos/`; after owner approval new Highlights go only to `generated/highlights/{Anime} - Season {SS} - Episode {EE}/`, not `generated/final/`. Preserve historical archives |

**Exception gate for narrator use:** Before adding an original narration scene, document (1) the exact missing causal story element, (2) relevant source dialogue/context and why source-only editing can't deliver it, (3) minimal original added commentary, (4) on-screen-caption exact voiceover match, (5) source visual and original-audio handoff. If story remains intelligible without the VO, remove it. Application render code does NOT silently delete intentionally planned narration; the editor/planner must apply this rule.

## Engineering enforcement and compatibility

`media-worker/app/main.py::CreativeRenderRequest.lock_owner_approved_amv_v2` locks `sourceDialogueCaptionPreset=AMV_V2_KINETIC_CENTER` and defaults the approved watermark `AML_NEON_BRUSH_GLITCH` for requests explicitly declaring `amvStyle=AMV_V2`; it prevents simultaneous old persistent top-right `channelBrand`. Renderer original-PNG SHA and dimensions are checked before processing. The subtitle renderer has the locked 40px font; watermark renderer scales original once to 390px and composites at 60% alpha. `test_amv_v2_owner_lock.py`, `test_caption_renderer.py`, and `test_aml_neon_brush_production.py` check these. Legacy requests with `amvStyle=DEFAULT`, previously completed artifacts, and earlier opt-in standalone AMV experiments are unchanged. Do not switch the **global** non-AMV renderer default.

## Next approved production scope — JJK source87 Episode 2

Owner approved rerendering the remaining **four distinct E02 Highlights 01–04** in this locked V2 style, with no narrator unless demonstrably necessary, original English-dub CC/ASR reconciliation for every included native line, and **one immutable new output per Highlight**; previous E02/E03 MP4s and folders must not be overwritten. Reuse episode P03/WhisperX caches and source 87 SHA, old original render plans, shot proof, and exact root source. For each separately ensure complete utterance boundaries, including previously omitted CC dialogue and silent impact/action/reactions, by actually checking cut windows and word coverage before dispatch. Refrain from unverified captions, speculative corrections and unsourced/overlong footage.

**Validated precedent:** Episode 2 H05 owner-approved r2 [run ledger](short-production-runs/2026-10-22-source87-episode2-highlight05-amvv2-neon-brush-single-pilot-run.md); earlier E02 five archived original edits [ledger](short-production-runs/2026-10-20-source87-episode2-all-amv-highlights-and-corner-identity-run.md). **QA gates**: guarded deployed worker SHA, signed-off source windows, exact caption tokens and word clocks, one Windows worker render, real final MP4 SHA/frame/duration, AAC packet gaps/loudness, visually sampled 5–9s watermark and caption safe area, owner playback approval before archival/publishing.

**Narration exception software guard (2026-10-23):** The `CreativeRenderRequest` now adds optional `amvV2NarrationJustification`. Explicit `amvStyle=AMV_V2` with a narration scene that has generated `voiceoverText` fails request validation unless a **specific causal-context justification of at least 80 characters** is supplied. It does not automatically add narration or rewrite scripts; the producer still chooses whether to include it and validates meaning. Tests in `media-worker/app/test_amv_v2_owner_lock.py`. This follow-up guard was committed after the first H01/H03 native-original master render and must be safely guarded-deployed **after current E02 jobs finish**, not while Windows is actively rendering. Historical non-V2 requests untouched.

**Windows deployment proof:** The follow-up explicit narrator-exception software guard described above is no longer just staged. Guarded [Windows terminal #6484](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6484) verified **deployed SHA `772525f4af5b8d85690a874a92736362c3a9c84f`**, IDLE/healthy full stack and completed relevant build/tests on 2026-10-23. This is the active AMV V2 production default. The four newly rendered source87 Episode 2 H01–H04 review videos all have zero generated voiceovers; output checksums and individual QA are in [episode run](short-production-runs/2026-10-23-source87-episode2-remaining-highlights-amvv2-run.md). Historical media remains immutable.

## 2026-10-23 H05 optional phonk audition (not a new AMV V2 default)

After approving the locked no-narration H05 r2, the owner asked to **audition one trending phonk background bed** instead of the previously considered source music removal. This is a **single-video optional soundtrack experiment**, NOT authorization to add phonk to all V2 highlights or replace archived videos. The original 1× dubbed voices, impacts and sound effects remain authoritative and intelligible; chosen song must be low-volume and ducked during dialogue, possibly slightly louder only in speech-free impact segments. Licensed/permissioned audio required for locally rendered output; YouTube Shorts music picker and external burned-in track have different music-rights consequences. Song shortlist, web trend evidence, original r2 SHA and future mix QA gate recorded in [H05 original single-pilot run](short-production-runs/2026-10-22-source87-episode2-highlight05-amvv2-neon-brush-single-pilot-run.md). No chosen song, no new mix or MP4 yet.
