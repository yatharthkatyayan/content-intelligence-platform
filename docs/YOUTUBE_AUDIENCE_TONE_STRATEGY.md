# YouTube Audience & Tone Strategy — separate pre-script editorial gate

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
