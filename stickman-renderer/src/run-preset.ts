// The first frame is deliberately a fixed experimental quality benchmark,
// not an arbitrary script-to-art API. These values will become scene-schema
// defaults after an actual still has passed the visual-quality gate.
export const RUN_PRESET = Object.freeze({
  id: 'RunZombieStill',
  width: 1080,
  height: 1920,
  actorCount: 4,
  style: 'WHITE_BACKGROUND_BLACK_INK',
  provenance: 'USER_APPROVED_REFERENCE_VECTOR_TRACE',
  poseRigComplete: false,
});
