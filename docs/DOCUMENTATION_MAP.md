# Project documentation structure and exact new-agent navigation

> **2026-10-13 NEW RESEARCH READ-GATE:** [JJK fandom motivation and source-action evidence research](research/JJK_FANDOM_AND_SOURCE_FIRST_SHORTS_RESEARCH_2026-10-13.md). Required before next anime idea/story selection; user prioritizes fandom-informed discovery followed by verified actual moving animation + native dubbed payoff, and only then scripting. Indexed from AGENTS, bootstrap, idea backlog, creative and tone strategy. Research-only change; P04 and source119 production remain untouched.

> **2026-10-13 creative decision and deferred implementation:** Before future anime Moment Hook scripts, source-anchor plans or square framing changes, read [ANIME_FIRST_MOMENT_EDITORIAL_DIRECTION_2026-10-13.md](ANIME_FIRST_MOMENT_EDITORIAL_DIRECTION_2026-10-13.md). It documents actual source119 viewer-feedback failures and the user's **anime-source footage/native dubbed audio first, generated narrator second** direction; also notes the **native 1:1 square output was NOT implemented** by the existing 9:16 square-window feature. This is **DOCUMENTATION ONLY**: do not alter the P04 phase contract/script-writing implementation until user instructs. Active source119 ownership remains [issue #3486](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3486).

**Mandatory router:** [PHASE_RULES/INDEX.md](PHASE_RULES/INDEX.md) and [PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md](PHASE_RULES/00_GLOBAL_EXECUTION_CONTRACT.md). **Complete file inventory:** [DOCUMENT_INVENTORY.md](DOCUMENT_INVENTORY.md). Active GitHub feature branch is source of truth; main may be older. Created to enforce the user's 2026-10-11 phase ownership, compulsory in-phase reading, and **explain after three unsuccessful loops** rules without loading all historical documents into every new chat.

## Documentation architecture

| Tier / location | What it contains | When to read |
| --- | --- | --- |
| Root `AGENTS.md` | Highest-priority agent operating/safety instructions, source-of-truth and phase router | **Every new agent and chat** |
| `docs/AGENT_BOOTSTRAP.md` | Lightweight startup, determine latest branch, active run/source/next incomplete step and task readset | **Every new agent and chat** |
| `docs/PHASE_RULES/INDEX.md` + `00_GLOBAL_EXECUTION_CONTRACT.md` | Canonical P01–P07 routing, one owner per deliverable, actual acceptance gates, mandatory read manifest, loop1–3 and pre-loop4 explanation | **Before substantive project work in any phase** |
| `docs/PHASE_RULES/01_...md` through `07_...md` | One complete binding phase contract each: exact SOP step range; mandatory canonical docs and source artifacts to read; scope, required work, exit evidence, cannot mark done examples | **Read current phase's ENTIRE contract** |
| `docs/PHASE_RULES/OPERATIONS_AND_CONTROL_SAFETY.md` | Cross-cutting controls, cost/deployment, GitHub Actions, Telegram user-permission formatting, authorization | **When the active phase uses runtime tools/side effects** |
| `docs/PHASE_RULES/PHASE_CHECKPOINT_TEMPLATE.md` | One phase attempt ledger schema: read evidence/branch, loop count, true runtime artifact and exact pass/fail acceptance | **Every production phase attempt and handoff** |
| `docs/NEXT_SHORT_CREATION_SOP.md` | Full 27-step pipeline, exact order, business stage dependencies and quality gates | **Every active Short production phase** |
| `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` | Whole-episode WhisperX-original dub process; **two actual correction passes**; missing speech and source-native captions; actual Spring READY | **P02 preprocessing and P03 transcript correction; P05 native-caption sections** |
| `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` | Creative original-story, engagement, editing, source scenes, original/source VO and visual/audio QA | **P01 / P04 / P05 / P06 as routed** |
| `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`, `SHORT_IDEA_BACKLOG.md`, `ENGAGEMENT_BAIT_BASELINE.md` | Current audience evidence, researched idea shortlist, channel creative/engagement tone | **P01 / P04; P07 analytic learning** |
| `docs/FINAL_VISUAL_FINISHING_PIPELINE.md`, `GENERATED_SHORT_SCORES.md` | Shot framing, square experiments, per-scene color, free local anime enhancement, QA scoring/release threshold | **P05 / P06** |
| `docs/YOUTUBE_PUBLICATION_READINESS.md` | Current user-only manual YouTube Studio upload; revoked prior API authorization, historical publishing experiments | **P07 and any operation touching publishing** |
| `docs/PLATFORM_CAPABILITIES.md` | Huge but targeted live capabilities catalog: control actions, exact endpoints, preprocessing/render/jobs, read-only analytics and access | **Read ALL relevant parts when phase uses control/implementation, not automatically entire 156KB at login** |
| `docs/PLATFORM_NOTIFICATIONS.md`, `TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md`, `MEDIA_JOB_NOTIFICATIONS.md` | Notification outbox, bot messages, distinct orange/green decision block, accepted vs actual delivered | **Before actual Telegram notifications or media-job notification edits** |
| `docs/GITHUB_ACTIONS_POLICY.md`, `LOCAL_HARDWARE_RESOURCE_PLAN.md`, `GPU_CREATIVE_RENDER_BENCHMARK.md`, `R2_COST_GUARD.md` | Deployment/CI restrictions, laptop limits, GPU benchmarks and object storage cost guard | **Only when those operations are in scope** |
| `docs/CURRENT_ANIME_SHORTS_STATE.md` | Very large chronological Short state/history. Some old sections describe stale checkpoints; current run controls actual next phase | **Read exact current active source portions; don't treat old titles as latest stage** |
| `docs/short-production-runs/` | 117 history/current Short cycle run/decisions, detailed phase checkpoints. One current active run is the owner of phaseId/loop count/status | **Read active exact run in full for a continuation; archived other runs only if needed as evidence** |
| `docs/transcript-verification/` | 86 real transcript source word pass shards, original dub CC provenance, acoustic gap repairs and submitted/draft artifacts | **P03: read ALL relevant active source pass, gap and context artifacts; P05 when native dialogue involved** |
| `docs/episode-intelligence/` | Structured source episode understanding artifacts | **P04 relevant episode** |
| `docs/PROJECT_CONTEXT.md`, `PROJECT_CONTINUITY.md`, `FUTURE_CHAT_HANDOFF.md`, `FUTURE_SCOPE.md` | Long history, repository same-turn durability, detailed handoffs, deferred future architecture | **Read when changing cross-stage policy, history, future work, architecture or handing off** |
| `docs/CHATGPT_MEDIA_BRIDGE.md`, `RENDERED_SHORT_ACCESS.md`, `PLATFORM_NOTIFICATIONS.md` | How source/render media can and cannot be accessed; tool limitations and delivery | **When that media/control route is used** |
| `docs/DOCUMENT_INVENTORY.md` | Complete per-file catalog with path and purpose; 246 tracked Markdown/JSON docs at initial snapshot | **When finding an unfamiliar document; not a list of universal startup reads** |

The above is a map of **ALL document groups**. Consult the exhaustive inventory for each of the 86 source-verification and 117 run-history filenames. No existing documents are deleted. Old claims such as four-pass audio by default, selected-clips-only Spring bypass, universal gloomy grading or automated publishing are **not current authority**.

## Required distinction: two audio verification gates (updated 2026-10-11)

Every future anime Short must use this fixed boundary. **P03 Step11 is complete WHOLE-EPISODE original-English-dub LEXICAL CORRECTION:** every genuine spoken word and WhisperX-omitted utterance inventoried; two actual independent correcting passes; complete evidence-supported, source-fingerprinted corrected text; persisted Spring READY and zero ambiguities. Spring may approve a corrected `verifiedWords` phrase of a different length without every inserted token having a certified native word clock. **P05 Steps16–20 is SELECTED-SCENE ORIGINAL-AUDIO TIMING/CAPTION QA:** every actual spoken word in selected `SOURCE_AUDIO` scenes has genuine source-native timing and accurate captions, even if original WhisperX had zero rows; validate audio1.0x, source cut boundaries, worker transport and playback/onset A/V sync. Missing *lexical truth* keeps P03 open; missing *native word timing* on a selected scene keeps P05 open. Don't repeatedly realign an entire episode merely to finish P03; don't skip whole-episode lexical gate or imply P03 READY guarantees synchronized scene captions. Authoritative [P03 contract](PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md), [P05 contract](PHASE_RULES/05_SHOT_AUDIO_AND_PLAN.md), [episode transcript workflow](ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md) and [SOP](NEXT_SHORT_CREATION_SOP.md). Concrete source94/95-to-source119 precedent: [closure plan](transcript-verification/source-119-full-episode-correction-closure-execution-plan.md).

## Current production process — one phase owns one kind of work

**P01 idea/selection → P02 source/full-episode preprocessing → P03 two corrective whole-dub verification passes and Spring READY → P04 episode story/script → P05 shots, original/native audio, captions and CreativePlan → P06 render/finish/output QA → P07 user-only Studio handoff and analytics.**

Do not reinterpret this as requiring consecutive chats. Phase is defined by **the deliverable and gate**, not by calendar day, number of user messages, file names or CPU tool invocations. Batching 1,733 words within two genuine corrective passes is in P03; review-only third/fourth pass is **not allowed** to pass as progress. P03 owns all omitted original dub spoken words even if WhisperX failed to index them.

## Example: a NEW agent receives "continue short generation" for source119

1. Check all GitHub branches and last commits. Use `feature/engagement-bait-cross-episode-render` if still freshest at that moment. Read `AGENTS.md` and `docs/AGENT_BOOTSTRAP.md` **completely enough to obey all current active rules**.
2. Read `docs/PHASE_RULES/INDEX.md`, `00_GLOBAL_EXECUTION_CONTRACT.md` in full. Resolve CURRENT run ledger `docs/short-production-runs/2026-10-10-source-next-yuta-domain-roach-quality-first-001.md`; inspect current persisted source119/workflow35 runtime.
3. Active source119 P03 is **BLOCKED/IN_PROGRESS**, not accepted merely because the two original and extra two targeted REVIEW sweeps traversed all indexes. Read full `docs/PHASE_RULES/03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md`, `docs/NEXT_SHORT_CREATION_SOP.md`, and **entire** `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`.
4. Read required source-specific current artifacts: `docs/transcript-verification/source-119-full-episode-correction-closure-execution-plan.md`, `source-119-whole-episode-effective-text-working-overlay.json`, `source-119-all-episode-integrated-effective-word-draft.json`, `source-119-all-298-cc-cue-zero-original-index-audit.json`, two original full indexed review pass ledgers + sharded Pass2, two one-time targeted correction pass shards + manifests, original-dub CC/source Word index #3083/#3081 and related actual audio gap repair evidence, current Spring GET.
5. Write **PHASE_READ_MANIFEST** with exact checked file paths and commit SHA, code/tool evidence, current P03 exit requirements and persisted loop count (historical source119 repeated attempts **well exceed three; exact loop number NOT audited**; this actual user conversation provides the requested explanation, but no fourth identical attempt is authorized merely by "continue"). Use approved/source-grounded actual missing-utterance corrections, don't manufacture word clocks or begin another review-only phase.
6. Exit ONLY if all actor-spoken lexical corrections and omissions are applied/reconciled, independently confirmed full-episode Spring READY/0-ambiguity for the immutable source fingerprint, and necessary native caption safety recorded. Until then **keep P03 as owner**; do not start creative P04, render or publish. If irreducible actor wording remains, tell user exact times and need in Telegram visually isolated orange action block.

## New-agent reading and acceptance checklist

- [ ] Confirmed freshest branch, latest commit and exact active workflow/phase.
- [ ] Actually read every compulsory stage policy and current source/run/evidence file (not just its index), recorded paths.
- [ ] Identified the ONE required deliverable and real exit-gate runtime proof.
- [ ] Started from prior accepted checkpoint; did not reprocess healthy cached work or revive a superseded policy.
- [ ] Used genuine source actor speech, not merely all initial ASR words, to judge audio completeness.
- [ ] Tracked current phase loop count persistently across agents and informed user after three failed loops before fourth.
- [ ] Did NOT call a phase DONE with flagged errors, unfinished repairs, merely docs/Telegram successes or HTTP202.
- [ ] Updated active run and canonical current-phase artifacts before final message.

### Important enforcement limitation

Directory-level `docs/AGENTS.md`, `docs/transcript-verification/AGENTS.md` and `docs/short-production-runs/AGENTS.md` additionally deliver these instructions in relevant filesystem scopes for agents that respect scoped AGENTS rules. This is a **mandatory repository agent operating policy and documented read/acceptance attestation**, not a claim that an LLM's actual file reading can be proven cryptographically or that Spring currently hard-enforces the read-manifest and three-loop counters. Production code's own business validators still enforce real Spring READY for source119. Machine enforcement of read/loop attestations would require separately designed, implemented and tested tool/controller checks; no such runtime code has been altered by this documentation-only change.
