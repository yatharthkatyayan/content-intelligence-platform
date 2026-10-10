# Agent Bootstrap

Updated: 2026-10-07

## Purpose

This is the **small mandatory new-chat bootstrap** for Content Platform work.

The repository deliberately keeps much deeper project history and specialized
operating documentation, but future chats must **not preload every canonical
document by default**. Large historical/tool documents consume conversation
record space quickly and can shorten otherwise healthy ChatGPT threads.

The rule is therefore:

1. read the small mandatory core;
2. identify the actual task;
3. read only the task-specific documents needed for that task;
4. use optional/deep-history documents when they materially help.

No knowledge has been deleted by this policy. Lower-priority material remains in
the repository and agents may consult it whenever useful.

## Mandatory startup core

For every new Content Platform chat/session, read:

1. `AGENTS.md`
2. `docs/AGENT_BOOTSTRAP.md` (this file)

Then identify whether the user's request continues an existing durable run,
caption pass, deployment, render, preprocessing operation or other persisted
workflow. If it does, read that workflow's **specific active ledger/state file**
before doing substantive work.

Do **not** automatically read `PROJECT_CONTEXT.md`,
`PLATFORM_CAPABILITIES.md`, `FUTURE_SCOPE.md`,
`SHORT_IDEA_BACKLOG.md`, `CURRENT_ANIME_SHORTS_STATE.md` or every creative /
transcript document merely because a new chat started. Read them when the task
routing below requires them or when the agent judges them useful.

## Task-complete reading is mandatory — clarified 2026-10-10

The mandatory two-document *core* is only the first step, **not a sufficient reading set for ongoing production**. After identifying the active source and latest branch, follow the task matrix below and **read the entire active run ledger and all relevant focused manuals before operating**. In particular, "continue short generation" requires `docs/NEXT_SHORT_CREATION_SOP.md`, the exact active `docs/short-production-runs/*.md`, `docs/CURRENT_ANIME_SHORTS_STATE.md`, the matching sections of `docs/PLATFORM_CAPABILITIES.md`, and the current live control state. Whenever that Short is still in episode-audio preprocessing/caption gating (currently source119), `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` and the corresponding transcript/pass ledger become mandatory too. For new idea/tone decisions, additionally read `docs/SHORT_IDEA_BACKLOG.md`, `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` and `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`. Read `docs/PLATFORM_NOTIFICATIONS.md` **before** creating Telegram notices. Review implementation files and latest commits whenever modifying or diagnosing code. Put a record of the reading set and exact runtime result in the active run ledger.

The "don't preload all history" rule only exempts irrelevant archived/deep-history materials, **not task-relevant source code, stage instructions, ledgers, or operational capability documentation**. Never stop after the universal two files, merely skim an index, or infer the current checkpoint from old chats. Whenever a source needs full audio, use the one existing resumable original-dub local WHISPER_X chunk supervisor (not manual dozens of window invocations): see `docs/PLATFORM_CAPABILITIES.md` § Whole-episode local CPU WhisperX preprocessing orchestration and `docs/NEXT_SHORT_CREATION_SOP.md` Step10. Verify its status before starting/resuming; active source119 is already RUNNING in 14-second windows at last verified [#3056](https://github.com/yatharthkatyayan/content-intelligence-platform/issues/3056), 0–166s of1710.058s cached. Full time coverage → real CC omissions audit → targeted long-gap repair → two full independent caption passes → script/render/QA. No paid GPU, no YouTube API writes.

## Exact audio-window overlap rule — 2026-10-10 latest user correction

**14-second original-dub WhisperX windows → 2-second overlap. 30-second windows → 6-second overlap.** This is a window-size-specific rule for future/new runs too, **not** six seconds for every window. Do not infer a formula or invent a required overlap for 10s/16s/20s/other sizes; read the authoritative audio SOP and use explicit validated configuration as appropriate.

**Actual implementation:** `control-agent/whisperx_episode_job.py` currently hardcodes 2s overlap for ALL sizes. The active source119 job uses correct **14s/2s** and MUST remain unchanged. A future **30s/6s** local WhisperX implementation/configuration must be tested and deployed after the current Short is safe; until then do not tell the user 30s/6s is already functional on this endpoint. Earlier Groq segmentation 6s is a separate path. Read `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`, `docs/PLATFORM_CAPABILITIES.md`, `docs/FUTURE_SCOPE.md` when changing ASR parameters.

## Source of truth

- Repository: `yatharthkatyayan/content-intelligence-platform`.
- Use the current active/deployment branch as source of truth. At the time this
  policy was introduced it is
  `feature/engagement-bait-cross-episode-render`.
- Inspect current repository code/docs before making implementation assumptions.
- Do not ask the user to restate project history that is already durable in the
  repository.
- GitHub is the normal source of truth; do not request ZIP handoffs unless the
  user explicitly asks for one.

## Current user overrides — 2026-10-10

- **Never YouTube-upload/publish/schedule through ChatGPT or the Content Platform, not even a QA-PASS unlisted/private review copy.** User exclusively operates YouTube Studio; read-only analytics and metadata drafts remain allowed. Historical release permissions are revoked. Keep all YouTube write/review/schedule switches and scoped permits OFF. The former automated release watches are disabled and rewritten as read-only.
- **Iterate recoverable missing long WhisperX passages first** using serial bounded original-dub window ASR until only short lexical residues remain (or genuine no-progress is documented); repair small remaining words manually from corroborated English-dub CC/context/other sources. Preserve whole-episode indexed raw timing authority, complete independent Pass1/Pass2, and mark untimed original speech caption-unsafe.

## Non-negotiable global rules

These rules remain active even though their long-form documentation is no longer
part of the universal startup preload.

### Durable continuity

After every meaningful project turn, check whether reusable project knowledge
changed. If it did, update the appropriate canonical repository document in the
same turn before replying. Do not rely on chat history as durable storage.

For active Short-production runs, checkpoint every completed numbered SOP stage
in the run ledger under `docs/short-production-runs/`.

When a reusable platform capability is added, removed, renamed or materially
changed, keep `docs/PLATFORM_CAPABILITIES.md` synchronized.

Never persist secrets, credentials or unverified guesses.

### Operational autonomy

Before asking the user to perform a manual platform step, check the relevant
capability documentation and existing control actions first. Local/free work
that the platform already exposes should normally be operated by ChatGPT.

Paid/cloud GPU use still requires explicit user approval unless that exact paid
run has already been approved. After a paid GPU launch, verify meaningful
progress and stop failed/stalled/idle billable workers promptly.

### Notifications

If the task may send any user-facing Telegram notification, read
`docs/PLATFORM_NOTIFICATIONS.md` **before the first send in that chat**.

Notifications must use the durable isolated notification path and readable rich
formatting. Do not treat an outbox PENDING state as proof of Telegram delivery
when final delivery matters.

### GitHub Actions

GitHub-hosted Actions are exception-only/manual and consume the user's limited
hosted minutes. Before changing or dispatching them, read
`docs/GITHUB_ACTIONS_POLICY.md`. Do not add automatic hosted triggers or
dispatch a hosted workflow without explicit user approval.

### Anime caption verification

When performing caption/transcript verification, read
`docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md` and the exact source/pass
ledger first. Persisted aligned WHISPER_X word indexes/order/timestamps remain
the timing authority unless a newer validated repository decision explicitly
supersedes that rule. Never fabricate timings for unanchored dialogue.

### Active production

When the user says "create the next Short", "continue the next Short", or an
equivalent recurring production command, read
`docs/NEXT_SHORT_CREATION_SOP.md` and the active run ledger first, then follow
the task-routing set below. Resume from the durable next stage instead of
restarting completed work.

## Task-routed required documents

Read these **only when the current task touches the corresponding area**.

| Task | Required focused documents |
| --- | --- |
| Continue an active Short-production run | active `docs/short-production-runs/*.md`; `docs/NEXT_SHORT_CREATION_SOP.md`; then only the focused docs required by the current stage |
| New Short ideation/selection | `docs/SHORT_IDEA_BACKLOG.md`; `docs/CURRENT_ANIME_SHORTS_STATE.md`; `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`; `docs/NEXT_SHORT_CREATION_SOP.md` |
| YouTube-first idea/angle/tone research or existing Short tonal rewrite | `docs/YOUTUBE_AUDIENCE_TONE_STRATEGY.md`; `docs/CURRENT_ANIME_SHORTS_STATE.md`; `docs/SHORT_IDEA_BACKLOG.md`; current source-specific run ledger; relevant YouTube analytics capability section |
| Caption validation / transcript correction | `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`; exact `docs/transcript-verification/*ledger*` for the source/pass |
| Telegram notification work or any chat-authored send | `docs/PLATFORM_NOTIFICATIONS.md` |
| Platform operation / control action / before asking for a manual operation | `docs/PLATFORM_CAPABILITIES.md` |
| GitHub Actions / hosted CI | `docs/GITHUB_ACTIONS_POLICY.md` |
| Creative renderer / anime editing behavior | `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`; `docs/CURRENT_ANIME_SHORTS_STATE.md`; use `docs/ENGAGEMENT_BAIT_BASELINE.md` when deeper benchmark rationale is useful |
| YouTube-driven idea ranking | relevant analytics capability section plus `docs/SHORT_IDEA_BACKLOG.md`; current creative state as needed |
| Future-scope planning or a change to deferred work | `docs/FUTURE_SCOPE.md` |
| Architecture/implementation change | relevant source code plus the focused capability/current-state document for that subsystem; consult `docs/PROJECT_CONTEXT.md` only for missing historical rationale |
| Deployment/runtime update | relevant sections of `docs/PLATFORM_CAPABILITIES.md`; deployment policy docs referenced there |
| R2/media bridge/review access | relevant sections of `docs/PLATFORM_CAPABILITIES.md` and current anime state if creative QA is involved |

"Required focused documents" means required **for that task**, not required for
every chat.

## Optional / deep-reference documents

The following remain durable and valuable, but are **not universal startup
requirements**:

- `docs/PROJECT_CONTEXT.md` — long-form project history, milestones and
  chronological decisions. Use when current focused docs do not explain why
  something exists or when historical provenance is needed.
- `docs/FUTURE_CHAT_HANDOFF.md` — detailed historical handoff notes and
  subsystem-specific continuity snapshots.
- `docs/PROJECT_CONTINUITY.md` — full continuity contract and routing detail.
  The essential per-turn durability rule is already summarized here.
- `docs/FUTURE_SCOPE.md` — deferred/accepted future work. Read when future
  scope is relevant, not on every startup.
- `docs/ENGAGEMENT_BAIT_BASELINE.md` — deeper creative benchmark/reference.
- historical run ledgers, old transcript ledgers and superseded benchmark notes
  not involved in the current task.

Agents are free to read these or any other repository document when doing so
will materially improve correctness. "Optional" means **not preloaded by
default**, not ignored or deprecated.

## Continuing work efficiently

For a continuation request:

1. inspect the active branch/current commit;
2. find the exact durable run/source/job/pass ledger relevant to the request;
3. read only the focused policy/state docs required for the current next stage;
4. verify live state if the stage depends on runtime state;
5. state a brief concrete plan for substantial work;
6. continue from the exact durable boundary.

Do not re-read large chronological histories merely to rediscover information
already captured in the active ledger/current-state document.

## Documentation design rule

Keep this bootstrap intentionally small and stable.

If a new rule is subsystem-specific, put the detailed rule in that subsystem's
canonical document and add only a short routing pointer here when necessary.
Do not grow the mandatory startup set back into a complete repository dump.

When current-state documents become large because they contain chronological
history, prefer a compact current snapshot plus archived/history sections or
files rather than making all history mandatory startup material.

## Conflict resolution

Prefer, in order:

1. current code/runtime truth for actual behavior;
2. the newest focused current-state/active-run document;
3. this bootstrap and `AGENTS.md` for operating policy;
4. specialized canonical documentation;
5. long-form historical context.

When a newer validated decision supersedes an older note, update the focused
current document and avoid forcing future agents to read history merely to
discover which statement won.
