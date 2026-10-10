# Source119 JJK S03E12 — imported WHISPER_X baseline and first long-gap audit

Status: **whole-episode original-dub timing baseline IMPORTED; long-gap audit OPEN; Pass1 and Pass2 NOT STARTED.**

## Immutable authoritative baseline (verified live)

- Source content ID **119**, original English dubbed stream **1**, source SHA-256 `068449ae7f6024cd5230b693a0b0462486989a0bbb0783cd26aff1521a5c53cc`.
- Media length **1710.058s**, all original audio covered by **140** source-fingerprinted local `medium.en` windows using validated **14s windows / 2s overlap**.
- Local whole-source job status `TRANSCRIPT_IMPORTED_NEEDS_TWO_PASS_REVIEW`; automatic import to Spring returned `IMPORTED_FOR_VERIFICATION`, **1733 immutable aligned raw indexed words**, actual source fingerprint and original dub stream validated. Zero missing audio *processing* coverage (but raw ASR can omit real speech). 1989 pre-dedupe source-window words.
- Imported raw-transcript fingerprint `13a19ccd2be8d81388a69cafca065f44c61e7b0ddf5770a9b22a484b63b3375f`; config fingerprint `e869823c62ad4146a010e79bc09c21f12739790301397e70258565a26a7ce89b`; current effective fingerprint `3de624fba962f2c67c5a52fed0ea4c7e8c61d78957e71f0e1255a131bbfe7bbd`. Existing corrections **0**.
- Evidence: completed job [control #3080](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3080), complete 1733-word authoritative [Spring verification context #3081](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3081), 298 cue original embedded English CC-derived [segments #3083](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3083).
- Spring `episode.transcript-verification` #3082 returns a no-completed-verification error because no reviewed full verification has been submitted; **this does not invalidate the imported raw timing baseline**. Do not claim READY.
- **Do not re-run the whole episode or replace the immutable imported word list with CC**, and do not change working audio/window/provider code.

## First non-destructive CC-versus-raw WhisperX audit

Compared all **298 original CC-derived source cues** against the 1733 raw words using cue/source-absolute timing plus lexical overlap. **This is a provisional high-recall candidate finder, not confirmed speech and not a caption verification pass**. Original CC is known to contain garbled, repeated, shifted and wrong words, including `Don't wait expansion!` where the intended phrase might be `Domain Expansion!`; words and positions need independent actual original-audio evidence.

Potential substantial omissions or timing shifts flagged for bounded original-dub acoustic diagnostics (highest-impact entries first):

| Source time (s) | Candidate issue | Initial evidence and limitations |
| --- | --- | --- |
| **322–361** | **~35s of largely absent original ASR words** across English CC on Uro's space/sky technique and why Yuta fights; baseline words 319.6–323.1, then jumps to356.3; some lines may overlap shots or track-time shift | CC at325–361 contains several complete apparent spoken lines, not just an exclamation. **Priority first long-gap recovery**. |
| **502–523** | **~20s missing meaningful conversation** about Ishigori's hunger and the feast analogy; raw words at500–503 then jump to525.5 | Credible several CC lines. Requires actual original audio verification. |
| **382–393** | **~12s absent explanation**: Kenjaku's stage, earning points, friends/lovers; baseline 381.5 then395.3 | Multiple CC cues; possible genuine acoustic ASR omission. |
| **175–191** | **~14s poor lexical/missing words** on Kurourushi exorcism, positive reverse cursed energy and opponents' question | Raw ASR has fragments at175–179 then jumps to189, while original CC contains fuller speech; needs audio confirmation. |
| **1082–1093** | **~11s poor or absent baseline** around Domain setup | CC itself badly duplicated/garbled; do not reuse verbatim or label every CC token as real dubbed speech. |
| **1102–1110** | **key brief declaration not represented by raw ASR**, original CC `Don't wait expansion!` and repeated `Yu-chan` | **Story-critical original Domain Expansion**. This is shorter than a long-gap threshold but must be acoustically recovered/verified before quoting or captioning; prioritize immediately after long multi-sentence gaps. |
| **1598–1605** | **~7s missing complete narrator-style line** on sorcerer/cursed-spirit aggression | Raw around1593 `I've seen` and1605.6 `overwhelming aggression`; likely meaningful complete omission. |
| **904–919** | **~15s no baseline words**; CC `You hurt Yuka!` and another short cue | Track may be corrupted or action/SFX; compare actual dubbed audio before attempting multiple diagnostic windows. |
| **425–437** | **~12s no baseline words**; CC garbled `Grenade Shit` and repeated growls, perhaps actual `Granite Blast` | Lower trust than coherent sentence spans: sounds, laughter and duplicated CC may not represent speech. |
| **215–254** | **~39s no baseline words, but CC includes nonsensical repetitions and short phrases** | Do not presume 39 seconds of omitted speech merely from cue timing. Prioritize higher-confidence dialogue passages and validate real audio first. |

Additional low-overlap cue groups exist. Their existence is **not** enough to change the imported base words or run unlimited retries. Only prioritize recoverable authentic longer dialogue, then manually correct remaining small residues. At present **Pass1=0/1733 and Pass2=0/1733; no READY claim**.

## Focused current recovery action

- [`local-media.dub-transcript-window` #3085](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3085): **original-source 322–336s, English, `localWhisperxOnly:true`, `modelOverride:small.en`**, 14s targeted local CPU diagnostic to avoid repeating medium.en's same omitted-passage error. Original source stream is selected by the existing endpoint; verify returned SHA, stream, engine, model, actual word timings and words **before accepting recovery evidence**.
- Bounded next windows if the result supports continued actual dialogue: **334–348s, 346–360s** (2s overlaps), one request at a time. Do not launch parallel GPU/CPU inference or alter known-good transcriber code.
- If dialogue content/timing remains unsafe, use corroborated source CC and short manually corrected lexical phrases *only with genuine raw/timed anchors* and mark otherwise `SOURCE_AUDIO_CAPTION_UNSAFE`, not invented word timestamps.

## Future caption verification

Once priority recoverable **long** dialogue passages are addressed, manually resolve smaller ASR lexical problems (character names `Yuta Okkotsu`, `Uro`, `Ryu Ishigori`, `Dhruv Lakdawalla`, `Kurourushi`, `Domain Expansion` only when acoustically supported) using actual dub, original CC, narrative context and reliable sources. Preserve raw indices/times. Then complete distinct full source-indexed Pass1 and Pass2 over **every** of the 1733 immutable raw words with recorded evidence/confidence/ambiguity and get Spring verification to real READY. A finished 100% ASR coverage is NOT caption QA PASS. Follow `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`.


## Source119 bounded local window result #3085

The independent original-audio diagnostic #3085 (322–336s, small.en, local WHISPER_X, verified original source fingerprint and English dubbed audio stream1) succeeded with 26 timed words over 322.502–331.254s. This acoustically recovered the previously omitted Uro-space explanation, and the words broadly agree with original English CC. Keep this as separately fingerprinted supporting evidence, not as a replacement for the immutable 1733-word full-episode medium.en baseline. Next serial bounded long-gap request #3086 addresses 334–348s; inspect its result before scheduling later windows. No Pass1/Pass2 verification is yet submitted.


## Recovery evidence 2 — 334–348s ASR did not recover a sentence

The next bounded original English-dub [local small.en diagnostic #3086](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3086) returned **HTTP200**, same exact source SHA, dub stream1 and `WHISPER_X` independent local model, but **only one low-confidence word `It's` at source 334.434–334.514s (confidence0.493)**. This does **not** validate the source CC's claimed several full sentences throughout 334–348; silence/low audibility, audio overlap/FX, or ASR failure is unresolved. Do not copy the unverified CC phrases wholesale or manufacture aligned word times. Never treat completed endpoint success as corrected caption success, and do not rerun identical window over and over. The exact original-dub raw whole-episode transcript remains unchanged.

A materially shifted third serial diagnostic [#3087](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3087) covers source **345–360s** using the same local `small.en` to examine the other end of the suspected long episode gap. Await its independent result before declaring whether the multi-sentence passage can be acoustically recovered with the current reliable tools. If this fails to make meaningful progress, flag the unresolved region as needing alternate genuine evidence/limited follow-up; do not spend unlimited CPU time at the expense of finishing the 1733-word verification.


## Recovery evidence 3 — source345–360 returns 47 timed original-dub words

Verified genuine local [diagnostic #3087](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3087) HTTP200 `engine=WHISPER_X`, `model=small.en`, English dub stream1, exact original SHA and same independent diagnostic config as #3085/#3086. **47 authentic time-aligned source words** across **345.714–360.000s**, covering a coherent original conversation asking why Yuta is seeking fights and referencing power/points. Its wording broadly agrees with source English CC; a few lexical details differ (e.g. `gonna` versus `going to`, `they` versus `you`) and will require deliberate later word verification, **not automatic CC replacement**. Local diagnostic indices0–46 are not global raw index identity. Combined recovered rich spans **322.502–331.254 (26 words)** and **345.714–360.000 (47 words)**, so **73 genuine separately time-aligned new diagnostic tokens** across the gap, plus the single unsupported/low-confidence word from 334–348s which must not be accepted blindly.

Between ~331.3–345.7s, original English CC lists further dialogue but earlier #3086 local small.en recognized only one low-confidence word. Do not hallucinate the missing bridge or claim full 322–361 speech covered. A **single meaningful alternative** [#3088](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3088) uses a *shifted original-audio window 331–345s and already installed `medium.en`*; wait for its actual result and stop repeatedly probing identical missing speech if not recoverable. Preserve all immutable full-episode baseline words and timestamps. Continue other credible long dialogue gaps separately, then manually correct the remaining short residues and complete two independent full raw-index verification passes; do not alter audio code, restart full-source ASR, or misreport READY.


## Recovery evidence 4 — 331–345s medium.en bridge is CONFIRMED

Independent terminal [original-English-dub control #3088](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3088#issuecomment-6098885081) returned HTTP200 with source SHA `068449ae7f6024cd5230b693a0b0462486989a0bbb0783cd26aff1521a5c53cc`, stream1, local `WHISPER_X medium.en` and **26 genuinely audio-aligned words at 332.270–344.526s**. The probe captured the Uro/surface explanation and reaction context: “You're wondering about my technique? It treats the sky as a surface. Here, let me show you. She's revealing her technique. Hurry up and attack already.” Earlier middle `small.en` #3086 returning only one low-confidence word does **not** negate this proven alternate result. Together the nonoverlapping reliable diagnostic groups are **26 words #3085 (322.502–331.254s) + 26 #3088 (332.270–344.526s) + 47 #3087 (345.714–360.000s) = 99 independently timed word observations** across the prior ~322–360s gap, with small genuine pauses between groups; independently verify lexical nuances and boundary overlap later. The #3086 isolated `It's` remains weak conflicting evidence and is excluded from this count. These are **supporting diagnostic indexes**, not replacements for source119's 1733 immutable raw global indexes nor a completed Pass1 or Pass2. Do not repeat this solved acoustic recovery just to chase minor choices.

**Next priority:** independently recover the substantive 502–523s conversation with serial, overlapping original-English-dub small.en windows, starting 500–514s, then 511–525s *only after the previous control result is terminal*. Afterwards inspect 382–393s, 175–191s, and story-critical 1102–1110s “Domain Expansion” word evidence. Preserve original fingerprint, stream1, no parallel CPU probes, no worker restart, no blanket changes to audio or timing code, no paid GPU, no publishing. Record each completed result before updating coverage; full two-pass indexed word verification and Spring READY still pending.


## Source119 next-gap precise evidence matrix — confirmed raw versus original CC, not acoustically approved

Rechecked complete Spring source119 [1733 raw indexed word verification context #3081](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3081) against original [298 source segment cues #3083](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3083), assembling each multipart read-only control response. This is timing/coverage triage, **not** a lexical/audio approval:

- **~502.8–525.5s:** baseline index548 ends `take` at **502.804s**, next index549 does not start until **525.530s**, leaving ~22.7s with no authoritative baseline words. Original CC cues 96–100 describe Ishigori's hunger, starving-kid/feast metaphor and a short response, spanning approx **502–523s**, with cue101 continuing 522–530s. This is coherent scene speech context rather than a music/SFX-only alarm. The overlapped diagnostic windows are **500–514s first** and **511–525s second**, pending first's verified completion before the second starts. CC `Okotsu` is not a safe final spelling, and CC timestamps cannot replace acoustic word timings.
- **~381.7–395.3s:** baseline index381 ends `lovers.` at **381.708s** (low lexical confidence), and index382 resumes with `huh` at **395.306s**. Source CC cues68–70 cover approx382–393s on Kenjaku's stage, earning points and friends/lovers. Target with verified source-audio windows, don't assume baseline truncated text can be attached to CC timestamps.
- **~1102–1110s:** baseline index1105 `meaningless!` ends **1097.673s**, isolated index1106 `Even` occupies **1103.294–1104.435s**, index1107 `if` appears **1107.256–1107.917s** and index1108 begins **1110.358s**. CC cues195–197 contain `Don't wait expansion!` and scrambled repeated words, so crucial `Domain Expansion` must be **acoustically** corroborated and properly time-aligned before using original-dub subtitles. Cue wording is *not* the authority.
- **~175–191s:** original baseline 179.445s to189.180s has a meaningful discontinuity; original CC cues30–32 are fuller on Kurourushi and reverse cursed technique. Character/technique terms are especially error-prone; source-aligned evidence needed before literal subtitle use.
- **~1598–1605s:** source CC cue289 reports a whole narrator sentence, while the raw baseline resumes `overwhelming aggression` around1605.634s; verify that original speech is present before attempting realignment.

Do not treat these CC cues as final transcription. Current source119 immutable raw word fingerprint remains `13a19ccd2be8d81388a69cafca065f44c61e7b0ddf5770a9b22a484b63b3375f`, Pass1/Pass2 both **0/1733**, Spring READY false. No changes to local ASR, caption renderer, original audio1.0x or deployment.

## Source119 500–514s diagnostic #3092 — returned lexical text BUT FAILED to anchor the missing passage

Original source-matched [#3092](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3092) terminal HTTP200 `WHISPER_X small.en`, same source SHA, English dubbed stream1 and valid diagnostic config reported 15 words “Would you tell a starving kid with a feast in front of him to take” but **placed all word timestamps at 500.000–502.804s**; its first several token confidences were **0.000–0.286** and source baseline around500–503s already covers a different preceding utterance. The **actual suspected omitted 503–523s interval was NOT acoustically recovered by this probe**. The matching CC's feast wording is useful *lexical hypothesis*, not proof of those early timestamps. Treat this output as **mispositioned/low-confidence, reject as timing evidence**, and do not import or add its 15 to reliable recovered-word counts.

A materially shifted, serialized follow-up [#3094](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3094) was launched at **511–525s**, same original local English audio / `small.en`; await real terminal result. If it still doesn't align missing words, inspect a bounded complementary medium.en interval and/or the existing source-CC-guided *audio-grounded* forced alignment (not CC timestamp substitution), recording rejects and low-confidence words. Do not iterate identical bad window. Do not start subsequent CPU probes while #3094 is PROCESSING.
