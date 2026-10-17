# Episode Recap Series — chronological multipart Shorts alongside Highlights

Date: 2026-10-16. Status: USER PROPOSAL / DOCUMENTED DESIGN ONLY. No code implementation, final CreativePlan, rendering, queueing, paid processing, YouTube scheduling or upload.

## Intent and two independent formats

The user wants to tell the full important story of **one episode across a numbered, connected series of recap Shorts**. Start Part 1 at the opening and meaningful buildup, Part 2 continues the events that Part 1 ends on, then Parts 3...N follow the episode through its real conclusion. Narration explains necessary context, character motivations, consequences, relationships and events between selected on-screen scenes. Show important genuine moving anime moments and source original English-dub acting as selective dramatic anchors. "Cover the whole episode" means comprehensive **meaningful plot coverage**, NOT reproducing every minute of copyrighted footage or replacing the episode in sequential source-only fragments.

This is **additional** to, NOT replacing, weakening, pausing or converting the present highlights: independently compelling Uro, Ryu, Kurourushi, Yuta/Rika, quiet character moments, comedy, mysteries etc still get independent cinematic Shorts with their own hooks, commentary, payoffs and QA. Highlight and recap may legitimately reuse some footage, but their audience promise, script/angle and editorial form are distinct.

### Format comparison

| | Current Highlight / Moment Hook | New Recap Series |
|---|---|---|
| Selection | Independent high-potential mini-stories from episode | All major chronological episode story beats |
| Scope | One cinematic moment / character POV / fight / atmosphere | Entire episode through connected Part 1...N |
| Narration | Selective interpretive/commentary; source action/voices dominate | Narration-led explanation of causality, dialogue/acting selectively preserved |
| Order | May reorder receipts deliberately | Main episode causality/time in correct order across all parts |
| Closure | Self-contained payoff | Each part has a meaningful local turn plus a continuation; last part resolves episode |
| Dependencies | Per Short only | Series bible + part plan + adjacent-part/whole-series coverage proofs |
| Number | All truly excellent qualifying highlight ideas | Enough chapters to cover every important narrative beat, no predetermined fixed part count |
| QA | Independent every Short | QA for each part AND full sequential series QA |
| Publishing | User-only manual Studio | User-only manual Studio + consistent Part N/N titles and playlist navigation |

## Verified repository baseline and architectural gap

- Active branch feature/engagement-bait-cross-episode-render is ahead of stale main (about 3888 commits at this review); seven branches inspected. The active source119 owner issue #3486 records accepted Uro v4, not an authorized new recap render.
- The existing Java enum at src/main/java/com/yatharth/contentplatform/source/anime/AnimeShortMode.java already defines EPISODE_RECAP at approximately target 145s / maximum 175s for **one output**. Existing single-video episode recap prompts in content/moment/strategy/AIMomentStoryStrategist.java, content/moment/script/AIStoryScriptWriter.java and content/moment/creative/AICreativeDirector.java target **one compressed setup-to-payoff story**. SourceSegmentController.java::animeRecapCandidates creates one all-segments candidate. None inspected provides episode-level series identity, episode-beat coverage ledger, ordered multi-part boundaries, shared continuity, part index/total, deduped source beat assignment, or complete ending assurance. DO NOT claim the new format is already implemented.
- Reuse the actual working source fingerprint, P02 moving analysis proxy, P03 whole-episode source-dub READY, verified source-word timing where selected, shot/preprocess caches, Story/CreativePlan, Kokoro TTS, deterministic caption rendering, square-frame/scene grade and source scene selection, persistent serialized media queue, renderer and source-video QA. No repeat episode-wide WhisperX merely for this new format.
- Earlier docs favored non-recap cinematic arguments. User's newer explicit instruction now adds the recap SERIES as a second supported content identity, while preserving previous Highlight strategy and its accepted files.
- Read source instructions and recent Uro failures: AGENTS.md, docs/AGENT_BOOTSTRAP.md, docs/PHASE_RULES/INDEX.md and global contract; relevant docs/ANIME_SHORT_CREATIVE_WORKFLOW.md and docs/SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md sections; existing P04/P05/P06, Uro revision retrospective, current source state and relevant current Java enum/controllers/script/strategy/director. Large historical references were consulted selectively, not read exhaustively. No continuous full-episode audio/video watch is claimed.

## Recommended series workflow — no render until approved

### R1: Episode-wide chronological source understanding

Watch the **entire moving episode proxy with original audio** and reuse the corrected full transcript. Unlike highlight candidate detection, recap cannot choose only viral moments. Inventory setup, character introductions, antagonists, motivations, relationships, fights, tactics, reactions, power/ability explanations, emotional pauses, reversals, world stakes, aftermath and transitions. Retain actual story chronology and source timestamps, no invented plot/canon.

Create EpisodeBeatLedger: each beat has beatId, episode start/end, speaker/addressed character, visible actors and shot evidence, actual canon event, causal stakes, emotional weight, importance level MUST_COVER / BRIDGE_WITH_NARRATION / OPTIONAL, and assigned recap part. Keep all high-importance events, including quiet/non-action sections. If audio/video source proof missing, do not claim VERIFIED.

### R2: Whole-episode story map before dividing into parts

Build full source-correct narrative spine first: episode beginning/premise -> conflicts -> major developments and motivations -> twists/reversals -> payoff/resolution. Divide at **meaningful story chapter boundaries** instead of splitting every fixed 3–5 minutes of source. Every important beat belongs to exactly one primary Part N, with brief labeled callbacks allowed in later parts only where needed. Track chronological [episode source start, source end] for each part and explain how omitted time is causally bridged. Last part must cover the true ending. Check no major characters, confrontations or consequences disappear just because less action.

First heuristic for a ~28.5-minute episode: approximately **5–8 parts**, each often **75–150 seconds** if story earns that duration, but let full source define part count and length. Do NOT pad: shorter parts are fine. Keep individual Shorts <=180s. Do not mechanically apply existing single-video EPISODE_RECAP target 145 / max175 to every new recap part. Do not create a 28-minute near-copy via source-only concatenation.

### R3: One authoritative EpisodeRecapSeriesBible and every part plan

Before scripting Part 1, record authoritative: sourceContentId / fingerprint / language / edition, seriesId and revision, full chronology, glossary/character relationship introductions, ordered canon beats and major spoilers, assigned Part 1..N ranges and beat IDs, cumulative coverage, voice/tone, subtitle and 1080x1080 framing style, title convention, planned last episode payoff and source citations.

Each EpisodeRecapPartPlan stores seriesId, partNumber, totalParts, episode in/out and distinct beatIds, why the part is needed, intro/callback to previous part, immediate scene-grounded hook, original narration plus selected source audio moments, exact source scene ranges, shot character/addressee identity, visual/frame/grade/caption/audio intent, natural local ending and true continuation point, duration estimate, quality/word-clock status and eventual immutable filename/hash. Each part is independently understandable but rewarding in a series.

### R4: Narrator/scene editorial rules

Use a **narrator-led, vivid, causally explanatory story** rather than a boring Wikipedia event list or merely source re-upload. Narration adds what cannot be conveyed efficiently by the short chosen footage: who did what and why, power/relationship relevance, consequence of each reversal, timeline/compressed gaps. Use selective real moving anime action, reactions, comedy/quiet atmosphere, and original English-dub speech where it is the emotional payoff, with natural 1.0x anime audio and precisely timed original dialogue captions. Generated TTS and synced phrase captions stay visually distinct. Respect anime's established names, exact source speaker/addressee, and separate grounded analysis from speculative theories. Do not over-narrate the actual dubbed acting.

Part opening has a meaningful current-stakes image/hook within ~1–2 seconds. Use a modest visible Part N/N badge, no long identical intro. If needed use only a compact one-line "Previously..." reminder (not a full reused scene). Close each part on a **genuine story turning point** or tension the next part will answer, not a fake unrelated cliffhanger. Final part provides a full episode resolution and true future hook if source supports it. Originality must be meaningful: narration and scene interpretation/selection are not a guarantee of fair use, rights or Content ID clearance.

### R5: Source119 JJK S03E12 possible six-chapter SKETCH — NOT APPROVED TIMELINES

Episode source119 has a cached ~1710.059s proxy (28m30s), approved full-episode P03 corrected English dub and source/shot artifacts, previously reused for independently scored Ryu and Uro highlights. Earlier episode evidence includes still-image surveys and limited windows; it does NOT prove the episode has been watched continuously with audio for recap segmentation. Therefore possible chapters below are **illustrative only**, may reorder/change after real watch:

1. Episode stakes, Yuta's role and initial Kurourushi danger / action.
2. Result of that conflict and Uro introduction, sky manipulation, past/Fujiwara grudge.
3. Ryu enters and the evolving Yuta / Uro / Ryu rivalry and desires.
4. Multi-party escalation and the disrupted Domain confrontation.
5. Rika/Yuta teamwork, consequences and pivotal fight reversals.
6. Actual climax, aftermath and what the episode changes going forward.

These are thematic hypotheses, not claims that all corresponding scenes occur in exactly this order or fit into six natural parts. The mandatory R1 watch may produce five, seven, eight or another sensible number. Every meaningful subplot and ending must be reconciled from actual source. **Do not create Part 1 script/render from this sketch alone.**

### R6: Pre-render and post-render QA so Uro repeated revisions are not repeated

At series planning gate: verified full source moving watch, complete chronology, mandatory beat coverage with no unexplained gaps, justifiable part order/length/ending, no spoiler prematurely stated, no overlap confusion with Highlight lane.

At each part P04: beat novelty, verified speakers/addressees and narrator claims, source evidentiary receipts, hook, complete causality/local turning point, no repeated VO information and an independently reviewed weakest five seconds. Every part should stand alone but make next part feel relevant.

At P05: full visual actor/source interval start/mid/end/cuts and framing identity, complete selected original utterances and verified native captions, exact Kokoro/caption syncing, 1080square actor faces unobstructed, per-scene vibrant but source-faithful color, consistent music and voice, no unauthorised clip swaps. Whole series continuity plan is reviewed before first part render.

At each part P06: actual MP4, SHA, dimensions, AAC/PTS/loudness, frame/cut/color/caption inspection AND full uninterrupted final audiovisual listening/viewing before claiming full-AV approval; if unavailable explicitly report FULL_AV_LISTENING_NOT_VERIFIED and don't inflate sample QA. Existing quality threshold overall >=8.5, hook >=8, pacing >=8, zero blocking defects remains relevant. Preserve immutable previous versions. Upon finishing Part N, audit accumulated Part1..N coverage; after last part watch the entire sequential series and confirm genuine start-to-finish full-episode narrative completeness.

### R7: Two product lanes and manual YouTube handling

Existing Highlights continue without waiting for recap scripts. Share source-proxy and P03 caches; do not create duplicate episode ASR or duplicate each other's editorial jobs. Persist separate recap series/part IDs, states, lineage and per-part independent render jobs (existing serialized DB media queue and bounded retries; no Kafka). A suggested future idempotency key is (sourceFingerprint, seriesRevision, partNumber). Schema migration/Java changes depend on actual code/persistence audit, not part of this design commitment.

Use distinct recap naming/metadata, e.g. "JJK S03E12 Recap — [specific turn] | Part 2/6" and user-managed playlist. Each part's description identifies current segment; prior/next links only after actual URLs exist. User alone uploads, schedules, updates metadata and publishes in YouTube Studio (the existing manual-only policy). Prefer preparing all outlines and the next ready part before the first one is manually published to avoid a series that stops halfway. Avoid flooding or claims that release cadence guarantees Shorts distribution. After publication use read-only metrics to measure recap parts as a distinct format versus independently published Highlights: part-to-part continuation/retention, actual first-seconds swipe behavior, completion, comments, shares and subs. Do not compare metrics without equal observation windows.

## Proposed implementation stages AFTER user approves the concept

1. Editorial design approval of dual lanes, narrator/visual format and series continuity rules (THIS DOCUMENT ONLY).
2. SOURCE119 full episode moving/audio read and complete EpisodeBeatLedger + authoritative series bible + **all parts mapped** (no render, no duplicate expensive preprocessing).
3. Audit live Java legacy EPISODE_RECAP and relevant persisted media/CreativePlan types; add distinct series orchestration/model/part status + tests; preserve old Highlight lane; no paid GPU. Prefer shared existing renderer/TTS/ASS/shot visual pipeline.
4. Write full Part1 original narration and CreativePlan using complete series knowledge, inspect all source scenes, approve with rigorous P04/P05 before single controlled Part1 render.
5. Real end-to-end Part1 viewer/audio/technical QA, then generate later parts from the shared bible with coverage and transition validation; confirm the last part finishes episode.
6. Prepare user-only Studio playlist/metadata/links and analyze subsequent real performance separately. No platform YouTube writes.

This is **planning only**. No user permission implied to alter code, deploy services, run the media worker, publish or re-render accepted v4/Ryu files. User feedback should refine the concept before implementation.

## 2026-10-17 current episode concrete blueprint — SOURCE119 SIX CONNECTED PARTS (PLAN ONLY)

The user now explicitly asked to **lay out the recap plan for current JJK S03E12 sourceContentId119**. Source-specific six-part breakdown, timestamp navigation, chapter intros/endings, full chronological beat-coverage matrix, reuse/renderer architecture and special claim risk are persisted in [2026-10-17 source119 six-part Sendai Recap blueprint](short-production-runs/2026-10-17-source119-sendai-recap-series-editorial-blueprint-v1.md) (commit `b4eb54c732b814c2d74f9024c344339fb57e327a`). This takes the earlier R5 **illustrative six-chapter sketch** to a specific editorial proposal; it is still **NOT source-audited locked cuts or six accepted final scripts**. Proposed navigation: Part1 Yuta/civilians/Kurourushi `0–275s`; Part2 Uro sky/grudge `275–475s`; Part3 Ryu first assaults and dessert motive `468–795s`; Part4 five-minute full Rika, escalating three-way combat `790–1098s`; Part5 Domain attempt, Kurourushi return/collapse and burnout `1097–1216s`; Part6 decisive Yuta/Ryu battle, mercy and points `1216–1620s`. Preserves all 12 intelligence beats, original source audio where critical, distinctive episode-summary continuity, authentic episode ending and existing separate highlight program.

**P01 Google live freshness receipt:** newly called `NEXT_SHORT_START` [#4473](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4473) HTTP200 `apiDirectResponseVerified=true` from 2026-10-17T12:48:38Z–12:48:43Z; NOT clearance for later Part1 start or future publishing schedule. Crucial source119 Kurourushi upload remains privately region-blocked, owner Studio reports `audio visual copyright`; episode recap publishing therefore has high **rights uncertainty** and must not be treated as fair-use-proven, safe to post, or a way around Content ID. Do not rewrite copyrighted whole episode frame-for-frame; rely on meaningful original commentary and rights-cleared visuals and review permission/legal basis. Pilot Part1 rights gate precedes batching. **No code/worker, render, deployment, Studio upload or schedule implied.** Full moving/audible source re-review required before episode beat/cuts approved. Single-writer highlight ownership unchanged.

## 2026-10-17 implementation authorized and first additive slice DEPLOYED

User explicitly authorized Java code changes for source119's connected Part1..6 series (separate from Highlights), with **short viewer CTAs about the next part/channel**. First source-compatible JPA/Flyway V41 + GET/POST blueprint registration, persistent series/ordered parts, source/P03 READY/coverage/timing validation and CTA policy are implemented and deployed at `03a15b8d945d533900629813e271bc6b33c9cb32`, guarded updater [#4480](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4480) and real deployment readback [#4484](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4484); 185/185 focused Spring tests PASS, runtime health PASS. Exact six-part DRAFT JSON [source119 request](short-production-runs/2026-10-17-source119-six-part-recap-series-draft-request-v1.json), authoritative details and still-unimplemented pipeline integration [source119 editorial blueprint](short-production-runs/2026-10-17-source119-sendai-recap-series-editorial-blueprint-v1.md). The legacy Java `EPISODE_RECAP` still exists and means ONE recap Short; the NEW controller is the multi-part series orchestrator **DRAFT registration slice only**, not the entire production pipeline. Part1–6 actual scripts/scenes/renderer jobs not produced.

**End CTA design:** Parts before finale say `Look for Part N on the channel. Follow for the next chapter.` until the next public part is independently verified, then may say `Part N is on the channel. Go watch what happens next.`; last part ends with `Want more Jujutsu Kaisen stories? Explore the channel.` TTS/phrase captions must use exactly identical CTA text, 1080×1080 lower/edge-safe treatment, not a central face-obscuring card or 10s repeated outro. Future CreativePlan integration must enforce <=180s inclusive. No arbitrary announcement of not-yet-published parts.

**Rights-specific correction:** User asked to place narration over music and make cuts to 'bypass copyright'. Do not build fingerprint/content-ID bypass logic, misleading rights claims or uploads intended to evade restrictions. Independently rights-cleared music/media, original creative graphics, and genuine analysis/narration can be used; altering copyrighted anime footage is not automatically authorized. The user remains sole YouTube Studio uploader/checker. Kurourushi Studio audiovisual copyright/region restriction remains separate channel evidence; source119 recap rights provenance pending, not falsely cleared.

### 2026-10-17 latest actual series state (supersedes earlier PLAN ONLY)

After user approval of implementation, additive Flyway/JPA service and control bridge were deployed on the active branch. **Series `sendai-recap-r1` exists in the live application**, `seriesId=1,sourceContentId=119`, six persisted DRAFT parts IDs1–6, each chronologically assigned the 12 mandatory story beats exactly once, validated by actual HTTP201 create [#4490](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4490) and independent HTTP200 readback [#4491](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4491). New preflight automatically triggered for registration and passed direct Google Data+Analytics at 2026-10-17T13:24Z. The second guarded local updater [#4489](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4489) reports deployed SHA `d1c0b010d452b9957b39fd976d1fe5beaf421b81`, Spring185/185 focused tests PASS and healthy stack. Parts have default truthful final CTA to look for next chapter / follow; finale points to further channel stories; outroNarration=outroCaptionText. No rendered parts, next stage needs verified moving/audio source, full original P04 scripts, series P05 CreativePlan/TTS/renderer hookup and per-part actual QA, user-only Studio publishing. The user-requested copyright-bypass mechanism is not implemented; soundtrack edits are not rights clearance.
