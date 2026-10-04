# Project Continuity Contract

Updated: 2026-10-04

This file defines how Content Platform work must be preserved so a new chat,
agent session, or future contributor can continue without requiring the user to
re-explain the project from the beginning.

## Core rule

Every meaningful piece of project work must leave durable context in the
repository before it is considered complete.

That includes:

- architectural decisions;
- creative-direction decisions;
- workflow changes;
- code changes;
- newly available capabilities;
- removed/deprecated capabilities;
- newly discovered reusable operational tools/endpoints;
- validated behavior;
- failed approaches and why they failed;
- important bugs and their known causes;
- production-quality observations from rendered outputs;
- current baselines and benchmarks;
- operational/deployment changes;
- external dependencies or required user inputs;
- active experiments;
- current blockers;
- next intended steps.

Do not rely on chat history alone for project continuity.

## Per-turn continuity rule

Continuity updates are not an end-of-session cleanup task.

After every meaningful project conversation turn, before the assistant sends its
final response, it must determine whether that turn produced reusable project
knowledge. If yes, the relevant canonical repository documentation must be
updated in that same turn.

Do not accumulate several turns of useful discoveries and plan to document them
later. A new chat may begin at any point, so the repository should be able to
represent the latest durable state after each meaningful exchange.

A documentation write is not required for purely conversational turns that add
no reusable project information, but the check itself is required every turn.

See `docs/FUTURE_CHAT_HANDOFF.md` for the routing policy and examples.

## Required update behavior

When a material project change happens, update the relevant canonical document
in the same conversation turn before the assistant's final response.

At minimum:

- accepted future scope:
  `docs/FUTURE_SCOPE.md`
- discovered/selected/deferred/rejected Short ideas:
  `docs/SHORT_IDEA_BACKLOG.md`
- anime creative direction / quality baseline:
  `docs/CURRENT_ANIME_SHORTS_STATE.md`
- anime creative process:
  `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md`
- engagement-bait style / framing baseline:
  `docs/ENGAGEMENT_BAIT_BASELINE.md`
- cross-project continuity / current handoff:
  `docs/PROJECT_CONTEXT.md`
- operational capabilities/actions/endpoints:
  `docs/PLATFORM_CAPABILITIES.md`
- agent operating rules:
  `AGENTS.md`

If none of those files cleanly fit a durable fact, either extend
`docs/PROJECT_CONTEXT.md` or create a focused document and link it from
`AGENTS.md` / `docs/PROJECT_CONTEXT.md`.

## What PROJECT_CONTEXT.md must contain

`docs/PROJECT_CONTEXT.md` is the handoff entry point for future chats.

It should always summarize:

1. what the Content Platform currently is;
2. the current top priority;
3. the current source branch / operating mode when relevant;
4. the major validated architecture already in place;
5. the current anime Short creative direction;
6. the current rendering/media-worker contract;
7. current operational/deployment workflow;
8. important active experiments;
9. important unresolved issues;
10. the next intended steps;
11. pointers to detailed canonical docs.

It should be concise enough to read at the start of a new chat but complete
enough to prevent restarting old work.

## New-chat rule

At the beginning of a new Content Platform chat/session, read:

1. `AGENTS.md`
2. `docs/PROJECT_CONTEXT.md`
3. `docs/PLATFORM_CAPABILITIES.md`
4. `docs/PROJECT_CONTINUITY.md`
5. `docs/FUTURE_SCOPE.md`
6. `docs/SHORT_IDEA_BACKLOG.md`
7. `docs/CURRENT_ANIME_SHORTS_STATE.md`
8. any linked focused document relevant to the requested task.

Then inspect the current code before making implementation assumptions.

Before substantive work begins, tell the user the concrete steps you plan to
take. Include what you will inspect, change/produce, validate, and any user
input/access you may need.

Do not ask the user to restate project history that is already available in the
repository context.

## End-of-work rule

Before declaring a substantial project task complete, the future-scope review
is mandatory. Read `docs/FUTURE_SCOPE.md` again and update it if the session
added, completed, deferred, superseded or reprioritized future work.

For creative discovery/ideation work, the idea-backlog review is also mandatory.
Read `docs/SHORT_IDEA_BACKLOG.md` again and make sure every materially
considered idea and its current status is preserved before declaring the
session complete.

Then ask:

- Did the code change?
- Did the architecture change?
- Did the creative baseline change?
- Did we learn something from a render/test/failure?
- Did the current next step change?
- Did the operational workflow change?
- Did future scope change, and is `docs/FUTURE_SCOPE.md` updated?
- Did we add/remove/discover a capability or important endpoint?
- Is `docs/PLATFORM_CAPABILITIES.md` still accurate?
- Would a fresh chat know what just happened?

If any answer is yes, update the repository context first.

## Staleness rule

Do not allow old notes to silently override newer validated decisions.

When a newer decision supersedes an older one:

- update the current-state document;
- explicitly mark the old assumption as superseded when useful;
- avoid duplicating contradictory guidance across canonical docs;
- prefer one authoritative current statement with links to deeper history.

## User-input rule

If future progress depends on something ChatGPT cannot currently access — for
example an episode, proxy, render, credentialed service, model, machine
capability, or local process — say so explicitly and ask the user for that
specific input/action.

Do not silently narrow the project plan just because an input is unavailable.


## Future-scope continuity

Accepted future ideas are project context, not disposable brainstorming.

Every future-scope item that the user accepts must be recorded in
`docs/FUTURE_SCOPE.md` in the same work session, including its current status
and intent.

When a future item becomes active, reflect that in `docs/PROJECT_CONTEXT.md`.
When it is completed, move the validated behavior into the appropriate
current-state document and update its future-scope status.

New chats must read `docs/FUTURE_SCOPE.md` so they understand both what exists
now and what is intentionally planned later.
