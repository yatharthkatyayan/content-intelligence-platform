> **2026-10-20 ANIME MOMENT LAB CONTENT-FORMAT STRATEGY — PROPOSAL, NOT YET CHANNEL LOCK:** Owner asked what video types can maximize Shorts engagement/virality after approving permanent AMV editing rules. [Review the evidence-led proposed flagship identity and 12-Short test slate](ANIME_MOMENT_LAB_VIRAL_FORMAT_STRATEGY_2026-10-20.md): 'The Moment Everything Changed' source-first cinematic micro-story as main hypothesis, supported by Character Verdict, Fight IQ, Hidden Cost, while chronological Episode Recaps stay a separate product. These are **suggestions only**, not yet owner-approved fixed mix or proof of virality; use current real read-only channel/rights/Shorts-feed data before selecting any actual upload. Keep no-duplicate/no-API-publication and source/caption/rights controls. For any new production, visual quality follows the separate binding [AMV editing and color contract](AMV_SHORTS_EDITORIAL_PACING_AND_VISUAL_FINISHING_CONTRACT.md).

# YouTube Audience & Tone Strategy — separate pre-script editorial gate

> **2026-10-17 P0 FRESH EXTERNAL DATA BEFORE EVERY IDEA OR SCHEDULE:** Every new content-generation cycle and every specific recommended YouTube Studio posting time requires an independently fresh, direct authenticated YouTube API round trip—not just previously persisted analytics, a prior snapshot, a sync + DB read, or an advisory release planner. Check actual per-video playability/privacy/territory and separate blocked, claimed/unknown, or never-public Shorts from normally distributable videos before interpreting view/retention failures. Use direct Analytics for newest fully processed reporting dates and direct Data API for latest lifetime counters/status; rights/Content ID need user Studio Checks. For full evidence/fail-closed semantics and existing code capability gaps, read [YOUTUBE_LIVE_API_PREFLIGHT.md](YOUTUBE_LIVE_API_PREFLIGHT.md). This policy does not create any YouTube write permission.


> **2026-10-13 JJK FANDOM RESEARCH (READ BEFORE IDEATION):** [Source-grounded fandom study](research/JJK_FANDOM_AND_SOURCE_FIRST_SHORTS_RESEARCH_2026-10-13.md) records different positive audience motivations (action, drama, character presence, original dub, humor, grounded rivalries) and dislikes (redundant exposition, untagged manga spoilers, unwatchable action and low-effort edits). Discovery based on fan interests is encouraged but **must be followed by proof of real animated source action/reaction and natural English dub** before scripting. Interest or fan-vote totals do not mean enough footage exists. This turn requests documentation only; no script/tone code, render or YouTube changes.

## 2026-10-10 publication override

YouTube audience research, script strategy and **read-only** channel analytics are still required. All older historical text about ChatGPT uploading, 2–3 daily releases, choosing scheduled slots or publishing experiments is **superseded**: no ChatGPT/API YouTube upload, even unlisted, and no automated/public schedule or remote metadata writes. The user uploads/publishes manually in Studio. The previous source94 Maki API-upload reach restriction is user-suspected, not proven algorithmic suppression. Any experiment requires a separately manually uploaded video and real postpublication viewer evidence.

Created: 2026-10-08
Status: **RESEARCH COMPLETE / USER BRAINSTORM PENDING / NO RE-RENDER AUTHORIZED**

## Decision and scope

The user wants a standalone **YouTube-first audience/angle/tone strategy stage**
between discovery/idea selection and final script/storyline lock. The platform
must not directly repurpose the strongest Reddit argument as the YouTube
narration/format. Reddit and similar discussions are opportunity seeds, not
evidence of how this particular YouTube audience responds.

Sarcasm, playful roasts, character hypocrisy, payoff-driven humor and well
supported cross-episode callbacks are first-class candidate approaches. The
exact dominant format is **not locked** pending a collaborative brainstorm and
future YouTube performance tests. Avoid invented claims, personal harassment,
sexualized insults, discrimination and accidental endorsement of Naoya's
misogyny; criticize fictional character behavior and use verified scene
receipts rather than putting unsupported lines into the dub.

This is a **creative workflow policy/documentation stage only**. No new
persistent Java stage/schema/controller, default prompt change, full Short
rerender, publication, requeue or deployment has been authorized or completed.
Existing G9 grading choice is unaffected.

## Evidence: owned-channel refresh (2026-10-08 UTC)

Repository control issues:
- #1824 `youtube.analytics.sync(backfill=false)` completed HTTP 200, roughly
  2026-10-08 08:25 UTC; 3 uploaded Shorts discovered; 17 daily rows upserted;
  3 realtime snapshots; 200 retention points; 15 traffic-source rows. One
  YouTube Analytics per-video upstream backend error for Toji occurred during
  sync; recent Toji persisted metrics and real-time snapshots nevertheless
  remained available; do not misrepresent the old processed totals as fresh.
- #1825 `youtube.analytics.videos(days=30)` HTTP 200;
- #1826 `youtube.analytics.channel(days=30)` HTTP 200;
- #1827, #1828, #1829 individual `youtube.analytics.video` results with
  realtime snapshots, retention and traffic-source arrays.

Channel: **Anime Moment Lab**, `UCTRpUFj2JlOaEmprYFjaylw`.
Snapshot source (latest live/Data API): 2026-10-08 around 08:25 UTC.

| Short (YouTube ID) | Current realtime views / likes / comments | Processed engaged views | Processed avg view % | Processed shares / subscribers gained |
| --- | --- | ---: | ---: | --- |
| Toji spent 47 hours nerfing Gojo (`bp08AgKPoNo`) | **1328 / 48 / 1** | 581 | 36.62% | 0 / 0 |
| Gojo's mission had a second threat (`ZsEcOi1BtXw`) | **1387 / 53 / 1** | 765 | 34.82% | 0 / 1 |
| Why this hallway never ends (`KAUMgqDCJAA`) | **1348 / 53 / 2** | 891 | 37.68% | 2 / 4 |

Across the three latest realtime snapshots: **4,063 views, 154 likes,
4 comments**. These are current Data API snapshots; do not substitute the
lagged deep-Analytics totals.

30-day processed channel rollup as of refresh:
- 3 Shorts, **2,237 engaged views / 3,617 processed views**;
- 1,244 minutes watch time;
- average view duration 32.03s; average percentage viewed 36.32%;
- 136 processed likes / 3 comments / 2 shares;
- 5 subscribers gained, 0 lost;
- 930 conventional thumbnail impressions / CTR 4.84%.
Shorts-feed discovery is dominant in per-video traffic sources; conventional
thumbnail CTR should not be treated as Shorts-feed swipe-to-watch rate.

Per-video sampled YouTube audience-watch-ratio curve (percent of total video):
- **Toji:** 5% 1.066; 10% 0.712; 20% 0.518; 50% 0.309;
- **Mission:** 5% 1.059; 10% 0.739; 20% 0.367; 50% 0.260;
- **Hallway:** 5% 1.082; 10% 0.687; 20% 0.496; 50% 0.336.
These are watch ratios, not the Studio "stayed to watch" swipe rate. All
three exhibit meaningful early drop. Frame-accurate causation (the specific
sentence or still responsible) is unproven without contextual review.

**What own-channel data does show:** Hallway has the best processed conversion
in this small sample (4/5 subscribers, both shares, 2 processed comments)
and highest processed average-viewed %; Toji's higher raw average watch seconds
and 48 current likes have not yet translated into known equivalent conversion.
**What it does not show:** success of sarcastic narration, mockery, Naoya roasts,
Maki cross-episode history, or a specific commenter demographic. None have
received a controlled YouTube test. Sample size is only three published Shorts.

Official methodology:
- YouTube Shorts performance metrics:
  https://support.google.com/youtube/answer/12942217
- Engaged views, stayed-to-watch, reach terminology:
  https://support.google.com/youtube/answer/12220281
- Retention curve metrics:
  https://developers.google.com/youtube/analytics/channel_reports
- Updated 2026 qualification explanation:
  https://blog.youtube/news-and-events/youtube-monetization-qualified-watch-hours-shorts-views/

## Public discovery: relevant fandom signals, not verified direct YouTube experiments

1. Recent r/Jujutsufolk commentary contrasts Maki/Naoya fandom perceptions,
   includes anecdotes about disagreement in **YouTube comment sections**:
   https://www.reddit.com/r/Jujutsufolk/comments/1w9rkge/naoya_fans_talking_about_maki_maki_fans_will/
2. r/Jujutsufolk has discussed satirical "was Naoya right" edit trends and
   claims some perform better than the creators' usual clips; this is
   **secondhand anecdote**, not independently verified YouTube performance:
   https://www.reddit.com/r/Jujutsufolk/comments/1uryijm/the_was_naoya_right_posts/
3. Publicly indexed 2026 YouTube Short examples indicate comedic "aura",
   Naoya hair-flip memes and Maki payback visual framing do exist, e.g.:
   https://www.youtube.com/shorts/PyOR7A5EHMU
   https://www.youtube.com/shorts/I9i_nIuNE4I
   These links support *existence/format*, not an asserted views/retention rank.
4. r/Jujutsufolk Maki/Naoya meme thread contains a fan reaction to
   "Naoya slander" edits:
   https://www.reddit.com/r/Jujutsufolk/comments/1vdmm33/maki_slander_i_found_from_yt_shorts/

Do **not** claim these sources establish that YouTube prefers roasts,
sarcasm or misogyny-related arguments over moral trials. Treat them as
discovery material for a YouTube-specific testable creative hypothesis.

## Stage charter (candidate operation, pending brainstorming)

Working name: **YOUTUBE_AUDIENCE_TONE_STRATEGY**.

**Placement:** after channel analytics + fandom/source discovery + candidate
idea selection/breadth pass; **before script locking, final editorial scene
authoring and creative render**. If the selected story angle changes, revise
the story package rather than dressing the existing immutable timeline in new
one-liners. For Maki, an eventual selected revision may require a deliberate
full pipeline restart and new render revision after the user approves it.

Inputs:
- current owned-channel YouTube performance + retention;
- comparable accessible YouTube Shorts titles/hooks/examples/comments
  where verifiable, including direct platform evidence vs secondhand mentions;
- subreddit and other fandom signals clearly labeled as discovery only;
- source 94 verified episode/transcript/proxy, actual footage receipts;
- optional cross-episode/source assets with verified local availability and
  spoiler/time/cost constraints.

Outputs (draft, not persisted in a new DB table yet):
- 3-5 **YouTube-specific concept/tone combinations**;
- one strong **instant hook**, a **visual first receipt**, escalation/payoff,
  contextual setup budget and a plausible end/comment prompt per variant;
- role of humor: narrator sardonic voice, exaggeration for comic effect
  without altering canonical facts, character hypocrisy roast, vindication,
  comedic reversal, suspense -> punchline, callback/cross-episode contrast,
  or analytically serious version as the control;
- production evidence/cross-episode dependencies, confidence, spoiler boundary;
- a reasoned prediction for *which YouTube metric* should benefit, what
  could backfire (misframed anime canon, gratuitous provocation, pacing loss,
  repeating meme over time, too many source jumps);
- comparative score rubric: first 2-5 seconds, payoff speed, visual receipts,
  audience comprehensibility, originality, coherent story, retention,
  laugh/rewatch likelihood, comment conversion, subscriber conversion,
  source cost/verification;
- **human discussion and creative lock for current Maki revision before any
  queue/re-render**.

## Specific Maki S03E04 (sourceContentId 94) brainstorming lanes — provisional

**A. Naoya's confidence was writing checks Maki cashed (character-hypocrisy
roast).** Dramatic setup that quotes a real boast, then lets the exact Maki
fight beat deliver the embarrassing reversal. Character-roast targets: ego,
Toji gatekeeping, clan privilege, misogynistic contempt where supported by
dub/visible evidence. Avoid telling an unsupported invented dialogue quote.

**B. They spent years treating Maki like a mistake—then acted surprised
when she stopped taking orders (cross-episode emotional/payback contrast).**
Cross-episode Maki/Zenin treatment -> later Mai loss/reversal -> Naoya payoff.
Higher emotional depth and channel identity potential; costs more receipts,
episode continuity verification, and spoiler management. Validate actual
availability before promising a specific cross-season visual sequence.

**C. The Zenin clan learned absolutely nothing from Toji (family-history
callback).** Cross-episode/saga contrast, escalation to Maki's reversal.
Strong potential for comedy + meaning; avoid implying Toji/Maki exactly
equivalent or off-screen causality unsupported by source.

**D. Three verdicts, but delivered like a sardonic prosecutor.**
Preserve the already completed three-count trial, make the narrator more wry
and the verdict transitions less lecture-like. Lower production cost, but
moral-verdict framing remains central and may still suffer YouTube scroll
friction. Treat current completed cut as the **serious-control baseline**,
not as a failed YouTube format (it has not been published/tested).

These are **research hypotheses**, not final script/title/anchor selections.
Do not assign fabricated likelihoods or promise audience success.

## Decision & next step

**ACTION REQUIRED — brainstorm with user.** Compare roast vs cross-episode
payback vs family callback vs sardonic verdict and decide whether to combine
the strongest two, the spoiler policy, and required payoff. Only **after**
that creative lock may GPT revise source94 story/script/final plan and
explicitly queue a new revision. Do **not** now rerender, requeue, publish,
delete, or overwrite the current completed 86.959s three-verdict artifact.

Preserve completed source94 job #30/artifact and accepted G9
`PREMIUM_SDR_MAX_RICH` as the downstream picture grade for the **eventual**
new final render when the user authorizes proceeding.


## 2026-10-08 decision support — US-first AVD and retention ranking (PROVISIONAL)

**Question:** Of the three Maki approaches A (Naoya arrogance roast), B (Maki's past-versus-present vindication), and C (Zenin clan/Toji family-history callback), which should be developed first to maximize Shorts-feed initial engagement, retained viewing, and engaged average view duration while avoiding the current early decline? The user reports that US viewers are the channel's largest geography. This reported audience priority is an editorial requirement, **not** proof of a US-specific preference for any tone or proof that the reported geography was independently verified in this turn.

**Decision hypothesis:** Prioritize a **Naoya hypocrisy/ego roast as the first-second packaging**, supported by **Maki's prior treatment -> earned comeback -> Naoya humiliation** as the story engine. This is *A + compact B*, not a full Reddit-style moral trial and not a pure one-joke roast. No creative lock until discussion/approval.

### Qualitative comparison (not measured forecast)

| Dimension | A: Naoya roast alone | B: past -> present alone | C: Zenin/Toji callback |
| --- | --- | --- | --- |
| Initial 1–3-second swipe resistance | Highest candidate: obvious antagonist + instant contradiction | Medium-high if cold-open payoff first; lower if childhood recap/setup first | Medium for broad feed; depends on Toji lore recognition |
| Early 5–20% retention | Strong if boast and first visual contradiction arrive immediately; risk if same joke repeats | Strong only when chronology is compressed and Naoya/conflict appears early | Lower because family comparison may need setup and multiple timelines |
| Engaged AVD / sustained middle | Medium unless escalating beyond one joke | Potentially highest **if** story earns payoff; also greatest risk from long setup | Medium, with niche lore and crossover jumps |
| Final payoff / shares / future-channel identity | High embarrassment/reversal, risk of cheap one-note meme | High emotional vindication; Hallway's stronger sub/share conversion makes depth worth keeping as a hypothesis | High among context-rich fans; narrower cold-audience accessibility |
| Verdict | **Best single first test** for early retention | Best component for sustained watch time | Reserve as a light one-line callback or later standalone experiment |

**Combined A+B outranks any pure candidate as the working creative bet**, since it uses the instantly understandable roast to earn attention, then switches to a very short prior-treatment receipt before escalating to a real on-screen result. This is not an empirically measured prediction: only three channel Shorts are published, none tests sarcasm/roasts, and existing videos differ in multiple dimensions.

### US-first adaptation — creative requirement, not cultural stereotype

- Use clear conversational **American English** with dry, confident, specific sarcasm rather than heavy regional slang, Reddit jargon, profanity, or lengthy moral vocabulary.
- Make the premise understandable to an English-speaking viewer who knows the characters but cannot recall the exact episode: **Naoya believed Maki was beneath him; the footage proves otherwise**. Require no knowledge of obscure clan genealogy for the first 5–10 seconds.
- Character hypocrisy and a sharply timed reversal drive humor; mock Naoya's conduct, entitlement, arrogance and evidenced contempt, never misogyny as a positive identity and never groups of real viewers.
- Original anime dialogue/visual reactions are the **receipts**; avoid overtalking iconic source-audio moments. Source G9 finishing stays locked.
- Storyboard for captions readable on a US mobile phone with sound optional; no fixed upload-time/US algorithm claim without geography/time-of-day data.

### Candidate beat map for discussion, NOT a locked plan

Target **approximately 50–65 seconds to trial** if credible evidence/story permits; shorter or longer only when the actual source story earns that runtime. Current preserved three-verdict master is 86.959 seconds and is not an experimental result. The time windows below are creative budgets, not source-video timestamps or an approved render:

1. **0–2s:** open on Naoya's arrogant demeanor and a sharp contradiction, e.g. *"Naoya picked the worst person to underestimate."* Provide immediate character/action picture; avoid a cold definition of Zenin hierarchy.
2. **2–8s:** visible quick receipt of contempt or arrogant Toji comparison (use authenticated original source line if quoted).
3. **8–16s:** *one or two* verified earlier-treatment / Mai/Maki receipts, subordinated to the current conflict. Do not create a long chronology recap.
4. **16–30s:** Naoya overcommits; Maki reads or counters his technique. Preserve visual action and relevant source audio; raise the stakes rather than repeating insults.
5. **30–48s:** fight reverses; use Naoya reaction, Maki's decisive footage and the real source payoff *"Sorry. Can you repeat that?"* at a narratively natural point rather than narrating over it.
6. **48–~60s:** short irony tag or emotional resolution with an optional very light Toji callback if understandable without exposition; no detached question/CTA that dilutes the payoff.

**Important:** Do not frontload the *complete* win in the hook: tease the imbalance and promise a reversal, then let viewers experience the strongest payoff later. Source alignment, character framing, factual checks, full-episode caption verification and original-audio scene boundaries remain mandatory. Cross-episode footage availability/rights and previous Maki treatment receipts must be audited before locking B clips; do not invent episode IDs/times.

### Experimental design and success metrics

Treat three controllable axes **independently**: idea/premise, narrative tone, and actual receipt footage/visual edit. First produce a coherent combined A+B concept, then compare against the preserved serious three-verdict Short *as an internal editorial baseline only*. An uploaded comparison would not isolate tone if length, visuals and story all change; avoid falsely attributing outcomes.

For a later controlled test, hold premise, length band, first visual proof and footage quality as close as practicable between a dry-roast and a serious narrator version. For a separate idea test, compare A-only against A+B with matched delivery/editing.

Primary YouTube measurements: **stayed to watch** (swipe-to-view), engaged views, first 1–3s and 5/10/20%-of-runtime retention, audience-watch-ratio at ~50%, engaged AVD and average percentage viewed, plus completion; secondary: shares, subscriber gains per engaged view and return viewers. Compare similar runtimes; never optimize raw AVD by lengthening a lower-retention video. Review US geography split and US-specific retention *only if available*; current country preference is user-reported.

Owned-channel baseline in this file: three published Shorts, all with early retention decline; the Hallway Short has the highest processed average percentage viewed (37.68%) and leads known shares/subscriber conversion. This **motivates** fast clarity plus story payoff; it does not prove the hybrid is a winner. Confidence is **medium for conceptual choice / low for performance magnitude**.

**Creative checkpoint:** present the ranking, select the exact Naoya roast/emotional-payback balance with the user, and only then authorize an editorial/source audit and eventual render. No pipeline restart, full-Short render, requeue, publish, deployment or code change performed for this analysis.

## 2026-10-08 user update — select creative tone by REAL retention, allow multiple distinct uploads

The user explicitly removed the restriction to one Maki concept/tone: the platform may develop **several meaningfully different Shorts**, then evaluate their actual YouTube retention after publication, rather than asking the user to lock a single roast vs serious tone up front. The ranking earlier in this file is a **hypothesis and production order**, not an exclusive winning concept or a human creative approval blocker.

Suggested experiment portfolio, after publishing setup/quality gates: A=Naoya roast first, AB=roast with mini emotional backstory, B=past-versus-present vindication, and optional C=Zenin/Toji warning if enough unique creative substance. Retain the serious 86.959s three-verdict master as an **internal control** until it independently passes the same quality/retention-prediction gate; do not assert it has been audience-tested.

Make each public upload a distinct original editorial product with a clearly different thesis and visual/story progression. Avoid mere minimal-revision near-duplicates and rapid flooding. Compare stayed-to-watch, early/middle retention curves, engaged AVD, percentage viewed and subs/shares, especially among US viewers where geography-specific data is available. Use per-video sample sizes and a consistent post-upload maturation window; compare similar-duration editions and note time-of-day and audience mix confounders.

**User's latest priority order:** First set up **quality-gated YouTube publication**, requiring high-quality test plus a prepublication *predicted* audience-retention/editorial score. The existing AI-operated QA stage MUST enforce overall >=8.5/10, hook >=8.0/10, pacing >=8.0/10 and no critical defects; do not add a redundant database quality validator. Real YouTube audience retention is measured only *after* an upload has public viewers; it cannot pass a pre-upload gate. See `docs/YOUTUBE_PUBLICATION_READINESS.md`. The Google OAuth publishing-scopes opt-in is now committed but defaults OFF; publication write gate remains OFF; no Short upload, publishing, render, schedule or requeue is authorized by this setup phase.

**Supersedes** old “one Maki angle must be chosen by the user before proceeding” creative-lock language for routine future variant discovery; per-artifact release approval still remains mandatory.

## 2026-10-08 — tone-stage operational activation and multi-video permission

The earlier brainstorm-only hold is **superseded**. The user instructed agents to **incorporate tone/retention steps into the real Short-creation pipeline, update documentation, and create the next Short**. First trial should use **Naoya roast + Maki compact emotional vindication/payoff** if verified visuals support it; this is a first experimental hypothesis, not a claim that we know its real YouTube AVD. A pure roast and a stronger cross-episode childhood-treatment contrast remain distinct experiments for subsequent production. Do not mass-upload superficial derivatives.

The accepted per-video gate is *existing AI editorial QA*, **not new persistence or code score validation**: final MP4 must score >=8.5 overall, >=8 hook, >=8 pacing/retention, with no critical defects. Rework failed outputs and preserve the prior 86.959s serious trial as a control.

**Upload policy clarified:** the user will manually make videos public; the platform can upload a separately QA-passed video as **unlisted** once the write-worker configuration is safely enabled. YouTube OAuth on Anime Moment Lab has been verified to grant both `youtube.upload` and `youtube.force-ssl`; public API audit status should not block preparing an unlisted review copy, but actual upload privacy needs post-upload verification and quota/Google restrictions could still interfere. Do not take the public-finalization approval action.

## Publishing-time experiment hypothesis — 2026-10-08

For the first **QA-passed Naoya roast + Mai stakes** YouTube unlisted Short `B2XHz2aLbdE`, user-facing recommended manual PUBLIC schedule is **Friday 2026-10-09 19:00 EDT = 16:00 PDT = Saturday 2026-10-10 04:30 IST**. This is a balanced U.S. coastal test and informed **prior**, not a measured per-hour channel peak. Buffer July 2026 analysis of 1.8 million Shorts/longform samples ranks Friday late-afternoon/evening posting highly; official YouTube says upload time does not control long-term discovery. Sources: https://buffer.com/resources/best-time-to-post-on-youtube/, https://support.google.com/youtube/answer/141805 and https://support.google.com/youtube/answer/9314416?hl=en.

Live channel control #1949 (30 days) summarized four uploaded YouTube records, of which only three are actually published, and ~3,617 processed views; API report does not expose an hourly U.S.-only watcher activity heatmap. Thus do not infer we have discovered the channel's optimum. Future controlled tone tests should record U.S. daypart/time zone and rely on Studio > Analytics > Audience > **When your viewers are on YouTube** (28-day report) when available. Compare at similar post-release observation periods, separating creative story/retention effects from scheduling effects. User performs the PUBLIC scheduling themselves; no automated public-finalization.

## 2026-10-08 — daily U.S.-audience Shorts cadence and same-day scheduling

The user set a **production/publishing target of at least one independently high-quality Short per day** and asked for a **today** publishing time targeting U.S. viewers. This is a target, not permission to lower final video standards, auto-publish publicly or fabricate a finished/QA-passed Short. One real editorial product per day is preferable to several near-duplicates; support a queue of upcoming genuinely distinct tone/story variations and prepare unlisted uploads only after the existing QA gate passes (>=8.5 overall, >=8 hook, >=8 pacing, no critical defects). Public/scheduled visibility remains user-controlled in YouTube Studio. Record U.S. publication *date* and precise EDT/PDT and IST equivalent for each video.

**Thursday 2026-10-08 U.S. evening recommendation:** `2026-10-08 19:00 EDT` = `2026-10-08 16:00 PDT` = **Friday 2026-10-09 04:30 IST**. This is the preferred **U.S.-date Thursday** slot, although the calendar date is already Friday in India. The user was at 2026-10-08 ~16:35 IST when they asked; if they strictly need an **India-date Thursday** publication, **Thursday 2026-10-08 23:30 IST** = **Thursday 2026-10-08 14:00 EDT / 11:00 PDT**, an earlier U.S. afternoon/lunch compromise with less prime-evening coverage. Do not mistakenly present 04:30 IST Friday as still Thursday in India. **A U.S.-day-based daily publishing target will naturally happen at ~04:30 IST on the following India calendar day**.

Third-party Buffer 2026 Shorts analysis ranks Thursday ~19:00–21:00 local-viewer time as high-performing, but these are general cross-channel tendencies, *not owned-channel validation*: https://buffer.com/resources/best-time-to-post-on-youtube/. Prefer `YouTube Studio > Analytics > Audience > When your viewers are on YouTube` if the 28-day heatmap exists: https://support.google.com/youtube/answer/9314416?hl=en. Our own channel analytics presently include just 3 public Shorts without a trustworthy U.S. hour-by-hour viewer report. Vary publish slots as a controlled experiment if necessary, evaluating first 24/48 hours, 7-day retention and engaged views with similar runtimes/story classes. YouTube Help cautions that upload/publication timing is not known to drive *long-term* recommendations.

## Daily US-targeted Shorts cadence — confirmed user decision 2026-10-08

**Operational target:** aim to complete and have a publish-ready **minimum one truly distinct, existing-AI-QA-passed Short each day**, and recommend a specific US-targeted publishing time in IST. **Do not auto-publish or bypass quality when inventory is unavailable**. The user will schedule/make uploaded unlisted review copies PUBLIC personally through YouTube Studio. Maintain the accepted model QA gate >=8.5 overall / >=8 opening hook / >=8 pacing, zero critical defects, plus G9 for anime. The production SLA is a goal, not a waiver.

**Today's one-off release slot:** For Thursday October 8, 2026 in **India**, user explicitly asked to publish *today*, so recommend **23:30 IST Thursday October 8**, i.e. **14:00 EDT / 11:00 PDT Thursday October 8**. This is a pragmatic same-day compromise, **not** the best US early-evening hour. US Thursday 19:00 EDT / 16:00 PDT = **04:30 IST Friday October 9** is the better US-evening test if a next-calendar-day IST slot is acceptable. The prior recommendation of Friday US evening / Saturday India morning for this particular first Naoya Short was superseded by the user's request for today. Source https://buffer.com/resources/best-time-to-post-on-youtube/ highlights Thursday 7–9 PM in viewer-local time. YouTube notes scheduling may aid initial audience availability but is not known to affect long-term discovery: https://support.google.com/youtube/answer/141805.

For daily planning, select available quality-passed inventory, use actual `When your viewers are on YouTube` heatmap where present, and otherwise test Eastern prime-time/Pacific afternoon overlap. Preserve named timezones/date/daylight-saving conversions; **never tell the user 'today' if the IST date is actually tomorrow**. Track per-video U.S. publish time, views, engaged views, first-3-second retention, AVD/APV, shares/comments/subscribers. Channel-level analytics do not yet expose validated hourly US-only viewer data.

## Daily target update (2026-10-08)

Target at least one Short per IST calendar day, subject to existing AI QA PASS and manual YouTube Studio release. For today 2026-10-08 recommend 23:45 IST (14:15 EDT / 11:15 PDT). This is a same-day US daytime compromise, not a proven hourly audience peak. Track actual upload/public timestamps and post-release US retention. The previously suggested Saturday 04:30 IST remains a separate Friday USA evening option.

## 2026-10-08 — geo-aware 2–3 Shorts/day scheduling replaces single-daypart guess

User explicitly upgraded the cadence target from one Short/day to **2–3 *distinct, QA-approved* Shorts per US Eastern release day** and authorized ChatGPT/platform to schedule ready videos automatically at the next strong release slot, not just suggest a slot or wait for weekend. Planning refreshes **actual channel country watch-time**, optionally US state watch-time, and excludes near-conflicts with already scheduled public videos. At least 3 hours between releases; 2–3 is an *aspiration* not permission to skip editorial/audio/caption/rights QA. G9 retained.

The live YouTube Analytics API officially supports `dimensions=country` (`estimatedMinutesWatched`, views, average duration) and `dimensions=province&filters=country==US`. It does **not** expose the same precise 28-day hourly viewer-online heatmap shown in YouTube Studio. See https://developers.google.com/youtube/analytics/channel_reports and https://developers.google.com/youtube/analytics/sample-requests. Treat timing as **geo-weighted local-daypart heuristic**, not observed hourly completion propensity. US East/Pacific are initially modeled as 60:40 absent supported state breakdown; *do not mislabel that ratio as measured US audience shares*. If no country rows, explicitly mark FALLBACK. China/European etc time zones should not be guessed from ambiguous province strings. Country audience weights are updated per planning request, not locked forever from three initial Shorts.

Planned implementation returns up to three conflict-aware candidate slots in next 72h, across EDT/EST, PDT/PST, IST and UTC, with source freshness and relative country watch-time. It must be invoked **fresh before each real scheduled video**, followed by exact video-ID Google API readback. The earlier **Thursday 23:45 IST for Naoya** is a *prior already completed one-video schedule* and must not be moved or duplicated because of this new policy. On release and thereafter compare actual United States versus other-country watch time, stayed-to-watch, engaged view duration, per-video retention and competing content types; do not attribute success solely to release hour.

## First actual geographic scheduling-data validation — 2026-10-08

Read-only control **#1989** returned HTTP **200** against the newly deployed scheduling endpoint: evidence **LIVE_COUNTRY_ANALYTICS** for **2026-09-10–2026-10-07**, US state rows available and no hourly heatmap. Source watch-time country shares: **US 520 minutes / 48.0%**, **India 182 / 16.8%**, **Philippines 152 / 14.0%** (smaller GB/CA/AU/DE et al.). **US is the largest individual market, not over 50% of total watch time.** This supports optimizing both U.S. coast coverage and secondary country dayparts rather than assuming every viewer is American. The API's country metrics are processed reporting, not live Shorts-feed early-hour traffic; observe lag.

The planner read the already-scheduled Naoya Short `B2XHz2aLbdE` at **2026-10-08T18:15:00Z** and did not propose any release inside the 3-hour exclusion period. Initial sample scored Thursday **18:00 EDT** / Thursday **21:00 EDT**, followed by a weaker Friday 12:00 EDT tentative slot. A follow-up score adjustment reduces overweighting wait time, to avoid picking a low-activity next-day morning over a better next-day evening; **recheck actual post-deploy recommendations before treating these proposals as final**. No new video was scheduled or uploaded by this experiment; there is no new QA-passed inventory yet.

### Validated final planner ranking after the wait-time fix

Control **#1995** returned HTTP 200 from deployed revision **a8457014f5998feb6ef63c2767b9d32d38adcab3**, still showing live 28-day country watch-time shares US 48.0%, IN 16.8%, PH 14.0%, and US state rows. With **Maki's Thursday 2026-10-08 18:15Z** scheduled release already occupied, the three **hypothetical next available** windows are:
1. **Thursday Oct 8 18:00 EDT / 15:00 PDT** = **Friday Oct 9 03:30 IST**, UTC **2026-10-08T22:00Z**, ~3h45 after Maki.
2. **Thursday Oct 8 21:00 EDT / 18:00 PDT** = **Friday Oct 9 06:30 IST**, UTC **2026-10-09T01:00Z**, 3h after the preceding candidate.
3. **Friday Oct 9 21:00 EDT / 18:00 PDT** = **Saturday Oct 10 06:30 IST**, UTC **2026-10-10T01:00Z**, only if another independent QA-passed video is available and the planner still ranks it after refresh.

**These are advisory slots, not scheduled new video uploads.** The two Thursday U.S. windows could theoretically make **three Thursday US releases total including Maki**, but only if two more independently quality-passed Shorts actually exist. Current accepted Short production does not have two more available at this milestone; leave slots unfilled rather than release failed/duplicated videos. Planner will recalculate before each upload/schedule and may select different slots as audience geography changes.

## 2026-10-09 — Source95 JJK S03E09 complete YouTube tone gate (NOT a Maki creative re-lock)

**Canonical run-specific report:** [source95 Step14A YouTube tone plan](short-production-runs/2026-10-09-source95-step14a-youtube-tone-plan.md). The earlier Maki brainstorm-only language above is superseded by 2026-10-08 user authorization for multiple distinct experiments; it does not block another episode's default autonomous selection.

Fresh owned-channel sync [control #2288](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/2288) on Oct8 22:15Z: 4 records, **3 previously published Shorts** with processed 2,241 engaged/3,629 views and significant first 10–20% abandonment; fourth Naoya roast unlisted record has 4 realtime views / zero processed retention, so **no real audience validation yet for roast/sarcasm**. Mature public Hallway Short remains best among these on 37.66% average viewed, 2 processed shares and 4 subscribers gained. The newest reporting/public snapshots must not be conflated; processed/channel and realtime/Data API views are separate. Source detailed controls #2289–#2295.

**Source95 chosen first trial**: Yuji 'retrial → confesses to Shibuya mass murder' immediate authentic picture and harsh Judgeman death verdict, creator dry one-line irony, reveal evidence of Sukuna's involuntary control much later, then Yuji's earned moral guilt. Score qualitatively **4.5/5 opening** and **4.5/5 middle/ending**, editorial planning only, **NOT finished-MP4 QA or measured YouTube**. This is an early-stop-scroll test with a true emotional argument, not a pure Reddit morality poll. Real source proof [Step13](short-production-runs/2026-10-09-source95-step13-source-evidence.md); rigorous canon claim bounds [Step14](short-production-runs/2026-10-09-source95-step14-fact-check.md). Do not claim a formal Judgeman acquittal or mock Yuji's actual trauma. Hero/source-dialogue word-level captions require selected-window proof before rendering.

**Independent future variant 1**: Higuruma's attorney/justice crisis, driven by the lawyer's reaction and his own violent guilt. **Variant 2**: Shibuya survivor guilt via independently verified prior-episode footage. A cheap standalone repetitive courtroom roast is **rejected**. Backlog updated with SELECTED/EXPERIMENT/DEFERRED/REJECTED statuses. Current Step15 next = write real story/script; selected exact source clips, scene engineering, G9 grade and QA are **not yet done**. 


## 2026-10-10 — User-suspected low reach on Naoya/Maki source94: READ-ONLY evidence and undecidable Shorts-feed exposure

After source94 Naoya/Maki video `B2XHz2aLbdE` was automatically scheduled/public via the now-revoked legacy OAuth upload workflow, the user reported fewer than 20 views and suspected that API automation made YouTube suppress it. **Actual connected YouTube status #2967** verifies Google `public` / `processed` / platform `PUBLISHED`; **realtime view snapshot #2968** at2026-10-10 08:36UTC reports **15 views, 1 like, no comments** after ~38h21m public. Deep engaged-view/AVD/APV, traffic-source and retention rows have **not populated**, not genuine measured zeros. Stored Reporting API has 182 *thumbnail* impressions, CTR2.75% on Oct8; these **do not count Shorts-feed "Shown in feed" or swipes**.

Mature comparison older Shorts `KAUMgqDCJAA` (Hallway:1261/1348 **93.5%** feed), `ZsEcOi1BtXw` (Mission:1303/1387 **93.9%**), `bp08AgKPoNo` (Toji:838/900 **93.1%**) derived from fresh read-only controls #2973–#2975. They ran for more days, so not a matched first38h performance A/B. **No `Shown in feed`, `How many chose to view` or Studio `Restrictions` readback for Maki is accessible through the existing operator API.** An API-upload "shadow ban" is **UNVERIFIED**, not a creative rule. Distinguish no feed test from mass swiping and Content ID/age/geography restrictions before attributing cause, and never equate thumbnail CTR with swipe rate.

The exact evidence and conditional Studio diagnosis are in [source94 read-only low-reach report](short-production-runs/2026-10-10-source94-naoya-low-reach-readonly-diagnosis.md). Need user-provided **read-only** Studio cards for this exact Short showing `Shown in feed`, `Chose to view`, source split and `Restrictions`; no platform upload/reupload, metadata change or schedule under 2026-10-10 revoked permissions. Keep collecting genuine mature viewer data before concluding Naoya roast, one-minute-plus footage, creative approach, or upload method caused the reach.


## 2026-10-11 — Channel keyword metadata draft (manual Studio only)

The user showed YouTube Studio > Settings > Channel > Basic info with channel keywords `anime, anime shorts, anime moments, anime explained, anime commentary, anime analysis, anime theories, anime fights, anime story, anime edits, shonen` (Studio displayed 157/500 characters). Since currently publishing Jujutsu Kaisen transformations, recommend keeping the broad anime tags while adding specific JJK series, characters, current arc, powers and analytical/entertainment format terms. This is a **draft recommendation**, not evidence of increased impressions and **not authorization to change live YouTube metadata**. The user manually decides whether to paste and save it in Studio.

Recommended comma-separated keyword set (count by plain JS chars: 472; verify Studio's live counter and prune if needed):

```text
anime, anime shorts, anime moments, anime explained, anime commentary, anime analysis, anime theories, anime fights, anime story, anime edits, shonen, jujutsu kaisen, jjk, jjk shorts, jujutsu kaisen shorts, jjk fights, jjk explained, jjk theories, gojo satoru, ryomen sukuna, yuji itadori, toji fushiguro, maki zenin, yuta okkotsu, megumi fushiguro, suguru geto, domain expansion, cursed techniques, culling game, jjk season 3, anime power scaling, jujutsu kaisen season 3
```

Do not stuff irrelevant trending franchises or unrelated character terms. Revise JJK-season/arc tags when current channel focus changes and use character-specific names in an individual Short's title/description when that video actually features the character. YouTube official guidance: [channel keywords describe a channel](https://support.google.com/youtube/answer/2976814), but [Shorts discovery principally follows viewer selection, retention and satisfaction](https://support.google.com/youtube/answer/11914225); [video tags have minimal discovery benefit](https://support.google.com/youtube/answer/146402). Prioritize hooks, original commentary/story framing, staying-to-watch, AVD/APV and genuine engagement. This recommendation makes **no automated YouTube writes**, changes no Short production quality gate, and does not unblock pending source119 transcript approval.
