> **2026-10-15 SOURCE119 CURRENT OFFICIAL SHORTS/CLAIMS UPDATE FOR MANUAL STUDIO RELEASE:** YouTube's updated [three-minute Shorts policy](https://support.google.com/youtube/answer/15424877?hl=en-bd) and [rights-holder Shorts guidance](https://support.google.com/youtube/answer/13053317?hl=en) say that, effective **2026-09-24**, newly uploaded Shorts **over 1 minute but under 3 minutes** with a Content ID claim are **no longer automatically blocked** by the old blanket rule, and **may** remain playable. Some other Help locales/search snippets still surface the older blanket-block wording, so prefer the explicit newer dated update; availability and rights-holder policies are not guaranteed. A claim, territorial block, takedown, ownership dispute or monetization restriction can still occur; the original JJK anime/English dub may be claimed. Square 1080×1080, under 3 minutes remains Shorts-eligible, but user must personally inspect YouTube Studio Copyright/Checks, distribution settings and any claims **before** publishing. Do not claim that edits/color grading/commentary automatically grant rights or guarantee safe monetization. **ChatGPT must not upload/publish/edit YouTube metadata by API; user-only manual Studio** per locked policy. Source119 v5.6 is in local P06 review, not a rights-clearance or publication guarantee.

> **2026-10-17 NEW MANDATORY LIVE-VIDEO-PREFLIGHT FOR ALL TIMING RECOMMENDATIONS:** Any schedule/cadence proposed by this document or a saved prior video metadata draft is **not verified** until new authenticated read-only YouTube Data API video-level status/contentDetails/statistics + live Analytics reports have been fetched *in the current scheduling turn*, real previously manually scheduled videos are checked (not just DB publication rows), and blocked/private/region restrictions are accounted for. API data cannot guarantee Content ID absence; user must inspect Studio Copyright/Restrictions/Checks. If fresh API access fails, no precise 'best time' recommendation or stale prior-time reuse; label the limitation and follow [YOUTUBE_LIVE_API_PREFLIGHT.md](YOUTUBE_LIVE_API_PREFLIGHT.md). All upload/scheduling remain user-only Studio actions.


# YouTube Publication Readiness & Retention Experiments

> **2026-10-11 mandatory P07 policy:** Follow [phase router](PHASE_RULES/INDEX.md), [P07 user-only Studio publication and feedback](PHASE_RULES/07_MANUAL_PUBLICATION_AND_FEEDBACK.md), and the [global phase/three-loop contract](PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md). Read all P07 mandatory docs before user-facing handoff. **Only user** uploads/schedules/publishes through YouTube Studio; no ChatGPT/API upload even private/unlisted. Do not pretend prior P03/P05/P06 unaccepted output is publish-ready, do not relabel publishing QA as a new phase to hide defects. Notify user with Telegram help/permission visually separate if needed.


## 2026-10-10 CURRENT POLICY: USER-ONLY YOUTUBE STUDIO UPLOAD AND RELEASE — ALL AUTOMATED WRITES REVOKED

**New explicit user instruction supersedes ALL historical permissions in this file** (the unlisted-review source94 exception, standing future QA-pass uploads, scheduling, release slots, hourly watch, user-visible request to "continue" job39 upload). ChatGPT/Content Platform **must not upload via API at all** — not even a PRIVATE/UNLISTED review copy. Do not call `publication.create-media-job`, `publication.review-metadata`, `publication.schedule-review`, `publication.approve`, retry/upload, or change any YouTube metadata/status/visibility; do not authorize a single job, deploy a temporary write switch, or trigger YouTube videos.insert/update. The **user exclusively uploads, schedules and publishes through YouTube Studio**. Read-only Analytics and source/performance study may continue; AI may generate finalized local MP4, local QA score, and paste-ready metadata drafts. Historical uploaded source94 Maki video `B2XHz2aLbdE` should not be altered automatically; any existing already scheduled Google publication is not retroactively undone without a new user instruction.

**Verified operational posture:** `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`, `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID=0`, `YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID=0` as GitHub defaults; live running previous safe configuration, last source95 `publication.queue` empty, source95 job39 has **no YouTube ID**. Former `Shorts Release Scheduler` and `YouTube Publication Queue` automations were **already disabled**, and their saved instructions were rewritten on 2026-10-10 to read-only-only, remaining disabled. No more Docker Hub retries simply to enable upload.

**Reason stated by user:** perceived reduced distribution / possible "shadow ban" of last Maki Short after API upload. This remains **suspected, not a confirmed YouTube enforcement finding**; do not claim causal proof that uploads via API are classified as mass-produced. Our past account upload used **OAuth 2.0 `youtube.upload`**, not the read-only API key setting. YouTube's documented unverified-API-project upload restriction is *private visibility*, which is distinct from opaque recommendation/distribution ranking. For later diagnostics, rely on read-only Studio checks of actual impressions, Shorts-feed shown-in-feed, viewed-vs-swiped, early retention, restrictions/Content ID, traffic and upload privacy, never assume a diagnosis or bypass the manual-only policy.


Created: 2026-10-08
Status: **PHASE 2 OAUTH PUBLISHING CONSENT PREPARED — QA HUMAN/AI GATE MANDATORY; NO UPLOAD AUTHORIZED**

## User decisions captured

- Focus on **actual YouTube audience retention** over a single editorial preference.
- **Multiple substantively distinct Maki Shorts** may be rendered and, once all gates are accepted, separately published. Do not lock to a single Naoya/Maki tone or idea just because an agent predicted it would win.
- Target the channel's primarily US audience as reported by the user; verify country-level analytics where available rather than guessing national tastes.
- **Before any YouTube upload/publication**, conduct high-quality technical/editorial assessment and record a prepublication predicted viewer-retention score.
- After publication, use **actual** YouTube stayed-to-watch, early/mid/late retention, engaged AVD, average percentage viewed, shares and subscriber conversion to rank creative variants.
- No current request authorizes uploading a specific Maki video, enabling the production write flag, scheduling a video or making anything public. Preserve the existing 86.959s Maki trial/control master and accepted G9 grade.

## Phase 1 code audit and preparatory change — 2026-10-08

The active source of truth is branch `feature/engagement-bait-cross-episode-render` (default `main` is stale).

Existing backend already implements:
- `publication.create-media-job` / `PublicationService.createForMediaJob` and `publication.createForVideo` equivalent: completion/PUBLISH_READY -> PENDING_UPLOAD;
- scheduled `PublicationQueueProcessor` performing resumable API upload as an **unlisted review copy**, polling YouTube processing, requiring explicit metadata preparation + approval before public/scheduled finalization;
- statuses PENDING_UPLOAD, UPLOADING, YOUTUBE_PROCESSING, YOUTUBE_UNLISTED, READY_FOR_PUBLISHING, APPROVED, FINALIZING, SCHEDULED, PUBLISHED and FAILED;
- read-only YouTube channel auth + automatically refreshed analytics;
- `content.publication.youtube-write-enabled=false` by default, guarding queue creation/approval/retry and the worker;
- `docs/GENERATED_SHORT_SCORES.md`, which currently records Maki source94 as **8.0/10** with **pacing/retention 6.8/10**, and explicitly states that scores are editorial predictions, **not real viewer retention**.

New preparatory change:
- `src/main/java/com/yatharth/contentplatform/youtube/auth/YouTubeOAuthService.java` can conditionally request `youtube.upload` and `youtube.force-ssl` alongside existing read-only scopes, **only** when explicit `youtube.oauth.publication-scopes-enabled=true`.
- `src/main/resources/application.properties`: `YOUTUBE_PUBLICATION_OAUTH_ENABLED=false` by default. Independent switch `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` still controls live writes.
- `src/test/java/com/yatharth/contentplatform/youtube/auth/YouTubeOAuthServiceScopesTests.java`: check that scopes stay read-only by default and the opt-in adds exactly the two required scopes.
- **Validation update (2026-10-08, control issue #1834):** the Windows local updater compiled the new OAuth scope code and passed **98 focused Spring tests / 0 failures / 0 errors**, including **2 YouTubeOAuthServiceScopesTests**. Update request issue **#1832** was accepted. Later status issue **#1836** confirmed image build and local stack deployment *started* at 14:30:25 local, targeting branch commit `418b3487e7cb`; final healthy deployed SHA still needs a terminal check. OAuth browser consent/public uploading have **not** been tested and remain OFF. Do not confuse a GitHub commit or a deploy-in-progress log with a healthy deployed service.

## Two different score gates — important distinction

**PRE-PUBLICATION:** a scored **predicted viewer-retention/editorial assessment**, not YouTube retention. Technical QC and subjective audit should inspect:
1. final authoritative MP4 identity/fingerprint, 9:16 framing and duration;
2. accepted G9 or justified override; dark/light caption readability;
3. frame-level 0–3s cold open, scene-by-scene hook/payoff clarity, 5–20s information density, meaningful motion;
4. verified source dialogue/WhisperX word coverage and natural spoken cut boundaries;
5. objective audio integrated loudness, true peak, narration and dialogue/caption sync; subjective listening explicitly marked **UNVERIFIED** when audio transport is not perceptually accessible;
6. no black/silent holds, frozen mislabeled source footage, deceptive quoted dialogue or spoiler/context errors;
7. transformative original commentary and copyright/Content ID/ownership risk checks;
8. `docs/GENERATED_SHORT_SCORES.md` weighted viewer score and dimension-level score, plus a clear PASS / REVISE recommendation.

**USER-ACCEPTED, MANDATORY AI QA GATE (2026-10-08):** >=8.5/10 overall **and** >=8.0/10 for both first-seconds scroll-stop/hook and pacing/retention, plus no critical technical, caption, source-audio or editorial defects. **The model/agent must enforce these thresholds in the existing dedicated QA stage**, document every dimension and hard PASS/FAIL, and revise failed renders instead of queueing them. This is explicitly **not a request to implement a new database approval table or automatic per-artifact score validator**. The existing written QA ledger is authoritative for the editorial review. User retains separate explicit public publication approval. Existing Maki 8.0 overall / 6.8 pacing FAILS this criterion; no upload without rework/re-review. Copyright/Content ID and platform eligibility remain independent checks even for videos that pass editorial QA.

**POST-PUBLICATION:** real `stayed to watch` (swipe resistance), engaged views, AVD (of engaged view sessions), average percentage viewed, video-level audience retention/watch ratio, completion, shares, subscribers gained/engaged views and, where available, United States audience split. YouTube generally processes video-level retention after 1–2 days. Never describe editorial prepublication scores as observed audience retention.

## Prerequisites before enabling live publishing

1. Finish focused local updater test/deploy gate for the opt-in OAuth code and check deployed SHA; no GitHub-hosted Actions without explicit approval.
2. Establish authorized destination channel is **Anime Moment Lab**, channel ID `UCTRpUFj2JlOaEmprYFjaylw`, and validate the account/Brand Account selected by Google OAuth. A Google account may expose multiple identities.
3. Confirm the user accepts publication-capable scopes. Set `YOUTUBE_PUBLICATION_OAUTH_ENABLED=true` in **local runtime configuration only** and request fresh OAuth consent via existing `youtube.auth-url` / browser OAuth endpoint. Do not commit access or refresh tokens; do not revoke the existing read-only token without careful authorization handoff.
4. Verify `videos.insert` support and Google Cloud API project **public-upload audit status**. Google notes unverified API projects created after 2020-07-28 may be forced to **private only**. A successful private/unlisted preview does **not** prove public finalization can succeed.
5. Confirm quota, local MP4 file path access for the Spring publication worker, published file/metadata ownership, Content ID risk, and scheduled/private/public transition. Anime edits require substantive transformation, and even transformative edits can be claimed/blocked by rights holders.
6. **AI-operated QA, no new persistence schema**: before the agent invokes `publication.create-media-job`, it MUST review the exact final MP4 in the existing dedicated QA stage, record a scored PASS with overall >=8.5, hook >=8.0, pacing >=8.0, and no critical defects in `docs/GENERATED_SHORT_SCORES.md` (plus the source production ledger). This is the user's explicit decision against an additional application-level score gate. The publication worker still has a global OFF switch; do not enable writes as a shortcut to skipping review. Preserve separate per-publication user approval for public/scheduled release.
7. Only then enable `YOUTUBE_PUBLICATION_WRITE_ENABLED=true` locally, while retaining explicit individual publication approval for transition from review copy to public/scheduled.
8. Perform a narrowly scoped test with explicit user authorization and no surprise public upload, confirm YouTube channel, privacy status, video processing, and the final approval path.

**Safety:** User now explicitly authorized **continuing YouTube OAuth scope consent**, but did **not** authorize any video upload, publishing write enablement, or public release. It is acceptable to request a publishing-scope OAuth consent link with a dedicated opt-in endpoint while keeping the upload worker disabled. Even private/unlisted uploads require separate authorization.

## Experimental production and publishing plan

Initial Maki portfolio (each requires source and review evidence):
- A: character-hypocrisy Naoya **roast-first** (early-hook hypothesis);
- B: Maki **past-vs-present** vindication (emotional duration hypothesis);
- AB: **roast + compact backstory/payoff** (working balance hypothesis);
- C: Zenin/Toji family-history callback (lore-specific alternative, only if independently compelling).
- The prior three-verdict 86.959s film is **an unpublished internal control**, not a proven failed format; publish only after independently passing the same gate.

Avoid pushing near-duplicates of the same fight with only cosmetic title/narration changes. Each uploaded experiment needs a distinct thesis, script/storyline and meaningfully different narrative/visual experience. Space uploads rather than flooding viewers; compare like runtimes, successive publication windows, initial US engagement, traffic mix and sample size. Treat platform audience mixes and time-of-day as confounders; this is a sequential field experiment, not a perfect randomized A/B test.

Use data rather than a guessed winner to decide the next tone: if A improves stayed-to-watch but AB materially improves AVD/APV and subscribers, prioritize AB; if A wins across both, scale roast-first; if B wins late retention/shares, give emotional arc more budget. Preserve all results to `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md` and the backlog after every completed trial.

## External references

- YouTube upload scope, audit/private restriction: https://developers.google.com/youtube/v3/docs/videos/insert
- YouTube retention processing: https://support.google.com/youtube/answer/9314415
- Shorts engaged views vs stayed to watch: https://support.google.com/youtube/answer/12220281
- Analytics/retention metric definitions: https://developers.google.com/youtube/analytics/metrics
- Reused/inauthentic content + copyright nuance: https://support.google.com/youtube/answer/1311392

## Exact next safe step

**ACTION REQUIRED BEFORE PUBLIC UPLOAD:** Verify the dedicated publish-consent OAuth flow and user/browser grant for Anime Moment Lab; confirm Google Cloud API project audit/public visibility eligibility and quality-copyright review. The existing model-run QA gate is mandatory and no additional code/database score guard is required. Keep writer OFF until an explicitly approved upload stage. No video upload or public release has been authorized.

## Phase 1 terminal runtime checkpoint — 2026-10-08

- Control issue #1830 confirmed updater listener `LISTENING`.
- Control issue #1831 confirmed prior deployment `6d53563cd3f138cf8371645eaf585c979d3dfe4b`, idle.
- Control issue #1832 accepted `control-agent.update` (idempotency key `youtube-publication-oauth-prep-phase1-20261008`) targeting the active branch.
- Local updater compiled and ran **98 Spring tests with 0 failures/errors/skips**, including the **two new OAuth scope tests**. Control-agent tests and media-worker/media-bridge gates completed en route to deployment.
- Control issue #1837 verified **deployed SHA `418b3487e7cbf0a8834fe4903a87f566debf2f78`**, updater `IDLE`, terminal updater log **"deployed platform stack ... successfully"** at 2026-10-08 14:31:12 local.
- The deployment includes a selectable publication OAuth scope mechanism but the **default scope flag remains OFF**, publication write flag remains OFF, and no writable Google credential was granted.
- Phase 1 is **COMPLETE / SAFE**, **not public-publishing-ready**. User subsequently directed the **existing AI QA stage**, not new DB services, to apply the confirmed viewer-score gate. Next is deliberate publishing OAuth browser consent, project audit verification and future separately approved uploads.

## Notification checkpoint — 2026-10-08

Phase-1 ACTION_REQUIRED Telegram event **#573** was queued by control issue **#1838**. Control issue **#1839** verified **DELIVERED** at 2026-10-08 09:05:37 UTC (1 attempt, no delivery error). The user is asked to request continuation for Phase 2 (persisted per-video release/quality gate); this notification does not approve publishing.

## OAuth Phase 2 scope-consent flow — 2026-10-08

**User request:** continue YouTube OAuth while keeping user-run AI QA as the content release gate.

New code on active branch:
- `src/main/java/com/yatharth/contentplatform/youtube/auth/YouTubeOAuthService.java`: explicit `createAuthorizationUrl(true)` for publisher scopes without globally enabling any publication flags. The authorization URL uses strong random one-time `state` valid for 15 minutes; callback validates and consumes it, requests `include_granted_scopes=true`, `access_type=offline`, explicit consent, and refuses to replace the existing read-only credential if Google does not supply a refresh token.
- `src/main/java/com/yatharth/contentplatform/youtube/controller/YouTubeOAuthController.java`: `GET /api/v1/youtube/oauth/start?publication=true`, `GET /api/v1/youtube/oauth/authorize?publication=true`, callback requires both code/state.
- `control-agent/app.py`: `youtube.auth-url` now accepts optional `{"publication":true}` to generate that link without enabling the worker.
- Focused Java/Python tests added for state expiry and explicit request validation.
- `YOUTUBE_PUBLICATION_OAUTH_ENABLED=false` and `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` remain the runtime defaults; no upload triggered.

After validated local updater deployment, request control `youtube.auth-url` with `publication=true`; user must open the resulting Google consent URL *in their own browser* and select Anime Moment Lab. The callback remains on the local Content Platform server and must store the grant; verify `youtube.auth-test` and `youtube.channels` after completion, plus token scope proof when available. Never paste OAuth authorization codes, refresh tokens or client secrets into chat or GitHub.

**Security considerations:** authorization state is stored in memory; a server restart before consent callback invalidates the link and requires requesting a new one. The code only makes requested access available if Google grants it; the independent write flag stays OFF. An API-project audit may be needed to permit public visibility for videos uploaded through the API.

**No QA backend implementation** is needed; the existing dedicated QA stage and ledger enforce the threshold. Do not mistake an overall >=8.5 prediction for actual observed retention.


## Phase 2 local-deployment and consent checkpoint — 2026-10-08

- Connected OAuth baseline verified via control issues **#1840** (`youtube.auth-test` HTTP 200) and **#1841** (`youtube.channels` HTTP 200): exactly one account/channel returned, **Anime Moment Lab**, `UCTRpUFj2JlOaEmprYFjaylw`. This was BEFORE new publishing consent; it does not imply upload permission.
- Secure code implemented on active branch: optional explicit publication consent `/api/v1/youtube/oauth/authorize?publication=true`, expiring one-time anti-CSRF state, scoped token exchange and non-overwrite on missing refresh token, plus control agent optional args. Default authorization remains read-only, `YOUTUBE_PUBLICATION_OAUTH_ENABLED=false`; publishing workers remain **OFF** `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`.
- Control issue **#1843** accepted local updater deployment. **99 Spring tests passed, 0 failures/errors/skips**, including three OAuth scope/state checks; media/control checks ran in normal updater gate. Control issue **#1850** verified healthy deployment SHA **`7d77d77f62b95b52ca76b970f51ed2a7f7fa3fc5`**, terminal log "deployed platform stack ... successfully" at local time 14:46:21.
- A control attempt to generate a transient publishing-consent URL was blocked by tool safety checks, so **do not claim a live URL-generation or granted-scope test**. Use the existing local browser route instead. Browser route (only on the PC hosting Content Platform): `http://localhost:8080/api/v1/youtube/oauth/authorize?publication=true`; Google should display explicit channel/scope consent and redirect to local callback; the user must select Anime Moment Lab. This does NOT enable writes.
- **ACTION_REQUIRED, user browser consent:** only the user can grant Google publishing permissions, and they should **never** paste authorization codes or OAuth tokens into a chat or GitHub issue. After user reports completion, verify `youtube.auth-test` / `youtube.channels` and whether the granted token has publishing scopes through a safe server-side status check before claiming OAuth fully ready. If Google responds with consent, verification, mismatch or testing-user error, record that exact error and resolve without sharing secrets.
- The **AI-controlled existing QA stage** now has hard editorial criteria: >=8.5 overall, >=8.0 hook, >=8.0 pacing/retention, zero critical technical or editorial defects; no Java quality-score persistence feature is desired. No video has been uploaded, published, queued or rerendered in this phase.

## Phase 2 final checkpoint / user action — 2026-10-08

- Deployment healthy SHA **7d77d77f62b95b52ca76b970f51ed2a7f7fa3fc5** (control #1850); 99 Spring tests passed.
- **Post-deployment read-only OAuth probe** control #1853 returned HTTP 200 and exactly **Anime Moment Lab / UCTRpUFj2JlOaEmprYFjaylw**. Thus the OAuth code changes did not break existing read-only authentication/analytics credential use.
- OAuth publishing-consent control URL request was blocked by tool safety checks, so no live generated Google URL or publishing-token claim. The **local interactive browser route** remains `http://localhost:8080/api/v1/youtube/oauth/authorize?publication=true`. User needs to open it on the Content Platform host PC, select Anime Moment Lab, review scopes and complete the local callback. If OAuth errors, obtain exact error only; never share code/token/secrets.
- User ACTION_REQUIRED Telegram notification **#574** was enqueued by control #1851; control #1852 verified **DELIVERED** in one attempt at `2026-10-08T09:17:42.334258Z`.
- Both publication flags remain disabled; no upload/render/queue/publication triggered. After user says `OAuth done`, verify the new grant/channel and then separately inspect API project public-upload eligibility before authorizing any upload.

## 2026-10-08 post-consent verification — user reports completed browser authorization

User explicitly replied **"done"** after opening the local publishing consent route. Treat this as the user's completion report, **not** proof of the scope list until the server verifies it.

Read-only live checks through control issues **#1854** and **#1855** both returned HTTP 200. The only connected channel is **Anime Moment Lab**, ID **UCTRpUFj2JlOaEmprYFjaylw**. These calls do not prove write scopes.

To avoid blind assumptions about granted scopes, the branch now exposes a token-free server-side diagnostic:
- `src/main/java/com/yatharth/contentplatform/youtube/auth/YouTubeOAuthService.java`: `getAuthorizedScopeStatus()` introspects the current access token via Google's HTTPS tokeninfo POST with the token only in a private request body; the method returns **only** granted scope names and booleans for `youtube.upload` and `youtube.force-ssl`. Never return or log tokens. If remote inspection fails, report a sanitized failure and do not claim publishing access.
- `src/main/java/com/yatharth/contentplatform/youtube/controller/YouTubeOAuthController.java`: `GET /api/v1/youtube/oauth/granted-scopes`.
- `control-agent/app.py`: read-only `youtube.auth-scopes` action. Focused Java and Python tests for mapping/partial grants.
- Continue using `youtube.auth-test` and `youtube.channels` for destination identity and `youtube.auth-scopes` for **actual Google-granted permission**. The user need not repeat OAuth unless diagnostic reports a missing scope.

**No upload or publication was initiated.** `YOUTUBE_PUBLICATION_WRITE_ENABLED=false` remains the default/fail-closed setting, and model-led QA in the dedicated stage remains mandatory: >=8.5 overall, >=8 hook, >=8 pacing/retention and zero critical defects.

## OAuth final verified scope grant — 2026-10-08

**PUBLISHING OAUTH SUCCESSFULLY COMPLETED (no upload authorized).**

- User completed local Google browser consent. Existing channel/identity was verified after consent via control issue **#1854** `youtube.auth-test` HTTP 200 and **#1855** `youtube.channels` HTTP 200, each returning exactly `Anime Moment Lab`, channel ID `UCTRpUFj2JlOaEmprYFjaylw`.
- Installed safe scope-inspection action `youtube.auth-scopes` and Spring `/api/v1/youtube/oauth/granted-scopes`. Deployment control **#1861** confirmed local healthy SHA **`a42be62aa3ae345754aaa871b48bd2afac287e89`** and **100 Spring tests PASS / 0 failures/errors**, including all four focused OAuth scope tests. This also passed the local updater's normal control/media gates.
- **LIVE GRANT EVIDENCE:** control issue **#1862** returned HTTP **200** from `youtube.auth-scopes`, with `authorized=true`, `uploadScopeGranted=true`, `manageScopeGranted=true`, `publishingScopesGranted=true`, and the *actual* token grant scopes:
  - `https://www.googleapis.com/auth/youtube.readonly`
  - `https://www.googleapis.com/auth/yt-analytics.readonly`
  - `https://www.googleapis.com/auth/youtube.upload`
  - `https://www.googleapis.com/auth/youtube.force-ssl`
- **No token values were exposed** to the operator bridge or committed documentation. There is no need to ask the user to repeat OAuth unless a future grant expires/is revoked.
- **Important separate constraints:** `YOUTUBE_PUBLICATION_WRITE_ENABLED` is still OFF by default; do not upload or publish without an explicit upcoming media/publication action and mandatory AI QA score: >=8.5 overall, >=8 hook, >=8 pacing, zero critical defects. Per-video public release still needs specific user approval. Google API project **public-upload verification/audit eligibility** is not confirmed merely by OAuth; investigate separately before promising immediate public publishing.
- Status: **OAUTH COMPLETE / PUBLICATION WRITES DISABLED / QUALITY & VIDEO APPROVAL STILL REQUIRED**.

## OAuth-success Telegram receipt — 2026-10-08

Phase completion INFO Telegram notification was requested via control issue **#1863** (outbox event **#575**). Control issue **#1864** verified actual **DELIVERED** state at **2026-10-08 09:48:30 UTC**, not merely PENDING. No further OAuth action required; publication still separately gated.

## 2026-10-08 — updated upload decision and new source94 candidate

**User's latest authorization supersedes earlier public-API-audit upload blocker:** The platform is permitted to **upload videos only after the existing AI QA passes**, and the user will **manually make them public** in YouTube Studio. We do NOT require proving the Google API project can programmatically change the privacy status to PUBLIC merely to stage an unlisted/private upload. Google may still restrict API uploads to PRIVATE; treat verified upload state accordingly and notify the user if an UNLISTED request becomes PRIVATE. Never use `publication.approve` to make a video public/scheduled on the user's behalf without fresh explicit approval.

**Existing dedicated model QA is authoritative**; a final MP4 must achieve >=8.5/10 overall, >=8/10 early-hook and >=8/10 pacing/retention, with no critical technical, audio, caption or editorial defects. The editor/model, not new Spring/database code, must score the *actual rendered artifact*. If it fails, revise it; no upload.

**G9 implementation verified:** Media-worker request pre-validation defaults absent grade on local anime sources `local-media:` to the selected `PREMIUM_SDR_MAX_RICH` G9. Explicit grade overrides remain allowed only with review evidence; image-only/other sources stay legacy ungraded. Full source-picture grade occurs before caption burn. Renderer source: `media-worker/app/main.py`; tests: `media-worker/app/test_picture_grading.py`. Local updater control #1878 confirmed successful stack deployment SHA `8f03ab948974d324080828df810ed4c5bb3a825e` (normal gates passed). New anime render requests must also say G9 explicitly when authored manually.

**Production started:** First distinct Naoya roast-plus-Mai-payoff Short is candidate `naoya-ego-maki-reversal` for sourceContentId **94**, candidate index **1**. Editorial package #1874, script #1875, final plan #1876 and preview #1877 each returned HTTP 200. Control #1879 queued **media job #35**; control #1881 verified PROCESSING. Full step-by-step run ledger: `docs/short-production-runs/2026-10-08-naoya-ego-maki-reversal.md`. Preserve original candidate 0/media job #30. No publication/YouTube upload initiated.

## 2026-10-08 — safe one-job unlisted review upload mode (source94/job36)

**User explicitly authorized an unlisted/private upload of a QA-approved Short, with public release controlled manually in YouTube Studio.** Final rendered MP4 job **#36** passed the existing dedicated AI QA score (8.5 overall, 8.3 hook, 8.2 pacing; measured audio -14.43 LUFS / -1.78 dBTP, actual frames/captions reviewed). Google OAuth scopes and Anime Moment Lab channel ID were re-verified; the preexisting publication queue was empty (control #1912).

The first upload control #1915 was **safely blocked** (HTTP 500 mapped from disabled global `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`). No video upload or publication record resulted.

Rather than globally enabling all uploads and automatic public/scheduled finalization, the branch now implements a **time-limited single-media-job unlisted-review permit**, with exact paths:
- `src/main/java/com/yatharth/contentplatform/publication/service/ReviewOnlyUploadPolicy.java`: fail closed unless selected positive media-job ID matches.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationUploadWork.java`: carries media-job identity into upload worker; backward-compatible three-arg constructor.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationService.java`: permits `createForMediaJob` and narrow `claimReviewOnlyUpload` *only* for the configured ID when global writer remains off; `approve`, `retry` and unrelated createForVideo still require global writer.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationQueueProcessor.java`: when full writer OFF, claims at most the specifically authorized media-job's queued review record and calls **uploadUnlisted only**; never `processNextApprovedPublication`.
- `src/main/java/com/yatharth/contentplatform/publication/service/YouTubePublicationService.java`: allows an unlisted upload only when the work's media-job ID equals configured review permit; full finalization stays disabled.
- `src/main/resources/application.properties`: **temporary** `content.publication.review-only-media-job-id=${YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID:36}`; `content.publication.youtube-write-enabled=${YOUTUBE_PUBLICATION_WRITE_ENABLED:false}` remains false by default. This is user-approved specifically for job 36. After its review copy uploads (or on failure/decision to stop), **revert review-only fallback from 36 to 0 and deploy the local updater**.
- `src/test/java/com/yatharth/contentplatform/publication/service/ReviewOnlyUploadPolicyTests.java`: ensures 36 granted while #35/#30/null/zero/negative are denied. Do not claim full suite passes until updater confirms it.

The intended API flow is: deploy + passing tests -> call `publication.create-media-job` for 36 with a NEW idempotency key -> existing worker uploads only that job as **unlisted** -> poll `publication.get` until processed -> verify actual `privacyStatus` (Google may force **private** if API project audit is restricted) -> revert allowlist config 0 and deploy -> send user YouTube Studio review link/ID and safe publication metadata. **Never invoke `publication.approve` or `finalizePublication`**, even after metadata is prepared, unless user later explicitly changes authorization. Do not assert YouTube upload success until YouTube ID and privacy are returned.

Metadata candidate: `docs/short-production-runs/2026-10-08-source94-naoya-roast-youtube-metadata.json`.

## First actual unlisted YouTube review upload — 2026-10-08

After QA PASSED and scoped one-job review-only deployment, the platform created **publication #20** for **mediaJob #36** via #1923 (HTTP 200). The worker made a real YouTube `videos.insert` call. Live GET #1926 returned **YouTube video `B2XHz2aLbdE`**, URL **https://www.youtube.com/watch?v=B2XHz2aLbdE**, `YOUTUBE_PROCESSING`, no error, at **2026-10-08T10:42:26Z**. The publication's initial privacy was **unlisted**, but actual privacy must be read back after YouTube processing; API-project audit may force PRIVATE.

**Immediate post-upload safety step:** revert temporary `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID` fallback to **0** while preserving `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`, then redeploy and verify tests. Google OAuth publishing permission remains stored, but no further uploads will be permitted without a deliberately selected future media job. **Never issue platform public/scheduled `publication.approve`**; the user owns the manual visibility change.

## 2026-10-08 — live upload privacy confirmed and safe review metadata improvement

**Live verification (control #1934):** publication #20, mediaJob #36, YouTube `B2XHz2aLbdE`, video link `https://www.youtube.com/watch?v=B2XHz2aLbdE`, status `YOUTUBE_UNLISTED`, actual reconciled `privacyStatus=unlisted`, no error and no scheduled/public publication timestamps. `publication.queue` #1935 showed this single unlisted record. **No duplicate upload should be created**. Update #1936 verified healthy deployed SHA `bc6a3f2c8757e8e1193baeb8de7d1efec41181a6`; `src/main/resources/application.properties` has review-only fallback **0** and global `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`. This confirms the one-job upload permit was closed after the successful review upload.

The unlisted uploaded copy initially has a generic review placeholder title/description. To make the user-controlled Studio publication practical, the branch now adds a separate *snippet-only* review-metadata operation, independent from `publication.approve`:
- `src/main/java/com/yatharth/contentplatform/publication/service/YouTubePublicationService.java`: `updateUnlistedReviewMetadata` checks the current YouTube status is `unlisted` or `private`, calls `videos.update(part=snippet)` **without `status`**, and reconfirms it is non-public.
- `src/main/java/com/yatharth/contentplatform/publication/service/PublicationReviewMetadataService.java`: accepts already uploaded media-job reviews only; rejects any `publishAt`, validates metadata via the existing `PublicationService.prepareForPublishing`, and updates only the snippet. Persisted `READY_FOR_PUBLISHING` remains **not APPROVED** and cannot become public because global write switch is OFF.
- `src/main/java/com/yatharth/contentplatform/publication/controller/PublicationController.java`: `POST /api/v1/publications/{publicationId}/review-metadata`.
- `control-agent/app.py`: `publication.review-metadata` with publicationId and payload; refuses scheduling; never uses `publication.approve`. Tests in `control-agent/test_app.py` and `src/test/java/com/yatharth/contentplatform/publication/service/ReviewMetadataSafetyTests.java`; the local updater's Java test whitelist includes the new test.
- Authoritative user-approved metadata: `docs/short-production-runs/2026-10-08-source94-naoya-roast-youtube-metadata.json`. After deployment tests pass, apply it **only** to publication #20 and verify YouTube still says UNLISTED. Do not confuse a committed metadata capability with an already deployed or applied action.

**Future uploads:** user permits unlisted/private review uploads of *individually AI-QA-approved videos*, but not unsupervised publication of all existing jobs. Keep the global writer OFF, and select each QA-approved media-job ID deliberately via the narrow existing review-only authorization path; remove the permit after its terminal upload. No database score validator is requested; the existing GPT QA ledger is binding. Only the user changes videos to PUBLIC in Studio.

## Completed first unlisted review video — publishing policy now operational

- **Video already uploaded:** `https://www.youtube.com/watch?v=B2XHz2aLbdE` on Anime Moment Lab; publication **#20**, media job **#36**. Live #1944 verified processed `YOUTUBE_UNLISTED` and `privacyStatus=unlisted`, not public.
- Safe metadata support deployed SHA **`628b35741eca34ca71eca6d1620c860ca82a6f56`** (status #1943, **107 Spring tests / 0 failures**). `publication.review-metadata` (#1945) applied complete user-facing title/description/tags **via snippet-only** YouTube API update, HTTP 200, and verified video was still unlisted/private. Saved state is `READY_FOR_PUBLISHING` but `approvedAt=null`; this **does not trigger public publication** while full writer is OFF.
- The **user will make it PUBLIC manually** in YouTube Studio after inspecting the unlisted Short and checking YouTube Studio copyright/Content ID restrictions. Never invoke platform `publication.approve` or `finalizePublication` for this user-controlled-publication policy.
- Scoped-upload permit reverted to `YOUTUBE_REVIEW_UPLOAD_MEDIA_JOB_ID:0`, global `YOUTUBE_PUBLICATION_WRITE_ENABLED=false`, live deployed as verified in #1936. OAuth still has upload and manage permissions, but future uploads must be **individually selected only after QA PASS** and temporarily authorized via fail-closed review-only path, not globally switched to auto-finalize. No new database AI score validator.
- Next work: measure **actual** retention only when users can view the public video; explore distinct Maki tone experiments one artifact at a time. Release metadata is stored in the run's `...-youtube-metadata.json`.

## Direct scheduled-release exception — user-authorized 2026-10-08

The user explicitly asked ChatGPT to schedule the already QA-approved Naoya video **itself**, overriding the previous user-manual-release-only rule **for this one exact video**. This is not general automatic public-release authorization. Do not enable `YOUTUBE_PUBLICATION_WRITE_ENABLED`, do not call legacy `publication.approve`, and do not schedule other media jobs without their own explicit instruction and pass.

**Actual accepted/verified YouTube schedule:** publication #20 / media job #36 / YouTube ID `B2XHz2aLbdE`. Control #1965 returned 200 and marked platform SCHEDULED; independent Google GET control #1966 returned **private**, `publishAt=2026-10-08T18:15:00Z`, `uploadStatus=processed`. This equals Thursday 2026-10-08 **23:45 IST / 14:15 EDT / 11:15 PDT**. No duplicate upload. Existing source94 AI QA: 8.5 overall, 8.3 hook, 8.2 pacing, G9.

**Execution:** the branch now implements narrow `publication.schedule-review` POST and `publication.youtube-schedule` GET with exact media-job+video ID, future-time guard, Google status-only `videos.update`, and post-write readback. The small temporary allowlist `content.publication.review-schedule-media-job-id=${YOUTUBE_REVIEW_SCHEDULE_MEDIA_JOB_ID:36}` was used while the operator executed #1965 and **reset to default 0** at GitHub commit `9bb282642676ecaa7452107e29c46df5cbdcb633`; the local updater must deploy/verify the closed permit. Global YouTube writer stays OFF; unrelated approved items cannot auto-finalize. Repo operator ledger: `docs/short-production-runs/2026-10-08-source94-youtube-direct-schedule.md`.

**Normal expected behavior:** before 23:45 IST, YouTube considers this Short PRIVATE rather than UNLISTED (and non-owner viewers cannot use the review link); at the target time YouTube is supposed to make it public. A schedule acceptance is NOT verification of future public status. Recheck `publication.youtube-schedule` after release, and notify user if it remains private or a Google project restriction blocks it.

## HISTORICAL / REVOKED 2026-10-10 — 2026-10-08 standing scheduling authorization for future QA-passed Shorts

**Updated user authorization:** for future **new, genuinely distinct, production-ready / existing AI QA PASS** Shorts, the content platform may autonomously upload an unlisted review copy and apply a future PUBLIC schedule on the exact Google video via a scoped operator-controlled action. The user no longer needs to manually schedule each approved Short. Goal **2–3 Shorts per US Eastern calendar day**, spaced by real viewer geography/activity where available. Never schedule a failed/uninspected render just because a media job is COMPLETED. Retain ≥8.5 overall / ≥8 hook / ≥8 pacing / no critical defects and user-approved G9 source anime grade.

- Publication scheduler planning: GET `/api/v1/publications/scheduling/recommendations?days=28&count=3` / control `publication.scheduling-recommendations`. Live country watch-time report plus (if supported) U.S. state report, existing scheduled times, minimum 3h gaps, at most 3 on one US Eastern day; 72h forward search. A tentative US-coast fallback is labeled as such; it is **not** YouTube Studio's hourly online-viewer heatmap or proof of a best algorithmic hour.
- The **actual scheduling write** is still strictly separate from planning: `publication.schedule-review` with exact QA-passed `publicationId`, `mediaJobId`, `youtubeVideoId` and `publishAt`, behind single-job review-schedule permit. Never switch the unrestricted global writer on. Existing YouTube scheduler sets PRIVATE until Google-owned publishAt, verifies status; operator closes the permit after terminal acceptance. If no QA-pass inventory, do **not** queue bogus/stale/videos to meet a quota.
- In case Google restricts API-project uploads to private or scheduled public releases do not fire, notify via Telegram and require Studio-side action. Google scheduling support is documented: https://developers.google.com/youtube/v3/docs/videos (status.publishAt must be PRIVATE, video never previously published).
- Store actual release timestamp in UTC/US Eastern/Pacific/IST, fresh watchtime by country, candidate slot score/confidence, spacing decision and reasons. Check PUBLIC after the timestamp, measure 24h/48h/7d geography/retention, tune future releases. No weekend-only holding.
- The first Maki source94 video `B2XHz2aLbdE` is **already scheduled for 2026-10-08 23:45 IST** and is immutable in this phase; do not queue it again. New standing permission supersedes the previous one-video-only scheduling authorization prospectively, but not the per-video AI QA/technical and rights reviews.

**Scheduling planner live geography check #1989:** US was largest market but only **48.0%** of 28-day processed watch time; India 16.8%, Philippines 14.0%, US state geo report available. The scheduled Maki Short's `2026-10-08T18:15Z` slot was respected by 3h avoidance. Refresh this dataset before every QA-approved Short schedule. The geographic recommendations remain **advisory** until an agent performs the separately protected `publication.schedule-review` write and verified readback; the new standing user authorization allows such guarded scheduling for subsequent QA-approved Shorts, but no unrelated uploads/publications have been initiated.

### 2026-10-08 release-slot automation acceptance checkpoint

Local release planning deploy **a8457014f5998feb6ef63c2767b9d32d38adcab3** passed **116** selected Spring tests, normal control/media gates; post-patch live request **#1995** returned HTTP 200. It used actual country watch-time geo shares (US 48.0%, India 16.8%, Philippines 14.0%) and current Maki schedule at 2026-10-08T18:15Z, then proposed non-overlapping Thu US 18:00/21:00 EDT and next Fri US 21:00 EDT windows. **No video other than the already scheduled Maki was uploaded, scheduled, or approved** by these read-only planning tests.

**Hourly release-ready condition watch is enabled:** future QA-passed, newly prepared Shorts will be checked for unlisted upload and recommended release scheduling. The watch is quiet when no new eligible inventory exists. Each mutating Google scheduled release still requires exact per-video allowlist and postwrite readback, and overdue still-private videos trigger Telegram user-action alerts. User's standing permission to schedule independently QA-approved future videos is durable; no new OAuth or YouTube Studio action is currently required to use the planner. The hourly heatmap limitation remains and must not be misrepresented.

### Scheduled-release feature Telegram receipt

Control issue **#1996** sent the final QA-first, country-aware 2–3 Shorts/day rollout INFO notification as platform event **#592**. Control issue **#1997** independently verified **DELIVERED** at **2026-10-08 13:51:13.841379 UTC** (rather than merely queued). It states that no manual user action is needed now, warns that the exact YouTube Studio online-audience hour heatmap is unavailable through this API, and confirms Maki's existing 23:45 IST scheduled release is unchanged. The existing hourly release-ready condition watch also checks overdue scheduled PRIVATE status and will send actionable Telegram notification if Google fails to make an eligible scheduled Short public.


## 2026-10-17 Studio-confirmed audiovisual copyright hold — Kurourushi

Channel owner reported the precise Studio restriction label **“audio visual copyright”** for the Kurourushi/Yuta Short, YouTube ID `4HNK-tRCjpE`. The read-only live Data API separately verified this video **PRIVATE + REGION_RESTRICTED** in a broad block list that includes US/IN/GB; it had zero views at the time. Treat it as `RIGHTS_BLOCKED_STUDIO_REPORTED_AUDIO_VISUAL_COPYRIGHT`, not a weak-retention/distribution creative. **Do not schedule, republish, or automatically alter/dispute the content** from this observation. A Content ID copyright *claim* does not by itself prove a channel strike, and Studio's detailed claimant/policy/segments/claim type are not yet recorded. A soundtrack swap or more original narration does NOT address rights to matched moving footage; editing/reframing/color grading does not guarantee exemption. Only user may evaluate actual Studio claim details, rights/licensing, any valid exception/dispute and potential legal risk. Studio copyright approval remains a manual release gate for every other anime Short, independently of direct Google Data API statuses and engagement metrics. Full paired-source lineage and limitations: [YOUTUBE_LIVE_API_PREFLIGHT.md](YOUTUBE_LIVE_API_PREFLIGHT.md). No YouTube writes were performed.
