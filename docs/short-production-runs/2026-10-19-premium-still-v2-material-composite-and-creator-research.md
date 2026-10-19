# Film01 V2: Native worker hybrid still POC and creator-tool research (2026-10-19)

## User mandate
Continue autonomously until blocker; compare user reference against actual V1 media-worker 1080x1920 PNG and deliver ONE original materially better local-worker V2 still **before any video**. V1 worker technical success/creative failure preserved in sibling owner ledger. Do not silently overwrite V1, sample ChatGPT image generation instead of worker, launch GPU, upload/publish, or claim likeness approval before real pixels reviewed.

## Evidence-based creator research
Public vendor docs reviewed Oct 19, 2026, do not attribute the user-supplied artwork/video to an unverified creator pipeline.
- Anthropic Opus 5.5 is a coding/agents/reasoning model, not marketed as native video synthesis: https://www.anthropic.com/claude/opus .
- Runway short-image-anchored video, character/location plates, and assembly advice: https://help.runwayml.com/hc/en-us/articles/26871350018835-How-to-create-longer-videos-and-films ; image references: https://help.runwayml.com/hc/en-us/articles/40042718905875-Creating-with-Gen-4-Image-References ; Gen-4.5 noted as current successor to older Gen-4 in https://help.runwayml.com/hc/en-us/articles/37327109429011-Creating-with-Gen-4-Video .
- Kling's current image-to-video reference + keyframe workflow: https://kling.ai/feature/image-to-video .
- LTX image-to-video with image/keyframes and on-prem/API positioning: https://ltx.io/model/capabilities/image-to-video-model .
- Sora discontinued as a product April 26 2026 per https://openai.com/index/sora/ .
**Supported inference:** A plausible high-quality creator stack is LLM for planning + generated consistent image/character plates + dedicated image-to-video motion model + NLE post-production. Not proven that the specific uploaded creator uses Opus or Kling/Runway/LTX. Do not pay for API inference in this POC.

## V2 native still design and fixed contract
- Preserve editable SVG V1 body/face/hoodie rig and composition but upgrade garment fold geometry, shadow layering and specular details; DO NOT embed the user's reference image or copyrighted third-party assets.
- Native vector-led two-pass: Node/resvg generates V2 SVG and an intermediate original 1080x1920 base PNG, then Python/Pillow/numpy local media worker makes the final deterministic 1080x1920 V2 PNG with fabric microtexture, material-aware lighting, actor/environment occlusion, selective bloom and color grade. Record raw base SHA + final SHA, and verify persisted actual bytes separately. NO video encoding.
- Exact versioned immutable output names all under `generated/images/`: `stickman-film01-premium-reference-still-v2.svg`, `stickman-film01-premium-reference-still-v2-base.png` and `stickman-film01-premium-reference-still-v2.png`.
- Fixed no-input sidecar POST `/api/v1/stickman/film01/premium-reference-still-v2/render`; media worker POST `/api/v1/media/stickman-film01/premium-reference-still-v2/render`, GET `/inspect` and GET `/preview`; control actions `media.stickman-film01.premium-reference-still-v2.render/inspect/preview`. No user-controlled path, URL, svg or script.
- Quality gate: inspect actual worker preview; large hero/reflection staging + careful eye identity; detailed cloth panels, soft convincing rim/glass/light, props, no text; target significantly closer to reference. "Technical pass" is never automatically "art approval." If still too flat, mark FAIL and pursue image-guided character-plate hybrid rather than endless SVG redraw.

## Checkpoint
V2 implementation in progress; no V2 render/deployment yet. Further evidence appended after actual guarded worker run.
