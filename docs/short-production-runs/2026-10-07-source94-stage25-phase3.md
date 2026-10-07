# Source94 Stage 25 phase 3 checkpoint — 2026-10-07

Status: COMPLETE. Stage 25 remains active only for verification of the final rerender.

## Mastering result

The accepted visual revision measured **-16.28 LUFS / -1.17 dBTP / 6.9 LU LRA**, so blind single-pass normalization was rejected.

The media worker now uses measured two-pass FFmpeg loudnorm. It measures the exact pre-master mix, supplies those values to the second pass, copies video, re-encodes only audio, and reserves **0.5 dB** of internal AAC codec headroom.

Issue #1498 proved the first two-pass path:
- input: -16.28 LUFS / 6.9 LU / -1.17 dBTP;
- output: -14.19 LUFS / 5.7 LU / -1.03 dBTP.

That fixed integrated loudness but exposed AAC post-encode peak overshoot.

Issue #1507, after codec headroom:
- input: -16.28 LUFS / 6.9 LU / -1.17 dBTP;
- output: **-14.23 LUFS / 5.3 LU / -1.78 dBTP**.

This is accepted as matching the approximate -14 LUFS / -1.5 dBTP production baseline with safe encoded peak headroom.

## Implementation and deployment

Relevant commits:
- `5f12b491d4fd2aa1cc85575841d9c2e5b608a3ac` — measured two-pass mastering;
- `e95b5c02d414d7988eb11a2f385046dd427a0d86` — mastering tests;
- `8ca49e430b99f8712faa2d4415bea56d9d2d35e9` — non-persistent mastering preview;
- `468cbe15257d91dd8490f22b1009da92f7f8633f` — preview tests;
- `6a09d9fdf3ea0f3112506a96fb60c7a12b3bb097` — control mapping;
- `163fd9e3101d887620298a43245bc2582618a814` — control mapping tests;
- `09f1e6883c3fb9e36fd779eec9c41d39d3107fb5` — capability documentation/deployed preview baseline;
- `2790754ccae43ab43b53b6982a6fdc93856d7416` — AAC true-peak headroom;
- `22b3ebff77697da4fd772cd3b54984f93e96d584` — final regression coverage and deployed runtime.

Issue #1506 confirmed runtime SHA `22b3ebff77697da4fd772cd3b54984f93e96d584` deployed successfully with **94 Spring tests / 0 failures / 0 errors / 0 skipped**, plus the focused media-worker and media-bridge gates.

## Final rerender

Issue #1508 confirmed no active source94 render before queueing.

Issue #1509 deliberately requeued the deterministic source94 candidate with `forceReplan=true`.

Result:
- media job **#30**;
- returned status **QUEUED**;
- output `content-94-moment-hook-candidate-0-maki-thr-rf4ff7a1b.mp4`;
- planningError null;
- unchanged authoritative render revision `f4ff7a1b48c55287900218e67f1cfd26b50de595d190f66d24e3e5c7138a94ac`.

The application intentionally replaces/requeues the existing candidate+revision job when the deterministic external editorial plan is unchanged, so no duplicate media job was created.

## Phase notification

The first attempts to reconcile the phase-boundary command encountered transient GitHub HTTP 500 responses while the control agent was posting results. The same idempotent notification command was eventually accepted successfully.

- notification event: **#528**;
- kind: **ACTION_REQUIRED**;
- delivery status: **DELIVERED**;
- delivery attempts: **1**;
- last delivery error: null;
- delivered at: **2026-10-07T15:17:13.928487Z**;
- readback control issue: **#1510**.

## Next phase

After explicit continuation:
1. observe requeued job #30 to terminal state without queueing anything else;
2. inspect exact output metadata/fingerprint;
3. measure the newly encoded artifact with `review.loudness`;
4. confirm visual/editorial integrity remains equivalent to the already accepted 86.959-second revision;
5. close Stage 25 only if the actual encoded master matches the proven approximate production baseline.
