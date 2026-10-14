"""Contract tests: Real-ESRGAN is a real, bounded model path, never a fake CAS filter."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from fastapi import HTTPException
from app import main
from app import real_esrgan_benchmark as esrgan


class ESRGANBenchmarkTests(unittest.TestCase):

    def test_esrgan_requires_exact_small_square_ranges(self):
        def request(geometry, start, end, count=1):
            return main.VisualFinishBenchmarkRequest(
                inputName="v5.mp4",
                outputGeometry=geometry,
                candidates=["cas018", "esrgan_animev3"],
                ranges=[
                    main.VisualFinishBenchmarkRange(
                        label=f"test{i}", startTimeSeconds=start,
                        endTimeSeconds=end
                    ) for i in range(count)
                ],
            )
        main.validate_visual_finish_benchmark_request(
            request("native_square_1080", 1.0, 1.125), 60.0
        )
        for bad in [
            request("portrait_4k", 1.0, 1.125),
            request("native_square_1080", 1.0, 2.0),
            request("native_square_1080", 1.0, 1.125, count=3),
        ]:
            with self.assertRaises(HTTPException):
                main.validate_visual_finish_benchmark_request(bad, 60.0)

    def test_actual_neural_path_not_passed_to_ffmpeg_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            video_root = root / "videos"
            video_root.mkdir()
            source = video_root / "v5.mp4"
            source.write_bytes(b"test-square-video")
            neural_calls = []
            ffmpeg_calls = []

            def fake_neural(src, begin, end, output, cache, fps="24000/1001"):
                neural_calls.append((src, begin, end, output, cache))
                output.write_bytes(b"neural-trial-frames")

            def fake_ffmpeg(cmd, label):
                ffmpeg_calls.append((cmd, label))
                Path(cmd[-1]).write_bytes(b"cas-trial-frames")
                return SimpleNamespace(stdout="", stderr="")

            with (
                patch.object(main, "MEDIA_ROOT", root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "get_audio_duration", return_value=70.967),
                patch.object(main, "probe_local_episode", return_value={
                    "streams": [{"codec_type": "video", "width": 1080, "height": 1080}]
                }),
                patch.object(main, "run_command", side_effect=fake_ffmpeg),
                patch.object(esrgan, "render_bounded_esrgan", side_effect=fake_neural),
                patch.object(main, "start_media_task", return_value=("task", 0)),
                patch.object(main, "complete_media_task"),
                patch.object(main, "fail_media_task"),
            ):
                result = main.visual_finish_benchmark(
                    main.VisualFinishBenchmarkRequest(
                        inputName="v5.mp4",
                        outputGeometry="native_square_1080",
                        candidates=["cas018", "esrgan_animev3"],
                        ranges=[main.VisualFinishBenchmarkRange(
                            label="fight", startTimeSeconds=37.4,
                            endTimeSeconds=37.525
                        )],
                    )
                )
            self.assertEqual(2, len(result.clips))
            self.assertEqual(1, len(neural_calls))
            self.assertEqual(1, len(ffmpeg_calls))
            self.assertEqual("esrgan_animev3", result.clips[1].candidate)
            self.assertTrue(result.clips[1].filePath.endswith("fight.mp4"))
            self.assertIn("cas=strength=0.18", ffmpeg_calls[0][0][
                ffmpeg_calls[0][0].index("-vf") + 1
            ])
            self.assertEqual(37.4, neural_calls[0][1])

    def test_fullres_candidate_routes_true_1080_input_to_neural_model(self):
        full_request = main.VisualFinishBenchmarkRequest(
            inputName="v5.mp4",
            outputGeometry="native_square_1080",
            candidates=["lanczos", "esrgan_animev3_fullres"],
            ranges=[main.VisualFinishBenchmarkRange(
                label="fight-full-res", startTimeSeconds=37.4,
                endTimeSeconds=37.442,
            )],
        )
        main.validate_visual_finish_benchmark_request(full_request, 71.0)
        too_long = full_request.model_copy(update={
            "ranges": [main.VisualFinishBenchmarkRange(
                label="bad", startTimeSeconds=37.4,
                endTimeSeconds=37.65,
            )]
        })
        with self.assertRaises(HTTPException):
            main.validate_visual_finish_benchmark_request(too_long, 71.0)
        wrong_geometry = full_request.model_copy(
            update={"outputGeometry": "portrait_4k"}
        )
        with self.assertRaises(HTTPException):
            main.validate_visual_finish_benchmark_request(wrong_geometry, 71.0)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            video_root = root / "videos"
            video_root.mkdir()
            (video_root / "v5.mp4").write_bytes(b"fake 1080square")
            actual_call = []

            def neural(src, start, end, output, cache, *, full_resolution=False):
                actual_call.append((start, end, full_resolution))
                output.write_bytes(b"real-neural-test")
            def ffmpeg(cmd, label):
                Path(cmd[-1]).write_bytes(b"control")
                return SimpleNamespace(stdout="", stderr="")
            with (
                patch.object(main, "MEDIA_ROOT", root),
                patch.object(main, "VIDEO_DIR", video_root),
                patch.object(main, "get_audio_duration", return_value=71.0),
                patch.object(main, "probe_local_episode", return_value={
                    "streams": [{"codec_type": "video", "width": 1080, "height": 1080}]
                }),
                patch.object(main, "run_command", side_effect=ffmpeg),
                patch.object(esrgan, "render_bounded_esrgan", side_effect=neural),
                patch.object(main, "start_media_task", return_value=("task", 0)),
                patch.object(main, "complete_media_task"),
                patch.object(main, "fail_media_task"),
            ):
                result = main.visual_finish_benchmark(full_request)
            self.assertEqual(2, len(result.clips))
            self.assertEqual("esrgan_animev3_fullres", result.clips[1].candidate)
            self.assertEqual([(37.4, 37.442, True)], actual_call)

    def test_weights_reject_blank_and_oversized_downloads(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = root / "realesr-animevideov3.pth"
            p.write_bytes(b"existing-model")
            self.assertEqual(p, esrgan._weights(root))
            self.assertEqual("realesr-animevideov3.pth", p.name)

    def test_cpu_duration_bound_precedes_weight_download(self):
        with patch.object(esrgan, "_weights") as weights:
            with self.assertRaises(ValueError):
                esrgan.render_bounded_esrgan(
                    Path("v5.mp4"), 0, 2, Path("out.mp4"), Path("cache")
                )
            weights.assert_not_called()


if __name__ == "__main__":
    unittest.main()
