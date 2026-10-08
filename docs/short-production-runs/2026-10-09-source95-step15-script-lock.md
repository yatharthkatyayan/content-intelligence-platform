# Source95 JJK S03E09 — SOP Step15 Story and Script LOCK

**Locked 2026-10-09** on active branch `feature/engagement-bait-cross-episode-render`. Run: [Next Quality-First Short 002](2026-10-08-next-quality-first-002.md). Machine-readable companion: [Step15 locked beat package](2026-10-09-source95-step15-locked-script.json).

Status: **STEP15 STORY/SCRIPT LOCKED** — **NOT** a render-ready Final Editorial Plan, media-processing request or validated source-audio/word timing artifact.

## Creative brief

- **Working YouTube title:** *Yuji Was Innocent. He Still Pleaded Guilty.*
- **Viewer's hook:** A boy requests a retrial, then confesses to the one charge that can cost his life.
- **One-sentence thesis:** Higuruma can make the case that Yuji did not voluntarily commit the Shibuya killings; Yuji still believes he is responsible because he failed to stop Sukuna.
- **Original perspective / transformative contribution:** The contrast between the legal defense Yuji could make, the deliberately self-damaging plea he makes instead, and the burden that persists even after Higuruma calls him innocent. Use the irony only to open; respect Yuji's anguish at the end. This is not a recap listing all Culling Game rules.
- **Audience:** English-speaking JJK Shorts viewer, not assumed to recall this courtroom episode; understandable without the first pachinko trial in full.
- **Narrative order:** confession + death verdict cold-open → explanatory flashback to requested retrial → execution stakes → Higuruma's conflicting evidence → his Article 39 reasoning → Yuji's refusal to absolve himself → narrator's moral contrast.
- **Target:** approximately 70–85s (working planning midpoint 78s), never padded; <=180s hard limit. The JSON beat-level planning sum is **77.1s**; verify measured Kokoro TTS speed/native source runs in Step16+, trim/revise only if meaningful.
- **Locked style:** one dry joke early; serious, tightly paced middle; authentic dub lines given room; vulnerable emotional final beat; no detached comment-bait CTA. G9 `PREMIUM_SDR_MAX_RICH` picture grade is reserved for later rendering.
- **Verification proof:** source95 workflow32 READY, source identity `32a4517f76de5ec4f8990081e3e0b6bce36205cebab9479efe7617c097d5b438`, transcript verified fingerprint `71041cc0a73275476e37fdf982bc08b9f7fd6233c9d2994bbccf624697dfba04`; original English-dub embedded closed captions [#2080](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2080), real proxy frames [#2283](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2283)/[#2284](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2284), [Step13](2026-10-09-source95-step13-source-evidence.md), [Step14 canon audit](2026-10-09-source95-step14-fact-check.md), [Step14A tone](2026-10-09-source95-step14a-youtube-tone-plan.md). This script uses original CC as quote evidence, **not a false claim of ChatGPT directly hearing audio**.

## Final locked on-paper performance script

**Instructions:** `NARRATOR` means original creator VO with matching orange creator captions; `SOURCE` means short exact original English-dub dialogue with white source captions **only after Step16 source-audio/caption safety validation**. Never play both voices simultaneously. Footage/source cue positions listed below are **navigation hints**, not executable FFmpeg source windows or a Java/CreativePlan body. Narrative time is non-linear on purpose.

### Cold-open / 0–~14s — the confession is the receipt

**01 • NARRATOR — Yuji confession close-up**

> Yuji demanded a retrial. Then pleaded guilty to mass murder.

Visual: real centered original Yuji confession shot; original sound muted during VO; do not start with an opaque title or court-domain lore.

**02 • SOURCE — Yuji direct statement (source CC around 881.84–885.84s)**

> Yeah. I killed all of them. I'm not going to deny it.

Let his original acting play without VO if and only if source-selected timing/captions are fixed/validated. In absence of safe native timing, a separately produced and fact-checked muted-source narrator fallback exists in the JSON; repair is always attempted first.

**03 • SOURCE — Judgeman direct verdict (source CC around 889.10–895.60s)**

> Guilty! Confiscation! Death penalty!

The anime provides quick distinct Judgeman mask cuts at approximately 889.806, 891.307, 892.308, 893.559s and Yuji at 895.937s. The original 877–906s source-audio/word alignment is still unsafe, so Step16 must prove or recover it before any native word-timed subtitle.

### ~14–~33s — how this became a death sentence

**04 • NARRATOR — one dry courtroom line**

> That is one way to lose a retrial. And in this courtroom, a death sentence becomes an actual weapon.

This is the only deliberate early sarcastic remark; do not pile on jokes at the expense of Yuji's real pain.

**05 • NARRATOR — compact situational context**

> Higuruma's technique puts opponents on trial. Yuji forced a second hearing, only to face the Shibuya massacre instead.

Evidence: Yuji original retrial request at 824.62–826.58s and Shibuya accusation at 868.83–878.79s. Briefly flash back visually, with clear implied chronology and no half-dialogue source cut. Do not claim Higuruma is literally Judgeman or that Yuji admitted the first charge.

**06 • NARRATOR — consequences and real image**

> Now Higuruma holds the Executioner's Sword. One clean hit, and Yuji's dead.

Evidence: original narrator describes the sword's fatal property 963–976s; sampled Higuruma glowing sword visual ~982.190s. Choose a meaningful moving source reaction; no mismatched generic static filler.

### ~33–~50s — the lawyer asks the wrong-answer question

**07 • NARRATOR — tension pivot**

> But when the fight keeps going, the lawyer asks a question nobody expects.

Visual: Higuruma real intense shot ~1071.883s. Cut across fight action and reactions, not a long isolated random flashback.

**08 • SOURCE — Higuruma's question (source CC 1072.99–1075.07s)**

> Why did you admit your guilt?

Original Higuruma delivery preferred, source-caption safety check required.

**09 • NARRATOR — the withheld conflicting evidence**

> Turns out Higuruma already saw evidence Yuji didn't. And the answer isn't in Yuji's confession.

Evidence: original episode narrator at1075.12–1082.58s explicitly states Judgeman's evidence is shown to the sorcerer before defendant. Do not prematurely say the evidence proves a *formal courtroom reversal*.

**10 • SOURCE — Higuruma's real reveal (source CC 1087.67–1090.71s)**

> Sukuna! You didn't kill them!

Evidence: source shot samples near 1076–1103s include character fighting, wide impact frames and interleaved memories; Step16 must select visuals making the audible Higuruma line understandable, not assume every frame is talking-head lip sync.

### ~50–~68s — Higuruma's legal interpretation

**11 • NARRATOR — what Article 39 means in this particular scene**

> Sukuna took control of Yuji's body. Yuji never chose that. Citing Article 39, Higuruma argues he can't be blamed for actions he couldn't control.

The Article 39 point is **Higuruma's in-universe argument**, not general-purpose real-world Japanese legal advice. Original source dialogue 1116.20–1127.54s is historically `SOURCE_AUDIO_CAPTION_UNSAFE`; do **not** retain that exact long source-audio explanation without selected-window repair. Show relevant action/reaction safely with source muted during narrator voice.

**12 • SOURCE — Higuruma calls Yuji innocent (source CC 1143.48–1150.32s)**

> And so, you're innocent. You've committed no crime.

Credit **Higuruma**, never Judgeman, and don't fake a not-guilty verdict. Use original visual reaction cuts between Higuruma among broken seats and Yuji; verify native dialogue boundaries and captions. The pause between phrases belongs to the source unless trimming is proven natural.

### ~68–~78s — guilt the law cannot lift

**13 • NARRATOR — tiny reaction setup**

> That should be his way out of the blame. But listen to Yuji's answer.

Use Yuji's real face, no audio overlap with next original source reply.

**14 • SOURCE — Yuji's unresolved grief (source CC 1152.36–1158.07s)**

> Regardless of all that, it's still my fault. Because I was too weak to stop him.

**Non-negotiable emotional payoff**. Keep natural cadence, actual Yuji close-up/hand gesture sampled ~1154.612s, correct native captions or validated source-muted fallback; never talk over this line.

**15 • NARRATOR — closing creator judgment**

> Higuruma could make the case for Yuji's innocence. He couldn't make Yuji believe it.

End on a real sympathetic Yuji/Higuruma composition; no unrelated black card, unsupported point-transfer claim, fake final question, or generic “like and subscribe.” Cut cleanly on the emotional aftertaste.

## Intended audio/visual lanes and Step16 priorities

- **Source-audio priority:** receipt clips 02 (confession), 03 (Judgeman verdict), 08 (Higuruma's question), 10 (Sukuna revelation), 12 (Higuruma's innocence), 14 (Yuji's response). These quotes are **already checked against original source CC** and have separate `fallback` narration in the machine-readable script. Actual source-native speech, exact word alignment, acoustic confidence, shot boundaries and captions **are not yet certified** and cannot be silently assumed.
- **Repair-first rule:** the critical ~881–895s confession/verdict is historically `SOURCE_AUDIO_CAPTION_UNSAFE`. Reuse existing local diagnostic windows/caches and attempt only **bounded local original English-dub WhisperX or CC-guided alignment** on chosen media windows if necessary, using the existing no-paid-GPU control lane. Never rerun the whole verified episode and never treat subtitle-cue time as word-true. If repeated selected-window repair fails, switch **only the specific unsafe selected original-audio scene** to separately authored truthful creator VO over source-muted footage and re-assess final story. Don't allow the entire Short to quietly become a disconnected narrated recap.
- **Semantic visual policy:** portrait-focus Yuji and Judgeman tight close-ups; use purposeful Higuruma face reactions; pair narration about the sword with the real visible glowing sword; dark wide attacks/paired conversation must preserve relevant faces/action via shot-by-shot subject-aware framing or justified FIT_BLUR fallback. Do not cover the correct named reveal with unrelated memories/action simply because those frames happen under the source episode's sound.
- **Captions:** original voice → verified source wording with white dialogue captions; generated voice → exactly matching orange creator captions, timed against measured Kokoro audio. Never duplicate original in narrator/subtitle channel or fake source captions from dubious full-episode timestamps.
- **Quality:** no unsupported legal verdict, no point-transfer conflation, no jokey trauma denial. Opening and pacing predicted as an **editorial hypothesis**, not a finalized video QA pass. Native source runs, precise source timeline, TTS speed, caption placement, G9 grade, whole MP4 and actual model reviewer gates happen later.
- **Video editing status:** no Final Editorial Plan submitted to Spring, no media job queued, no MP4 produced, no unlisted upload, no public change, no paid GPU.

## Script completeness gate / next phase

**Step15 PASS: original commentary/story complete.** The beats form a full standalone chronology even for viewers unfamiliar with the specific episode: confession → verdict → retrial cause → death consequence → lawyer's conflicting evidence → Sukuna/legal reasoning → Yuji's internal guilt. Every quoted source line has a corroborated original English-dub cue. An actual-world legal acquittal/reversed verdict is *not* claimed. Remaining issues are **Step16 clip-selection/timing execution safety**, not unspoken script ideas.

**Exact NEXT SOP Step16:** inspect and select real original source windows around each beat, choose audio/visual semantic fit and source/focus timings, repair unsafe selected native word clocks locally as necessary (not full-episode), then proceed to Step17 shot-specific reframing, Step18 VO/captions, Step19 persisted authoritative Final Editorial Plan, Step20 independent pre-render QA, and render only when eligible. Quality-first applies; proceed in one bounded phase rather than start an expensive full render.
