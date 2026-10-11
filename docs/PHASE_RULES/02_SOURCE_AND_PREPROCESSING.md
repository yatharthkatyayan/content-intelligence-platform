# P02 — Source acquisition, episode preprocessing and cache

**SOP:** steps 9–10. **Owner:** source-readiness and one reusable original-audio/visual preprocessing pipeline per source fingerprint.

## Mandatory reading
- Root/global/this phase documents per `INDEX.md`.
- Entire `docs/NEXT_SHORT_CREATION_SOP.md` and `docs/ANIME_TRANSCRIPT_VERIFICATION_WORKFLOW.md`, current active Short run ledger and relevant `docs/CURRENT_ANIME_SHORTS_STATE.md` source portion.
- `docs/PLATFORM_CAPABILITIES.md` local-library, preprocessing, proxy, WhisperX, media/GPU and exact endpoint sections; source-specific supervisor/cache/proxy/manifest and code if any changes. `docs/LOCAL_HARDWARE_RESOURCE_PLAN.md` for laptop limits; `docs/GPU_CREATIVE_RENDER_BENCHMARK.md` only if GPU benchmark relevant.
- `OPERATIONS_AND_CONTROL_SAFETY.md` before runtime calls; `docs/GITHUB_ACTIONS_POLICY.md` before hosted CI changes.

## Single in-phase workflow
Inspect the existing job/cache first. Reuse exact fingerprinted current source and persisted completed windows, do not launch duplicate full-episode jobs. Complete one resumable *entire-episode* original English-dub `WHISPER_X` baseline and source/visual proxy using the working supervisor. Existing 14s/2s overlap is validated; 30s/6s is a future-specific target, not a universal coefficient. Do not perform routine word-by-word corrections inside the source-preparation phase. Actual omitted utterance detection/targeted recovery is **owned by P03**, once original baseline is complete.

## Exit
Confirmed source identity/audio-stream/language, complete durable reusable original episode ASR windows plus indexed raw transcript and unchanged clocks/fingerprints, decoded proxy/visual source reference, exact cache status recorded. A RUNNING queue status is NOT DONE; if job remains active record active state and do not duplicate. Once P02 accepted hand exactly one persistent source fingerprint to P03. Rebuilding the whole ASR per missing actor phrase is a violation; scoped repair remains within P03 and never resets P02.
