# Content Platform Agent Instructions

For all Content Platform work, read these files before planning, changing or
rendering content:

1. `docs/PROJECT_CONTEXT.md`
2. `docs/PROJECT_CONTINUITY.md`
3. `docs/CURRENT_ANIME_SHORTS_STATE.md`
4. `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`
5. `docs/ENGAGEMENT_BAIT_BASELINE.md`

Treat `docs/PROJECT_CONTEXT.md` as the new-chat handoff entry point and
`docs/CURRENT_ANIME_SHORTS_STATE.md` as the current anime creative source of
truth when older notes conflict with them.

## Anime Short workflow

Do not jump directly from a candidate/episode to a render.

The required sequence is:

1. inspect the current codebase/capabilities;
2. find the strongest engagement idea;
3. lock script/storyline;
4. design exact scenes;
5. complete a production-quality pre-render review;
6. render and iterate only on concrete defects.

The Creative Director is allowed to use cross-episode, cross-season,
cross-anime or newly invented formats when they create a better Short.

If an input/tool/capability that could materially improve the result is not
available, ask the user for it instead of silently omitting the option.

Do not redo already validated foundations. Reuse cached/preprocessed artifacts
and existing platform functionality.



## Mandatory project continuity

Repository context is part of the deliverable.

Every meaningful project change or discovery must be persisted in the
repository before the work is considered complete. This includes decisions,
architecture, implemented capabilities, removed capabilities, validation
results, failed approaches and lessons, render-quality findings, operational
changes, blockers, experiments and changed next steps.

Update the relevant canonical documents during the same work session. At
minimum keep `docs/PROJECT_CONTEXT.md` current enough that a new chat can
understand the current project state without asking the user to repeat history.

Follow `docs/PROJECT_CONTINUITY.md` for the full continuity contract.

Do not rely on chat memory as the only record of important project information.
Before declaring substantial work done, verify that a fresh chat could discover
what changed, why it changed, what is validated, and what should happen next
from the repository alone.

## Local deployment access

Do not assume a scheduled host updater exists.

Before requesting a local Git/build/deploy update, check whether the manual
Content Platform update listener is running. If it is not running, ask the user
to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

At the end of the active work session, request the listener to stop so no
PowerShell listener remains running while idle.
