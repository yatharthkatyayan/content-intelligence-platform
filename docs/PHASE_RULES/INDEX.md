# Mandatory phase-rule router — current authority

> **2026-10-13 SINGLE-EPISODE FULL-PROXY ROUTE OVERRIDE — READ BEFORE P01/P04:** [Whole-episode cinematic discovery contract](../SINGLE_EPISODE_WHOLE_PROXY_CINEMATIC_DISCOVERY.md) now applies to **single episode → potentially multiple independently high-quality Shorts**. **P01 selects EPISODE, not one locked Short; P02/P03 preprocess and correct entire episode ONCE; P04 consumes moving FULL proxy plus native original audio, generates and evidence-scores ALL eligible independent Shorts (reuse source sections allowed, one or many accepted), then locks per-candidate stories/scripts; P05/P06 validate/process each separately and serialize media workers.** This supersedes the P01 table's single-candidate wording **only for this mode**; cross-episode/crossover routes remain unchanged. Cinematic impact includes action, emotion, silence, atmosphere, character performance and visual poetry. Candidate discovery guide 8.5/10 is configurable and NOT a final post-render QA score. A still-mosaic or a fan-meme is not completion of the whole-episode audiovisual audit. Documented pipeline design does not mean code/runtime compliance is implemented or source119 re-audited.

**Effective:** 2026-10-11. **Audience:** every new or continuing Content Platform agent. **Policy status:** mandatory. These contracts supersede older instructions that marked review-only work complete or allowed unbounded repeated phases. The agent cannot skip the current phase's document reading, declare it complete without its exit artifact, or move unfinished tasks into a subsequent phase.

## Required navigation — no guessing from chat history

1. Examine ALL current GitHub branches and recent commits. Use the active/latest feature branch, not a potentially stale default. Read root `AGENTS.md` and `docs/AGENT_BOOTSTRAP.md` first.
2. Read this router AND the complete [global execution contract](00_GLOBAL_EXECUTION_CONTRACT.md). Identify the persisted current source/workflow/run and next **uncompleted** SOP step using the active `docs/short-production-runs/` record; check current runtime state when appropriate.
3. Select ONE current phase from the table. **Read its entire phase contract, every mandatory document named by that phase, and the complete relevant active source/episode/pass/render evidence records identified by it BEFORE acting.** Follow links to task-relevant subordinate documents, code, control responses and sources. List every required file actually read in the run record. Unrelated historical/archived docs may remain optional. A title/summary/readme alone is not a substitute for reading the phase documents.
4. State concrete phase entry evidence, in-phase work, target deliverable, exact exit conditions and current persisted loop number. Do the actual corrections/implementation/QA within the phase; write durable results when complete. Do not use the next phase to repair work deliberately left unresolved in the current one.
5. Re-evaluate evidence and acceptance, not merely progress/logs. **A phase is DONE only when every exit test passes and the authoritative runtime artifact/status actually exists.** If blocked, keep its owner phase OPEN. After three unsuccessful loops, explain the cause and alternatives to the user **before a fourth loop**; see global contract. Telegram must show a separate HELP / ASK / PERMISSION section.
6. On completing a phase, update one active durable run checkpoint, exact artifact/evidence references and next phase; only then change stage. Do not create a pseudo-phase, duplicate work under a new name, or loop without new information.

## Canonical phase routes

| Phase | SOP steps | Mandatory phase contract | Deliverable / exit boundary |
| --- | --- | --- | --- |
| P01 Discover and choose | 1–8 | [01_DISCOVERY_AND_IDEA.md](01_DISCOVERY_AND_IDEA.md) | Evidence-backed idea choice, source identification, backlog/tone saved |
| P02 Prepare source | 9–10 | [02_SOURCE_AND_PREPROCESSING.md](02_SOURCE_AND_PREPROCESSING.md) | Reusable preprocessing/cache complete and source fingerprinted |
| P03 Correct original dub | 11 | [03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md](03_ORIGINAL_DUB_TRANSCRIPT_CORRECTION.md) | **WHOLE-EPISODE LEXICAL**: two correcting passes; all actual dubbed words/omissions resolved; fingerprinted Spring READY / 0 ambiguous. **No episode-wide per-inserted-word clock requirement** |
| P04 Decide story/script | 12–15 | [04_EDITORIAL_AND_SCRIPT.md](04_EDITORIAL_AND_SCRIPT.md) | Source-evidenced coherent, engaging story and locked script |
| P05 Design shot/audio | 16–20 | [05_SHOT_AUDIO_AND_PLAN.md](05_SHOT_AUDIO_AND_PLAN.md) | **SELECTED-SCENE NATIVE TIMING**: every actual selected source-audio word source-timed and captioned; genuine A/V-PTS/sync QA; source/TTS timing and pre-render PASS |
| P06 Render, finish, review | 21–26A | [06_RENDER_FINISH_QA.md](06_RENDER_FINISH_QA.md) | One QA-accepted output master, revision and final file manifest |
| P07 Manual publish and learn | 26–27 | [07_MANUAL_PUBLICATION_AND_FEEDBACK.md](07_MANUAL_PUBLICATION_AND_FEEDBACK.md) | Handed-off final file, user-only upload, then read-only analytics/lessons |
| Cross-cutting operation | Any step with control, deployment, notifications, GitHub Actions, media access | [OPERATIONS_AND_CONTROL_SAFETY.md](OPERATIONS_AND_CONTROL_SAFETY.md) | Authorized/reconciled tool behavior; not an eighth production phase |

## Mandatory two-gate audio handoff (all future Shorts)

**P03 answers "What did the actors say across the entire dubbed episode?" P05 answers "Exactly when is every word spoken in each selected original-audio scene, and is the rendered caption synchronized?"** Spring's original-index-bounded `verifiedWords` can expand corrected wording without native clocks for each expansion word. This is allowed for P03 lexical READY **only** where the words are credibly verified and real missing actor speech is independently inventoried. Missing precise clocks alone are carried as honest P05 timing tasks for *selected scenes*. Unresolved real spoken wording **cannot** be moved into P05 or masked as clock-unsafe. Never require whole-episode native per-word realignment before Spring; never consider Spring READY enough to approve `PLAY_SOURCE` caption timing. See P03/P05 contracts, [whole-episode workflow](../ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md) and [source94/95 precedent recorded for source119](../transcript-verification/source-119-full-episode-correction-closure-execution-plan.md).

## Policies versus historical records

- **Global binding rules:** `AGENTS.md`, `docs/AGENT_BOOTSTRAP.md`, this router and global contract, followed by applicable user instructions.
- **Per-phase authority:** relevant contract above + its listed canonical detailed workflows + the active source run / actual runtime facts.
- **Historical evidence, not process authority:** chronological `docs/short-production-runs/`, `docs/transcript-verification/`, `docs/CURRENT_ANIME_SHORTS_STATE.md`, older options, superseded releases and experiments. For active work, their CURRENT checkpoint/data remain mandatory evidence, but past directions do not override current explicit rules.
- **Catalog of all existing documents:** [DOCUMENTATION_MAP.md](../DOCUMENTATION_MAP.md) for purpose and navigation, [DOCUMENT_INVENTORY.md](../DOCUMENT_INVENTORY.md) for complete file inventory and ownership. No bulk deleting history.
- This repository documentation does **not** technically prove an LLM read a file. Compliance is enforced procedurally by a written reading manifest and stage gate; mechanical/runtime enforcement requires a separate tested implementation and must not be claimed here.
