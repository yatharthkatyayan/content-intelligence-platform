"""V3 phase 2: verified subject-aware motion, geometric mask and safe auto style.

All tests are deterministic. No inferred face identity, video speedup or
source-audio manipulation. Expected filters also smoke tested with real FFmpeg.
"""
import unittest
from pydantic import ValidationError

from app.amv_v3_editorial import (
    V3EditorialEvidence, V3VerifiedFocus, pick_safe_style,
)
from app.amv_v3_masks import feather_mask_graph, MASK_STYLES
from app.amv_v3_transitions import (
    V3ReactionTransition, reaction_layer_filter, validate_timing,
)


def evidence(
    beat="DIALOGUE_REACTION", direction="STILL", confidence=.96,
    focus=True, mask=False,
):
    common = dict(
        beat=beat,
        outgoingMotion=direction,
        incomingMotion=direction,
        confidence=confidence,
        comment="Reviewed exact original anime frames and reaction purpose",
        permitGeometricMask=mask,
    )
    if focus:
        common["outgoingFocus"] = V3VerifiedFocus(
            x=.46, y=.50, evidence="SOURCE_FRAME_VERIFIED",
        )
        common["incomingFocus"] = V3VerifiedFocus(
            x=.48, y=.52, evidence="SOURCE_FRAME_VERIFIED",
        )
    return V3EditorialEvidence(**common)


class MotionEditorialTests(unittest.TestCase):
    def test_auto_matches_verified_face_anchors(self):
        cue = V3ReactionTransition(
            style="AUTO", editorialEvidence=evidence(),
        )
        self.assertEqual(cue.style, "MATCH_MOTION")
        graph, _ = reaction_layer_filter(
            input_label="[source]", output_label="[reaction]",
            transition=cue, duration=.75, start=2.42,
            frame_rate="24000/1001", idx=0,
        )
        self.assertIn("iw*0.480000-540", graph)
        self.assertIn("ih*0.520000-540", graph)

    def test_verified_face_bridge_uses_one_frame_alpha_but_eased_camera(self):
        cue = V3ReactionTransition(
            style="AUTO", editorialEvidence=evidence(),
            entryFrames=6, exitFrames=6,
        )
        graph, _ = reaction_layer_filter(
            input_label="[r]", output_label="[out]",
            transition=cue, start=2.42, duration=.75,
            frame_rate="24000/1001", idx=0,
        )
        self.assertIn("fade=t=in:st=0:d=0.041708", graph)
        self.assertIn("fade=t=out:st=0.708292:d=0.041708", graph)
        self.assertIn("eval=frame", graph)

    def test_safe_fallback_when_confidence_or_direction_missing(self):
        self.assertEqual(
            pick_safe_style(evidence(confidence=.50)), "SOFT_DISSOLVE"
        )
        self.assertEqual(
            pick_safe_style(evidence(focus=False)), "ZOOM_BRIDGE"
        )
        self.assertEqual(
            pick_safe_style(evidence(beat="ACTION_IMPACT", direction="RIGHT")),
            "SLIDE_RIGHT",
        )
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="AUTO")

    def test_both_focus_points_required_not_fake_identity(self):
        with self.assertRaises(ValidationError):
            V3EditorialEvidence(
                beat="DIALOGUE_REACTION", confidence=.99,
                outgoingFocus=V3VerifiedFocus(x=.55, evidence="HUMAN_VERIFIED"),
                comment="Only one cropped frame verified from original source",
            )

    def test_geometric_reveal_requires_verified_story_evidence(self):
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="MASK_REVEAL_LEFT")
        with self.assertRaises(ValidationError):
            evidence(beat="DIALOGUE_REACTION", mask=True)
        cue = V3ReactionTransition(
            style="AUTO", editorialEvidence=evidence(
                beat="OBJECT_REVEAL", direction="LEFT", mask=True,
            )
        )
        self.assertEqual(cue.style, "MASK_REVEAL_LEFT")

    def test_wipe_has_actual_feather_alpha_and_animated_exit(self):
        for style in MASK_STYLES:
            graph, x = reaction_layer_filter(
                input_label="[source]", output_label="[v]",
                transition=V3ReactionTransition(
                    style=style,
                    editorialEvidence=evidence(
                        beat="OBJECT_REVEAL", mask=True,
                    ),
                ),
                start=1.0, duration=.9, frame_rate="24000/1001", idx=0,
            )
            self.assertIn("format=yuva444p,geq=", graph)
            self.assertIn("geq=r='r(X,Y)'", graph)
            self.assertIn("255*min(", graph)
            self.assertIn("T/", graph)
            self.assertIn("setpts=PTS-STARTPTS+(1.000000)/TB", graph)
            self.assertEqual(x, "0")
            if "DIAGONAL" in style:
                self.assertIn("0.2200*(Y-H/2)", graph)

    def test_directional_blur_is_only_at_moving_edge(self):
        cue = V3ReactionTransition(style="SLIDE_LEFT", edgeBlur=.8)
        graph, x = reaction_layer_filter(
            input_label="[shot]", output_label="[out]",
            transition=cue, start=1.0, duration=.9,
            frame_rate="24000/1001", idx=0,
        )
        self.assertIn("avgblur=sizeX=", graph)
        self.assertIn("sizeY=1:enable='lt(t,", graph)
        self.assertIn("[v3fx0-directional]", graph)
        self.assertIn("1080*", x)

    def test_mask_parameter_bounds(self):
        with self.assertRaisesRegex(ValueError, "softness"):
            feather_mask_graph(
                "[x]", local_duration=.9, entry_seconds=.2,
                exit_seconds=.2, style="MASK_REVEAL_LEFT",
                softness_px=400,
            )

    def test_cinematic_reaction_requires_a_real_visible_hold(self):
        transition = V3ReactionTransition(
            style="ZOOM_BRIDGE", entryFrames=8, exitFrames=8,
            minimumHoldSeconds=.6, holdZoomDrift=.018,
        )
        with self.assertRaisesRegex(ValueError, "clear facial reaction hold"):
            validate_timing(transition, .74, "24000/1001")
        entry, exit_ = validate_timing(transition, 1.39, "24000/1001")
        self.assertGreater(1.39 - entry - exit_, .7)

    def test_cinematic_reaction_video_keeps_gently_moving_during_hold(self):
        transition = V3ReactionTransition(
            style="ZOOM_BRIDGE", entryFrames=8, exitFrames=8,
            minimumHoldSeconds=.6, holdZoomDrift=.018,
        )
        graph, _ = reaction_layer_filter(
            input_label="[r]", output_label="[out]", transition=transition,
            start=2.42, duration=1.39,
            frame_rate="24000/1001", idx=0,
        )
        self.assertIn("+0.018000*", graph)
        self.assertIn("scale=w=", graph)
        self.assertIn("eval=frame", graph)

    def test_cinematic_geometric_reveal_animates_its_picture_as_well_as_mask(self):
        transition = V3ReactionTransition(
            style="MASK_DIAGONAL_LEFT", entryFrames=9, exitFrames=9,
            minimumHoldSeconds=.7, holdZoomDrift=.012,
            editorialEvidence=evidence(
                beat="OBJECT_REVEAL", mask=True, focus=False,
            ),
        )
        graph, _ = reaction_layer_filter(
            input_label="[r]", output_label="[out]", transition=transition,
            start=6.7, duration=1.65, frame_rate="24000/1001", idx=1,
        )
        self.assertIn("[v3fx1-mask-glide]", graph)
        self.assertIn("0.012000", graph)
        self.assertIn("format=yuva444p,geq=", graph)
        self.assertNotIn("fade=t=in", graph)


if __name__ == "__main__":
    unittest.main()
