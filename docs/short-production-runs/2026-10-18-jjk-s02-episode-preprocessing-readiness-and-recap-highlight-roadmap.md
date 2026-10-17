# JJK Season 2 Episode Inventory — live authoritative status (2026-10-18)

Source of truth: current persisted `episode.status` JSON via local control agent for episode 1–21 and 23; separate live ingest+inspect error receipts for Episode 22. All requests were READ-ONLY; no queueing or preprocessing was initiated in this inventory turn.

**Confirmed totals:** 23 episodes accounted for; **1 fully READY**, **20 waiting caption validation** (expensive analysis-proxy/audio/video already complete), **1 failed analysis proxy** (Ep13), **1 not ingested because corrupt local media** (Ep22). Do NOT report Episodes 2–23 as ready for production. All available cached fingerprints and assets should be reused; idempotently resume validation where safe, do not reprocess expensive audio/video.

| S2 Ep | SourceContentId | Authoritative status | Notes |
|---:|---:|---|---|
| 01 | 86 | `READY` | Preprocessing complete; transcript verified; intelligence complete |
| 02 | 87 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 03 | 88 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 04 | 89 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 05 | 90 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 06 | 91 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 07 | 96 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 08 | 97 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 09 | 92 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 10 | 98 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 11 | 99 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 12 | 100 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 13 | 101 | `FAILED` | Analysis proxy failed: source 1436.660 sec vs proxy 1435.132 sec; audio/video not complete |
| 14 | 102 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 15 | 103 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 16 | 104 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 17 | 93 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 18 | 105 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 19 | 106 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 20 | 107 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 21 | 108 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |
| 22 | — | `NOT_INGESTED` | Media file invalid Matroska EBML header; both ingests returned HTTP500 |
| 23 | 109 | `WAITING_FOR_CAPTION_VALIDATION` | Proxy, audio and video complete; captions/transcript not verified |

### Evidence and blockers

- Ep1 `sourceContentId=86`, `READY` at `PREPROCESSING_COMPLETED`; proxy, audio, video, transcript verification and intelligence timestamps all persisted. Live GET receipt [#4644](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4644). Episode1 is the correct first production episode for the new recap+highlight paired workflow.
- Ep2–12, Ep14–21, Ep23 are each `WAITING_FOR_CAPTION_VALIDATION`; verified audio, video, proxy creation complete but `transcriptVerifiedAt=null`, `intelligenceCompletedAt=null`. Live GET receipts [#4645–#4653](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4645) and [#4666–#4677](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4666). The previous source87 caption verification/pass work in another phase may exist; the persisted workflow state is still waiting, so reconcile truth before promoting.
- Ep13 `sourceContentId=101` `FAILED` at `ANALYSIS_PROXY`: local worker rejected mismatched episode/proxy duration source=1436.660s vs proxy=1435.132s (~1.528s). Live GET receipt [#4668](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/4668). Fix proxy duration/decoder alignment carefully and retry only failed stage, preserving source.
- Ep22 prior ingest attempts [#515](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/515) and [#1033](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/1033) failed HTTP500; inspect [#537](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/537) diagnosed EBML header parsing failed / invalid MKV first byte, likely corrupt/nonvideo file. No confirmed `sourceContentId`; do not infer successful ingestion or requeue it without repairing/replacing the source media.

### User-approved next production direction

- After scheduling the existing JJK S03E12 six-part Sendai recap, user says 'starting next, recap + highlight combo from Season 2 Episode 1, then complete Seasons 2 and 3.' Preserve original separate Highlights and episode-recap workflows. Produce both paired outputs per episode, fully user-visible human-readable `generated/recaps/JJK - Season 02 - Episode 01/` and `generated/highlights/JJK - Season 02 - Episode 01/`, not DB-ID folder names.
- Use `Season 2 Episode 1` as the **first paired editorial/creative plan** after confirming source cached episode intelligence, dub alignment, source rights, viewable output. Do not re-ingest or replay heavy P03 preprocessing because source86 is READY.
- Distinguish completed episode-level preprocessing from finished Shorts: `READY` means inputs are prepared, NOT that a new recap/highlight pair was rendered or published.
- Each NEXT creative planning decision can use fresh direct YouTube Data/Analytics, but after locking a CreativePlan `media.render-repo-file`, local QA, finishing, and archive must never be gated on YouTube Analytics outages. Target first-pass near-release quality, square/appropriate output, future centered 3–4sec eased AML brand intro, original captions/voice fidelity, coherent full-story recaps and unique compelling Highlight hooks.
- For the remaining Season 2 sources, unblock caption validation using existing caches; Ep13 requires proxy repair and Ep22 replacement of corrupt media. Keep publication, copyright/rights and user Studio review separate.

### Sources

Current GitHub branch `feature/engagement-bait-cross-episode-render`; current episode status receipts above. Inventory refreshed 2026-10-18; no production changes made by this check.
