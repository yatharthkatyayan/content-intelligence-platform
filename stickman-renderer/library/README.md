# Stickman reusable art library

**One library, many stories.** The same asset references should be usable in horror/zombie Shorts, comedy, explainers, tutorials and future 16:9 episodes. No per-scene reimplementation of the character.

- `manifest-v1.json` contains immutable (ID, exact semver) references with license/provenance, kind, readiness, style tokens and future rig plans.
- `schema-v1.mjs` checks ID/version, relative safe art paths, unique parts, rig joint DAG/pivots and the distinction between `reference_only` vs actually `approved` character.
- `scenes.mjs` defines normalized positions and format-specific viewport maps; scenes consume asset IDs and poses, not file paths.
- `registry.mjs` is the sole library loader, version resolver and export readiness gate.
- `examples/zombie-chase.scene.json` and `examples/missed-bus.scene.json` deliberately reuse the same exact neutral hero pack `character.neutral-stick-hero@0.1.0` and phone pack across different genres and 9:16/16:9. **These are draft plans, not approved render outputs.**

## Artist/engineer workflow

1. Add a source illustration inside `art/characters/{archetype}/{version}/layers` or `art/props/{prop}/{version}`.
2. Export independent SVG paths with stable viewBox, parent relationships, pivots and z-depth; preserve raw layered SVG for future edits.
3. Register an exact-semver pack in the manifest as `draft` until all approved parts exist and expressions/poses have been reviewed.
4. Only change to `approved` + `poseRigComplete:true` after the rig contract validates every required layer, pivot, non-cyclic parent graph, safe SVG path, core emotion and motion set. No composite art is allowed as all the layers.
5. Test the **same actor** in TWO very different scene plans and THREE output aspect ratios without modifying the character source. Run visual pose-sheet QA.
6. Use Remotion to animate actual joints on the high-quality art only after static pose-sheet approval. Fade/pan/zoom of a monolithic SVG never counts as valid character animation.

## Current truth

The current `art/run-approved.svg.zlib.b64` is a **high-quality traced composite reference**, NOT a ready multi-part actor. `reference.run-zombie-comic@1.0.0` is `reference_only`. The neutral hero, zombie, phone, fence, FX and running motion packs are `draft`, not falsely claimed reusable visuals yet. Library contracts, metadata and scene portability are implemented; hand-segmented actor art and quality validation remain the next step.

All artwork should be original or properly licensed; no arbitrary remote SVG URL, JavaScript or untrusted embed allowed inside approved packs.
