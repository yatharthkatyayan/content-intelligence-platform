# YouTube Publication Readiness & Retention Experiments

Created: 2026-10-08
Status: **PHASE 1 PREPARED IN REPOSITORY — NOT PUBLISH-READY / NO UPLOAD AUTHORIZED**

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

**Working suggested benchmark, not yet code-enforced or human-locked:** >=8.5/10 overall **and** >=8/10 on both first-seconds hook and pacing/retention, no critical technical, caption, copyright or source-audio defect. The user may revise the threshold. Maki's existing 8.0 overall/6.8 pacing fails this *proposed* strong-retention benchmark, so do not auto-publish that existing cut.

**POST-PUBLICATION:** real `stayed to watch` (swipe resistance), engaged views, AVD (of engaged view sessions), average percentage viewed, video-level audience retention/watch ratio, completion, shares, subscribers gained/engaged views and, where available, United States audience split. YouTube generally processes video-level retention after 1–2 days. Never describe editorial prepublication scores as observed audience retention.

## Prerequisites before enabling live publishing

1. Finish focused local updater test/deploy gate for the opt-in OAuth code and check deployed SHA; no GitHub-hosted Actions without explicit approval.
2. Establish authorized destination channel is **Anime Moment Lab**, channel ID `UCTRpUFj2JlOaEmprYFjaylw`, and validate the account/Brand Account selected by Google OAuth. A Google account may expose multiple identities.
3. Confirm the user accepts publication-capable scopes. Set `YOUTUBE_PUBLICATION_OAUTH_ENABLED=true` in **local runtime configuration only** and request fresh OAuth consent via existing `youtube.auth-url` / browser OAuth endpoint. Do not commit access or refresh tokens; do not revoke the existing read-only token without careful authorization handoff.
4. Verify `videos.insert` support and Google Cloud API project **public-upload audit status**. Google notes unverified API projects created after 2020-07-28 may be forced to **private only**. A successful private/unlisted preview does **not** prove public finalization can succeed.
5. Confirm quota, local MP4 file path access for the Spring publication worker, published file/metadata ownership, Content ID risk, and scheduled/private/public transition. Anime edits require substantive transformation, and even transformative edits can be claimed/blocked by rights holders.
6. Add/verify a **persisted, per-artifact quality approval gate** before allowing a completed job to enter `PENDING_UPLOAD`; currently quality scores live in Markdown and are not automatically enforced by `PublicationService`. Do **not** treat enabling the global write flag as a substitute for per-artifact gate enforcement.
7. Only then enable `YOUTUBE_PUBLICATION_WRITE_ENABLED=true` locally, while retaining explicit individual publication approval for transition from review copy to public/scheduled.
8. Perform a narrowly scoped test with explicit user authorization and no surprise public upload, confirm YouTube channel, privacy status, video processing, and the final approval path.

**Safety:** Until all applicable prerequisites pass, do not turn on either OAuth publishing scopes or the upload worker. An uploaded review copy is still a YouTube upload (even if marked private/unlisted) and needs explicit authorization.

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

**ACTION REQUIRED BEFORE PUBLIC UPLOAD:** First validate/ deploy the prepared scope-switch code, then implement and test per-artifact quality authorization (currently documentation only). Confirm the Google Cloud project's public-upload eligibility and request appropriate browser OAuth consent from the user. Keep the writer OFF while doing this. Proceed with editorial test Shorts only after the user approves the next production iteration. No publication, upload, pipeline restart or render occurred in this phase.

## Phase 1 terminal runtime checkpoint — 2026-10-08

- Control issue #1830 confirmed updater listener `LISTENING`.
- Control issue #1831 confirmed prior deployment `6d53563cd3f138cf8371645eaf585c979d3dfe4b`, idle.
- Control issue #1832 accepted `control-agent.update` (idempotency key `youtube-publication-oauth-prep-phase1-20261008`) targeting the active branch.
- Local updater compiled and ran **98 Spring tests with 0 failures/errors/skips**, including the **two new OAuth scope tests**. Control-agent tests and media-worker/media-bridge gates completed en route to deployment.
- Control issue #1837 verified **deployed SHA `418b3487e7cbf0a8834fe4903a87f566debf2f78`**, updater `IDLE`, terminal updater log **"deployed platform stack ... successfully"** at 2026-10-08 14:31:12 local.
- The deployment includes a selectable publication OAuth scope mechanism but the **default scope flag remains OFF**, publication write flag remains OFF, and no writable Google credential was granted.
- Phase 1 is **COMPLETE / SAFE**, **not public-publishing-ready**. Await next phase: persisted per-artifact prepublication score/quality approval gate, then explicit browser consent and API project audit verification; no upload now.

## Notification checkpoint — 2026-10-08

Phase-1 ACTION_REQUIRED Telegram event **#573** was queued by control issue **#1838**. Control issue **#1839** verified **DELIVERED** at 2026-10-08 09:05:37 UTC (1 attempt, no delivery error). The user is asked to request continuation for Phase 2 (persisted per-video release/quality gate); this notification does not approve publishing.
