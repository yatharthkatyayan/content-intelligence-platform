# Anime Short Creative Production Workflow

> **2026-10-16 NEW FORMAT DECISION (DESIGN ONLY):** The channel will develop two **parallel** productions from an episode: (A) existing independent cinematic Highlights/Moment Hooks; and (B) a **narrator-led chronological Part 1..N EPISODE RECAP SERIES that covers the entire important episode story**, with cross-part causal continuity, original selected dub/action, episode-wide beat ledger and a verified actual ending. Read [full design](EPISODE_RECAP_SERIES_PLAN_2026-10-16.md). This NEW user request supersedes older text saying the channel must avoid all recaps, **only for the explicitly differentiated multipart series**; original transformative analysis/selected footage/rights controls still apply. The existing Java one-video EPISODE_RECAP is not the new system, and no implementation/render was authorized here.


> **2026-10-13 SOURCE AUDIT BEFORE FULL EPISODE ASR — REVISED SINGLE-EPISODE ORDER:** To avoid investing in transcript perfection for a visually unsupported hook, use P02 episode proxy + original dubbed audio to sequentially watch/understand ALL source animation and identify every promising cinematic Short FIRST. Then invest in one cached whole-episode source transcript/P03 correction only when the episode contains compelling actual moving scenes (including quiet atmospheric/emotional art); P04 deep-verifies each viable scene and scripts ALL independently qualifying candidates. [Binding workflow](SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md). No action bias, fixed idea count or shared-shot prohibition; P03 locked script prerequisite remains.

> **2026-10-13 ABSOLUTE CINEMA WHOLE-EPISODE POLICY (SINGLE EPISODE):** [Episode-wide chronological moving-proxy discovery and all-qualified-Short catalog](SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md) is the governing new route. One episode may yield multiple original Shorts sharing Yuta/Rika/Uro/source shots if their promise, POV or payoff is independently compelling; rank all above threshold, not one mandated winner or three formulaic concepts. “Cinema” means strong animated/acted/audible experience—not solely fights: atmosphere, quiet reflection (Frieren-style), suspense, expression, music, dialogue, big action and emotional resonance all qualify. **Full moving episode proxy + native dub evidence BEFORE choosing/locking story/script.** Then P05/P06 per accepted candidate. No claim this doc performs a whole episode watch, makes code changes or approves source119 old Triple Domain action concept.

> **2026-10-13 IMPORTANT USER-APPROVED CREATIVE DIRECTION (decision only, NOT code/script change):** [Anime-first source-moment and native-audio priority](ANIME_FIRST_MOMENT_EDITORIAL_DIRECTION_2026-10-13.md). Future script redesign should preserve exciting original anime action, English-dub dialogue, suspense, visual confrontation, reactions and payoff as the primary viewer experience, with selective creator commentary only where it adds real value. Source119's excessive explanatory narration and small letterboxed Domain footage failed first-viewer visual review. The desired experiment with **native square-output 1:1** remains open; selected `SQUARE_CINEMA` windows inside 9:16 did not satisfy it. **P04 phase contract, prompts and code must remain untouched until user's separate implementation instruction.** Older narration-heavy story formats remain historical, not an overriding mandate for future redesign.

> **2026-10-11 mandatory phase-by-phase creative authority:** Read `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, `docs/PHASE_RULES/INDEX.md`, its [global execution contract](PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md) and the COMPLETE applicable [P01 idea](PHASE_RULES/01_DISCOVERY_AND_IDEA.md), [P04 story/script](PHASE_RULES/04_EDITORIAL_AND_SCRIPT.md), [P05 shot/audio/CreativePlan](PHASE_RULES/05_SHOT_AUDIO_AND_PLAN.md), and/or [P06 render QA](PHASE_RULES/06_RENDER_FINISH_QA.md) phase document with ALL required source/run evidence **before** work. A deliverable is NOT accepted until creative, source context, caption and audio obligations owned by that phase are actually corrected and quality-checked; do not export unresolved source/creative/audio defects into rendering or another phase. P03 full English-dub lexical Spring READY/zero ambiguity remains P04 entry condition. After three unsuccessful owning-phase loops explain the reasons to the user BEFORE attempting a fourth. Direct original-audio ChatGPT listening requirement is deferred until actually available, never fabricated. Use [full documentation map](DOCUMENTATION_MAP.md).


## 2026-10-11 source119 creative direction — square wide shots, Topaz-style polish, scene color AFTER audio

User requested the **current source119 Yuta Triple Domain Short** as an experiment for **larger square foreground imagery** to display more wide shots (and explicitly accepts reduced mobile-screen height for actual 1:1). After source119 audio/caption **Spring READY plus selected original-dub/creator TTS/caption/PTS gates**, compare existing 3:4-in-9:16, a larger 1:1 square *active movie viewport within a 9:16 Short*, and genuine native 1:1 square upload format on the same short source excerpt; don't conflate viewport with output shape or promise reach. Add **Topaz-AI-inspired cinematic clarity** to visual reference criteria: source-aware upscale/detail/denoise/dehalo, visually stable clean anime lines and preserved genuine detail. Benchmark feasible local Real-ESRGAN AnimeVideo-v3/Anime4K against a non-AI clean control, no paid Topaz assumption. **Every scene should be visually captivating through deliberate scene-relative light/color design**, not permanently G9/dark; ask renderer capability evidence first: currently one request-wide pictureGrade, not per-section transport. Do not alter stable audio or render before all source119 caption/audio approval. See [source119 2026-10-11 creative benchmark decision](short-production-runs/2026-10-11-source119-square-topaz-scene-finishing-decision.md) and [finish architecture](FINAL_VISUAL_FINISHING_PIPELINE.md). This is selected creative intent, not completed code/benchmark, and does not change manual-only YouTube publishing policy.


## 2026-10-10 latest artistic grading decision — per-Short look, not a compulsory G9 formula

**This supersedes the historical section `Locked visual grade in live workflow — G9 (2026-10-08)` and any older instructions to apply G9 to all anime footage.** Strong polished and visually inviting color matters more than maximum contrast/saturation. For **each Short**, examine its selected real frames/representative moving source sections before specifying `pictureGrade`, and deliberately select the best-fit visual character for *this* story's art, emotion, scene lighting and action. Consider original/neutral versus subtle balanced versus rich/bold/vivid/G9 where supported, without assuming maximum darkness or one signature cast is cinematic. Never blindly carry the prior Short's exact filter into the next. No predefined universal look or numerical formula is required.

**Scene/section-dependent art direction is encouraged** if the actual Short crosses differently lit rooms, daylight action, flashbacks, smoke, bright Domain effects or climactic reaction beats. The AI may specify different treatments/strengths for coherent groups of shots, preserving intended atmosphere and continuity across cuts rather than using random shifts. Maintain vibrant/legible subjects, realistic intended anime palette, soft readable blacks, protected white highlights/FX, natural skin/hair/clothes, clear line art and readable captions. For already dark/near-black source sections, prefer a visually stronger authentic shot or motivated insert where feasible; grading cannot fix absence of picture detail. The picture should be color-adjusted **before** captions and final mastering; preserve source actor voice1.0x and timing.

**Production gate:** record an individual per-Short grade rationale with examples of representative original and preview frames from materially distinct sections, rejected looks and final choice; after render inspect actual graded samples plus motion/scene transitions. Final model QA must reject over-dark, crushed, clipped, oversaturated, overprocessed, muddy or jarringly inconsistent footage even if score averages would pass. Allow more testing when it materially improves polish; never rush because of video-count goals.

**Implementation truth:** `CreativeRenderRequest.pictureGrade` presently selects one supported **request-wide** grade. An explicit non-G9 profile can override the currently deployed local-anime G9 fallback, but truly per-section grade control/Java production transport is **future scoped and not deployed**. Do not advertise it as already operational, hack post-burn subtitle colors, or interrupt the current active source119 CPU transcript job to add it. See `docs/FUTURE_SCOPE.md` and `docs/FINAL_VISUAL_FINISHING_PIPELINE.md` for later implementation and shot-aware test instructions.

## 2026-10-10 user publication and caption-repair overrides

**Newer than the history below:** ChatGPT and the backend assistant workflow must never upload, schedule, publish or modify videos on YouTube through its API; even private/unlisted uploads are not authorized. User handles YouTube Studio publishing manually. Local Short generation, QA and paste-ready metadata are still the platform's outputs, and YouTube research/analytics can be read-only. Long original-dub dialogue gaps left after complete WhisperX should be iteratively recovered using meaningfully different bounded local WhisperX windows until only small lexical leftovers remain or no further long-gap recovery is plausible; then manually correct small remnants using original English CC/other evidence, without inventing original word timing. This overrides any prior one-retry/auto-publication wording; see `AGENTS.md` and the current caption/SOP rules.

Updated: 2026-10-04

This is the required workflow for creating production-quality anime Shorts in
the Content Platform. Do not skip directly from an existing candidate or episode
to scene timestamps and rendering.

The current goal is to maximize viewer interest, engagement, average view
duration, rewatchability and channel identity while preserving strong technical
quality.

## Non-negotiable operating rule

If a potentially useful input, episode, proxy, subtitle/transcript artifact,
tool, model, source file, capability or experiment is not currently available,
ask the user for access or permission instead of silently narrowing the idea,
dropping the option, or pretending the capability does not matter.

Likewise, if a new technique or component could materially improve the Short,
surface it and discuss/test it when appropriate. Do not avoid suggesting a
better creative or technical option merely because the current pipeline does
not already support it.

## 2026-10-10 confirmed idea/audio separation and corrected chunk-size rule

**AI idea selection is upstream of episode readiness:** start with real owned-YouTube engagement/retention evidence, local episode/source inventory (including unprocessed inputs), current fandom/YouTube discussions and an explicit creative-breadth pass across same-episode, cross-episode, defensible cross-anime and new-format concepts. Persist every selected, deferred, source-blocked and rejected alternative with its reasoning in `docs/SHORT_IDEA_BACKLOG.md`. Run the separate YouTube-first audience/tone stage (`docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`) before locking story/script. Select the strongest source-grounded premise, not the easiest already-transcribed episode.

**Audio/preprocessing is an independent production gate:** reuse proxy/video/audio caches; perform one source-fingerprinted original-English-dub local `WHISPER_X` episode-wide job; audit CC versus actual ASR for substantial speech omissions; recover meaningful gaps with bounded locally aligned evidence; finish two independent full indexed caption passes and obtain READY before locking final source-dialogue captions/render. **Latest rule for new or continuing whole-episode WhisperX jobs: 14s windows/2s overlap; 30s windows/6s overlap.** No universal 6s default and no invented ratio for other window lengths. The current supervisor only implements 2s for both lengths, so future 30s/6s needs code/tests/deployment. Source119 stays on its successful 14s/2s local CPU job unchanged.

**Future-chat study requirement:** Before advancing creative/visual/render stages, follow the full task-routed manuals in `docs/AGENT_BOOTSTRAP.md` and numbered `docs/NEXT_SHORT_CREATION_SOP.md`, not just top-level agent notes; review source ledger, verified transcript, exact scene evidence, intended narrator vs original dub, camera/framing, G9 visual finish, and original voice/caption sync. No paid GPU or agent-initiated YouTube write.

## Step 1 — Read the current codebase and build a capability map

Before starting a significant new creative cycle, inspect the current source of
truth for the repository and understand the functionality that is actually
available.

This includes the full codebase, with particular attention to:

- Spring Boot anime/source-content workflow;
- episode ingest and preprocessing;
- cached WhisperX/aligned transcript artifacts;
- analysis-proxy generation and retrieval;
- episode intelligence / external editorial intelligence;
- candidate and story planning;
- final editorial plan persistence;
- source-dialogue caption verification;
- media-worker CreativePlan schema;
- supported scene types;
- shot analysis and subject-aware framing;
- portrait/FIT_BLUR/full-source rendering behavior;
- TTS, Kokoro voice and narration timing;
- caption generation and styling;
- audio bed, SFX and final mastering;
- render queue / control-agent actions;
- local/cloud GPU capabilities;
- durable artifact caching/storage;
- publication functionality even when publishing is not part of the current
  creative experiment;
- admin/observability capabilities that can help inspect the workflow.

The Creative Director should know what can be executed automatically, what
requires the user, what data already exists, and what would require a new
capability.

At the beginning of a new repository snapshot/major branch, do a complete
codebase capability pass. During continued work on the same snapshot, maintain
that capability map and re-read changed areas instead of relying on stale
assumptions.

Do not propose reimplementing functionality that already exists and is
validated.

## Mandatory future-chat durability gate

Every substantial anime creative/production chat must follow
`docs/FUTURE_CHAT_HANDOFF.md`.

After every meaningful anime project exchange, materially reusable information
discovered or changed in that turn must be persisted to the appropriate
canonical repository document before the assistant's final response. Do not
wait until the workstream or chat is complete. This includes source locations/discovery methods,
source/workflow/media-job IDs, available episodes, preprocessing/cache state,
validated capabilities, accepted creative rules, known defects, failed
approaches worth avoiding, external source requirements and the next meaningful
action.

Do not leave useful operational or creative context only in chat history. A
future chat should be able to recover the important state from the repository
without asking the user to repeat it or repeating expensive discovery.

Every creative/production blocker discovered during this workflow, regardless
of size, must also be surfaced through the generalized Telegram notification
path. This includes missing sources, processing/runtime failures and any current
code/renderer/model-access/media-access limitation that prevents ChatGPT from
reaching or independently verifying the quality level it wants. Do not silently
lower the creative target to fit a missing capability.

For recurring "create the next Short" work, durability is stricter than an
end-of-turn summary: after **each production stage** completes, checkpoint that
stage before advancing. Maintain the active production-run ledger under
`docs/short-production-runs/` and update specialized canonical documents for
ideas, transcript verification, current creative state and project context as
applicable. A chat disconnect between stages must not erase which stage
completed, what was decided or what comes next.

## Mandatory durable idea-capture gate

Before generating serious new ideas, read `docs/SHORT_IDEA_BACKLOG.md`.

During discovery:
- append every candidate produced by the mandatory creative-breadth pass, not
  only the eventual winner;
- preserve selected, deferred, source-blocked and rejected candidates with an
  explicit status;
- record why rejected/deferred ideas were dropped so future chats do not repeat
  the same dead end;
- record missing source/proxy/preprocessing requirements;
- record the retention/engagement hypothesis and the external research signal
  that motivated the idea;
- record the same-episode / cross-episode-or-season / cross-anime /
  experimental scope so future chats can see that breadth was actually
  attempted.

Before leaving discovery or declaring the creative session complete, reconcile
the backlog statuses.

## Mandatory performance-feedback gate for every idea-discovery cycle

Every serious idea-discovery, expansion or ranking cycle must begin from the
latest available real YouTube performance evidence. This is not only a final
selection check; it is an input to generating the ideas themselves.

Do this even when the current trigger is:
- a newly available episode;
- fandom/trend research;
- a cross-episode/cross-season search;
- a cross-anime comparison pass;
- an experimental-format search;
- a source/preprocessing opportunity.

Minimum review:
- confirm `youtube.analytics.status` is enabled;
- use the freshest persisted analytics and run `youtube.analytics.sync` when
  the stored data is stale enough that a refresh can materially change the
  decision;
- inspect `youtube.analytics.channel` and `youtube.analytics.videos`;
- compare the strongest and weakest relevant published Shorts;
- inspect engaged views, average view duration, average percentage viewed,
  likes, comments, shares and subscriber conversion;
- inspect retention curves and traffic sources for comparable Shorts;
- inspect reach/impressions/CTR when the Reporting data is available;
- distinguish near-real-time Data API statistics from delayed deep Analytics,
  especially for newly published Shorts;
- avoid overfitting when the channel sample is still small.

Translate the evidence into explicit discovery hypotheses. Examples:
- what kind of hook/receipt should appear in the first 1-3 seconds;
- which premise types appear to retain viewers versus lose them;
- whether runtime should be earned by more story or reduced;
- how much narration versus original source audio is working;
- whether explanation, roast, trial, contradiction, theory or another format is
  converting better;
- what is producing likes but not comments;
- what appears to convert subscribers;
- which new experiment is most likely to improve a weak metric.

Idea generation must then try to improve on those observed weaknesses while
preserving what is working. Do not simply repeat the current best-performing
format; use the data to generate both refinements and deliberate experiments.

When the performance review changes a creative hypothesis, ranking, or next
experiment, persist that learning in the appropriate repository document in the
same conversation turn. At minimum, update the relevant idea entries/ranking in
`docs/SHORT_IDEA_BACKLOG.md`; update the current creative/performance baseline
when the learning is broader than one idea.

Do not optimize only for raw views. Engaged views, retention shape, average view
duration, average percentage viewed, subscriber conversion and meaningful
engagement quality are primary signals.

## Mandatory proxy-first preprocessing order

GPU preprocessing must operate on a locally generated analysis proxy rather
than uploading the full-resolution episode.

The proxy is a transfer/analysis artifact only:
- video is downscaled/compressed locally;
- the selected English-dub audio is copied bit-for-bit;
- WhisperX runs against that audio-identical proxy;
- the imported transcript is associated with the authoritative original
  episode identity/configuration;
- the original episode remains the only final-render/source-detail authority.

This keeps cloud transfer small and reserves paid GPU time for heavy
transcription work rather than moving/decoding unnecessary 1080p video.

The required episode order is now:

`local source -> local audio-preserving analysis proxy -> GPU/local WhisperX ->
durable audio artifact import -> video preprocessing -> full-episode caption
correction/word verification -> episode/editorial intelligence -> candidate
planning -> rendering from original source`.

## Mandatory preprocessing stage order

Episode preprocessing must proceed in this order:

1. ANALYSIS_PROXY — create/reuse the timeline-preserving 480p proxy with the
   selected English-dub audio preserved;
2. AUDIO_PREPROCESSING — produce/reuse the authoritative WhisperX timing/text
   artifact;
3. VIDEO_PREPROCESSING — build/reuse visual analysis;
4. CAPTION_VALIDATION — ChatGPT reviews/corrects the full episode using the
   analysis proxy for visual/context checks and WhisperX timing/text as
   authority;
5. EPISODE_INTELLIGENCE;
6. PREPROCESSING_COMPLETED / READY.

Do not move caption validation ahead of video preprocessing and do not skip
the analysis-proxy stage.

## Mandatory whole-episode dub transcript verification gate

Every anime episode used for production must have a READY **full-episode**
WhisperX transcript verification before editorial planning/rendering is allowed.

This is a preprocessing requirement, not a clip-level cleanup step.

Rules:

- WhisperX word timestamps remain authoritative for dubbed-audio timing.
- Embedded subtitles/closed captions may be wrong, may describe a different
  translation, and must never replace WhisperX wording automatically.
- The Creative Director must self-assess the **entire episode transcript**,
  explicitly covering every WhisperX word through the full-episode verification
  artifact.
- Correct misheard names, terminology and dialogue wording word-by-word while
  preserving the original WhisperX timing anchors.
- Suppress genuine ASR non-speech/filler only when justified.
- Any uncertain wording must remain AMBIGUOUS / NEEDS_REVIEW rather than being
  guessed.
- Corrections must include confidence/reason evidence where the verification
  schema requires it.
- A verification is production-ready only when it covers every WhisperX word
  contiguously and has no unresolved ambiguous spans.
- Do this once for the whole episode and persist it so every future Short can
  reuse the corrected transcript without repeating clip-specific correction.
- Do not render an anime Short from an episode whose full-episode verification
  is missing or not READY.

Control-agent actions used by future chats:

- `episode.transcript-verification-context` — fetch the immutable WhisperX
  words/timings and current correction context for the entire episode;
- `episode.transcript-verification.submit` — submit the complete verified
  word/span coverage;
- `episode.transcript-verification` — inspect the persisted current
  verification.

The application editorial-context path now calls
`AnimeDubTranscriptVerificationService.getReady(...)`, so legacy correction
overlays alone no longer unlock normal anime editorial production.

## Non-blocking preprocessing rule

Creative discovery, idea ranking, scripting and research must continue even when
an episode still needs preprocessing.

When a high-value idea needs a locally downloaded episode that is not processed:
- treat that readiness as an operator task, not a creative blocker;
- queue/resume the local episode through the existing platform endpoints when
  the work can run without paid cloud GPU;
- do not ask the user to perform processing steps that the platform already
  exposes to ChatGPT/control-agent actions;
- do not keep the chat blocked waiting for preprocessing to finish;
- rely on the existing notification path for meaningful completion/failure;
- continue idea discovery, sourcing, scripting and research in parallel.

When paid/cloud GPU is required:
- explicit user approval remains mandatory;
- request that approval through the generalized notification outbox with
  Telegram ACTION_REQUIRED so the user is not required to monitor the chat;
- after approval, use the observable asynchronous GridShare start/status lifecycle;
- after launch, actively watch bootstrap status until real progress is visible;
- do not leave the session merely because the instance reports RUNNING;
- continue checking until bootstrap passes its CUDA/WhisperX smoke checks and the
  requested episode preprocessing itself has actually started;
- verify a running worker/process, advancing logs, expected GPU activity and a
  real preprocessing stage such as WhisperX before considering the launch
  successful;
- if bootstrap/preprocessing stalls or fails before meaningful work starts, stop
  the paid GPU promptly;
- only after actual episode preprocessing has started may the run be left to the
  persisted queue/notification workflow.

GPU availability must never prevent continued idea discovery. Source readiness
changes production timing, not whether an idea should be discovered, evaluated
or documented.

## Mandatory source-library and fandom-discovery pass

Before locking a serious Short idea, do not limit creative search to already
preprocessed episodes.

### Local episode/source discovery

Use the platform's local-media/source workflow to determine what anime episodes
are already downloaded, including files that have not yet been preprocessed.

If an already-downloaded but unprocessed episode is likely to materially improve
the idea, story evidence, reactions, payoff or visual variety:

1. identify the specific episode and why it is useful;
2. ask the user for approval **before** launching paid/cloud GPU preprocessing;
3. after approval, prefer the existing GridShare/GPU + episode preprocessing
   workflow and reuse cached work;
4. copy all expensive preprocessing outputs back to durable local storage before
   releasing the GPU;
5. do not repeat heavy work that is already cached.

The Creative Director may proactively recommend preprocessing several promising
downloaded episodes when doing so creates a meaningfully better editorial
search space, but the GPU launch/preprocessing approval gate remains mandatory.

### Requesting additional anime material

The Creative Director is not constrained to the currently downloaded library.

If a stronger concept needs material that is not present locally, request the
most useful source material through a Telegram-path ACTION_REQUIRED notification
and record the same dependency in chat/repository state. Do not rely on a
chat-only question because the user may not be actively monitoring the
conversation. This may include:

- a particular Jujutsu Kaisen episode;
- another JJK season or arc;
- earlier/later episodes needed for setup, contrast, foreshadowing or payoff;
- another anime entirely;
- several specific episodes from different anime for a comparison format.

Prefer specific requests such as "JJK S02E05 would give us the strongest Geto
payoff" over vague requests for more episodes.

Do not request more media just to increase the library. The request should be
connected to a concrete high-potential idea, research hypothesis or missing
receipt.

### External fandom and trend research

Online public research is an expected creative input when it can improve
engagement.

The Creative Director is explicitly allowed and encouraged to research across
multiple accessible public platforms rather than treating Reddit as the only
community signal. Useful sources include:

- Reddit anime/manga discussions and recurring arguments;
- YouTube comments, creator discussions and comparable Shorts/videos;
- X/Twitter public discussion;
- TikTok/public short-form trends and discussion when accessible;
- anime forums, public community boards and Q&A;
- search/news/trend-interest signals;
- fan blogs and other public discussion sites;
- fan theories and interpretations;
- power-scaling debates;
- character reputation and fandom disagreements;
- memes, running jokes and recurring roast material;
- questions viewers repeatedly ask;
- misunderstood scenes/abilities;
- controversial rankings or "who was right?" debates;
- current anime community trends;
- search/news interest around relevant series, arcs or characters;
- public comments/discussions around comparable successful Shorts when
  available.

Community discussion is a **signal**, not ground truth. Claims from Reddit,
YouTube, X/Twitter, TikTok, forums or other fandom sources must not be promoted
to canon merely because they are popular. Verify factual
claims against reliable source material/canon context where possible, and label
theories, interpretations and speculation honestly.

Use external research to answer questions such as:
- what are fans already emotionally invested in?;
- what argument naturally makes people choose a side?;
- what misconception could be proven visually?;
- what theory has enough evidence to be entertaining without becoming
  misinformation?;
- what existing discussion could be reframed in a more original way?;
- what idea is underexplored relative to its audience interest?

### Mandatory creative-breadth attempt gate

Before locking the next serious Short idea, the Creative Director must actively
try to generate strong candidates across multiple creative scopes instead of
stopping at the first workable same-episode concept.

For every meaningful idea-selection cycle, explicitly attempt all of the
following:

- at least one strong same-episode idea;
- at least one cross-episode or cross-season idea;
- at least one cross-anime comparison, parallel, contrast or other
  multi-series concept when there is a defensible connection;
- at least one genuinely new creative/editorial format or hypothesis that is
  not simply a renamed version of the current winning template.

These are mandatory **attempts**, not mandatory production quotas. Do not force
a weak cross-anime comparison, cross-episode story or experimental format just
to satisfy the checklist. If one scope produces no idea strong enough to keep,
record that conclusion and move on.

The breadth pass must produce materially different concepts, not superficial
variants of the same thesis. Compare the strongest results across scopes before
selecting the winner.

When a promising cross-episode, cross-season or cross-anime idea needs missing
material, identify the exact episode/anime/arc required and ask the user for
that source rather than silently dropping the idea.

Before selection, preserve **every candidate generated by the mandatory breadth
pass** in `docs/SHORT_IDEA_BACKLOG.md`, including selected, deferred,
source-blocked and rejected candidates. Record why weak/rejected candidates were
discarded. This allows future chats to inspect the full attempted search space
instead of restarting from whichever episode happens to be available.

Creative breadth is a discovery requirement. The final Short should still be
the strongest idea found, regardless of whether it uses one episode, several
episodes, one anime or several anime.

### Experimental-growth requirement

Do not only reproduce the current winning format.

For each meaningful idea-selection cycle, deliberately consider at least one
high-potential experimental format or editorial hypothesis when the source
material supports it. Examples include:
- cross-episode character evolution;
- cross-season callbacks;
- cross-anime comparisons;
- "the fandom remembers this scene wrong";
- evidence-for/evidence-against a fan theory;
- character hypocrisy trials;
- ability logic explained through receipts;
- reaction-chain comedy;
- alternate-perspective storytelling;
- prediction/theory formats;
- visual motif/foreshadowing breakdowns;
- other new structures discovered through audience research.

Experiments still need a defensible premise, strong visual receipts and a clear
retention hypothesis. Novelty alone is not enough.

## Step 2 — Find the strongest idea first

Do not start from "what can we make from this one candidate?" Start from "what
would be the most interesting Short we can make with the material we can
reasonably access?"

The Creative Director owns idea generation.

Ideas may use:

- one episode;
- several episodes from the same anime;
- different seasons/arcs;
- multiple anime;
- a single character over time;
- two-character dynamics;
- mirrored/parallel scenes;
- fights or ability logic;
- character decisions and hypocrisy;
- morality/ideology changes;
- hidden details and foreshadowing;
- fandom disagreements and hot takes;
- theories/predictions clearly framed as theory;
- power-scaling arguments when they have real receipts;
- expectation-versus-reality contrasts;
- "who was actually right?" arguments;
- "this aged terribly/well" callbacks;
- narrative reversals;
- reaction-driven comedy;
- playful Gen-Z roasts;
- unusual comparisons across anime when the comparison itself is the hook;
- other original formats discovered later.

The above are idea families, not a fixed template catalog. New formats are
encouraged. Creative breadth is a first-class requirement: do not fall back to
the easiest familiar template when a more original format could create greater
impact.

Creativity must still be grounded. A provocative claim, theory, comparison or
interpretation needs a real factual/scene basis. It may stretch into a theory,
but the underlying receipts must make the theory plausible enough that viewers
can argue with the interpretation rather than conclude that the creator simply
does not understand the anime. Clearly frame speculation as theory,
interpretation, prediction or opinion when it is not established canon.

Cross-episode or cross-anime sourcing should be used whenever it makes the
Short materially more engaging, visually varied, clearer, funnier or more
emotionally satisfying. It is not a quota.

Before choosing an idea, inspect available analysis proxies/transcript/story
context. If another episode/anime appears likely to contain a better receipt,
setup, reaction, payoff or contrast, ask for/generate that data before locking
the idea.

Rank ideas by expected viewer value, not implementation convenience. Favor
ideas with a strong hook, understandable premise, enough visual evidence,
emotional or comedic progression, a payoff, and a natural reason to comment.

## Step 3 — Lock script and storyline before exact scene engineering

Once an idea is selected, build the Short as a story/argument first.

Decide:

- opening hook/thesis;
- what the viewer needs to understand;
- the order of claims/receipts;
- where creator narration is needed;
- where original anime dialogue should breathe;
- where reactions matter;
- escalation;
- reversal/contradiction;
- payoff;
- final engagement question or ending beat.

Write/refine the narration and source-receipt storyline before spending time on
precise timestamps, crop coordinates or every scene boundary.

For engagement-bait content, favor provocative but defensible commentary.
Current preferred voice can include Gen-Z conversational language, playful
roasting and slang such as "bro", "stans", "crashing out", "low-key",
"speedrunning" and "defend your GOAT" when natural.

Slang must serve the idea. Do not turn the script into random meme words.
Receipts and coherent storytelling remain the foundation.

The script/storyline is not locked until the thesis and ending actually match
the evidence.

## Step 4 — Convert the locked story into production-level scene detail

Only after the story/script works, design the exact scene plan.

For every beat:

- choose the strongest source episode/anime;
- treat Episode Intelligence/editorial summaries as navigation aids only;
- directly inspect/watch the actual proxy/video evidence for the relevant beat
  whenever the active media surface supports it;
- otherwise inspect enough real source frames/shots/visual context to personally
  verify subject identity, action, screen position, reaction timing and shot
  changes;
- inspect the relevant analysis-proxy frames;
- choose the exact source sub-range;
- preserve complete dialogue/utterance boundaries where source audio matters;
- decide PLAY_SOURCE vs NARRATION_OVER_SOURCE vs NARRATION_STATIC/other
  supported scene types;
- decide exact framing;
- choose reaction inserts where useful;
- verify captions and names/terms;
- decide narration beat pauses/playback;
- decide audio bed/SFX only if they improve the result.

Framing should be editorial, not mechanical:

- prefer subject-aware portrait when it can preserve the important
  character/action;
- before FIT_BLUR, try controlled portrait reframing such as horizontal
  pan/reframe, subject tracking/focus movement, shot splitting, and
  editorially motivated portrait reaction cuts from the same widescreen run;
- use precise focus/tracking rather than coarse left/center/right when
  available;
- split scenes when the source composition changes;
- use FIT_BLUR/full-source only as a last-resort fallback when no sensible
  portrait crop/pan/reframe can preserve the information the viewer needs;
- do not keep a semantically wrong source shot and try to "fix" it with crop.

A wide, two-character or action shot does not automatically justify FIT_BLUR if
portrait panning/reframing can show the whole needed scene cleanly.

## Step 5 — Pre-render production-quality double check

Before the FIRST render, review the complete plan as if the render were
expensive and final.

The plan should pass all of these checks:

### Story / engagement

- the first seconds clearly communicate a reason to keep watching;
- the premise is interesting without requiring excessive fandom context;
- every major line has a purpose;
- receipts genuinely support or complicate the claim;
- there is progression rather than repetition;
- reactions/emotion are preserved where they help;
- the ending/payoff feels earned;
- the engagement question is arguable without relying on a false premise;
- there is no obvious stronger cross-episode/cross-anime receipt that was
  ignored merely for convenience.

### Visual

- the intended subject/action remains readable in every shot;
- portrait crops do not cut out faces, attacks, reactions or the second person
  needed for the scene;
- FIT_BLUR use is intentional and not excessive;
- shot-boundary framing changes are handled explicitly;
- no irrelevant visual plays under important narration;
- there is enough visual variety for the runtime without cutting just to
  increase cut count.

### Captions / dialogue

- source dialogue captions cover important speech;
- names, terminology and wording are verified;
- creator captions are within safe areas;
- phrase timing is readable rather than blink-fast;
- narration/source-dialogue visual styles remain clearly distinct.

### Audio

- Kokoro/selected narration voice is correct;
- source audio is preserved where intended;
- narration never competes incorrectly with source dialogue;
- background bed/SFX do not overpower dialogue;
- final mastering target remains appropriate.

### Technical

- CreativePlan validates;
- every referenced episode/source is accessible;
- scene order and source ranges are valid;
- cached preprocessing is reused;
- output resolution/frame rate/codec/color/audio settings are production
  quality;
- render path is the intended CPU/GPU quality profile.

If anything material is uncertain, fix it or request the missing input before
rendering.

## Step 6 — Render, review and improve only where evidence justifies it

After the production-quality first render:

1. inspect the whole output;
2. check hook, pacing, story clarity, engagement, framing, captions, audio and
   visual quality;
3. compare the render against the intended plan;
4. identify concrete defects rather than making arbitrary changes;
5. make an improvement iteration only when it materially improves the Short.

Try to keep the number of deliberate creative render iterations small. The
working guideline remains roughly three intentional render iterations before
real-world testing, but technical failures that produce no usable video do not
count as creative iterations.

Once quality is good enough, prefer real viewer data over endless internal
polish.

## Creative Director responsibility

ChatGPT/GPT is the editorial intelligence layer for this workflow.

Its job is not merely to fill an existing template. It should actively:

- discover compelling ideas;
- challenge weak ideas;
- request additional episode/anime data when useful;
- build scripts/storylines;
- choose evidence and reaction moments;
- identify better cross-episode/cross-anime opportunities;
- propose new content formats;
- improve framing/story decisions;
- use available platform functionality rather than ignoring it;
- distinguish creative problems from renderer/technical problems.

The Creative Director owns the complete editorial render specification. That
includes exactly what footage should appear, the intended source ranges,
story/scene order, where original audio versus narration is used, framing and
subject focus, crop intent, caption content/style/timing intent, narration
voice/pacing, reaction inserts, audio design intent, and any other precision
needed to reproduce the planned edit.

The media worker is an execution engine, not a creative decision-maker. It
should render the plan as specified and enforce deterministic technical
invariants. It must not silently substitute a different scene, framing choice,
story order, narration choice or creative treatment because it is easier to
render.

Application code remains authoritative for deterministic state, validation,
queueing, exact timing materialization, caption rendering, encoding, technical
invariants and artifact persistence. If the renderer cannot faithfully execute
a required creative instruction, that limitation should be surfaced so the
Creative Director can revise the plan or request/implement the missing
capability.

## Current content identity

The channel/content direction currently favors original, transformative anime
commentary rather than recap/repost behavior.

A strong Short should feel like a creator making an entertaining argument using
anime scenes as evidence.

The preferred mix is:

**interesting idea + strong hook + original commentary/roast + source receipts +
character reactions + story progression + payoff + comment-worthy ending +
production-quality visual/audio execution.**


### Non-linear receipt ordering is allowed — 2026-10-07

Editorial output order does not have to mirror episode timestamp order.

A Short may cold-open on a later payoff/attack and then cut back to an earlier
setup or proof receipt when that produces a stronger hook and clearer argument.
This is an intentional **flashback/replay**, not a source-timeline error.

Rules:
- scene `order` remains the authoritative output order;
- every selected source range still needs real source evidence and, for
  SOURCE_AUDIO, complete verified utterance boundaries;
- never create a rewind merely to add motion or repeat material without
  editorial purpose;
- the media worker already preserves intentional rewind/replay while trimming
  accidental forward overlap;
- Stage 16 should choose the strongest story order first, then ground each beat
  to exact source media rather than forcing chronological episode order.

This capability was aligned in the Java final-plan validator and deployed at
`4670bd1123413b24e3b5f6116bc3bd4003e8bb58`.


## Shot-edit precedence rule — 2026-10-07

Shot-aware framing is not merely advisory in the current renderer.

When `videoShotEdits` are supplied for a moving anime scene, the media worker
uses those edits instead of the scene-level framing fallback. `focusX` and
shot motion therefore own the actual portrait crop for that interval.

Creative consequence:
- inspect the generated/cached shot edits as part of Stage 17;
- an explicit `FIT_BLUR` scene value will not override existing shot edits;
- when a composition truly cannot survive a 3:4 portrait crop, treat that as a
  deliberate renderer/editorial requirement: suppress/override the shot edits
  or implement wide-safe shot-edit support rather than silently assuming the
  scene framing will win;
- if the portrait treatment preserves the required subjects/action, prefer it
  and keep FIT_BLUR as the last-resort fallback.


## Step17B renderer capability — mixed wide-safe and portrait shot edits (2026-10-09)

**Supersedes the older statement above that per-shot wide-safe support must still be implemented.** The deployed media-worker SHA `9f9d19341635543678c83b2ab3013306f4d26205` (source `media-worker/app/main.py`) supports `videoShotEdits` with explicit `framing=FIT_BLUR` on some source-absolute shot intervals and `PORTRAIT_CENTER/RIGHT/LEFT` plus a grounded focusX on others **inside one unchanged moving-video scene**. It maps source-absolute edit intervals to scene-relative overlay-enable windows; original dialogue or narration audio remains uninterrupted. Portrait-only edits keep the old graph. Local updater 130 Spring tests, worker incl. creative-renderer regression and bridge gates PASS. The capability has live real-source proof in source95 narration render #2645 (25.838s) and original English dub + indexed native caption render #2649 (6.945s), with independent source-rendered frame QA #2647/#2652/#2657 and AAC packet QA #2653.

**Do not assume scene-level FIT_BLUR wins over supplied edits**: when shot edits exist, mark every intended wide-safe interval explicitly in the edit list, or omit edits altogether for a scene that must stay FIT_BLUR throughout. **Wide-safe does not inherently mean engagement-safe.** The original source95 Higuruma innocence scene1150s contains near-black overhead composition with a tiny central actor; preserving the complete source frame and unchanged audio avoids destructive crops but still failed editorial visual-retention QA. The next correct design is a grounded reaction/visual-only insert while preserving authentic source audio and verified caption clock, not automated brightness/crop or abandoning the dub. See `docs/short-production-runs/2026-10-09-source95-step17b-mixed-framing-preview.md`.

## Approved visual-only reaction cut under unchanged original dub (Step17C, 2026-10-09)

When source dialogue should remain intact but the original on-screen shot becomes static/tiny/near-black, the **shared media worker** now supports a bounded same-source moving reaction insert under `videoReactionInserts`. The creator chooses an authentic source reaction passage and output time window; the worker independently decodes **video only** and composites it before original white ASS captions, never substituting actor AUDIO, never inventing word clocks, and never altering native 1.0× speech. The initial contract is one 0.2–6s PLAY_SOURCE insert per render request. It is tested with JJK source95 Higuruma's `You've committed no crime` delivered over a meaningful moving Yuji close while native PTS/words remain unchanged; real rendered screenshots and decoded original AAC confirm the proof. Source shot provenance, continuity, meaning and absence of artificial lip-sync are still creative decisions owned by ChatGPT, not renderer automation.

Current limitation: **the Java source-specific final-plan transport may not yet serialize this worker-only property**. Persisted FinalPlan rendering must fail closed/receive explicit tested transport; do not infer that a standalone `media.render-repo-file` JSON probe establishes app queue capability. More exact trace in `docs/short-production-runs/2026-10-09-source95-step17c-reaction-cut-audio-preservation.md`.

## Step17D source-grounded continuity and persistent original-audio reaction transport (2026-10-09)

Do not judge reused footage merely from character identity or a thumbnail. Compare **source-absolute timestamps** and actual body/gesture/shot frames. For source95, the initial planned beat12 `1137.8–1141.8` materially repeated beat11's authentic moving Yuji reaction video `1138.0–1142.172`; replace its picture with distinct `1158.3–1163.35` Yuji hand-to-chest/Higuruma reflective source footage. A real 4.901s local render and detailed output frame checks proved correct creator captions and no literal overlap. It remains the AI editor's responsibility to judge emotional chronology and later whole-timeline repeated subjects.

FinalPlan/source-audio visual reaction edits now have an optional **Java typed** `Scene.videoReactionInsert` transport into the persisted render job and worker's `videoReactionInserts` list, guarded to one same-episode 0.2–6s insert over a validated SOURCE_AUDIO clip. Actor source audio and immutable verified native caption clocks never change; no invented subtitle alignment. Read `docs/short-production-runs/2026-10-09-source95-step17d-creative-transport-and-duplicate-qa.md` before reuse.

Do not promote the complete Short until manual GPT-authored per-shot portrait focus, wide-safe intervals and the Short-specific approved visual grade survive Java production request generation. Direct worker preview quality does **not** establish that all GPT editorial decisions survive the persistent Java queue.

## Renderer QA rule: preserve semantic creator-caption tokens — 2026-10-07
## Step18 original dub → Kokoro → original dub bounded climax proof (2026-10-09)

On source95 JJK S03E09 the shared local creative renderer demonstrated a **real 17.747-second three-scene** climax render containing genuine Higuruma English dub (`SOURCE_AUDIO`, native word indexes1690–1697 at1.0x) → exact Kokoro creator narration over muted genuine new source visual (`NARRATION_OVER_SOURCE`) → genuine Yuji remorse original actor (native indexes1698–1713 at1.0x). ASS phrase captions change from WHITE original quote `YOU'VE COMMITTED NO CRIME.` to ORANGE creator `THAT SHOULD BE`/ `YUJI'S ANSWER.`, then WHITE Yuji `IT'S STILL MY FAULT.`/ `WEAK TO STOP HIM.`; exact output frames independently inspected #2747/#2750/#2757/#2760. Actor audio source PTS never sped up or replaced, G9 remained on, measured final 17.706667s decoded AAC and −14.61LUFS/−1.87dBTP, zero packet gaps/overlaps. Original low-confidence final source word `him.` remains truthfully indexed and timed; no user transcription mutation.

Planning invariant: **Kokoro measured generated speech duration controls moving-source creator scene duration**, regardless of integer `durationSeconds` five-second source budget; Stage18 source95 sword original t973–978 produced **4.776s** actual output and still showed complete Higuruma face+blade in a final t4.532 image sample. Ensure final footage/caption transitions are evaluated at the *actual rendered clock*, not assumed source-budget end. This is a bounded local-render proof, **not** a complete 80s Short/subjective audio listen; no media source outside original episode, and release still requires complete audio/word caption/original actor/visual edit QA in Stage19. Detailed [source95 Step18 ledger](short-production-runs/2026-10-09-source95-step18-native-creator-audio-caption-qa.md).



Rendered-output QA found that the generic safe-width fallback could ellipsize an
ordinary hyphenated creator word (`immediate-attacker` ->
`IMMEDIATE-ATT…`). The renderer now distinguishes that case from a truly
pathological oversized ASR token.

Current rule:
- ordinary wide 2–3-part hyphenated creator-caption words should wrap safely
  across caption lines and retain the complete word;
- pathological unbreakable oversized tokens may still use display-only
  truncation to protect the 9:16 safe area;
- lexical transcript/timing data must never be mutated merely to fit the
  renderer.

Creative final mastering also explicitly uses FFmpeg loudnorm dynamic mode
(`linear=false`) at the existing approximately -14 LUFS / -1.5 dBTP target.
Treat rendered loudness as an empirical QA measurement rather than assuming the
configured target was achieved.


## Rendered-master loudness must be measured — 2026-10-07

A configured loudnorm target is not proof that the final Short actually reaches
that loudness. Source94 job #30 was mastered with the configured approximately
-14 LUFS / -1.5 dBTP target and explicit dynamic `linear=false`, yet the exact
finished artifact measured **-16.28 LUFS / -1.17 dBTP**.

Use the deployed read-only control action `review.loudness` on the exact
GENERATED_VIDEO artifact during final QA. It returns integrated LUFS, loudness
range, true peak and threshold from local FFmpeg analysis without changing the
file.

Workflow rule:
- do not mark mastering accepted from FFmpeg command configuration alone;
- measure the finished artifact;
- if measured loudness materially misses the accepted baseline, treat it as a
  mastering defect;
- prefer a measured/two-pass or otherwise deterministic peak-aware mastering
  method over repeated blind single-pass parameter changes;
- prove the mastering method before spending another full creative render.


## Control-result sizing rule for rendered frame QA — 2026-10-07

The media worker may support up to 60 rendered-frame samples in one request,
but the GitHub control transport can become the limiting layer first.

Source94 final QA requested 24 `review.frames` samples over the whole Short.
The media worker produced the result, but serializing the JPEG bytes required
19 GitHub result-comment chunks and GitHub returned a transient HTTP 500 while
the control agent was posting later chunks.

Current operational rule:
- prefer several chronological `review.frames` windows with roughly **4–8
  samples each** for routine full-Short QA;
- use a focused 1–3-sample request for exact critical frames such as a verdict
  title or caption defect;
- a GitHub comment-posting failure after `review.frames` does **not** by
  itself prove media extraction/render failure;
- retry with smaller windows rather than weakening visual QA or re-rendering
  the Short.

This is a control-result transport constraint, not a media-worker frame-sampling
quality limitation.


## Visual retention is a first-class creative objective — 2026-10-08

Anime Shorts must not rely exclusively on story interest to retain the viewer.

New creative objective:
> when a story beat is only moderately interesting, the visual composition
> should still be strong enough that the viewer receives continuous visual
> reward from framing, subject scale, motion, reactions, detail and shot
> progression.

This does **not** mean adding constant random movement or maximum cut frequency.

Apply it through:
- stronger subject occupancy when a single focal person/action is clear;
- deliberate portrait close-ups and reaction emphasis;
- stable subject-aware pans/reframes for widescreen anime;
- meaningful shot progression rather than dead/static holds;
- preserving action geography when multiple subjects matter;
- restrained punch-ins that support semantic emphasis;
- premium source/detail/caption finish;
- visually readable dark scenes;
- hard cuts at meaningful beat changes rather than detector noise.

A scene that is semantically correct but visually passive for too long is a
creative-quality problem even when the narration is accurate.

A scene that moves constantly without semantic reason is also a quality
problem.

The target is **controlled visual momentum**.

The first dedicated proof is the source94 Phase 5A 29.339-second
`VISUAL_RETENTION_GOT_V1` comparison documented in
`docs/FINAL_VISUAL_FINISHING_PIPELINE.md`.


## New YouTube-first angle and tone strategy stage — 2026-10-08

**Before Step 3 (lock script/storyline), after idea discovery/selection**, run
the separate research-driven audience/tone decision documented in
`docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`. This stage compares creative
delivery modes (sarcasm, fictional character roast/hypocrisy, cross-episode
emotional payoff, comedic reversal, moral analysis) against **our own current
YouTube audience evidence** and accessible YouTube examples. Reddit debates
remain inspiration rather than target-platform success evidence.

Require a hook and instant proof, a coherent escalation/payoff, the tonal
narrator policy, verified source receipts including cross-episode needs,
spoiler boundaries, creative risks and a metric hypothesis. Select/lock the
angle/tone before constructing exact scene windows: a weak story premise
cannot be rescued only by color grading or funny lines.

For the current Maki S03E04 source94 revision, the user **has now authorized continuing** with the new YouTube-first tones/ideas and comparing multiple genuinely different uploads. Choose the most evidence-backed first test autonomously (roast-plus-earned-payoff favored as a **hypothesis**, not a proven retention winner). Preserve the prior 86.959s three-verdict master and its history. Every version requires first-3s explicit hook, receipts, earned escalation, complete original source dialogue, subject-safe dynamic framing, G9 as the tested baseline picture grade, and final existing AI QA >=8.5 overall / >=8 hook / >=8 pacing / zero critical defects. Mark actual retention as unmeasured until uploaded and viewed. Unlisted upload is user-authorized **after** QA PASS, while the user alone makes the video public.
This addition is a documented pre-script creative gate, not a newly
implemented application enum/service.

## Historical source94 G9 workflow rule (2026-10-08; superseded 2026-10-10)

Source94's test chose `pictureGrade=PREMIUM_SDR_MAX_RICH` (G9), and the currently deployed local-anime renderer retains this as a **technical fallback when no explicit grade is sent**. Do not turn that historical choice into the aesthetic default for all future Shorts. The **binding current rule is the per-Short/per-section frame-review policy at the top of this document**. Explicitly supply a quality-chosen supported request-wide grade today; per-section grading awaits validated implementation. Preserve authorial colors, clear faces/shadows/highlights, grade-before-captions and original audio clocks. Record each Short's own decision and visual QA evidence.

## Localized preprocessing error recovery BEFORE editorial compromise — 2026-10-08

**Quality first, not 2–3 Shorts/day.** A corrupt/missing caption window, transcript chunk, shot-analysis region, proxy passage or audio region must NOT quietly remove a strong hook, reaction or payoff from a Short. Identify precise episode/source/range and failure stage; **recover/reprocess the affected section** using the smallest validated existing unit and overlap where necessary, preserving healthy cached sections, model/WhisperX timing invariants, and original source footage. Verify the repaired audiovisual content and actual line/shot boundaries before restoring it to the plan.

The current `episode.preprocess` action is a stage-level workflow operation; `episode.transcript-preprocess` supports chunkSeconds/overlapSeconds, NOT caller-selected source timestamp ranges. If a source-window retry interface is missing, do **not** pretend the full-episode action offers section retry: first inspect the worker/services and add a truly scoped, cache-safe repair tool in an authorized implementation phase, or use the least-expensive existing safe stage. Preserve full-episode WhisperX verification: repairing source clips for render does not waive all-word coverage.

After a demonstrably unsuccessful targeted repair, voiceover only that **specific** section over factually relevant visual evidence with muted untrustworthy source audio; or remove only the irreparable part if the story still has a compelling, truthful start, escalation and payoff. Escalate/abandon concept if a necessary climax or hook remains broken. A failed or partial preprocessing stage is not a reason to accelerate toward a daily quota. Record why and where a fallback was made, all effects on captions/timing/source audio, and final AI QA recheck. Per-Short visual finishing, not mandatory G9, is the working anime quality standard.

**Bounded operator repair action:** `episode.transcript-window-cache` now connects to Spring's already implemented `/{sourceContentId}/dub-transcript/cache?startTimeSeconds=&endTimeSeconds=` with <=180s finite window validation and reuse of cached coverage. It must be coupled with checking actual returned transcription `engine`, source identity and visual/audio evidence. The global full-episode `episode.transcript-preprocess` still does not have source-time window args. Existing Groq result cannot meet WhisperX source-caption timing criteria.


## Reusable final AAC mastering invariant — 2026-10-09

Final creative Short mastering must keep **original anime PLAY_SOURCE dubbed actor audio at 1.0× with its real source trim and word timestamps**. After measured two-pass dynamic FFmpeg loudnorm, **both** normal and audioDesign mixed final-master branches resample to PCM 48kHz without asynchronous timestamp stretching and set output audio PTS from decoded sample count using `aresample=48000:async=0,asetpts=N/SR/TB`. Do not apply this at source-scene trim, use `-shortest`, accelerate actor audio or fabricate word timings. This is a deterministic renderer/mux invariant, not an AI editorial choice. Source95 validated with original two-scene 11.305s Yuji/Judgeman test, two real master branches: both audio11.328s and container11.366s, zero AAC duration anomalies or packet gaps, native captions legible, G9 and 24000/1001 preserved. See `docs/short-production-runs/2026-10-09-source95-step16d-timing-investigation.md` for evidence and exact deployed SHA. Release still requires full-Short peak/loudness, subjective dialogue intelligibility, source-caption completeness, narrative and portrait-framing QA; do not treat a controlled short A/V test as a published/full video.


## Source-aware Step17 visual defect detection — 2026-10-09

When planning moving anime in a portrait Short, inspect the **exact selected source window** at the real shot boundaries and at least one representative frame *inside* each important shot, not only a face detector's focusX or coarse story-label metadata. A detected face count of 0 may be a valid mask, footwear suspense shot, far-field camera or bright flashback. But a **sustained hard-black shot** under an important creator narration is a source-selection/visual continuity defect: change the source visual with source-grounded evidence, not by reframing black. `videoShotEdits` take precedence over scene `FIT_BLUR`; keep the edits absent for whole-source fallback unless the scene is split safely or hybrid per-shot wide composition is validated. Keep actor audio1.0x and immutable source word clocks when splitting source-audio scenes, and align muted source narration cuts to actual measured Kokoro phrase durations. Source95 Step17A read-only review found previously unnoticed ~900.566–902.568 hard-black aftermath inside a selected narration visual (corrective candidate Yuji reaction then Higuruma hallway), and corrected a misidentified Higuruma ending reaction to the **real centered Yuji closeup at1163.5–1168.5**; see `docs/short-production-runs/2026-10-09-source95-step17-grounded-framing-plan.json`. This is a planning/audit milestone, not proof the full Short or a shot-split preview was rendered.
