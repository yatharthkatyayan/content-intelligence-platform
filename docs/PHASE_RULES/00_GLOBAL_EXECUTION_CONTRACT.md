# Global phase execution, correction and escalation contract

> **2026-10-11 USER MANDATE — CONTINUE TO ACTUAL COMPLETION; NO ARTIFICIAL CHECKPOINT STOPS.** On a request to continue project execution, do all useful, safe, authorized work toward the current owning phase's REAL accepted exit in the current response. A saved checkpoint, GitHub commit, interim count/report, partial correction, or a few fixes are NOT reasons to end execution or request another user `continue`. Stop only for a genuinely unavoidable blocker (state its concrete proof), an essential user decision/permission (state the exact decision), completed acceptance, or an actual message/tool execution limit. If limited by execution/time budget, explain that specific limit and the exact unfinished work; never manufacture an arbitrary phase boundary or misuse ACTION REQUIRED to secure the next prompt. If a tool fails, pursue other safe available paths first. Preserve useful incremental commits DURING work without treating them as the finish line. This does NOT permit claiming an unverified result, unsafe forced approvals, unauthorized paid processing or publishing.


**Binding 2026-10-11 rule** for every agent, every production phase and all continuing chats. Read fully along with [phase router](INDEX.md), root `AGENTS.md` and `docs/AGENT_BOOTSTRAP.md`.

## 1. Single ownership and non-repeat

Every SOP deliverable has exactly ONE owning phase. If work is not accepted in that phase, it is **INCOMPLETE**, not a finished review or a new phase. Subsequent phases may consume an accepted artifact, not finish mandatory old work. A material new defect discovered later reopens the ORIGINAL owning phase and must carry the original loop count/defect ID; do not invent P03B, pass3, another QA phase or duplicate pipeline to evade history. A corrective pass includes actually correcting findings, not just triage or checking counts.

**Cannot close a phase:** all indexes examined; percentage progressed; review batches inspected; a speculative plan, draft, error register, document commit, notification delivered, successful queueing, transcription invocation or a saved proposed patch. **Can close a phase only:** exact defined business/quality outcome confirmed with artifacts and runtime validations matching phase exit criteria. Incomplete work must be reported truthfully and ownership retained.

## 2. Mandatory reading and honest attestation

Before work, the agent shall read the entire applicable phase contract; all **mandatory** listed relevant documents and current source run/pass/evidence files; the latest relevant code/control state for operational changes. Repository breadth is not permission to skip active files. Start each stage record with a `PHASE_READ_MANIFEST` containing: active branch+SHA; phase ID and SOP step; exact paths and checked versions/sections as appropriate; active source/run/job IDs; currently accepted previous-phase artifacts; pending blocker inventory; and loop number. An agent may not simply mark a file READ without inspecting it. Partial read, missing connector data or unreadable evidence is a blocking limitation, not attestation. For exceptionally large history, read all active/current content directly relevant to the phase; archived unrelated records are not automatically required.

No direct ChatGPT hearing of the actual English-dub episode audio is currently mandated: that capability is **deferred until a future chat has actual listenable audio access**. Never cite unavailable model hearing as already performed or keep opening new ASR loops solely to simulate it. Verified actual original dub CC, cached source-local ASR, independent variant-identified external subtitles/transcripts, story/canon and aligned source clock evidence should be used in the two real correction passes. Actor-native caption timing is separately validated; do not invent words/timestamps.

## Mandatory cross-phase audio ownership: lexical proof is not word-clock proof

For every dubbed anime Short, **P03** fully resolves actor original-English-dub **wording** across the **entire episode**, including omitted speech with no WhisperX indexes, in two correcting passes, and obtains genuinely persisted fingerprint-matched Spring READY/zero ambiguity. Spring accepts variable-length corrected `verifiedWords` in raw-index-bounded spans; no per-word native timestamp guarantee follows for inserted words. An evidence-proven corrected phrase MAY finish P03 with its selected-scene native timing still pending; the phase must still retain honest utterance/source provenance and comprehensive real-spoken-word inventory. Genuinely unresolvable actor word identity blocks P03. **P05** then resolves genuine original-audio word clocks, caption transport and synchronized playback only for actual selected source-audio scenes, including utterances omitted from original indexed raw words. A missing selected-scene clock blocks P05, **not** the past episode-wide lexical approval. Never force speculative words, silence flags, false confidence or timing to reach READY; never move unresolved actual lexical corrections into P05, nor confuse whole-episode READY with approved native source captions. Source94/95 precedent and this split apply to future runs, preserving phase ownership and all other exit rules.

## 3. Three-loop rule (MANDATORY ESCALATION)

A **loop** is one attempt to make a phase exit gate pass after phase entry (including retry, full re-review, newly named micro-phase, fresh chat with same unsolved gate, or reopening the same phase). Bounded batches needed within an actual attempt are sub-steps, but cannot hide a repeat attempt. Store `phaseId`, `source/workflow`, `loopCount`, `attemptStartEvidence`, `deliverable`, `failureReason`, `materialChange` and `runtimeExitProof` in ONE active source/run checkpoint. Loop counts persist across chats and agents.

- **Loop 1:** perform the complete phase outcome. If exit fails, diagnose with exact evidence; fix within the **same phase**.
- **Loop 2:** reuse prior work, address distinct identified causes, and show a measurable change in acceptance evidence; do not redo successfully completed processing.
- **Loop 3:** final ordinary attempt. If gate still fails, create an explicit user-facing **WHY THIS PHASE IS STILL OPEN** analysis in the original phase ledger, and send it to the user *before any fourth attempt*. Name exact unresolved defects, root causes, what attempts1–3 accomplished, why attempts did not finish, already available evidence, least-risk options and genuinely required help/permission. Never produce a routine "continue" status as a substitute for this explanation.
- **Loop 4+:** require that user explanation first. A fourth loop is allowed only with a documented materially new way to resolve the gate and the user informed; request explicit approval if a consequential change, expense, deployment, publication or workflow requirement is involved. Do not make a fourth identical attempt or hide it via an alias/new chat/new phase. If no materially new path exists, stop further repeating work and state the blocker.
- More than three loops is **not automatically forbidden forever**; the user's rule is that an **explanation to the user is mandatory before passing three**, and the same-phase scope/ownership must be kept. An ordinary user "continue" is NOT permission for paid/publish actions and not an excuse to restart work unchanged.

A loop is **not** each original indexed word, each file-read, each 160-index batch, each 14-second cached audio window, or every internal sub-call that makes forward progress in a single agreed correction pass. Count retries that genuinely attempt the **same exit gate**, rather than numbers in chronological file titles.

## 4. No fabricated completeness

- Maintain `NOT_STARTED / IN_PROGRESS / BLOCKED / ACCEPTED`; `REVIEWED_ONLY` and `DRAFT_PATCHED` must never be displayed as complete.
- Preserve raw baseline, source fingerprints, provenance and successful caches. Distinguish draft text correction from finally accepted lexical text, and from actual source-word timing.
- Phase exit evidence must be **positive**: Spring READY is an actual persisted readback, final video is an inspected artifact, QA PASS is measured. HTTP202 queued is not Telegram DELIVERED.
- A checker that verifies every *existing* input item does NOT establish completeness if raw input omitted spoken words, scenes, events or files. Each phase's checks must cover expected **real-world content** separately from parsed-input coverage.
- Support source-original audio 1.0x, original vs creator captions, no double-source/narration audio, and the user-only manual YouTube publishing rule.

## 5. Escalation / documentation / communication

Update the **single active run ledger** and relevant canonical specialized artifacts before final response. Keep one current document and versioned outputs per phase; older ledgers are immutable evidence, not extra phases. Prefer source evidence and final corrected artifacts to hundreds of new speculative status records. No "phase finished" notification until real exit accepted.

When a blocker or 3-loop escalation is user-relevant, send Telegram with a visually isolated **🟧 HELP / ASK / PERMISSION** section only if actual help/approval is needed, or isolated **🟩 HELP / ASK / PERMISSION** with "no permission needed" when purely explanatory; follow `docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md`. Distinguish send accepted from independently confirmed delivery. **Notify the user of failed third loop before any fourth**, whether or not approval is needed.

## 6. Disagreements

Newest explicit user instruction, active mandatory global/phase contracts and valid safety rules take precedence over contradictory historical documentation. Runtime/code truth determines what a capability DOES, not permission to bypass a user-required quality gate. If contradiction remains, keep stage BLOCKED and report specific conflict; do not choose an easier path silently.
