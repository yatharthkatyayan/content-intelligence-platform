# Source95 Step17B — bounded black-free and shot-aware portrait preview

Date: 2026-10-09
Branch: `feature/engagement-bait-cross-episode-render`
Run: JJK S03E09 English dub, sourceContentId95, workflow32, "Yuji Was Innocent. He Still Pleaded Guilty."
**State at initial checkpoint: CODE COMMITTED / LOCAL DEPLOY AND RENDER QA NOT YET CONFIRMED. Step17 NOT COMPLETE.**

## Preserved production invariants

- Step16D native original dubbed actor audio/caption synchronization remains PASSED, full source dialogue unchanged at 1.0x. Its proven separate native-caption QA files are not replaced or retranscribed by this preview.
- Authoritative source fingerprint `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`; verified WHISPER_X whole-episode baseline 1,925 original indexes and 16 approved supplemental native source words remain immutable.
- Creator narration/caption words identical to Step15 locked script; G9 `PREMIUM_SDR_MAX_RICH`, 1080x1920, original 24000/1001 fps output. No paid GPU/hosted Actions, FinalPlan submit, full 79.515s Short render, YouTube upload or publication.

## Source-grounded new visual evidence

Previously verified source original frames @900.783/901.645/902.283 are hard black. Following the Step17A proposal, additional **read-only actual ANALYSIS_PROXY** control [#2623](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2623) returned HTTP200 source-matched fingerprint `4ebc9a21e31fd8a45ce1fba3b0d9b05b8e53f2b624d9f23b9156fd4d0219aeec` and real images:
- @904.640s: Higuruma in a bright hallway;
- @907.135s: cut to the older suited man/closer hallway figure, a distinct reaction/edit.
Therefore the new **test-only** scene3 narration visual replacement avoids the true black source portion: Yuji courtroom reaction `895.930–900.500` then naturally shifted footage `902.568–908.950` with genuine scene cut @905.279. Text is split at the original period after "retrial"; no invented commentary, and the new two-scene Kokoro durations/hold behavior MUST be measured and reviewed. The hallway visuals may need reframing or changed positioning based on the rendered test.

## Existing renderer bug and narrow code change

Existing `media-worker/app/main.py::_vertical_video_filter_with_shot_edits` always selected 3:4 portrait foreground whenever any per-shot edits existed, overriding even a scene-level `FIT_BLUR`. That can crop away Yuji/Higuruma and combat context in the source95 wide battle @1061–1063.271 or the rapid-source action @1075.3–1081.3.

Candidate implementation commits:
- `media-worker/app/main.py` at `127ca450b9fa8f4d284158575c7377486b03c192`: explicit source-absolute `FIT_BLUR` shot intervals are converted to scene-relative overlay enable windows, stacking a full-source foreground over the existing blurred background and showing portrait crop only outside approved wide intervals. It does not introduce audio modification, source clip trimming, scene splitting, content creation or TTS changes. Portrait-only scenes retain original filtergraph path.
- `media-worker/app/test_creative_renderer.py` at `e7179ce0029269e8d1f59020d69c4ad701ca9ff2`: tests preserve old portrait-only filtergraph and new mixed wide+portrait interval bounds/focus.
- [test-only local worker render manifest](2026-10-09-source95-step17b-corridor-wide-portrait-preview.json) created `3bae8c33e84a3701cf28765d08a088ca9353d2cc`. Five original creator narration scenes selected (two corrected beat3 parts, beat6, beat8 and corrected Yuji final beat14), five wide/portrait shot edits, all actual source times, no original SOURCE_AUDIO clauses. Do **NOT** reuse this shortened diagnostic as a final Short or publish.

### Candidate exact preview geometry

- Beat6 (preview order2): original `1061.200–1063.271` wide/full-source then `1063.271–1065.200` portrait-right Higuruma focusX .616 without splitting creator speech.
- Beat8 (preview order3): `1075.300–1077.118` FIT_BLUR wide, `1077.118–1078.578` portrait-center observed Higuruma closeup, `1078.578–1081.300` FIT_BLUR context action, still one uninterrupted script line.
- Beat14 (preview order4): original `1163.500–1168.500`, corrected **Yuji** center focusX .52 (not the prior incorrect Higuruma target).
- Beat11 **must retain original actor audio + verified native captions and full-source FIT_BLUR** until subsequent per-shot audio/caption-safe visual QA. It is not included in the narration-only five-scene test.

## Operational handoff

- Local updater listener read-only [#2622](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2622): HTTP200 `LISTENING`.
- Submitted narrow local updater [#2625](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2625), pending terminal healthy/130-test proof; successful acceptance is NOT a deployed claim.
- **NEXT:** after #2625 updater is demonstrably deployed healthy with Spring + media-worker/control-agent gates, use `media.render-repo-file` on the above manifest, read `review.metadata` plus dense `review.frames` at precise wide->portrait transitions, test black-frame absence and actual Kokoro voiceover/scene duration, check `review.loudness`, then decide whether final shot/crop refinements are necessary. Only after actual render QA promote into executable Step17 plan; source actor speech scene11 and full-Short quality gate remain separate.

All meaningful continuation evidence must be appended here and to the active source95 run ledger. Do not label Step17B complete from tests or mere queued controls.


## 2026-10-09 Step17B operational blocker — local updater listener STOPPED (phase handoff)

**No new renderer deployed or real preview rendered.** The source95 black-free/shot-aware five-scene test and worker code/tests are committed and remain safe in the active GitHub branch, but local deployment is **BLOCKED** by stopped Windows updater listener.

- Updater request [#2625](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2625) returned HTTP202 `UPDATE_REQUESTED` for feature branch, but subsequent [#2629](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2629) reported `UPDATE_PENDING` with OLD deployed SHA `d7f4897c9f70aedadc1915cc9567c7626367a257`. Historical log-tail 130 Spring PASS belongs to **previous** deployed code, NOT this Step17B patch.
- Crucial independent [#2630](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2630) returned HTTP200 `control-agent.listener-status=STOPPED`, `heartbeat=null`. **Do not blindly submit another updater request, render using the old worker, or claim new test success.**
- Local operator action required to restart existing listener on Windows:
  `powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"`
  Then check listener and `control-agent.update-status`; let existing pending request process, verify terminal deployed SHA is a descendant of `127ca450` and e7179ce, focused Spring/media-worker/control-agent gates, container health. If the pending file did not resume, diagnose before sending an explicitly new update (no duplicate assumptions).
- Rich ACTION_REQUIRED Telegram [#2631](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2631) created event **820**; independent [#2632](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2632) verified HTTP200 **DELIVERED** on first attempt, at **2026-10-09 12:00:10 UTC**, no error. User received explicit restart instruction, source/status and next continuation.
- **Next after user restarts listener and says continue:** verify local terminal deployment, run the already-staged [Step17B render manifest](2026-10-09-source95-step17b-corridor-wide-portrait-preview.json), inspect actual rendered frames at scene3 & beat6/8 wide/portrait boundaries and audio/caption durations, ensure no black image or subject crop; then finish original-audio scene11 safely. **Step17 still OPEN.** No full 79.515s Short, paid GPU, YouTube publication or new caption timing claims.

## 2026-10-09 Step17B continuation — recovered local updater and preview render in flight

- Active feature branch resumed without resetting prior Step16D or source95 assets. Read-only control [#2642](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2642) transiently returned listener `STOPPED` with **stale heartbeat during synchronous updater execution**; do not treat a stale heartbeat alone as proof a requested updater failed.
- Authoritative updater terminal [#2644](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2644) returned HTTP200 `IDLE`, `pendingRequest=null`, **DEPLOYED SHA `9f9d19341635543678c83b2ab3013306f4d26205`** on active branch, API/control-agent/media-worker Up and Postgres healthy. Deployed updater log confirms **130 Spring tests PASS (zero failures)**, and ran the media-worker test suite including `app.test_creative_renderer`, control-agent tests and media-bridge tests. This supersedes prior Step17B `UPDATE_PENDING`/old d7f489 SHA blocker.
- Only one bounded local five-scene narration/shot-framing smoke [#2645](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2645) created, using the source95 repo JSON `docs/short-production-runs/2026-10-09-source95-step17b-corridor-wide-portrait-preview.json`. At this checkpoint it is **PROCESSING**, with no terminal result, visual/pass claim or new production Short. **Do not queue a duplicate**; inspect #2645 terminal and real artifact first.
- Prepared a second **NOT YET RENDERED**, 6.91s continuous original-actor source-audio beat11 safety probe `docs/short-production-runs/2026-10-09-source95-step17b-innocence-native-wide-portrait-preview.json` (final content commit `876232eb544de0c69194733c08b43f9194dd365d`). It preserves actual source `1143.49–1150.40`, corrected original audible line `And so, you're innocent. You've committed no crime.` with *exact* immutable original WHISPER_X original indexes **1690–1697**, actual original times 1143.790–1150.055 and original measured confidence (not inflated), as authenticated in source95 transcript verification context [#2070](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2070). Testing-only dynamic visuals: Yuji close `1143.49–1144.352` portrait; Higuruma `1144.352–1146.228` portrait; entire original overhead wide `1146.228–1150.40` FIT_BLUR. Audio/video source runs continuously without source scene split or TTS. This is not a production-ready FinalPlan or new caption approval. Run only after current worker job #2645 finishes and native scene QA remains needed.
- Next: wait #2645 terminal; review actual frames/metadata/voiceover/caption timing and visual meaning (corridor shot could be semantically weak for 'actual weapon'); if good, run the single-source continuous beat11 probe and independently check its true original dub/captions, native audio sample clocks, closeup-to-wide continuity. Then decide Step17 completion. **No full Short, paid GPU, upload or publication.**
