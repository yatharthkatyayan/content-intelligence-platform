# Permanent source-first story, original voice, creative-cut and retention contract

**Owner decision:** 2026-10-20. **Status:** BINDING for planning (P04), audio/caption/shot planning (P05), rendered-content QA (P06) and all future agents. User-approved source87 **Geto V7** establishes the *storytelling approach*, not a measured YouTube retention guarantee. Apply alongside [the AMV visual-finishing contract](AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md), [Black Flash full-video style analysis](reference-video-reviews/2026-10-20-the-black-flash-160s-pacing-and-editorial-rhythm.md), [V7 actual composition/QA](short-production-runs/2026-10-20-source87-geto-amv-square-fullbleed-owner-correction-v7.md), and [history-first rules](HISTORY_FIRST_AND_AUDIO_CAPTION_COMPLETION_CONTRACT.md).


## Owner-locked uniform color finish — 2026-10-20 (NEWEST RULE)

The owner explicitly confirms: **keep `PREMIUM_SDR_BOLD` as the default color grade for now and apply the SAME grade to the ENTIRE Short rather than deciding grades scene by scene.** This is a cross-format future-production decision for all new source-backed Anime Moment Lab AMVs, Highlights, Moment Hooks and episode Recaps (and any other compatible SDR creative renders using this shared picture-grading path). It is independent of the V7 story/pacing/original-audio directives above.

**Binding P05 render-request contract, currently supported without code changes:**

```json
{
  "pictureGrade": "PREMIUM_SDR_BOLD",
  "scenes": [
    { "order": 0, "visual": { "type": "VIDEO", "framing": "COVER_CROP" } }
  ]
}
```

This is **only an illustrative fragment**, not a complete render payload or a command to strip required existing scene properties. Preserve all source, audio, caption, motion, framing, output profile and story fields in real manifests.

- Set **root** `pictureGrade: "PREMIUM_SDR_BOLD"` on every future applicable CreativeRenderRequest. **Omit** `scenes[*].visual.pictureGrade` or leave it null in all scenes so they inherit the global setting. Do not use a mix of `PREMIUM_SDR_RICH`, `PREMIUM_SDR_VIVID`, `NONE`, etc. No shot-specific grade choices, auto-selection or grade-adaptive scene changes by default.
- The existing worker `media-worker/app/main.py::scene_picture_grade(scene, request_grade)` **prefers a non-null scene override** and otherwise returns the global request grade; this means **root grade alone is not sufficient if old scene overrides remain**. Remove/normalize overrides when constructing a NEW manifest. Enforce the intent with a P05 preflight: one root BOLD, zero non-null per-scene grade overrides, and all VIDEO source sections resolving to BOLD. This is a **uniform grade parameter across the full resulting film**, although the worker currently applies the same picture filter as it encodes each scene; do not claim a literal post-concat single-pass FFmpeg grade or a software default changed globally.
- The current named filter is `curves=all='0/0 0.18/0.085 0.50/0.550 0.82/0.920 1/1',eq=contrast=1.025:saturation=1.165`. The current `NATIVE_SQUARE_1080_CAS018` finishing profile/sharpening is a separate encoding/display setting, not a per-scene color grade.
- In P06 inspect actual shadow detail, bright cursed-energy effects, oversaturation, clipping, banding and face/linework readability throughout low/high brightness shots. **Do not secretly weaken or replace the whole-film grade scene-by-scene** to solve a defect. Record the observed problem and propose an **explicit owner-approved** change to the global preset/version if uniform BOLD materially harms quality. No retroactive change to already accepted outputs.
- **Scope and non-regression:** Geto V7's historical seven BOLD/five RICH/two VIVID scene mix remains historical evidence. Geto **V8** was already independently queued and returned HTTP200 in control [#5446](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5446) using root BOLD **plus BOLD explicitly on each of its 14 scenes**. V8 therefore already has a single visual grade, but **keep its exact immutable submitted manifest/output unchanged**; the cleaner root-only no-override contract applies to **NEW** render plans. Do not rerender old versions, regenerate captions or edit stories on account of this policy.

**Precedence:** This newest owner decision supersedes older portions of the AMV finishing contract, P04/P05/P06, SOP or source87 V7 guidance that encourage **per-scene RICH/BOLD/VIVID selection, scene-specific automatic grades or per-shot grading optimization**. Such historical descriptions remain as prior-run evidence only. Deliberate source-specific framing, cuts, original dialogue and emotional story beat decisions remain fully scene-aware: **only the COLOR GRADE preset is uniform**.

## Exact owner intent / scope

Owner on 2026-10-20: "for the amv style rentention, V7 story looks good . we will have those set as rules going forward for all form of contents. whether it is highlights or recaps. we will keep the original voice as well in the audio and narration voice should be used to conenct/fill the gaps. also, there should not be exact long copy paste scenes in the video, we should be using carfeul editing cuts ands pans to make the video retention good."

These requirements apply to **ALL new source-based anime Shorts and longer content, including AMVs, Highlights, Moment Hooks, and chronological episodic Recaps** (and analogous third-party/source-footage stories), not just the isolated Geto experiment. For wholly original stickman/animation or topic-first content with no source speech, preserve the editing/story principles while original-dub constraints are not applicable: do not invent source audio.

The purpose is a **high-engagement, story-complete, authored edit**: real emotional beats and anime performances + original creator connective perspective + intentionally chosen footage, rather than either full-scene reposts or wall-to-wall TTS recitation. Format identity remains different: Highlights center a self-contained moment/opinion; Recaps maintain truthful chronological/causal episode coverage and coherent cross-part endings. The accepted V7 story is a strong editorial reference, **not** a fixed template of timings, dialogue percentage, grade, 14-scene count, or edit cadence.

## 1. Original character voice stays in the final mix by default

- **Default priority:** preserve the valuable original dubbed character dialogue, performance, emotional inflection and source sound effects **at native playback speed 1.0×** inside verified, coherent `PLAY_SOURCE` source-audio anchors. For non-anime footage, preserve meaningful real source voices where authorized/appropriate. Character source audio is **part of storytelling**, not merely material to be stripped and paraphrased by TTS.
- **Narration is connective tissue.** Use generated narration to briefly establish missing context, bridge compressed elapsed events/time jumps, explain stakes, add earned creative analysis/interpretation, or introduce/pay off the next key beat. Prefer fewer stronger commentary phrases over continuous plot repetition. Never have the narrator redundantly restate the actor line the viewer just heard, spoil the next natural source reveal, or drown out the important original performance.
- Place commentary in actual story gaps or before/after key actor audio. For gaps with usable moving non-anchor footage, `NARRATION_OVER_SOURCE` mutes only THAT background source audio and uses narrator voice + precisely matching narrator captions. Do **not** mute a key `PLAY_SOURCE` anchor underneath generated speech. If no usable gap exists, plan safe setup/bridge adjacent to the anchor without corrupting its actor audio.
- **Dialogue and captions must agree:** original actor lines show accurately checked, aligned white source-dialogue captions; generated narration uses matching phrase-synchronized creator captions (distinct visual style). Preserve native lexemes/timing, word-clock provenance, actor/speaker truth; do not move/clip sentence boundaries merely to increase edit count. A source actor can speak during a deliberate cutaway to a truthful reaction as long as the audio/caption clock remains correct and the visual does not misrepresent who said it.
- Do not impose a numerical ratio of original audio to creator narration. However, for an anime-source Short, P04/P05 must **identify the retained dramatic original dialogue/audio anchors and justify any story-critical spoken line they replace with narrator-only summary**. Never pass a generated source-based recital with all meaningful original acting muted **by default** just because it is simpler to render.
- Music can support tension and transitions but must remain subordinate to speech and comply with independent licensing/rights checks. Never claim a pitch/filter/remix edit makes unlicensed source audio lawful.

## 2. No unedited extended source-scene copy-paste

- **Reject the source-repost pattern:** playing a long uninterrupted excerpt solely because it already looks/sounds exciting while adding only border crop, captions, grading, music, incidental zoom or a one-line intro. It is not a sufficient original edit.
- Build each output from **purposefully selected, source-truthful editorial beats**—speaker close-up, significant line, opponent reaction, spatial/action receipt, escalation, consequence, payoff—selected from relevant verified source shot boundaries. Omit nonessential pauses, repeats, dead air, filler, unimportant walkups and overlong setup. Tie every kept region to a genuine story or emotional reason.
- Use **motivated hard cuts**, subject-focused reframes between verified shots, reaction inserts, close-up/punch-in, and **controlled pan where the renderer actually supports it**. Do not fabricate character faces, flip scene meaning, imply false chronological cause, lose a critical attack/speaker, or break an intelligible dialogue clause for faster cutting.
- **Long holds are allowed when performance earns them.** A substantial uninterrupted actor exchange, breath, reaction or action movement may remain if independently supported by source and story purpose; it is NOT automatically a failure at 3, 5, 8 or 10 seconds. But for every extended source-audio run, explicitly record why the continuous line/acting must be preserved and how the surrounding cut/bridge/reaction/creator perspective changes the *whole* piece. If a long scene feels like original unaltered playback rather than a carefully authored narrative, shorten/restructure it instead of merely applying cosmetic filters.
- **Do not substitute artificial high cut counts for retention.** Use fast–slow–fast tension, anticipation, original voice, quiet contrast, earned action/cuts, and meaningful last reaction/payoff. Source changes should be measured by story and physical output, not guessed from requested scene count or pixel change detector.
- **Copyright/reused-content are separate gates.** Source cuts, crops, zooms, pans, color, dialogue retention or new voiceover can still result in rights claims, blocks and monetization limits. Evaluate permission/licensing, proportional necessary excerpts and substantive creative contribution; never design edits to evade content matching or promise claim avoidance.

## 3. Mandatory P04/P05 plan artifacts

For each new source-based short/recap, lock an **original-voice + creator-bridge map** before rendering:
1. **Story spine:** first-frame character/conflict/hook → legible setup/context → meaningful actor exchange → new consequence or interpretation → payoff/reaction; recap may span multiple chronological event clusters. Preserve who, why and how, not just spectacular shots.
2. **Source audio anchors:** verified sourceContentId/fingerprint, exact native start/end times, character/speaker/addressee, quoted approved dialogue where known, actor-caption provenance, `PLAY_SOURCE` and reason to keep original performance. Preserve native 1× speech/effects.
3. **Narrator bridges:** what indispensable missing context/insight each short creator line adds, planned placement, which underlying non-anchor footage can be safely muted, exact parity with captions, no redundancy/spoiler and no false visuals.
4. **Editorial-cut map:** every output interval maps to a verified source subclip or original production visual, source shot ID/boundary, visible character/reaction/action, crop/focus, intended cut/reframe/pan/zoom, *why this visual is chosen*, source vs narrator audio ownership, and continuity/natural-speech review. Make explicit the justified exceptions for extended unchanged-visual/source-audio takes.
5. **Reuse/rights review:** distinguish authentic source-audio evidence preserved for story from excessive continuous source reproduction; note licensed/cleared material and unresolved claim risks. Prove the assembled work offers meaningful independent editorial/narrative viewpoint, not merely scene filtering.
6. **Capability gate:** do not prescribe movements the actual selected FFmpeg path cannot execute; engineer, test and version the missing action first, or make an honestly supported alternative edit.

No P04 story lock or P05 final CreativePlan should be accepted with an empty source-audio map (unless documented source-speech unavailability/rights necessity, or wholly original content), one broad source window standing in for editorial cuts, or a narrator-first recap that eliminates all valuable original acting merely for convenience.

## 4. Renderer truth and prioritized engineering gap (2026-10-20)

Working baseline verified: `media-worker/app/main.py`, `NATIVE_SQUARE_1080_CAS018`, VIDEO `COVER_CROP`, explicit `focusX`, supported `STATIC/PUSH_IN/PULL_OUT`, distinct `PLAY_SOURCE` vs `NARRATION_OVER_SOURCE`, original and narrator caption infrastructure. **Currently COVER_CROP PAN_LEFT/PAN_RIGHT is rejected by the worker**; arbitrary multiple noncontiguous source subclips under one narrator phrase/continuous-motion subject-aware pans also must not be claimed as generally implemented. The older `SQUARE_CINEMA` blurred composition is NOT a compliant substitute for the owner's full-bleed square format.

**Future engineering required for fully automated editorial execution:** subject-aware pan/reframe compatible with full-bleed square; source-verified multi-subclip narration montage and shot-boundary-aware cuts, audio handoffs that leave important actor audio at 1× without gaps, and synchronized source/creator captions. Add code and real FFmpeg/frame/audio integration tests before using any new JSON pan/montage contract in a render. The existing supported hard cuts/focusX variations/push-ins may be used now; label unsupported ideas as `NOT_IMPLEMENTED` in plan QA. Do not silently change to portrait or blur geometry to fake the visual effect.

## 5. P06 finished-output acceptance (not merely a JSON/technical pass)

For each future rendered anime Highlight/Recap/AMV, reviewer must check **actual complete output** and record:
- Presence, audibility, synchronization, and narrative importance of original character voice; correct white captions and native original 1× performance, distinct intelligible generated narration and captions, no critical line ducked, cut mid-word or repeated in TTS.
- Visual shot-by-shot and first/middle/last verification: who speaks, whose reaction is shown, what changed meaningfully, genuine cut/reframe/pan physically visible and supported, actor face/eyes/effect safe in square crop.
- No gratuitously long unchanged source scene or untransformed passage. For every extended hold document a positive actor/emotion/story reason AND transformed surrounding editorial/context; a long shot that is meaningful is not automatically disallowed.
- Meaningful tension curve, quiet-to-impact contrast, coherent causal story, last payoff/reaction and no blank/dark/credit-fill while narrator claims a visible event.
- Mobile-view captions, audible source/voice/music balance, color/linework/highlight handling, complete decoded timeline and appropriate rights/source-use review.
- Editorial evidence is not YouTube retention analytics: until live watch-time/retention data exists, mark this as **creative quality hypothesis**, not demonstrated engagement lift.

**Non-regression:** Preserve all existing V1–V8 jobs and approved recap/highlight masters unchanged. This is a **forward-only policy**, no automatic rerender, existing queue restart, republishing, new ASR or changes to the in-flight V8 grading-only locked manifest.

## Conflict precedence

This 2026-10-20 explicit owner rule **supersedes older allowances for narration-only default recaps, generic single-window-per-narration footage, and numeric visual change quotas**, when they would erase meaningful native acting or leave unedited long anime extracts. It does **not** demand source speech where no valid/authorized source audio exists, mandate a fixed source-voice percentage, force an edit inside every dramatic hold, relax caption accuracy gates, guarantee YouTube retention, or claim edits remove source-media copyright risk.
