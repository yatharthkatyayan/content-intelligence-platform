# JJK Season 2 Episode 2 — four-part recap preproduction only (NOT render-authorized)

Updated: 2026-10-19
Owner: sourceContentId 87 / P03 transcript verification, issue #4968
Branch: feature/engagement-bait-cross-episode-render

## Authority and safety boundary

User asked to continue recap generation after accepting the four Episode 1 review MP4s. This is an **offline, text-only story outline** to avoid losing time while source87 remains blocked in mandatory `CAPTION_VALIDATION`; it is NOT an approved P04 creative plan, not an executable render request, not a native-English-dub transcript, and is NOT permission to bypass the Episode 2 P03 gate.

Fresh source87 episode.status #5111: workflow3 WAITING_FOR_CAPTION_VALIDATION, audio/video/proxy complete. Strict episode.transcript-verification #5112: HTTP404, no accepted Spring full-episode transcript. Original 2,540 word indexes and all correction evidence remain authoritative/cached. The only outstanding targeted local speech check is #5113 327–357s medium.en retry; inspect its terminal status before any dependent decision.

Cross-check: Episode1 successful user-liked first-review series is four 1080×1080 narrated parts (108.608s, 82.790s, 72.989s, 63.021s), with upper-left JJK recap/Part N/4 identity, orange/yellow readable narration captions, centered AML brand, clean original scene selection and ~−14 LUFS. Preserve the established house style; individual source87 part runtime remains an editorial choice, not a promise.

Episode2 factual story spine is also supported by published official episode metadata and independent contemporaneous summaries; these are narrative checks, NOT actor-word or timestamp authority:
- https://www.crunchyroll.com/watch/G14U49P9G/hidden-inventory-2
- https://www.crunchyroll.com/news/features/2023/8/29/jujutsu-kaisen-season-2-gojo-past-recap
- https://www.thereviewgeek.com/jujutsukaisen-s2e2review/

## Tentative four-part story cut

### Part 1/4 — The Plan to Exhaust Gojo

**Story objective:** Connect the defeated Q attackers to the real threat. Show the attackers failing to stop Gojo/Geto, then reveal Toji's less obvious tactic: rather than face the strongest sorcerer head-on, he puts a 30-million-yen bounty on Riko so successive hunters wear the escort down.

**Viewer promise:** Even Gojo's overwhelming strength becomes the basis of Toji's strategy, not a guarantee Riko is safe.

**Possible outgoing hook:** Gojo can beat one attacker. But can he keep Riko safe when the whole curse-user world gets invited to try?

**Do not:** Imply Toji already defeats Gojo, misstate whether Q and the religious faction are identical, or use Japanese-translated subtitle wording as English dub.

### Part 2/4 — Riko's Last Normal Day

**Story objective:** Properly introduce Riko Amanai and her caretaker Misato Kuroi, Riko's fierce attitude about being assimilated with Tengen, and the order to respect her wishes. Explain why the seemingly trivial desire to return to school matters when the merger will end her normal life. Highlight the differences between Gojo's impatient joking and Geto's empathy.

**Viewer promise:** The escort is not just protecting a mission asset; Riko is a girl with limited time and someone she loves as family.

**Possible outgoing hook:** They let Riko have one more normal school day. Then the people hunting her get to work.

**Do not:** Falsely say assimilation has already occurred or that Riko unambiguously wants to die.

### Part 3/4 — The School Turns into a Hunt

**Story objective:** Rebuild the spatial sequence: cursed sentries around Riko go down, Gojo/Geto/Kuroi separate to find her, Geto encounters an attacker, and Gojo unexpectedly becomes the center of Riko's classroom attention. Retain brief source comedy and the clearly audible teacher's foreground dialogue; the user explicitly requests skipping overlapping classmates' boyfriend/cousin discussion at 15:45–15:58 and unintelligible classmates' complaining at 16:28–16:48. Compress those overlaps using original narration rather than fabricated group-dialogue captions.

**Viewer promise:** The bounty has transformed an ordinary school day into a public, vulnerable security breach.

**Possible outgoing hook:** Gojo finds Riko. But the enemy they thought they'd left behind isn't finished.

**Do not:** Invent exact group banter at ~1003–1005s, or insert fake word-clock captions for overlapping English voices. Preserve the teacher as the only caption-eligible intelligible foreground line in that overlap; verify whether she says 'the school' or 'this school' before treating that small disputed word as verified.

### Part 4/4 — The Kidnapping Text

**Story objective:** Preserve the payoff of the pursuit: Geto/Kuroi encounter bounty hunters; the clone-using curse user catches up to Gojo and Riko; Gojo wins while trying and failing to pull off the Reverse Cursed Technique: Red; then Riko receives the message establishing that Kuroi has been kidnapped. The user directly verified the original English-dub Groq actor dialogue verbatim as 'It's from Kuroi. Oh no! Kuroi has... Kuroi has been...'. The sentence is intentionally cut off: **the kidnapping is communicated visually, not spoken aloud**. Preserve this exact interrupted audio and synchronized source captions where authentic clocks are later established; do not append 'kidnapped' as a voiced word, machine caption, or fabricated timestamp. Original optional narration may separately contextualize the visual reveal if editorially useful, without making it sound like a source quote.

**Viewer promise:** Gojo wins the visible fight, but the enemy's trap creates a human cost he cannot punch away.

**Episode boundary:** End on Kuroi's capture and unresolved rescue mission. Do not include the Okinawa rescue, the later Toji confrontation, or outcomes from Episodes 3–4.

**Possible outgoing hook:** Gojo beat everyone in front of him. But while he was fighting, someone took Riko's only family. Next episode: the rescue.

## Non-renderable next steps and gates

1. Finish original-English-dub P03 contextual/full two-pass review against source-fingerprinted existing WhisperX word order and clocks; preserve ambiguities when not audibly or otherwise reliably settled. Never write fabricated raw timed words.
2. Independently verify Spring transcript `READY` and zero ambiguous spans after submission. No direct render requests or episode advancement before that milestone.
3. Export source87 editorial context and locally review actual original 1435.04s video to map these story beats to real video/shot clock intervals. **No source start/end numbers are asserted by this document.**
4. Convert the approved structure to a four-part runnable CreativePlan and preflight source dialogue caption semantics, narration-to-source visual fit, safe 1080×1080 composition, branded card/Part N/4 identity, AAC clocks and copyright/YouTube manual release controls.
5. Render one review part on the local worker; independently inspect actual MP4 duration, SHA, audio integrity, framing, caption clips and mobile watchability, then render and hash-archive all four in `generated/recaps/JJK - Season 02 - Episode 02/` only after quality acceptance.

**User 2026-10-19 scene QA:** source87 15:45–15:58 classmates omitted from recap captions; 16:28–16:48 only teacher foreground captioned; 21:52–22:10 user directly confirms the original Groq actor wording through 'Kuroi has been...' **IS ACCURATE**, and 'Kuroi was kidnapped' is communicated **only visually** (not a missed actor word). Only selected-scene genuine caption timing remains unverified, not lexical phrasing for this attested line. Full source evidence at control #5171 and source87 P03 effective overlay. No repeated crowd ASR retries unless user reopens it.

**Status:** STORY OUTLINE ONLY; zero newly rendered Episode 2 parts. P03 owner issue #4968 remains active. No production queue, paid GPU or YouTube changes.
