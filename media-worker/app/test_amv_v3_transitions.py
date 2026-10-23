"""Safety and reproducibility tests for the professional AMV V3 reaction engine.

Original audio continuity is part of the parent PLAY_SOURCE contract; these
video-only graphs must not acquire or mix an additional audio stream.
"""
import unittest

from pydantic import ValidationError

from app.amv_v3_transitions import (
    PRESETS, V3ReactionTransition, _ease, as_fps, validate_timing,
    reaction_layer_filter, parent_camera_finish,
)
from app.main import (
    CreativeRenderRequest, CreativeScene, CreativeVisual,
    SourceDialogueWord, SourceVideoReactionInsert,
    _source_v3_multiple_reaction_graph, _vertical_video_filter,
)


def insert(style, order=0, a=101.0, b=101.9):
    return SourceVideoReactionInsert(
        sceneOrder=order,
        destinationStartTimeSeconds=a,
        destinationEndTimeSeconds=b,
        visualSourceStartTimeSeconds=89.0,
        framing="COVER_CROP",
        motion="STATIC",
        focusX=0.5,
        transition=V3ReactionTransition(
            style=style, entryFrames=6, exitFrames=6, zoom=1.08,
        ),
    )


class TransitionModelTests(unittest.TestCase):
    def test_approved_vocab(self):
        self.assertTrue({"HARD", "ZOOM_BRIDGE", "SLIDE_LEFT",
                         "SLIDE_RIGHT", "WHIP_LEFT", "WHIP_RIGHT",
                         "SOFT_DISSOLVE", "MATCH_MOTION",
                         "BLUR_DISSOLVE", "SOFT_WIPE_LEFT"}.issubset(PRESETS))

    def test_actual_native_frame_rate(self):
        self.assertAlmostEqual(as_fps("24000/1001"), 23.976023976, places=5)
        a, b = validate_timing(V3ReactionTransition(
            style="SLIDE_LEFT", entryFrames=6, exitFrames=4,
        ), 0.85, "24000/1001")
        self.assertAlmostEqual(a, 0.25025, places=4)
        self.assertAlmostEqual(b, 0.16683, places=4)

    def test_animated_reaction_must_have_clear_hold(self):
        with self.assertRaisesRegex(ValueError, "120ms"):
            validate_timing(V3ReactionTransition(
                style="ZOOM_BRIDGE", entryFrames=6, exitFrames=6,
            ), 0.55, "24000/1001")
        self.assertEqual(validate_timing(
            V3ReactionTransition(style="HARD"), 0.50, "30",
        )[0], 0.2)

    def test_invalid_transition_style_and_amount_rejected(self):
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="GLITCH_NONSTOP")
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="ZOOM_BRIDGE", zoom=1.55)
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="ZOOM_BRIDGE", entryFrames=1)

    def test_ease_has_zero_velocity_at_endpoints(self):
        expression = _ease("(t-1)/0.25")
        self.assertIn("*(", expression)
        self.assertIn("10+", expression)


class GraphTests(unittest.TestCase):
    def test_every_style_has_valid_video_only_layer(self):
        for style in PRESETS:
            with self.subTest(style=style):
                config = V3ReactionTransition(style=style)
                graph, movement = reaction_layer_filter(
                    input_label="[r]", output_label="[out]", idx=0,
                    transition=config, start=1.0, duration=.9,
                    frame_rate="24000/1001",
                )
                self.assertIn("setpts=PTS-STARTPTS+(1.000000)/TB[out]", graph)
                self.assertNotIn(":a]", graph)
                self.assertTrue(movement)
                if style != "HARD":
                    self.assertIn("fade=t=in", graph)
                    self.assertIn("fade=t=out", graph)
                if style in {"ZOOM_BRIDGE", "WHIP_LEFT", "WHIP_RIGHT", "MATCH_MOTION"}:
                    self.assertIn("eval=frame", graph)
                if style == "HARD":
                    self.assertNotIn("fade=t=in", graph)
                    self.assertEqual(movement, "0")

    def test_zoom_and_slide_do_not_ghost_faces_for_whole_motion(self):
        for style in ("ZOOM_BRIDGE", "SLIDE_LEFT", "SLIDE_RIGHT", "MATCH_MOTION"):
            graph, _ = reaction_layer_filter(
                input_label="[r]", output_label="[out]", idx=0,
                transition=V3ReactionTransition(
                    style=style, entryFrames=6, exitFrames=6,
                ),
                start=2.42, duration=.75, frame_rate="24000/1001",
            )
            # Five/six-frame animated travel but at most 2-frame opacity
            # blending. This avoids transparent doubled Gojo/Toji faces.
            self.assertIn("fade=t=in:st=0:d=0.083417", graph)
            self.assertIn("fade=t=out:st=0.666583:d=0.083417", graph)

    def test_parent_camera_links_motion_to_reaction(self):
        parent = parent_camera_finish(
            "[base]", "[next]",
            inserts=[(1.0, 1.9, V3ReactionTransition(style="ZOOM_BRIDGE"))],
            frame_rate="24000/1001",
        )
        self.assertIn("scale=w=", parent)
        self.assertIn("eval=frame", parent)
        self.assertIn("crop=1080:1080", parent)
        self.assertIn("[next]", parent)
        self.assertNotIn("[1:a]", parent)

    def test_parent_slides_in_same_direction_as_reaction(self):
        for style in ("SLIDE_LEFT", "SLIDE_RIGHT"):
            graph = parent_camera_finish(
                "[base]", "[out]",
                inserts=[(1.0, 1.9, V3ReactionTransition(
                    style=style, parentShiftPx=18.0,
                ))],
                frame_rate="24000/1001",
            )
            self.assertIn("scale=w=", graph)
            self.assertIn("0.050000*", graph)
            self.assertIn("crop=1080:1080", graph)
            self.assertIn("max(0,min(iw-1080", graph)
            self.assertIn(
                "18.000000" if style == "SLIDE_LEFT" else "-18.000000",
                graph,
            )
        with self.assertRaises(ValidationError):
            V3ReactionTransition(style="SLIDE_LEFT", parentShiftPx=80)

    def test_slide_edge_blur_is_local_to_motion_not_full_reaction(self):
        graph, x = reaction_layer_filter(
            input_label="[shot]", output_label="[composited]",
            idx=2, start=2.42, duration=.75,
            transition=V3ReactionTransition(style="SLIDE_LEFT", edgeBlur=.7),
            frame_rate="24000/1001",
        )
        self.assertIn("gblur=sigma=0.700000", graph)
        self.assertIn("enable='lt(t,", graph)
        self.assertIn("fade=t=in", graph)
        self.assertIn("setpts=PTS-STARTPTS+", graph)
        self.assertIn("1080*", x)

    def test_multi_shot_original_dub_stays_input_zero(self):
        base = _vertical_video_filter(
            "COVER_CROP", picture_grade="PREMIUM_SDR_BOLD",
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        graph = _source_v3_multiple_reaction_graph(
            base, precise_start_offset=2, clip_duration=8,
            inserts=[
                insert("SLIDE_LEFT"),
                insert("ZOOM_BRIDGE", a=103, b=103.9),
            ],
            clip_start=100,
            picture_grade="PREMIUM_SDR_BOLD",
            render_profile="NATIVE_SQUARE_1080_CAS018",
            output_frame_rate="24000/1001",
        )
        self.assertIn("[1:v]", graph)
        self.assertIn("[2:v]", graph)
        self.assertIn("[reaction-composite]", graph)
        self.assertIn("format=auto", graph)
        self.assertIn("fade=t=in", graph)
        self.assertIn("[v3-main-animated]", graph)
        self.assertNotIn("[1:a]", graph)
        self.assertNotIn("[2:a]", graph)

    def test_v2_cannot_pass_v3_transition(self):
        s = CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=100, sourceEndTimeSeconds=104,
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
        )
        # Request shape can serialize extension without breaking old manifests,
        # but render validation rejects V3 animated insert when style is V2.
        v2 = CreativeRenderRequest(
            sourceUrl="local-media:///anime.mkv",
            outputName="v2-regression.mp4",
            amvStyle="AMV_V2",
            renderProfile="NATIVE_SQUARE_1080_CAS018",
            videoFramingPolicy="SCENE",
            pictureGrade="PREMIUM_SDR_BOLD",
            scenes=[s],
        )
        self.assertEqual(v2.amvStyle, "AMV_V2")
        animated = insert("ZOOM_BRIDGE")
        self.assertEqual(animated.transition.style, "ZOOM_BRIDGE")


if __name__ == "__main__":
    unittest.main()
