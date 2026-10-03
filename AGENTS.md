# Content Platform Agent Instructions

For all anime Short work, read these files before planning, changing or
rendering content:

1. `docs/CURRENT_ANIME_SHORTS_STATE.md`
2. `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`
3. `docs/ENGAGEMENT_BAIT_BASELINE.md`

Treat `docs/CURRENT_ANIME_SHORTS_STATE.md` as the current source of truth when
older notes conflict with it.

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


## Local deployment access

Do not assume a scheduled host updater exists.

Before requesting a local Git/build/deploy update, check whether the manual
Content Platform update listener is running. If it is not running, ask the user
to start:

    powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\ContentPlatform\Updater\start-control-agent-update-listener.ps1"

At the end of the active work session, request the listener to stop so no
PowerShell listener remains running while idle.
