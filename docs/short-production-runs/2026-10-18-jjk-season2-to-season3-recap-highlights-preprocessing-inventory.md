# JJK Season 2 → Season 3 dual-lane recap + highlights rollout — processing inventory

**Date:** 2026-10-18. **New user decision:** Begin with **JJK Season 2 Episode 1**, produce an original high-quality **episode recap series + standalone Highlight Shorts** for each episode, continue through the remaining Season 2 and then Season 3 in story order. Existing six-part S03E12 Sendai recap collection and scheduled publication are separate completed work and must not be overwritten or published from this inventory task. The user is needed primarily for final visual review and Studio publication; source discovery/preprocessing reuse, planning/rendering/QA/host-visible delivery is agent owned with appropriate owner locks. Preserve distinct Highlights and Recaps folders (see `docs/MEDIA_COLLECTION_FOLDER_NAMING.md`).

## AUTHORITATIVE LIVE P03 WORKFLOW READBACK — as of 2026-10-18

The `episode.status` API was queried fresh for all 22 successfully registered Season 2 sources using the existing read-only GitHub control-agent bridge issues. (S02E22 has no working registered source because its local MKV is corrupt.) The status is a **P03 preprocessing workflow status, NOT an assertion that a finished recap/Highlight exists**.

| Episode | SourceContent ID | Persisted preprocessing status | Audio | Video | Proxy | Verified transcript | Episode intelligence |
|---|---:|---|---|---|---|---|---|
| S02E01 | 86 | **READY / PREPROCESSING_COMPLETED** | ✓ | ✓ | ✓ | ✓ | ✓ |
| S02E02 | 87 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E03 | 88 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E04 | 89 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E05 | 90 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E06 | 91 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E07 | 96 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E08 | 97 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E09 | 92 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E10 | 98 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E11 | 99 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E12 | 100 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E13 | 101 | **FAILED at ANALYSIS_PROXY (8 retries)** | — | — | — | — | — |
| S02E14 | 102 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E15 | 103 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E16 | 104 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E17 | 93 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E18 | 105 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E19 | 106 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E20 | 107 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E21 | 108 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |
| S02E22 | — | **INGEST BLOCKED: corrupt local MKV** | — | — | — | — | — |
| S02E23 | 109 | WAITING_FOR_CAPTION_VALIDATION | ✓ | ✓ | ✓ | — | — |

**Counts:** 21/23 episodes have the expensive source audio, video and analysis proxy artifacts complete (one of these 21, S02E01, also has verified captions and episode intelligence); **20/23 WAIT on caption validation** despite cached audio/video, **1/23 S02E13 FAILED**, **1/23 S02E22 corrupted input, no valid ingest**. Source86 `discoveredCandidateCount=4`, `READY`, `PREPROCESSING_COMPLETED`; it is eligible for new editorial work, NOT automatically four upload-ready Shorts. No production automatically started during this inventory request.

**Live read-only receipt mapping:** S02E01–E10 fresh statuses [#4644](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4644) through [#4653](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4653) in episode order (note source IDs are NOT all contiguous); S02E11–E21 and E23 fresh statuses [#4654](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4654) through [#4665](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4665), with Episode 17 at issue #4660, Episode 23 at #4665. All 22 returned HTTP200 from actual persisted workflow status on 2026-10-18. S02E13 #4656 `FAILED`, `retryCount=8`, exact block `sourceDurationSeconds=1436.660, proxyDurationSeconds=1435.132`; retry needs bounded proxy duration handling and provenance-preserving repair instead of blindly repeating the same failed encode. S02E22 old [#537](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/537) FFprobe EBML header parse FAILED, 'Invalid data found when processing input'; ingest #515 and #1033 failed HTTP500. Requires a genuine valid replacement file; DO NOT launch GPU/reprocess a corrupt MKV.

## Next production sequence when user asks to proceed

1. Begin S02E01 source86: reuse transcript corrections, authoritative voice timing, visual/shot preprocessing and cached editorial intelligence. Audit candidate/anchors/story coverage to create an engaging episode-accurate recap Parts 1..N (N based on episode narrative, not forced six), plus separate original commentary-led highlight options. Produce **first-run near-review-quality** outputs in native-square style, 2D anime thumbnail treatment and smooth centered 3–4s AML opening with text shadow on future renders; no retroactive edits to S03E12 originals. Publish decisions and rights checks remain with user.
2. Do not needlessly re-run full WhisperX or video preprocessing on E02–E12, E14–E21 and E23. Work on pending captions safely (source word corrections, context, ASR) using the cached source timestamps; verify before displaying any original spoken-word subtitle. Then pursue editorial intelligence and recap/highlight production in episode order, with automatic local delivery to human-readable `generated/recaps/JJK - Season 02 - Episode 01` and `generated/highlights/JJK - Season 02 - Episode 01` folder families (depending on selection/QA).
3. Treat E13 proxy mismatch as a focused deterministic engineering blocker; treat E22 bad local file as an external source-replacement blocker. Don't equate ingest success with readiness, don't mark caption-waiting episodes READY, don't count generated candidates as completed videos.
4. Continue through S2E23 then S3 in episode order, checking actual current source mappings and completion states again when approaching those episodes. Separate release strategy from rendering: YouTube Analytics only when deciding the editorial plan and publication schedule, NOT while merely rendering a locked plan. Handle highlights and recap as distinct workstreams/collections with exact source-episode metadata, filenames may retain internal identifiers.
5. Reuse serialized local media worker, bounded retries, verified Windows-visible local artifacts, no unnecessary paid GPU idle. User's just-scheduled S03E12 playlist and manual Related Video linking after the six are public remain independent.

**No new preprocessing, paid GPU, new render, YouTube write or cross-owner code change authorized by the inventory question.** This record is a scoped read-only inventory + new user production direction.
