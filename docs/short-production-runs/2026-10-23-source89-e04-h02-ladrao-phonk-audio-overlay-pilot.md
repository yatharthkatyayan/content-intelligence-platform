# JJK S02E04 H02 Gojo Red — owner-requested single local phonk overlay preview

**Owner request, 2026-10-23:** “there are some phonk songs in generated/audio/phonk folder, some may be video or audio, use them on one of the video and let see how good the output is. choose one good video and lets good phonk on that”.

## Project rules / history and selection

- Connected repo branch `feature/engagement-bait-cross-episode-render` HEAD checked `ff2db6c6f6bc8f8cfa5ce583850f7123e75b2337`; `main` is stale. Root AGENTS / AGENT_BOOTSTRAP / P06 / global and operations/capabilities reviewed. User-requested Windows-generated preview, **never a ChatGPT temp file**.
- Best candidate: new source89/JJK S02E04 H02 Gojo comeback–Red–Toji-reaction AMV V2, actual Windows render [#6622](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6622) HTTP200 at `generated/videos/source89-jjk-s02e04-highlight-02-gojo-red-toji-reaction-amvv2-no-vo-r3-review.mp4`, worker-reported ~58s. Distinct dialogue setup, fight impact ~33–41 output seconds, Toji actor recognition payoff to end. **Independent metadata full file SHA must be read before muxing.** No narration; native actor dub and attack SFX must stay clear.
- Earlier successful source87 E02 H05 ROOMLOST soundtrack precedents [#6498](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6498) inventory, [#6499](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6499) r1 mix, [#6513](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6513) r2 louder actual mixed video. The first r1 was **not audible enough** to the owner (0.105/0.16 gain, aggressive ducking), while r2 normalizes to -14 LUFS, 0.76/0.88 bed gain, mild sidechain 1.35 and independent FFmpeg MP4 QA. Existing implementation `media-worker/app/highlight_phonk_preview.py` is **H05-only, SHA-locked to E02** and currently inventories only video extensions. Never claim it can arbitrarily mix E04 without a guarded extension.
- Fresh live Windows host read-only inventory [#6631](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/6631) HTTP200 under `generated/audio/phonk` identified **seven MP4s with AAC audio**:
  - `MONTAGEM LADRAO SLOWED.mp4` 85.078s SHA256 `1e2578bc5dab069d350fd415fcab10e7aa5996d9fd529006e5f75e1d09c3db58`
  - `MONTAGEM ROOMLOST Super Slowed.mp4` 80.938s SHA `88cff700e54653861e41226c7a837cbe80f99677f8791c6366702526b4c87ef3`
  - `Montagem Supersonic (Ultra Slowed).mp4` 124.267s SHA `3d2082b1b4dc7a8cc75ded93238b30e1f3d3cfebf63e18916662bd65ba9b4cc1`
  - `MONTAGEM-BATCHI-Super-SnapYT.App.mp4` 104.049s SHA `a64b48953ae901579335c8d01cdf75f0df143818a0bae9d2fc83618a1ff32988`
  - `MONTAGEM-RUGADA-SLOWED-SnapYT.App.mp4` 103.747s SHA `1b38dfe3c9d3e44c11758836596482b7a3a9256f9a06d897e617a30cc17f8ad7`
  - `MONTAGEM-TOMADA-SLOWED-SnapYT.App.mp4` 85.031s SHA `44c7df111973cb47935dfd44f5e05ea06bd45f4c30801916a44771ea829f12a3`
  - `MONTAGEM-XONADA-SnapYT.App.mp4` 75.651s SHA `672d7316441eef2e02d3ae488c3d9177d286383f0e67bdb56ccc6d7fcd51b0ec`.
  Existing inventory checks only video suffixes, so this does NOT rule out audio-only local files. Extend safely to inspect audio+video before final selection where practical.
- First editorial test choice: **`MONTAGEM LADRAO SLOWED.mp4`**, enough 85s to cover ~58s without looping, use time 0. Chosen as a reasonable tempo candidate based on local file metadata/title and Gojo Red edit; **no direct song listening yet**. Music should swell primarily around Red's source visual impact (~33–41 edited seconds), sit below dub/dialogue otherwise, and fade near end to expose Toji recognition. Preserve original SFX+dialogue at unity, with no source audio muting or destructive stem separation.

## Delivery / safeguards

- Reuse proven `ffmpeg -c:v copy` and isolated normalized soundtrack with mild voice/SFX sidechain ducking; do **not** re-encode video, change AMV V2 captions, watermark, framing or subtitle timings. Separate new immutable `generated/videos/source89-jjk-s02e04-highlight-02-gojo-red-toji-amvv2-ladrao-phonk-r1-review.mp4`. Pin exact source/master SHA and phonk-source SHA in a committed manifest; render through deployed Windows media worker action, guarded deploy/tests if new generic action needed. Avoid unverified remote downloads.
- QA real HTTP200, no overwrite of source/approved collection, new MP4 full SHA/1080x1080/duration, audio packets and loudness, decoded opening/watermark and blast/post-blast frames, subjective listening by owner on Windows Explorer. Rights/licensing for phonk remains **UNVERIFIED**; never auto-publish/Studio-write.
- **Status on opening:** actual source + phonk assets inventoried and selected, generic remix not yet deployed/submitted and no mixed MP4 yet. Update this log with actual run controls/outcomes and any blocker before claiming finished.
