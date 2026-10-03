# Content Platform Future Scope

Updated: 2026-10-04

This is the canonical backlog for future Content Platform capabilities and
ideas that are intentionally not part of the immediate task.

All future-scope items must be recorded here (or in a linked focused document)
when they are identified. New chats/agents must read this file before planning
substantial work so they know what is already intended and do not lose or
silently reinvent future plans.

## Status meanings

- PLANNED — accepted future scope, not yet active
- READY_FOR_DESIGN — next-level design can begin when prioritized
- IN_PROGRESS — implementation/validation is actively underway
- EXPERIMENT — should be benchmarked/validated before adoption
- DEFERRED — intentionally postponed
- DONE — implemented and validated; move durable details to current-state docs

## Task-completion notifications

Status: PLANNED

Goal: the user should not have to sit in chat or manually poll long-running
Content Platform tasks.

Examples:
- creative render completes;
- preprocessing completes;
- GPU benchmark completes;
- upload/publication completes;
- a queued job fails or exhausts retries.

Desired behavior:

1. ChatGPT/agent submits a long-running task and receives a persisted job ID.
2. The platform continues processing independently.
3. When the task reaches a terminal state, the platform emits a completion
   event.
4. The user receives a notification that clearly identifies:
   - task/job;
   - result status;
   - output artifact when available;
   - failure reason when applicable;
   - useful next action.
5. The user can return later, review the output, and provide it to ChatGPT when
   full-media review is needed.

Important constraints:
- no busy-waiting in chat;
- no requirement for the user to keep a browser/chat open;
- notifications should be event-driven where possible rather than frequent
  external polling;
- notifications must be idempotent so one completed task does not spam the
  user repeatedly;
- notification delivery state should be persisted.

Potential delivery mechanisms should be evaluated when this becomes active.
The architecture should keep the internal task-completion event separate from
the delivery channel so notification destinations can evolve later.

## Unified renderer queue

Status: PLANNED

The platform already has persistent production/media job concepts and a
serialized media-worker flow. Do not discard or duplicate those foundations.

Future goal: add a unified persistent queue for direct CreativePlan/render
requests as well, including ad-hoc editorial renders initiated by ChatGPT.

Desired capabilities:
- persisted render job ID;
- QUEUED / PROCESSING / COMPLETED / FAILED / CANCELLED state;
- created/started/completed timestamps;
- priority;
- deterministic idempotency key;
- bounded retries;
- retry count / last failure;
- requested CreativePlan/version/fingerprint;
- output artifact path and metadata;
- worker ownership/lease;
- cancellation before processing where safe;
- queue position / observability;
- one or configurable multiple render workers later;
- completion event integration with task notifications.

The first implementation should reuse the existing DB-backed media queue/state
model wherever possible rather than introducing Kafka or a separate queueing
system.

This is especially useful when ChatGPT wants to enqueue one or more renders,
continue doing other work, and let the renderer process them independently.

## Analysis-proxy and rendered-Short access

Status: IN_PROGRESS

Current decisions:

- no object-storage provider is configured;
- the user will upload finished rendered Shorts into the active ChatGPT chat
  for full final visual/audio review for now;
- analysis proxies should become inspectable through local Content Platform
  tooling without requiring manual uploads for every episode.

Preferred direction:
- extend the existing media-worker/control-agent review capabilities rather
  than create a parallel service;
- support safe read-only review of approved artifact roots;
- analysis-proxy discovery/metadata;
- representative shot/frame extraction;
- targeted high-density frame inspection by timestamp/range;
- shot boundaries and source timing;
- contact sheets/review bundles where useful;
- generated-video metadata and frame inspection.

Current implementation in progress:
- `media-worker/app/review_artifacts.py` adds safe allowlisted review roots;
- `ANALYSIS_PROXY` and `GENERATED_VIDEO` are supported artifact types;
- discovery/metadata, timestamped representative frames, and shot analysis are
  exposed through review endpoints;
- control-agent actions `review.artifacts`, `review.metadata`,
  `review.frames`, and `review.shots` are implemented;
- arbitrary filesystem paths are not accepted;
- every frame/shot response carries artifact identity/fingerprint and exact
  source timestamps;
- deployment now gates on the focused review-artifact unit test module.

This remains IN_PROGRESS until it is deployed and validated against a real
cached analysis proxy.

A future private full-artifact bridge can be reconsidered only if local review
plus user-uploaded final Shorts is insufficient.

## Automatic review bundle

Status: PLANNED

After a Short finishes rendering, generate a review bundle that can be used by
the Creative Director to diagnose defects quickly.

Potential contents:
- exact CreativePlan used;
- output file metadata;
- scene timeline;
- source episode + timestamps per scene;
- rendered-scene start/end times;
- representative frames;
- detected shot boundaries;
- caption timing/style data;
- audio loudness/peak/silence analysis;
- render/source fingerprints;
- version/provenance data.

This should make a defect at a specific output timestamp traceable back to the
scene and source material that created it.

## GPU creative rendering

Status: EXPERIMENT

Keep CPU libx264 CRF 18 as the current quality baseline until the controlled
NVENC benchmark in `docs/GPU_CREATIVE_RENDER_BENCHMARK.md` demonstrates a
meaningful end-to-end speedup without visible/audible quality regression.

## Future-scope governance

Whenever a new future idea is accepted:
1. add it here immediately;
2. record status and why it matters;
3. link a focused design document if one is created;
4. when it becomes active work, update PROJECT_CONTEXT.md;
5. when completed, move the validated current behavior into the appropriate
   current-state document and mark the backlog item DONE.

Do not leave accepted future scope only in chat history.
