# Source94 Stage 25 phase 3 checkpoint — 2026-10-07

Status: COMPLETE. Stage 25 remains active only for verification of the final rerender.

## Mastering change

The accepted visual revision measured -16.28 LUFS integrated and -1.17 dBTP, so blind single-pass normalization was rejected.

The media worker now uses measured two-pass FFmpeg loudnorm. It first measures the exact mix, then supplies those measured values to the final loudnorm pass while copying video and re-encoding only audio. A 0.5 dB internal codec-headroom margin is applied before AAC encode.

Relevant commits:
- 5f12b491d4fd2aa1cc85575841d9c2e5b608a3ac — measured two-pass mastering
- e95b5c02d414d7988eb11a2f385046dd427a0d86 — mastering tests
- 8ca49e430b99f8712faa2d4415bea56d9d2d35e9 — non-persistent mastering preview
- 468cbe15257d91dd8490f22b1009da92f7f8633f — preview tests
- 6a09d9fdf3ea0f3112506a96fb60c7a12b3bb097 — control action
- 163fd9e3101d887620298a43245bc2582618a814 — control mapping test
- 09f1e6883c3fb9e36fd779eec9c41d39d3107fb5 — capability documentation/deployed preview baseline
- 2790754ccae43ab43b53b6982a6fdc93856d7416 — AAC true-peak headroom
- 22b3ebff77697da4fd772cd3b54984f93e96d584 — regression coverage and deployed runtime

## Empirical proof

Issue #1498, first two-pass preview:
- input: -16.28 LUFS, 6.9 LU LRA, -1.17 dBTP
- output: -14.19 LUFS, 5.7 LU LRA, -1.03 dBTP

This fixed integrated loudness but exposed AAC post-encode peak overshoot.

Issue #1507, after 0.5 dB codec headroom:
- input: -16.28 LUFS, 6.9 LU LRA, -1.17 dBTP
- output: -14.23 LUFS, 5.3 LU LRA, -1.78 dBTP

This is accepted as matching the approximate -14 LUFS / -1.5 dBTP production baseline with safe encoded peak headroom.

The preview is temporary and non-persistent. It does not replace the authoritative generated artifact.

## Deployment and final rerender

Issue #1506 confirmed deployed SHA 22b3ebff77697da4fd772cd3b54984f93e96d584. Validation reported 94 Spring tests with 0 failures/errors/skips plus the focused media-worker and media-bridge gates.

Issue #1508 confirmed no active source94 render before queueing.

Issue #1509 deliberately requeued the deterministic source94 candidate using forceReplan=true.

Queue result:
- media job: #30
- returned status: QUEUED
- output: content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4
- planningError: null
- render revision: f4ff7a1b48c55287900218e67f1cfd26b50de595d190f66d24e3e5c7138a94ac

The existing candidate+revision job is intentionally requeued when the authoritative plan is unchanged, so no duplicate media job was created.

## Next phase

After explicit continuation:
1. observe requeued job #30 to terminal state without queueing anything else;
2. inspect exact artifact metadata/fingerprint;
3. measure the new artifact with review.loudness;
4. confirm visual/editorial output remains equivalent to the already accepted revision;
5. close Stage 25 only if the actual encoded master matches the proven approximate production baseline.
