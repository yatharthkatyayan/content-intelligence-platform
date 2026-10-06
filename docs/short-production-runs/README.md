# Short Production Run Ledgers

Updated: 2026-10-06

This directory stores the durable stage-by-stage checkpoint for each recurring
anime Short production cycle started by commands such as "create the next
Short".

The canonical ordered procedure is:
- `docs/NEXT_SHORT_CREATION_SOP.md`.

## Why this exists

A production cycle spans analytics review, source discovery, multi-platform
research, idea generation, preprocessing, caption verification, scripting,
scene engineering, rendering and final QA. A chat can disconnect between any of
those stages.

Therefore end-of-cycle documentation is not sufficient.

After every numbered SOP stage reaches its exit condition, update the active run
ledger **before advancing to the next stage**. Another chat must be able to open
the ledger and know exactly what already completed, what evidence/IDs were used,
what is blocked, and what stage comes next.

## File naming

Create one Markdown file per production cycle, for example:

`docs/short-production-runs/2026-10-06-next-short-001.md`

Use a stable descriptive run ID once a concept is selected. Do not create a new
run ledger merely because the work continues in another chat.

## Required checkpoint fields

Each run ledger should contain:

- run ID;
- started-at date/time;
- current SOP stage;
- last completed SOP stage;
- selected idea when known;
- all breadth-pass candidates and their statuses, or links to the corresponding
  `docs/SHORT_IDEA_BACKLOG.md` entries;
- YouTube performance hypotheses used for discovery;
- public research sources/signals used;
- required anime/sourceContentIds and readiness;
- missing-source or paid-GPU ACTION_REQUIRED notification IDs/status when any;
- preprocessing/workflow/job IDs;
- caption-verification source/pass/current next word index;
- script/story version or summary;
- authoritative final-plan/CreativePlan identity;
- render/media job ID;
- final local artifact identity/path when known;
- rendered-media access/review state;
- concrete QA defects and fixes;
- current blocker;
- exact next action.

## Stage checkpoint rule

After every SOP stage:

1. write the stage result to this run ledger;
2. update specialized canonical docs when the stage changed durable domain
   state, including idea backlog, transcript-verification ledgers, current anime
   creative state, platform capabilities, future scope or project context;
3. commit the documentation update;
4. only then proceed to the next SOP stage.

Even a meaningful no-op conclusion belongs in the ledger, for example:
"Stage 5 complete: all required sources already local and READY; no preprocessing
action required."

## Notification dependencies

When user input is required and the user may not be watching the chat, record
the Telegram-path ACTION_REQUIRED request in the run ledger. This includes at
least:

- missing episode/source acquisition;
- paid/cloud GPU approval;
- rendered-media attachment request when direct ChatGPT access is unavailable;
- caption-validation phase completion/continuation request.

The chat may also describe the dependency, but Telegram is the required
attention path for these production blockers.

## Caption-validation handoff

A caption ledger prevents concurrent duplicate review but does not permanently
belong to the chat that created it. If another chat is no longer actively
working that source/pass, a new chat may take over from the exact durable next
word index after recording the takeover.

## Finalization

The run ledger remains as historical production lineage after the Short is
complete. The final checkpoint should record the final local artifact, render
job, QA outcome, selected idea/source IDs, significant lessons, and which
performance/creative hypothesis should be tested by the next Short.
