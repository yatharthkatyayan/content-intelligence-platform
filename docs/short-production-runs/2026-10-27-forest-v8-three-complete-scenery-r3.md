# Forest V8 R3 — complete three-plane artwork, Windows-rendered

Owner instruction: Use existing complete illustrated scenery, NOT separately regenerated clouds/sun or screenshot-visible fragments. Use only three independent fixed XY world cards: sky with sun/clouds already baked in, full mountain/hills layer, full meadow/path/treeline layer. Important foreground cutouts come later. Original full forest illustration is initial-camera reference, not the cutout source.

Verified Windows image library: see GitHub issues #7826, #7455 and #7506. Original sky filename: ChatGPT Image Oct 26, 2026, 04_53_27 PM.png (SHA256 240bc9d9653663705a46efe464788bb295df9fbb5e3a88775450fbae32644b1d). Mountain filename: ChatGPT Image Oct 26, 2026, 11_01_50 PM.png (SHA256 34596dffb4282b9905025b61a706b91da59e3bac3f5be3922cd0cdf4d147eb94). Meadow filename: ChatGPT Image Oct 26, 2026, 11_01_45 PM.png (SHA256 5c6ae7ee4229e588829b4f2a6d10966e0c6ade5a73139419930c61ee806445bc). Corresponding chat attachments have different byte/pixel hashes, so we specifically used verified Windows sources as requested, without claiming byte identity to the chat copies.

Implementation: media-worker/app/forest_v8_complete_three_plane.py projects each COMPLETE original cutout using the existing real perspective _composite_quad method on an upright camera-facing world XY quad, camera (0,0,0), no camera travel or animation. The sky is opaque, other two cutouts have their original transparent upper portions. Not one cutout per cloud. World width and height compensate chosen depth; all pose parameters recorded in immutable manifest.

R1 Windows render #7832, opening #7833, original comparison #7835, replay #7836: valid, but sky too low and meadow covered too much distant mountain.
R2 Windows render #7844, opening #7845, original comparison #7846, replay #7847: moved sky higher, mountains registered better, meadow lower. Right mountain card had an obvious cropped vertical boundary, so R2 is visually rejected.
R3 adjusted ONLY the mountain card horizontal width to prevent the right edge from entering the frame. Deployed SHA ea0355f2cb06015e62cb9b63bbdb4293d4262313 (#7850), actual Windows media-worker render #7851, rendered preview #7852 visually inspected, reproducible replay #7854 HTTP200 V8_COMPLETE_3_PLANE_REPLAY_VERIFIED. Owner artistic approval still pending.

Persisted initial image-space parameters: SKY: Z1000, screen offset(-16,-40), XY scale(1.10,1.20). MOUNTAINS: Z38, offset(-70,+35), scale(1.12,1.00). MEADOW: Z14, offset(0,+235), scale(1.00,1.00). Exact world X/Y/Z, width/height and all three pinned source SHA checks are in world-multiplane-manifest.json. No generated artwork, no source image modification.

Windows files: C:\contentplatform\contentplatform\generated\images\scene-packs\pastoral-forest\approach-b-v2\v8-complete-three-plane-r3\
Outputs: 00-sky-only.png, 01-sky-plus-mountains.png, 02-sky-mountains-meadow-opening.png, 03-original-vs-composite.png, world-multiplane-manifest.json. Final native opening SHA256 e99ede3c396d54cc2e2b19101ec1b31431658e8e3f142ebb002e66089613afa7.
Actual Windows preview sample: docs/short-production-runs/previews/forest-v8-r3-complete-three-scenery-windows.svg, not an assistant-side reconstruction.

Owner gate: show R3 opening and STOP for visual feedback. Don't proceed to trees, boy, rocks, camera flight or video unless asked. ArtisticApproved=false.

## Process correction after owner follow-up

Owner questioned why trivial placement of three existing PNGs led to repeated code changes and full Windows deployments. This criticism is correct: the original multiplane renderer and fixed-camera projection were already present, and V8 R1/R2/R3 should have been handled as scene data/pose updates followed by a worker still render. Repeatedly editing Python source, rerunning application tests, and redeploying for XY/width adjustments was unnecessary overhead. Future placement iterations MUST keep stable renderer code, read independently versioned scene manifests (per layer: asset id/path/hash, XYZ/depth, physical size, ordering) and rerender only the static frame with the Windows worker—NO rebuild/redeployment for mere pose changes. Preserve immutable source assets and owner approval gate.

Status reviewed again: R3 was already Windows rendered (#7851), its actual screenshot was inspected (#7852), and replay verified (#7854). Three-layer scenery composition is physically complete and ready for owner visual review, but artistic approval is not claimed. Do not start another deployment or regenerate images merely in response to a status question.
