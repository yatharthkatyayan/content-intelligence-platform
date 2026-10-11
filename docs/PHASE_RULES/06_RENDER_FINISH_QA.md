# P06 — Render, shot finishing, complete output QA and final-master promotion

**SOP:** steps 21–26A. **Entry:** P05 final CreativePlan and full audio/scene QA passed. Use working serialized DB media queue, not Kafka or a new ad hoc pipeline.

## Mandatory reading
- Root/global/this contract; `docs/NEXT_SHORT_CREATION_SOP.md`, `docs/ANIME_SHORT_CREATIVE_WORKFLOW.md` renderer invariants, `docs/FINAL_VISUAL_FINISHING_PIPELINE.md`, `docs/GENERATED_SHORT_SCORES.md`, current source `docs/CURRENT_ANIME_SHORTS_STATE.md`, `docs/PLATFORM_CAPABILITIES.md` media queue, renderer, rendered artifact review, final local folder.
- Active exact `docs/short-production-runs/<run>.md`, approved P05 plan, actual media job identity/state, source/edit timing, desired image treatment and pre-render QA; all render and output artifacts involved. `docs/PLATFORM_NOTIFICATIONS.md` and `docs/TELEGRAM_ACTION_REQUEST_VISUAL_FORMAT.md` when notifying.
- Relevant source119 square vs portrait/1:1 and shot-grade decision doc when finishing that Short; `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md` for constrained laptop optimization; operations contract before control/deployment.

## In-phase execution
Queue ONE idempotent render, distinguish QUEUED/PROCESSING/PAUSED/FAILED/COMPLETE truthfully, don't duplicate a render when an artifact exists. Keep source dialogue/captions intact and audio measured. Compare agreed larger-square viewport, native1:1 and 3:4 control where appropriate, apply free local anime-aware enhancement experiments (not paid Topaz API) and selective scene-specific grading only after audio gate. Read actual output frames, cuts, audio, loudness, AV sync, artifact integrity, format/mobile legibility, editorial impact and retention pacing. Rerender only if a concrete defect warrants a bounded fix, not indefinite grade polishing. Maintain versioned candidate outputs. A new substantive script/timing defect returns to its originating P04/P05 phase and carries the underlying loop history.

## Exit
Actual complete MP4, QA score and evidence pass, no source/VO/caption/scene/crop/PTS/loudness failures, legal/safety constraints, approved metadata/output revision. Promote the exact verified hash/manifest to `generated/final/` by approved explicit operation **only after full output QA PASS**; revisioned trial outputs remain in generated/videos. A successful render job is NOT final QA approval. P07 may receive ONLY an actual final-reviewed user-accessible master and its precise file.
