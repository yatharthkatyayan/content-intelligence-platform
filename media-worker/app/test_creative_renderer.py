import sys
import unittest
from unittest.mock import patch
from pathlib import Path

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from fastapi import HTTPException  # noqa: E402

from app import main  # noqa: E402
from app.main import (  # noqa: E402
    CreativeRenderRequest,
    CreativeScene,
    CreativeVisual,
    _vertical_video_filter,
    initial_source_timestamp,
    normalize_source_intervals,
    resolve_video_framing,
    validate_creative_scene,
    aligned_source_dialogue_cues_for_scene,
    SourceDialogueWord,
)


class CreativeRendererTest(unittest.TestCase):

    def test_whisperx_words_are_grouped_with_exact_scene_relative_timing(self):
        words = [
            SourceDialogueWord(
                wordIndex=0, text="Nozarashi",
                startTimeSeconds=10.20, endTimeSeconds=10.80, confidence=0.99
            ),
            SourceDialogueWord(
                wordIndex=1, text="drink",
                startTimeSeconds=10.90, endTimeSeconds=11.20, confidence=0.98
            ),
            SourceDialogueWord(
                wordIndex=2, text="it",
                startTimeSeconds=11.25, endTimeSeconds=11.45, confidence=0.97
            ),
        ]

        cues = aligned_source_dialogue_cues_for_scene(words, 10.0, 12.0)

        self.assertEqual(1, len(cues))
        self.assertEqual("Nozarashi drink it", cues[0].text)
        self.assertAlmostEqual(0.20, cues[0].start_seconds, places=6)
        self.assertAlmostEqual(1.45, cues[0].end_seconds, places=6)

    def test_video_framing_defaults_to_non_destructive_fit_blur(self):
        request = CreativeRenderRequest(
            sourceUrl="https://www.youtube.com/watch?v=episode",
            scenes=[
                CreativeScene(
                    order=1,
                    type="PLAY_SOURCE",
                    sourceStartTimeSeconds=12.25,
                    sourceEndTimeSeconds=18.75,
                )
            ],
            outputName="anime-short.mp4",
        )

        self.assertEqual("FIT_BLUR", request.videoFramingPolicy)
        self.assertIn("boxblur", _vertical_video_filter("FIT_BLUR"))

    def test_scene_policy_allows_explicit_cover_crop_for_video(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="COVER_CROP",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(
            "COVER_CROP",
            resolve_video_framing(scene, "SCENE"),
        )
        self.assertNotIn("boxblur", _vertical_video_filter("COVER_CROP"))


    def test_scene_policy_supports_portrait_center_for_video(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="PORTRAIT_CENTER",
                motion="STATIC",
            ),
        )

        validate_creative_scene(scene)
        self.assertEqual(
            "PORTRAIT_CENTER",
            resolve_video_framing(scene, "SCENE"),
        )
        portrait_filter = _vertical_video_filter("PORTRAIT_CENTER")
        self.assertIn("crop='ih*3/4'", portrait_filter)
        self.assertIn("scale=1080:1440", portrait_filter)
        self.assertIn("boxblur", portrait_filter)

    def test_video_visual_rejects_image_motion(self):
        scene = CreativeScene(
            order=1,
            type="PLAY_SOURCE",
            sourceStartTimeSeconds=2.0,
            sourceEndTimeSeconds=5.0,
            visual=CreativeVisual(
                type="VIDEO",
                framing="FIT_BLUR",
                motion="PAN_LEFT",
            ),
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)

    def test_opening_narration_uses_first_planned_source_moment(self):
        scenes = [
            CreativeScene(
                order=1,
                type="NARRATION",
                voiceoverText="Ichigo is about to learn the truth.",
                captionText="Ichigo is about to learn the truth.",
            ),
            CreativeScene(
                order=2,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=534.0,
                sourceEndTimeSeconds=540.0,
            ),
        ]

        self.assertEqual(534.0, initial_source_timestamp(scenes))

    def test_source_intervals_receive_padding_and_trim_forward_overlap(self):
        scenes = normalize_source_intervals([
            CreativeScene(
                order=1,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=10.0,
                sourceEndTimeSeconds=14.0,
            ),
            CreativeScene(
                order=2,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=13.8,
                sourceEndTimeSeconds=18.0,
            ),
        ])

        self.assertEqual(9.8, scenes[0].sourceStartTimeSeconds)
        self.assertEqual(14.2, scenes[1].sourceStartTimeSeconds)

    def test_narration_over_source_is_moving_and_receives_overlap_normalization(self):
        scenes = normalize_source_intervals([
            CreativeScene(
                order=1,
                type="PLAY_SOURCE",
                sourceStartTimeSeconds=1343.0,
                sourceEndTimeSeconds=1370.0,
            ),
            CreativeScene(
                order=2,
                type="NARRATION_OVER_SOURCE",
                sourceStartTimeSeconds=1369.9,
                sourceEndTimeSeconds=1375.0,
                voiceoverText="The attack should have ended the fight.",
                captionText="The attack should have ended the fight.",
            ),
        ])

        self.assertEqual(1370.2, scenes[1].sourceStartTimeSeconds)
        validate_creative_scene(scenes[1])

    def test_narration_over_source_rejects_mismatched_caption(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1370.0,
            voiceoverText="The attack should have ended the fight.",
            captionText="Different caption.",
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)

    def test_narration_over_source_rejects_voiceover_longer_than_visual_window(self):
        import tempfile

        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1360.0,
            voiceoverText="The attack should have ended the fight.",
            captionText="The attack should have ended the fight.",
        )

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "generate_voiceover"), \
                patch.object(main, "get_audio_duration", return_value=6.0), \
                patch.object(main, "create_source_clip") as clip_mock:
            with self.assertRaises(HTTPException) as error:
                main.render_narration_over_source_scene(
                    Path(temp_dir) / "episode.mp4",
                    scene,
                    Path(temp_dir) / "out.mp4",
                    Path(temp_dir),
                    narration_playback_rate=1.5,
                )

        self.assertIn("never looped", error.exception.detail)
        clip_mock.assert_not_called()

    def test_narration_over_source_never_uses_stream_loop(self):
        import tempfile

        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=1355.0,
            sourceEndTimeSeconds=1362.0,
            voiceoverText="The attack should have ended the fight.",
            captionText="The attack should have ended the fight.",
        )

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(main, "generate_voiceover"), \
                patch.object(main, "get_audio_duration", return_value=4.0), \
                patch.object(main, "create_source_clip"), \
                patch.object(main, "add_caption"), \
                patch.object(main, "run_command") as run_mock:
            main.render_narration_over_source_scene(
                Path(temp_dir) / "episode.mp4",
                scene,
                Path(temp_dir) / "out.mp4",
                Path(temp_dir),
                narration_playback_rate=1.5,
            )

        commands = [call.args[0] for call in run_mock.call_args_list]
        flattened = [item for command in commands for item in command]
        self.assertNotIn("-stream_loop", flattened)

    def test_narration_over_source_rejects_non_positive_source_range(self):
        scene = CreativeScene(
            order=1,
            type="NARRATION_OVER_SOURCE",
            sourceStartTimeSeconds=10.0,
            sourceEndTimeSeconds=10.0,
            voiceoverText="Theory line.",
            captionText="Theory line.",
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)


    def test_narration_playback_rate_defaults_to_normal_speed(self):
        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="NARRATION",
                    voiceoverText="Aizen planned this long before anyone noticed.",
                    captionText="Aizen planned this long before anyone noticed.",
                )
            ],
            outputName="narration.mp4",
        )

        self.assertEqual(1.0, request.narrationPlaybackRate)

    def test_generate_voiceover_applies_requested_tempo(self):
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "voice.wav"

            def fake_synthesize(_text, raw_path):
                raw_path.write_bytes(b"raw-audio")
                return "test"

            def fake_run(command, _label):
                Path(command[-1]).write_bytes(b"sped-audio")

            with patch.object(main, "synthesize_speech", side_effect=fake_synthesize), \
                    patch.object(main, "run_command", side_effect=fake_run) as run_mock:
                main.generate_voiceover(
                    "This narration should be faster.",
                    output_path,
                    1.5,
                )

            self.assertTrue(output_path.exists())
            command = run_mock.call_args.args[0]
            self.assertIn("atempo=1.5000", command)

    def test_long_silent_freeze_is_rejected(self):
        scene = CreativeScene(
            order=1,
            type="FREEZE_FRAME",
            freezeTimeSeconds=24.0,
            durationSeconds=2.0,
        )

        with self.assertRaises(HTTPException):
            validate_creative_scene(scene)

    def test_render_creative_releases_tts_resources_when_render_fails(self):
        import tempfile

        request = CreativeRenderRequest(
            scenes=[
                CreativeScene(
                    order=1,
                    type="NARRATION",
                    voiceoverText="This render intentionally fails.",
                    captionText="This render intentionally fails.",
                    visual=CreativeVisual(
                        type="IMAGE",
                        source="images/test.png",
                        framing="COVER_CROP",
                        motion="STATIC",
                    ),
                )
            ],
            outputName="cleanup-failure.mp4",
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir) / "creative-test"
            work_dir.mkdir()

            with patch.object(main.tempfile, "mkdtemp", return_value=str(work_dir)), \
                    patch.object(
                        main,
                        "render_narration_scene",
                        side_effect=RuntimeError("intentional render failure"),
                    ), \
                    patch.object(main, "release_tts_resources") as release_mock:
                with self.assertRaisesRegex(RuntimeError, "intentional render failure"):
                    main.render_creative(request)

            release_mock.assert_called_once_with()
            self.assertFalse(work_dir.exists())


if __name__ == "__main__":
    unittest.main()
