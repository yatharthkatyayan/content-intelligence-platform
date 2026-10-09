# Source95 Step16D — Original dubbed caption / source clip timestamp investigation

Date 2026-10-09. Branch `feature/engagement-bait-cross-episode-render`. Source: Jujutsu Kaisen S03E09, sourceContentId95/workflow32. Original two-pass 1,925 indexed WhisperX READY is immutable. Original source actor audio1, dub CC3 and accepted 16 recovered source-word captions are not being retranscribed.

## Existing issue and observed initial discrepancy

[Original issue #2331](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2331): the [two-scene original dub caption smoke render](2026-10-09-source95-step16c-native-caption-smoke-render.json) selected **4.180 + 7.125 = 11.305 seconds** of source video, but local original MP4 returned **12.223 seconds**, +0.918s. Real frame t3.916 still displayed `I'M NOT GOING TO` although actual source acoustic `deny` begins at source885.487, clip-relative3.737. Real captions burn and visible source shots DO work. PTS accuracy not yet certified from audio.

## Independent source-clip isolation — confirms inflation is per original clip, not concat

We generated only each existing original-source clip with unchanged original English audio + correctly source-aligned white words, G9 and exact real start/end, **without a second scene to concatenate**. These are *not* new full Shorts or source transcript imports:

| Render | Original source window | Intended seconds | Local render issue | Actual generated MP4 and metadata issue | Actual seconds | Difference |
| --- | --- | ---: | --- | --- | ---: | ---: |
| Yuji confession | 881.750–885.930 | 4.180 | [#2336](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2336) HTTP200 | [#2338](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2338) HTTP200; `source95-step16d-isolate-scene-0-original-audio.mp4` | **4.621** | **+0.441** |
| Judgeman verdict | 888.805–895.930 | 7.125 | [#2337](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2337) HTTP200 | [#2339](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2339) HTTP200; `source95-step16d-isolate-scene-1-original-audio.mp4` | **7.622** | **+0.497** |

Sum isolated outputs12.243s, within0.020s of concatenated12.223s, so concatenation is **not the main source of the ~0.9s inflation**. Even individually each source clip lasts ~0.44–0.50s longer than its true selected source interval. This is independent of actual word ASR confidence. Local `media.render-repo-file` returned rounded duration5s and8s for individual clips because `get_duration` rounds; actual `review.metadata` FFprobe format duration is the high-precision authority **4.621s and7.622s**.

## Actual code path and bounded technical hypothesis

`media-worker/app/main.py::render_play_source_scene` currently builds scenes with `ffmpeg -ss <sourceStart> -i <source MKV> -t <selected duration> -filter_complex <vertical picture finish then ASS> -map video -map 0:a:0? -r 24000/1001 -c:v ... -c:a ...`. The filter graph does not explicitly zero video input PTS before drawing timed ASS cues; the mapped audio stream likewise lacks explicit PTS normalization. The extra standalone clip lengths are consistent with a nonzero initial video/audio stream PTS or seek-to-keyframe pre-roll, but these are **hypotheses**, not confirmed. Do not globally retime captions or slow native anime source footage based only on this.

**Bounded next diagnostic implemented, deployment pending:** `media-worker/app/main.py::probe_local_episode` adds FFprobe stream `start_time,duration,start_pts,duration_ts,nb_frames` in the same metadata read. `media-worker/app/review_artifacts.py::ReviewArtifactMetadata` now exposes read-only per-video and per-audio **streamStartSeconds and streamDurationSeconds** from those real probe streams (optional fields preserving existing response shape), plus local regression `media-worker/app/test_review_artifacts.py::test_metadata_exposes_nonzero_video_and_audio_pts_offsets`. No arbitrary shell/URL facility; reuse existing safe `review.metadata` control for previously rendered two isolated MP4s and combined MP4 after local updater tests and deployment. **Do not claim those stream values exist live yet.**

**Decision after live PTS:** If frame/video stream initial PTS is nonzero or audio/video differ, fix source-scene seek/PTS normalization *before* ASS overlay, preserve original source audio1.0x and natural noninterrupted dialogue, then confirm both isolated clips and final two-clip source MP4 have expected duration (<= one or two frame tolerances) and cue at true onset. If values disprove the hypothesis, inspect FFmpeg logs, stream sampling and encoder packet timestamps before touching production. New changed renderer behavior must have focused tests and local worker validation. No full source video render, publishing or paid GPU until this exact question is resolved.

**Next:** deploy safe read-only stream timing diagnostics, inspect actual old isolated streams, then implement narrow deterministic source-trim/PTS fix only if supported and rerender the same tiny original-dub sample. Full Short stays blocked until precise voice/subtitle QA.

## Exact stream-level PTS evidence — original rendered clips

Read-only source-targeted `review.metadata` stream start/duration fields deployed on healthy local SHA `41afa73b19559b827c04f1ddce862d8ac11873e2` (local #2346), with 130 focused Spring tests PASS plus media-worker including newly added original `test_review_artifacts` diagnostic. Independently fetched exact generated MP4 streams through existing safe review controls #2347/#2348/#2349 (all HTTP200):

| Artifact | Container duration | Video stream start | Video stream duration | Audio stream start | Audio stream duration |
| --- | ---: | ---: | ---: | ---: | ---: |
| Source95 scene0 Yuji | 4.621s | **0.021s** | **4.587917s** | **0.000s** | **4.621333s** |
| Source95 scene1 Judgeman | 7.622s | **0.021s** | **7.549208s** | **0.000s** | **7.621667s** |
| Concatenated two-scene smoke | 12.223s | **0.021s** | **12.137125s** | **0.000s** | **12.222917s** |

**Disconfirmed hypothesis:** the final MP4 video and audio stream start times are not offset by ~0.45s; video starts at.021s and audio at0.0s. The actual *stream durations*, not a nonzero initial PTS, are too long. It is therefore incorrect to fix the bug by simply subtracting.45 seconds from final audio-caption timings or applying output `setpts` after burned captions. `-ss` input-only for local original MKV is still a plausible cause: it seeks to an earlier decode keyframe then overextends output source clip relative to the requested start/end. We should test decoding from a bounded earlier keyframe then apply a short **output-side accurate seek and trim**, not blindly shift captions.

**Targeted candidate (NOT yet proven):** `media-worker/app/main.py::render_play_source_scene` now makes a bounded two-stage FFmpeg seek: input seek `max(0,sourceStart-3)`, decode at most three seconds of preroll, then output-side `-ss 3.000000` (or less at episode start), `-t EXACT selected source end-start`; preserve original dub1.0x, video grade, source-aligned ASS and existing source shot framing. Scoped regression in `media-worker/app/test_creative_renderer.py` checks seek argument position and exact7s test window. Committed at candidate code SHA `3cadf153d9c79963e38c94eaaf37077036562557` and updater requested via control #2350. **Not yet accepted:** must verify new Docker deployment/test health and rerender SAME two original scenes, check video/audio stream durations against 4.180+7.125s and exact `deny it` onset visually. If this output-side seek changes original spoken word position, reject/repair based on evidence, not guessed timing. No whole-episode re-ASR, no paid GPU, no full Short render/upload.
