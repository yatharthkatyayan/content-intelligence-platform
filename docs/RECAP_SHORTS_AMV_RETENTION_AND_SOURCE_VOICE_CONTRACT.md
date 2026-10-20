# Recap Shorts — mandatory key-event, hook, source-dialogue and AMV editing standard

**Date:** 2026-10-20. **Authority:** latest explicit owner instructions. **Applies:** every NEW episode recap Short and recap series (including unfinished recaps at their next P04/P05 plan lock) across Anime Moment Lab. **Status:** BINDING planning/quality specification; not a claim that missing editor/pan automation is already shipped. The equivalent creative principles continue to apply to Highlights and Moment Hooks via [the parent source-first contract](SOURCE_FIRST_NATIVE_AUDIO_AND_EDITORIAL_RETENTION_CONTRACT.md).

## Exact owner choice and required distinction

The owner accepted Geto **V7's story** and explicitly requires recaps to use the **same AMV-inspired retention approach** as Highlights: purposeful editing, source voices, controlled fast–slow–fast tension and genuinely interesting visual moments. Recaps must **not attempt to show the whole episode** or concatenate complete original anime scenes. They must present only the **important episode story events** with enough cause/effect context to make sense. This policy takes priority over earlier default narration-driven recaps or exhaustive scene-by-scene plot summaries.

A recap is an **authored selection of consequential events**, not a compressed substitute for watching an episode. It can use dramatic beats from several places in the episode but must respect the actual event order, reveal timing and narrative truth once its cold open has established the hook. Do not fabricate dialogue, alternate outcomes or causal relationships by moving footage out of context.

## P04 — Editorial and hook lock (mandatory)

1. **Select the episode's main story events first**, using cached full-episode intelligence, source-video/proxy evidence and corrected original English-dub transcript. For each candidate event classify as:
   - `ESSENTIAL` — central conflict, change in stakes, decisive decision, reveal, turning point, or meaningful aftermath.
   - `BRIDGE_ONLY` — context the viewer needs for continuity but can understand from **one brief original narrated line**, on-screen cue or purposeful reaction cut; do not replay its full source scene.
   - `OMIT` — minor conversation, repeated exposition, filler/extended travel, nonconsequential side scene, credits or duplicated event.
   Preserve episode-specific cause/effect and identity. No minimum event count or percentage of episode coverage.
2. **Cold open with an immediate, verified hook.** The first shot must be visually/story compelling, not a generic logo, black frame, slow scenery or setup monologue. Acceptable choices are:
   - A powerful **original dubbed character line** with face/reaction/action and native source audio;
   - A concise original **narrator hook** that creates a question or stakes, with relevant dramatic footage;
   - An **action/reveal visual** with genuine source sound/dialogue (where meaningful), followed promptly by a clear link to the story.
   Prefer a striking action opening **when the episode genuinely contains an appropriate, relevant shot**. Do not manufacture unrelated spectacle or use a major reveal as deceptive bait. A cold-open source flash-forward is permitted if the video swiftly re-establishes context and the viewer isn't misled about event chronology.
3. **Build a causal mini-story, not an event checklist:** hook → who/why/stakes → essential original-actor moment(s) → consequential turning point → earned payoff/reaction or a truthful next-part handoff. A series of recap parts may divide an episode's main events cleanly; **do not stretch into extra parts just to cover every conversation**. Every part must retain enough immediate context to be understandable and rewarding.
4. **Source voices lead.** For each essential moment identify the compelling original-English-dub lines/character performances/effects to **actually hear** (1.0×) and the safe native audio window. The narrator is a **filler/connector**, limited in purpose to bridge skipped time, establish one missing fact, explain stakes or add distinct author interpretation. No wall-to-wall AI narration that paraphrases meaningful character audio. No forced percentage of source speech or narration.
5. **Plan retention as emotional contrasts rather than speed:** tension, character acting and dialogue, escalating danger/decision, meaningful reactions, and earned short action cuts. A whole-film strong storyline outranks short shot duration or a prescribed cut count. Close on a consequence, reaction, or truthful suspense, not end credits/filler.

### Required P04 acceptance artifact: Key-event + hook + voice map

Before locking each recap Short, record:
- Episode / source fingerprint; selected **ESSENTIAL** events in source-true order, their source clocks and why they matter; what `BRIDGE_ONLY` and `OMIT` removed; any narrator bridge explaining omission.
- **Exact hook shot/source clock** and chosen type (`ORIGINAL_VOICE`, `NARRATOR`, `ACTION`), what makes it compelling, where it belongs chronologically, and how the very next beats orient viewers.
- Essential **original-audio anchors** by character, approved words if present, 1.0× source interval, intended white actor-caption coverage, and why those voices cannot be replaced by paraphrase.
- Every **narrator connector** with the precise omitted fact/time-gap/stakes it repairs, matched creator-caption phrase and non-anchor moving source context. A narrator line without a missing-information or distinct-editorial purpose is removed.
- Main event/payoff, selected part boundary, story-completeness check and what would be unintelligible without omitted footage.

P04 **FAIL** when a recap resembles episode-by-episode re-telling, tries to cover minor scenes, opens on weak scenery/branding when relevant compelling source exists, omits dramatic original actor speech without reason, or has no source-grounded hook/main-event/payoff plan.

## P05 — Real source-true selective editing and audio ownership

**No whole-source-scene copy-paste:** do not include prolonged unedited source sequences solely because they already contain a conversation/fight, even if cropped, captioned, sharpened, color graded or overlaid with background music. Select the most necessary lines and shots; compress setup via narrator bridges; cut out redundant or nonconsequential intervals. A naturally long source take MAY remain if the *actual performance, action continuity or complete dramatic line* needs it, and the larger output shows substantial creative editorial selection, context and restructuring. Document the reason—do not apply an arbitrary length cutoff or cut inside speech.

For each selected recap beat write **exact** clip-level fields: source fingerprint, source-in/out, source shot boundaries, output-in/out, on-screen character/speaker/action, cue/caption coverage, audio policy (`PLAY_SOURCE` intact 1× or `NARRATION_OVER_SOURCE` muted non-anchor footage), cut/reaction rationale, crop/focus, supported motion and editorial continuity. Use verified source action/reactions rather than selecting a long source window and hoping FFmpeg shows the intended exciting portion. Make meaningful cuts, reaction inserts, focus changes, close-up punches, and natural shot transitions where appropriate. Never break a native clause, cut off a reaction/payoff, replay an earlier moment unknowingly, or introduce misleading visuals with a narrator claim.

**Source audio ownership:** key dubbed voices and sound effects play at native 1× during `PLAY_SOURCE` anchors. Use separate `NARRATION_OVER_SOURCE` or an appropriate static narration scene for short contextual bridges, never mask an important original line with TTS. Narration-caption text must exactly match generated spoken content; correct/verified source English-dub dialogue is captioned separately in the established source-caption style. Handle sound/music and audio transitions deliberately, without gap or collision.

**Known worker limits at this decision:** Native-square `NATIVE_SQUARE_1080_CAS018` + full-bleed `COVER_CROP` currently supports verified `focusX`, scene-to-scene cuts and `PUSH_IN/PULL_OUT`; true continuous `COVER_CROP PAN_LEFT/PAN_RIGHT` is not implemented. Arbitrary noncontiguous multiple source subclips inside one uninterrupted narration scene must not be assumed working. Track missing capabilities in [#5447](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/5447), use supported edits when honest, and test code changes before claiming full multi-shot/pan automation. **Do not solve unavailable pans with FIT_BLUR or switching the owner's 1080×1080 full-bleed square geometry.**

**Color policy:** For NEW recap render plans use a single global `pictureGrade: "PREMIUM_SDR_BOLD"` across the full Short with no non-null per-scene `visual.pictureGrade` override. Retain the appropriate square finishing/sharpening profile. Individual shot edits/framing still vary even though color preset does not.

P05 **FAIL** if the entire plan uses one generic uninterrupted source span per narrative beat, every meaningful original voice is muted into narrated explanation, chosen footage misses the hook/action/reaction, unsupported motion is described as implemented, source dialogue is clipped, or scenes reproduce a long essentially unchanged episode passage without justification.

## P06 — Final output QA gate, not a manifest-only approval

Review the actual complete render (frame sequence AND source/narrator audio) and record evidence for:
1. **First seconds:** authentic original-voice/narrated/action hook with recognizable stakes/character, source-correct visuals and no dead logo/blank/hallway startup. The hook must relate directly to a selected main episode event and should pay off later.
2. **Story compression:** all **ESSENTIAL** chosen events comprehensible, chronological/causal consistency, skipped minor events genuinely omitted, bridges concise, and no sensation that the viewer is seeing the episode scene-by-scene.
3. **Original audio:** a meaningful native-dub actor line/reaction/impact is audibly preserved when usable; captions and actual source actor 1× timing are correct; narrator does not redundantly explain over the actor or drown out the important anime sound.
4. **Real authored editing:** inspect shot/cut boundaries and reaction inserts; no prolonged unchanged excerpt with only minor cosmetic tweaks; every long acting hold has a source-grounded reason and intentionally edited surrounding construction. Catch repetitious footage, arbitrary fast cuts, disconnected scenes and low-information filler.
5. **Physical picture/audio:** actual 1080×1080 full-bleed frame, character/reaction-safe crop, supported pan/zoom truth, consistent `PREMIUM_SDR_BOLD` throughout, bright-energy/face/shadow detail, precise dual-caption safe areas, no AV packet discontinuities/cut-mid-sentence. Keep legal/rights clearance separate from technical/editorial quality.
6. **Payoff and viewer reason to finish:** explicit source-true reveal, consequence, impactful reaction or justified next-part cliffhanger, not unexplained truncation or credits. A nice color grade or a cut count does not prove retention.

`FAIL/REVISE` when original voice has been stripped without reason, the hook is weak/mismatched, the recap attempts the entire episode/mostly long original clips, core events are lost, or cuts/pans fail physical verification. Do not automatically re-render already approved historical masters to satisfy this forward-only rule. **These are creative quality gates, not measured audience-retention claims.**

## Historical rationale, explicit precedence and non-regression

- **Historical failure evidenced:** [Source86 episode 1, four recap audit](short-production-runs/2026-10-20-source86-episode1-recap-amv-pacing-grading-visual-audit.md) recorded 45/45 `NARRATION_OVER_SOURCE` (no meaningful original dialogue retained), 45 `SQUARE_CINEMA/STATIC` top-level scenes and long dark/empty/actor-missing intervals. This explains why original dub + meaningful visual beat selection must now be explicit acceptance gates. It does not imply the old videos have been altered.
- **Accepted storytelling model:** [Geto V7 actual owner review and verified square render](short-production-runs/2026-10-20-source87-geto-amv-square-fullbleed-owner-correction-v7.md), [Black Flash pacing study](reference-video-reviews/2026-10-20-the-black-flash-160s-pacing-and-editorial-rhythm.md). V7 is **accepted as an editorial reference**, not a universal runtime/cut count or proof of real YouTube audience retention.
- **Supersedes:** prior `narration-led recap`, exhaustive chronological **every scene** coverage, a single broad source-window per narration beat, automatic per-scene grade switching, and mandatory cut/scene density **to the extent they conflict**.
- **Preserves:** source fingerprints/cache, P03 original-dub correction and P05 timing, real 1× source audio, user-only YouTube publication, legal/reused-content review, completed approved videos and already submitted fixed edit manifests such as Geto V7/V8. Do not interrupt in-flight source88 preprocessing/transcript work. New or not-yet-final-locked recap scripts should use the policy at their next editorial approval before new renders; do not silently rewrite a user-approved immutable master.
