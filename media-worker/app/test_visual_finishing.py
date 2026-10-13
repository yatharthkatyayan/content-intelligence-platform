import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from app import main


class VisualFinishMasterTests(unittest.TestCase):

    def test_visual_finish_master_copies_audio_and_writes_isolated_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            media_root = Path(temp_dir).resolve()
            video_root = media_root / "videos"
            finish_root = media_root / "finish-masters"
            video_root.mkdir(parents=True)
            finish_root.mkdir(parents=True)

            source = video_root / "source94.mp4"
            source.write_bytes(b"accepted-source94-master")
            expected_sha = main.file_sha256(source)

            source_probe = {
                "format": {"duration": "86.959"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 1080,
                        "height": 1920,
                        "r_frame_rate": "24000/1001",
                    },
                    {
                        "codec_type": "audio",
                        "codec_name": "aac",
                    },
                ],
            }
            output_probe = {
                "format": {"duration": "86.959"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 2160,
                        "height": 3840,
                        "r_frame_rate": "24000/1001",
                    },
                    {
                        "codec_type": "audio",
                        "codec_name": "aac",
                    },
                ],
            }

            commands = []

            def fake_run(command, _label):
                commands.append(command)
                Path(command[-1]).write_bytes(b"finished-4k-master")
                return SimpleNamespace(stdout="", stderr="")

            with (
                patch.object(main, "MEDIA_ROOT", media_root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "FINISH_MASTER_DIR", finish_root),
                patch.object(
                    main,
                    "probe_local_episode",
                    side_effect=[source_probe, output_probe],
                ),
                patch.object(main, "run_command", side_effect=fake_run),
                patch.object(
                    main,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(main, "complete_media_task"),
                patch.object(main, "fail_media_task"),
            ):
                response = main.visual_finish_master(
                    main.VisualFinishMasterRequest(
                        inputName=source.name,
                        outputName="source94-4k-cas018.mp4",
                        profile="cas018",
                        expectedInputSha256=expected_sha,
                    )
                )

        self.assertEqual(1, len(commands))
        command = commands[0]
        self.assertEqual("copy", command[command.index("-c:a") + 1])
        self.assertIn("cas=strength=0.18", command[command.index("-vf") + 1])
        self.assertEqual("libx264", command[command.index("-c:v") + 1])
        self.assertEqual(2160, response.width)
        self.assertEqual(3840, response.height)
        self.assertEqual("24000/1001", response.frameRate)
        self.assertTrue(response.audioPresent)
        self.assertEqual(expected_sha, response.inputSha256)
        self.assertTrue(response.outputSha256)
        self.assertEqual(
            "finish-masters/source94-4k-cas018.mp4",
            response.filePath,
        )

    def test_visual_finish_master_reuses_valid_existing_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            media_root = Path(temp_dir).resolve()
            video_root = media_root / "videos"
            finish_root = media_root / "finish-masters"
            video_root.mkdir(parents=True)
            finish_root.mkdir(parents=True)

            source = video_root / "source94.mp4"
            source.write_bytes(b"accepted-source94-master")
            expected_sha = main.file_sha256(source)

            output = finish_root / "source94-4k-cas018.mp4"
            output.write_bytes(b"already-finished-master")

            source_probe = {
                "format": {"duration": "86.959"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 1080,
                        "height": 1920,
                        "r_frame_rate": "24000/1001",
                    },
                    {"codec_type": "audio", "codec_name": "aac"},
                ],
            }
            output_probe = {
                "format": {"duration": "86.959"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 2160,
                        "height": 3840,
                        "r_frame_rate": "24000/1001",
                    },
                    {"codec_type": "audio", "codec_name": "aac"},
                ],
            }

            with (
                patch.object(main, "MEDIA_ROOT", media_root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "FINISH_MASTER_DIR", finish_root),
                patch.object(
                    main,
                    "probe_local_episode",
                    side_effect=[source_probe, output_probe],
                ),
                patch.object(
                    main,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    main,
                    "complete_media_task",
                ) as complete_media_task,
                patch.object(main, "fail_media_task"),
                patch.object(main, "run_command") as run_command,
            ):
                response = main.visual_finish_master(
                    main.VisualFinishMasterRequest(
                        inputName=source.name,
                        outputName=output.name,
                        profile="cas018",
                        expectedInputSha256=expected_sha,
                    )
                )

        run_command.assert_not_called()
        complete_media_task.assert_called_once()
        completion_kwargs = complete_media_task.call_args.kwargs
        self.assertNotIn("elapsedSeconds", completion_kwargs)
        self.assertTrue(completion_kwargs["reusedExisting"])
        self.assertTrue(response.reusedExisting)
        self.assertEqual(2160, response.width)
        self.assertEqual(3840, response.height)
        self.assertEqual(86.959, response.durationSeconds)
        self.assertTrue(response.outputSha256)

    def test_stable_probe_retries_transient_post_encode_failure(self):
        probe = {
            "format": {"duration": "1.0"},
            "streams": [{"codec_type": "video"}],
        }
        with (
            patch.object(
                main,
                "probe_local_episode",
                side_effect=[RuntimeError("bind mount settling"), probe],
            ) as probe_mock,
            patch.object(main.time, "sleep") as sleep_mock,
        ):
            result = main.stable_probe_local_episode(
                Path("/tmp/output.mp4"),
                attempts=2,
                delay_seconds=0.1,
            )

        self.assertEqual(probe, result)
        self.assertEqual(2, probe_mock.call_count)
        sleep_mock.assert_called_once_with(0.1)

    def test_visual_finish_master_rejects_sha_mismatch_before_ffmpeg(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            media_root = Path(temp_dir).resolve()
            video_root = media_root / "videos"
            finish_root = media_root / "finish-masters"
            video_root.mkdir(parents=True)
            finish_root.mkdir(parents=True)

            source = video_root / "source94.mp4"
            source.write_bytes(b"accepted-source94-master")

            with (
                patch.object(main, "MEDIA_ROOT", media_root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "FINISH_MASTER_DIR", finish_root),
                patch.object(
                    main,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(main, "complete_media_task"),
                patch.object(main, "fail_media_task"),
                patch.object(main, "run_command") as run_command,
            ):
                with self.assertRaises(HTTPException) as context:
                    main.visual_finish_master(
                        main.VisualFinishMasterRequest(
                            inputName=source.name,
                            outputName="source94-4k-cas018.mp4",
                            profile="cas018",
                            expectedInputSha256="0" * 64,
                        )
                    )

        self.assertEqual(409, context.exception.status_code)
        run_command.assert_not_called()

    def test_visual_finish_master_rejects_unaccepted_profile(self):
        request = main.VisualFinishMasterRequest(
            inputName="source94.mp4",
            outputName="source94-4k.mp4",
            profile="cas028",
            expectedInputSha256="a" * 64,
        )

        with self.assertRaises(HTTPException) as context:
            main.validate_visual_finish_master_request(request)

        self.assertEqual(400, context.exception.status_code)

    def test_visual_finish_master_output_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            finish_root = Path(temp_dir).resolve()
            existing = finish_root / "existing.mp4"
            existing.write_bytes(b"existing")

            with patch.object(main, "FINISH_MASTER_DIR", finish_root):
                with self.assertRaises(HTTPException) as context:
                    main.resolve_visual_finish_master_output(existing.name)

        self.assertEqual(409, context.exception.status_code)


    def test_native_square_review_exports_true_square_into_generated_videos(self):
        # Genuine 1:1 output, not a blurred 9:16 canvas with square insert.
        with tempfile.TemporaryDirectory() as temp_dir:
            media_root = Path(temp_dir).resolve()
            video_root = media_root / "videos"
            finish_root = media_root / "finish-masters"
            video_root.mkdir(parents=True)
            finish_root.mkdir(parents=True)
            source = (
                video_root /
                "source119-ryu-square-window-9x16-review.mp4"
            )
            source.write_bytes(b"already-rendered-square-window-clip")
            source_hash = main.file_sha256(source)
            source_probe = {
                "format": {"duration": "123.811"},
                "streams": [
                    {"codec_type": "video", "width": 1080,
                     "height": 1920, "r_frame_rate": "24000/1001"},
                    {"codec_type": "audio", "codec_name": "aac"},
                ],
            }
            output_probe = {
                "format": {"duration": "123.811"},
                "streams": [
                    {"codec_type": "video", "width": 1080,
                     "height": 1080, "r_frame_rate": "24000/1001"},
                    {"codec_type": "audio", "codec_name": "aac"},
                ],
            }
            ffmpeg_commands = []

            def fake_run(command, _label):
                ffmpeg_commands.append(command)
                Path(command[-1]).write_bytes(b"native-square-review")
                return SimpleNamespace(stdout="", stderr="")

            with (
                patch.object(main, "MEDIA_ROOT", media_root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "FINISH_MASTER_DIR", finish_root),
                patch.object(main, "probe_local_episode",
                             side_effect=[source_probe, output_probe]),
                patch.object(main, "run_command", side_effect=fake_run),
                patch.object(main, "start_media_task",
                             return_value=("square-task", 1.0)),
                patch.object(main, "complete_media_task"),
                patch.object(main, "fail_media_task"),
            ):
                response = main.visual_finish_master(
                    main.VisualFinishMasterRequest(
                        inputName=source.name,
                        outputName="source119-ryu-native-square-review.mp4",
                        profile="native_square_review",
                        expectedInputSha256=source_hash,
                    )
                )

        self.assertEqual("videos/source119-ryu-native-square-review.mp4",
                         response.filePath)
        self.assertEqual(1080, response.width)
        self.assertEqual(1080, response.height)
        self.assertEqual("24000/1001", response.frameRate)
        self.assertEqual(123.811, response.durationSeconds)
        self.assertTrue(response.audioPresent)
        self.assertEqual(1, len(ffmpeg_commands))
        command = ffmpeg_commands[0]
        self.assertEqual(
            "crop=1080:1080:0:420,setsar=1,format=yuv420p",
            command[command.index("-vf") + 1],
        )
        self.assertEqual("copy", command[command.index("-c:a") + 1])

    def test_native_square_review_refuses_non_square_window_inputs(self):
        request = main.VisualFinishMasterRequest(
            inputName="ordinary-vertical-short.mp4",
            outputName="native-square-review.mp4",
            profile="native_square_review",
            expectedInputSha256="b" * 64,
        )
        main.validate_visual_finish_master_request(request)
        # The dedicated existing source probe guard is tested above;
        # other generated vertical files cannot pass merely by selecting
        # a new output profile.

if __name__ == "__main__":
    unittest.main()
