"""Regression tests for opt-in native-square AMV camera pans and visual montages."""

import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from app import main
from app.main import (
    CreativeScene,
    CreativeVisual,
    NarrationVideoBeat,
)


class AmvCinematicEditorTest(unittest.TestCase):

    @staticmethod
    def narrator_scene(*, beats=None):
        if beats is None:
            beats = [
                NarrationVideoBeat(
                    sourceStartTimeSeconds=12.0,
                    sourceEndTimeSeconds=13.5,
                    motion="PAN_RIGHT",
                    focusX=0.35,
                    focusEndX=0.50,
                ),
                NarrationVideoBeat(
                    sourceStartTimeSeconds=19.0,
                    sourceEndTimeSeconds=21.0,
                    motion="PUSH_IN",
                    focusX=0.55,
                    zoomScale=1.06,
                ),
            ]
        return CreativeScene(
            order=0,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10.0,
            sourceEndTimeSeconds=30.0,
            voiceoverText="One short original narrator bridge.",
            captionText="One short original narrator bridge.",
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="STATIC",
            ),
            narrationVideoBeats=beats,
        )

    def test_new_native_square_short_defaults_to_one_sdr_bold_grade(self):
        from app.main import CreativeRenderRequest
        request = CreativeRenderRequest(
            sourceUrl="episode.mp4",
            scenes=[CreativeScene(
                order=0, type="PLAY_SOURCE",
                sourceStartTimeSeconds=1, sourceEndTimeSeconds=2,
                visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
            )],
            outputName="square-new.mp4",
            renderProfile="NATIVE_SQUARE_1080_CAS018",
        )
        self.assertEqual("PREMIUM_SDR_BOLD", request.pictureGrade)
        self.assertIsNone(request.scenes[0].visual.pictureGrade)

    def test_old_explicit_scene_grade_stays_parseable_without_new_default(self):
        from app.main import CreativeRenderRequest
        request = CreativeRenderRequest(
            sourceUrl="local-media:///old-source.mkv",
            scenes=[CreativeScene(
                order=0, type="PLAY_SOURCE",
                sourceStartTimeSeconds=1, sourceEndTimeSeconds=2,
                visual=CreativeVisual(
                    type="VIDEO", framing="COVER_CROP",
                    pictureGrade="PREMIUM_SDR_RICH",
                ),
            )],
            outputName="archived-legacy.mp4",
            renderProfile="NATIVE_SQUARE_1080_CAS018",
            pictureGrade="NONE",
        )
        self.assertEqual("NONE", request.pictureGrade)
        self.assertEqual(
            "PREMIUM_SDR_RICH", request.scenes[0].visual.pictureGrade,
        )

    def test_new_square_bold_rejects_scene_color_grade_mixing(self):
        from app.main import CreativeRenderRequest
        request = CreativeRenderRequest(
            sourceUrl="episode.mp4",
            scenes=[CreativeScene(
                order=0, type="PLAY_SOURCE",
                sourceStartTimeSeconds=1, sourceEndTimeSeconds=3,
                visual=CreativeVisual(
                    type="VIDEO", framing="COVER_CROP",
                    pictureGrade="PREMIUM_SDR_VIVID",
                ),
            )],
            outputName="mixed-grade-rejected.mp4",
            videoFramingPolicy="SCENE",
            renderProfile="NATIVE_SQUARE_1080_CAS018",
        )
        with self.assertRaisesRegex(HTTPException, "whole-film SDR BOLD"):
            main.render_creative(request)

    def test_full_bleed_square_pan_is_smooth_and_no_blurred_background(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            motion="PAN_RIGHT",
            duration_seconds=2.5,
            picture_grade="PREMIUM_SDR_BOLD",
            focus_x=0.35,
            focus_end_x=0.50,
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        self.assertIn("crop=1080:1080", graph)
        self.assertIn("t/2.500000", graph)
        self.assertIn("3-2*", graph)
        self.assertIn("0.150000", graph)
        self.assertIn("setsar=1", graph)
        self.assertIn("eq=contrast=1.025:saturation=1.165", graph)
        self.assertNotIn("boxblur", graph)
        self.assertNotIn("overlay=", graph)

    def test_left_pan_moves_to_lower_subject_focus(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            motion="PAN_LEFT",
            duration_seconds=2.0,
            focus_x=0.72,
            focus_end_x=0.48,
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        self.assertIn("-0.240000", graph)
        self.assertIn("crop=1080:1080", graph)

    def test_wrong_pan_direction_is_rejected(self):
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1,
            sourceEndTimeSeconds=2,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP",
                motion="PAN_RIGHT", focusX=0.7, focusEndX=0.2,
            ),
        )
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_pan_missing_final_focus_is_rejected(self):
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1,
            sourceEndTimeSeconds=2,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP",
                motion="PAN_LEFT", focusX=0.55,
            ),
        )
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_excessively_fast_pan_travel_is_rejected(self):
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=1,
            sourceEndTimeSeconds=2,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP",
                motion="PAN_RIGHT", focusX=0.2, focusEndX=0.8,
            ),
        )
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_legacy_static_and_push_crop_remain_compatible(self):
        graph = main._vertical_video_filter(
            "COVER_CROP",
            motion="PUSH_IN", duration_seconds=3,
            zoom_scale=1.06, focus_x=0.50,
            render_profile="NATIVE_SQUARE_1080_CAS018",
        )
        self.assertIn("0.060000", graph)
        self.assertIn("crop=1080:1080", graph)
        self.assertNotIn("boxblur", graph)
        self.assertNotIn("PAN", graph)

    def test_multi_shot_montage_uses_only_creator_voice_not_original_dub(self):
        scene = self.narrator_scene()
        main.validate_creative_scene(scene)
        with patch.object(main, "run_command") as runner:
            main.render_narration_video_montage(
                Path("/tmp/episode.mkv"), scene,
                Path("/tmp/montage.mp4"), Path("/tmp/tts.wav"),
                Path("/tmp/creator.ass"), 3.5,
                "PREMIUM_SDR_BOLD",
                "NATIVE_SQUARE_1080_CAS018",
                "24000/1001",
            )
        cmd, name = runner.call_args.args
        self.assertEqual(name, "CREATE NARRATION SOURCE SHOT MONTAGE")
        self.assertEqual(cmd.count("-ss"), 2)
        self.assertEqual(cmd.count("-i"), 3)
        self.assertEqual(cmd.count("-map"), 2)
        video_map = cmd[cmd.index("-map") + 1]
        self.assertIn(video_map, ("[captioned]", "[finished]", "[montage]"))
        self.assertEqual("2:a:0", cmd[cmd.index("-map", cmd.index("-map") + 1) + 1])
        self.assertNotIn("0:a:0", cmd)
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("concat=n=2:v=1:a=0", graph)
        self.assertIn("[0:v]", graph)
        self.assertIn("[1:v]", graph)
        self.assertIn("crop=1080:1080", graph)
        self.assertIn("cas=strength=0.18", graph)
        self.assertIn("ass=filename=", graph)
        self.assertIn("eq=contrast=1.025:saturation=1.165", graph)
        self.assertNotIn("boxblur", graph)
        self.assertIn("tpad=stop_mode=clone", graph)
        self.assertIn("trim=duration=3.500000", graph)

    def test_original_dub_source_pan_starts_after_decoder_seek_preroll(self):
        scene = CreativeScene(
            order=0, type="PLAY_SOURCE",
            sourceStartTimeSeconds=10.0, sourceEndTimeSeconds=12.0,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", motion="PAN_RIGHT",
                focusX=0.35, focusEndX=0.50,
            ),
        )
        with patch.object(main, "run_command") as runner:
            main.render_play_source_scene(
                Path("source.mkv"), scene, Path("output.mp4"), Path("/tmp"),
                video_framing_policy="SCENE",
                render_profile="NATIVE_SQUARE_1080_CAS018",
                picture_grade="PREMIUM_SDR_BOLD",
            )
        cmd = runner.call_args.args[0]
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("(t-3.000000)/2.000000", graph)
        self.assertIn("crop=1080:1080", graph)
        self.assertIn("trim=start=3.000000:duration=2.000000", graph)
        self.assertEqual("0:a:0?", cmd[cmd.index("-af") - 1])

    def test_montage_rejects_voice_vs_visual_mismatch_before_ffmpeg(self):
        scene = self.narrator_scene()
        with patch.object(main, "run_command") as runner:
            with self.assertRaisesRegex(HTTPException, "Narration visual beats"):
                main.render_narration_video_montage(
                    Path("episode.mkv"), scene, Path("out.mp4"),
                    Path("tts.wav"), Path("caption.ass"), 8.0,
                    "PREMIUM_SDR_BOLD", "NATIVE_SQUARE_1080_CAS018", "24",
                )
        runner.assert_not_called()

    def test_montage_scene_envelope_is_not_generic_source_padded_or_shifted(self):
        scene = self.narrator_scene()
        following = CreativeScene(
            order=1, type="PLAY_SOURCE",
            sourceStartTimeSeconds=24.0, sourceEndTimeSeconds=27.0,
        )
        results = main.normalize_source_intervals([scene, following])
        self.assertEqual(10.0, results[0].sourceStartTimeSeconds)
        self.assertEqual(30.0, results[0].sourceEndTimeSeconds)
        # The unused remainder of the montage bounding envelope must NOT
        # suppress a later original actor clip at source t=24s.
        self.assertLess(results[1].sourceStartTimeSeconds, 25.0)

    def test_montage_rejects_unbounded_nonchronological_source_shots(self):
        scene = self.narrator_scene(beats=[
            NarrationVideoBeat(
                sourceStartTimeSeconds=20,
                sourceEndTimeSeconds=21,
            ),
            NarrationVideoBeat(
                sourceStartTimeSeconds=12,
                sourceEndTimeSeconds=13,
            ),
        ])
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_montage_rejects_duplicate_overlapping_source_footage(self):
        scene = self.narrator_scene(beats=[
            NarrationVideoBeat(sourceStartTimeSeconds=12.0, sourceEndTimeSeconds=14.0),
            NarrationVideoBeat(sourceStartTimeSeconds=13.5, sourceEndTimeSeconds=15.0),
        ])
        with self.assertRaisesRegex(HTTPException, "source-chronological"):
            main.validate_creative_scene(scene)

    def test_montage_rejects_more_than_350ms_tts_difference(self):
        scene = self.narrator_scene()
        with patch.object(main, "run_command") as runner:
            with self.assertRaisesRegex(HTTPException, "0.35s"):
                main.render_narration_video_montage(
                    Path("episode.mkv"), scene, Path("out.mp4"),
                    Path("voice.wav"), Path("caption.ass"),
                    3.9, "PREMIUM_SDR_BOLD",
                    "NATIVE_SQUARE_1080_CAS018", "24000/1001",
                )
        runner.assert_not_called()

    def test_montage_rejects_visual_outside_verified_scene_window(self):
        scene = self.narrator_scene(beats=[
            NarrationVideoBeat(
                sourceStartTimeSeconds=11,
                sourceEndTimeSeconds=12,
            ),
            NarrationVideoBeat(
                sourceStartTimeSeconds=29,
                sourceEndTimeSeconds=31,
            ),
        ])
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_montage_cannot_replace_an_original_actor_audio_scene(self):
        scene = self.narrator_scene()
        scene.type = "PLAY_SOURCE"
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_montage_rejects_static_picture_or_blurred_layout(self):
        scene = self.narrator_scene()
        scene.visual.framing = "SQUARE_CINEMA"
        with self.assertRaises(HTTPException):
            main.validate_creative_scene(scene)

    def test_full_bleed_square_reaction_preserves_original_actor_audio(self):
        from app.main import SourceVideoReactionInsert
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=4.0,
            sourceEndTimeSeconds=8.0,
            visual=CreativeVisual(
                type="VIDEO", framing="COVER_CROP", focusX=0.50,
            ),
        )
        insert = SourceVideoReactionInsert(
            sceneOrder=0,
            destinationStartTimeSeconds=5.0,
            destinationEndTimeSeconds=6.0,
            visualSourceStartTimeSeconds=1.0,
            framing="COVER_CROP",
            motion="PAN_LEFT",
            focusX=0.62,
            focusEndX=0.45,
        )
        self.assertAlmostEqual(
            1.0, main._validate_original_audio_reaction_insert(scene, insert),
        )
        with patch.object(main, "run_command") as runner:
            main.render_play_source_scene(
                Path("/tmp/episode.mkv"), scene,
                Path("/tmp/out.mp4"), Path("/tmp"),
                video_framing_policy="SCENE",
                render_profile="NATIVE_SQUARE_1080_CAS018",
                picture_grade="PREMIUM_SDR_BOLD",
                video_reaction_inserts=[insert],
            )
        cmd = runner.call_args.args[0]
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("crop=1080:1080", graph)
        self.assertIn("t/1.000000", graph)
        self.assertIn("reaction-composite", graph)
        self.assertNotIn("boxblur", graph)
        self.assertEqual("0:a:0?", cmd[cmd.index("-af") - 1])

    def test_reaction_requires_verified_focal_x_in_square(self):
        from app.main import SourceVideoReactionInsert
        scene = CreativeScene(
            order=0,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=4,
            sourceEndTimeSeconds=8,
        )
        insert = SourceVideoReactionInsert(
            sceneOrder=0,
            destinationStartTimeSeconds=5,
            destinationEndTimeSeconds=6,
            visualSourceStartTimeSeconds=2,
            framing="COVER_CROP",
        )
        with self.assertRaises(HTTPException):
            main._validate_original_audio_reaction_insert(scene, insert)

    def test_scene_with_no_visual_beats_remains_unaffected(self):
        scene = CreativeScene(
            order=0,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10,
            sourceEndTimeSeconds=15,
            voiceoverText="Creator voice.",
            captionText="Creator voice.",
            visual=CreativeVisual(type="VIDEO", framing="COVER_CROP"),
        )
        main.validate_creative_scene(scene)
        self.assertIsNone(scene.narrationVideoBeats)


if __name__ == "__main__":
    unittest.main()
