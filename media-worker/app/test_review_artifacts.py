import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from app import review_artifacts


class ReviewArtifactTests(unittest.TestCase):


    def test_audio_review_failure_categories(self):
        cases = [
            ("WhisperX subprocess exited without writing a result payload (childReturnCode=-9)", "ASR_CHILD_NO_RESULT", -9),
            ("WhisperX subprocess exceeded 7200 seconds and was terminated", "ASR_CHILD_TIMEOUT", None),
            ("WhisperX alignment returned no timed words", "ASR_NO_TIMED_WORDS", None),
            ("CUDA out of memory", "ASR_MEMORY_EXHAUSTED", None),
            ("File model.bin is incomplete", "ASR_MODEL_CACHE_READ_FAILURE", None),
        ]
        for message, category, code in cases:
            with self.subTest(category=category):
                result = review_artifacts._safe_audio_review_failure(RuntimeError(message))
                self.assertEqual(result.status_code, 503)
                self.assertEqual(result.detail["category"], category)
                self.assertEqual(result.detail["childReturnCode"], code)
                self.assertFalse(result.detail["audioReviewArtifactPersisted"])
                self.assertFalse(result.detail["retryRecommendedWithoutRepair"])
        original = HTTPException(status_code=422, detail="No audio")
        self.assertIs(review_artifacts._safe_audio_review_failure(original), original)

    def test_audio_review_failure_redacts_sensitive_information(self):
        error = review_artifacts._safe_audio_review_failure(
            RuntimeError("Problem at /app/generated/foo.wav https://example.com/path api_key=not-safe token=not-safe")
        )
        self.assertNotIn("/app/", error.detail["message"])
        self.assertNotIn("https://", error.detail["message"])
        self.assertNotIn("not-safe", error.detail["message"])
        self.assertLessEqual(len(error.detail["message"]), 300)

    def test_review_frames_request_allows_sixty_samples(self):
        request = review_artifacts.ReviewFramesRequest(
            artifactType="GENERATED_VIDEO",
            artifactId="final-short.mp4",
            startTimeSeconds=0.0,
            endTimeSeconds=90.0,
            maxSamples=60,
        )

        self.assertEqual(60, request.maxSamples)

        with self.assertRaises(ValidationError):
            review_artifacts.ReviewFramesRequest(
                artifactType="GENERATED_VIDEO",
                artifactId="final-short.mp4",
                startTimeSeconds=0.0,
                endTimeSeconds=90.0,
                maxSamples=61,
            )

    def test_review_thumbnail_width_is_optional_and_does_not_modify_full_frame(self):
        import base64
        import cv2
        import numpy as np

        frame = np.zeros((960, 540, 3), dtype=np.uint8)
        cv2.rectangle(frame, (40, 40), (500, 900), (30, 90, 220), -1)
        ok, original_bytes = cv2.imencode(".jpg", frame)
        self.assertTrue(ok)
        original = base64.b64encode(original_bytes.tobytes()).decode("ascii")
        self.assertEqual(
            original, review_artifacts._review_frame_thumbnail(original, None)
        )
        smaller = review_artifacts._review_frame_thumbnail(original, 320)
        preview = cv2.imdecode(
            np.frombuffer(base64.b64decode(smaller), dtype=np.uint8),
            cv2.IMREAD_COLOR,
        )
        self.assertEqual(320, preview.shape[1])
        self.assertEqual(569, preview.shape[0])
        self.assertLess(len(smaller), len(original))

        with self.assertRaises(ValidationError):
            review_artifacts.ReviewFramesRequest(
                artifactType="GENERATED_VIDEO",
                artifactId="final-short.mp4",
                startTimeSeconds=1, endTimeSeconds=2, maxWidth=721,
            )

    def test_full_short_audio_packet_qa_allows_53_seconds_but_not_long_episode(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO", artifactId="short.mp4",
            artifactFingerprint="test-sha", sizeBytes=500,
            durationSeconds=52.615, width=1080, height=1920,
            frameRate="24000/1001", audioPresent=True,
        )
        with (
            patch.object(review_artifacts, "resolve_review_artifact",
                         return_value=Path("/approved/short.mp4")),
            patch.object(review_artifacts, "_metadata_for", return_value=metadata),
            patch.object(review_artifacts, "run_command",
                         side_effect=RuntimeError("bounded-probe-reached")) as cmd,
        ):
            with self.assertRaisesRegex(RuntimeError, "bounded-probe-reached"):
                review_artifacts.review_audio_packet_timing(
                    review_artifacts.ReviewArtifactRef(
                        artifactType="GENERATED_VIDEO", artifactId="short.mp4",
                    )
                )
            cmd.assert_called_once()

    def test_analysis_proxy_resolution_is_confined_to_proxy_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-test-v1.mp4"
            proxy.write_bytes(b"proxy")

            with patch.object(
                review_artifacts,
                "ANALYSIS_PROXY_ROOT",
                root,
            ):
                resolved = review_artifacts.resolve_review_artifact(
                    "ANALYSIS_PROXY",
                    proxy.name,
                )

                self.assertEqual(proxy, resolved)

                with self.assertRaises(HTTPException):
                    review_artifacts.resolve_review_artifact(
                        "ANALYSIS_PROXY",
                        "../escape.mp4",
                    )

    def test_finish_benchmark_resolution_allows_nested_relative_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            clip = root / "run-1" / "cas018" / "hook.mp4"
            clip.parent.mkdir(parents=True)
            clip.write_bytes(b"benchmark")

            with patch.object(
                review_artifacts,
                "FINISH_BENCHMARK_ROOT",
                root,
            ):
                resolved = review_artifacts.resolve_review_artifact(
                    "FINISH_BENCHMARK",
                    "run-1/cas018/hook.mp4",
                )
                self.assertEqual(clip, resolved)

                with self.assertRaises(HTTPException):
                    review_artifacts.resolve_review_artifact(
                        "FINISH_BENCHMARK",
                        "../escape.mp4",
                    )

    def test_finish_master_resolution_is_confined_to_finish_master_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            master = root / "source94-4k-cas018.mp4"
            master.write_bytes(b"master")

            with patch.object(
                review_artifacts,
                "FINISH_MASTER_ROOT",
                root,
            ):
                resolved = review_artifacts.resolve_review_artifact(
                    "FINISH_MASTER",
                    master.name,
                )
                self.assertEqual(master, resolved)

                with self.assertRaises(HTTPException):
                    review_artifacts.resolve_review_artifact(
                        "FINISH_MASTER",
                        "../escape.mp4",
                    )

    def test_analysis_proxy_rejects_non_proxy_file_name(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            file_path = root / "random.mp4"
            file_path.write_bytes(b"video")

            with patch.object(
                review_artifacts,
                "ANALYSIS_PROXY_ROOT",
                root,
            ):
                with self.assertRaises(HTTPException) as context:
                    review_artifacts.resolve_review_artifact(
                        "ANALYSIS_PROXY",
                        file_path.name,
                    )

        self.assertEqual(400, context.exception.status_code)

    def test_list_review_artifacts_returns_proxy_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "123.456"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24000/1001",
                    },
                    {
                        "codec_type": "audio",
                    },
                ],
            }

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
            ):
                response = review_artifacts.list_review_artifacts(
                    review_artifacts.ReviewArtifactListRequest(
                        artifactType="ANALYSIS_PROXY",
                    )
                )

        self.assertEqual(1, len(response.artifacts))
        artifact = response.artifacts[0]
        self.assertEqual(proxy.name, artifact.artifactId)
        self.assertEqual(123.456, artifact.durationSeconds)
        self.assertEqual(854, artifact.width)
        self.assertEqual(480, artifact.height)
        self.assertEqual("24000/1001", artifact.frameRate)
        self.assertTrue(artifact.audioPresent)
        self.assertTrue(artifact.artifactFingerprint)

    def test_metadata_exposes_nonzero_video_and_audio_pts_offsets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            video = root / "isolated.mp4"
            video.write_bytes(b"not-a-real-file")
            probe = {
                "format": {"duration": "4.621"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 1080,
                        "height": 1920,
                        "r_frame_rate": "24000/1001",
                        "start_time": "0.441",
                        "duration": "4.180",
                    },
                    {
                        "codec_type": "audio",
                        "start_time": "0.441",
                        "duration": "4.180",
                    },
                ],
            }
            with (
                patch.object(review_artifacts, "GENERATED_VIDEO_ROOT", root),
                patch.object(review_artifacts, "probe_local_episode", return_value=probe),
            ):
                result = review_artifacts._metadata_for(
                    "GENERATED_VIDEO", video.name, include_full_sha256=True
                )
        self.assertEqual(4.621, result.durationSeconds)
        self.assertEqual(hashlib.sha256(b"not-a-real-file").hexdigest(), result.fullSha256)
        self.assertAlmostEqual(0.441, result.videoStreamStartSeconds)
        self.assertAlmostEqual(4.180, result.videoStreamDurationSeconds)
        self.assertAlmostEqual(0.441, result.audioStreamStartSeconds)
        self.assertAlmostEqual(4.180, result.audioStreamDurationSeconds)

    def test_audio_packet_timing_reports_decoded_samples_without_modifying_media(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO",
            artifactId="scene.mp4",
            artifactFingerprint="sha-proof",
            sizeBytes=100,
            durationSeconds=4.234,
            width=1080,
            height=1920,
            frameRate="24000/1001",
            audioPresent=True,
        )
        packets = {
            "streams": [{"codec_name": "aac", "sample_rate": "48000"}],
            "packets": [
                {"pts_time": "-0.021333", "duration_time": "0.021333",
                 "side_data_list": [{"side_data_type": "Skip Samples",
                                     "skip_samples": 1024, "discard_padding": 0}]},
                {"pts_time": "4.224", "duration_time": "0.021333",
                 "side_data_list": [{"side_data_type": "Skip Samples",
                                     "skip_samples": 0, "discard_padding": 512}]},
            ],
        }
        frames = {"frames": [
            {"best_effort_timestamp_time": "0.0", "nb_samples": 1024},
            {"best_effort_timestamp_time": "0.021333", "nb_samples": 480},
        ]}
        with (
            patch.object(review_artifacts, "resolve_review_artifact",
                         return_value=Path("/approved/scene.mp4")),
            patch.object(review_artifacts, "_metadata_for", return_value=metadata),
            patch.object(review_artifacts, "run_command",
                         side_effect=[
                             SimpleNamespace(stdout=__import__("json").dumps(packets)),
                             SimpleNamespace(stdout=__import__("json").dumps(frames)),
                             SimpleNamespace(stderr="[Parsed_volumedetect_0] mean_volume: -41.2 dB"),
                             SimpleNamespace(stderr="[Parsed_volumedetect_0] mean_volume: -17.0 dB"),
                         ]) as runner,
        ):
            result = review_artifacts.review_audio_packet_timing(
                review_artifacts.ReviewArtifactRef(
                    artifactType="GENERATED_VIDEO", artifactId="scene.mp4",
                )
            )
        self.assertEqual(4, runner.call_count)
        self.assertAlmostEqual(-41.2, result.tailWindowMeanDb)
        self.assertAlmostEqual(-17.0, result.precedingWindowMeanDb)
        self.assertEqual(False, result.tailWindowSilent)
        self.assertEqual(1, result.positiveGapCount)
        self.assertEqual(0, result.negativeOverlapCount)
        self.assertAlmostEqual(4.224, result.totalPositiveGapSeconds, places=6)
        self.assertEqual(1, result.topPacketGaps[0].packetIndex)
        self.assertEqual("aac", result.codecName)
        self.assertEqual(48000, result.sampleRate)
        self.assertEqual(1024, result.encoderSkipSamples)
        self.assertEqual(512, result.encoderDiscardPaddingSamples)
        self.assertEqual(1504, result.decodedSampleCount)
        self.assertAlmostEqual(1504 / 48000, result.decodedSampleDurationSeconds)
        self.assertAlmostEqual(4.245333, result.lastPacketEndSeconds, places=5)

    def test_audio_packet_gap_detection_reports_splice_and_overlap(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO", artifactId="gap.mp4",
            artifactFingerprint="sha", sizeBytes=10, durationSeconds=5.0,
            width=1080, height=1920, frameRate="24000/1001",
            audioPresent=True,
        )
        packets = {
            "streams": [{"codec_name": "aac", "sample_rate": "48000"}],
            "packets": [
                {"pts_time": "0.000", "duration_time": "0.021333"},
                {"pts_time": "0.021333", "duration_time": "0.021333"},
                {"pts_time": "0.120", "duration_time": "0.021333"},
                {"pts_time": "0.135", "duration_time": "0.021333"},
            ],
        }
        frames = {"frames": [
            {"pts_time": "0.0", "nb_samples": 1024},
            {"pts_time": "0.021333", "nb_samples": 1024},
        ]}
        value = review_artifacts._summarize_audio_packet_timing(
            metadata, packets, frames,
        )
        self.assertEqual(1, value.positiveGapCount)
        self.assertEqual(1, value.negativeOverlapCount)
        self.assertAlmostEqual(0.077334, value.totalPositiveGapSeconds, places=5)
        self.assertAlmostEqual(0.006333, value.totalNegativeOverlapSeconds, places=5)
        self.assertEqual(2, value.topPacketGaps[0].packetIndex)
        self.assertAlmostEqual(0.077334, value.topPacketGaps[0].gapSeconds, places=5)

    def test_aac_packet_duration_outliers_localize_abnormal_metadata(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO", artifactId="aac.mp4",
            artifactFingerprint="known", sizeBytes=10, durationSeconds=1.0,
            width=1080, height=1920, frameRate="24000/1001",
            audioPresent=True,
        )
        packet_probe = {
            "streams": [{"codec_name": "aac", "sample_rate": "48000"}],
            "packets": [
                {"pts_time": "0.000000", "duration_time": "0.021333"},
                {"pts_time": "0.021333", "duration_time": "0.053333"},
                {"pts_time": "0.074666", "duration_time": "0.021334"},
            ],
        }
        frames_probe = {"frames": [
            {"best_effort_timestamp_time": "0.000000", "nb_samples": 1024},
            {"best_effort_timestamp_time": "0.021333", "nb_samples": 1024},
            {"best_effort_timestamp_time": "0.074666", "nb_samples": 1024},
        ]}
        value = review_artifacts._summarize_audio_packet_timing(
            metadata, packet_probe, frames_probe
        )
        self.assertAlmostEqual(1024 / 48000, value.expectedAacPacketDurationSeconds)
        self.assertEqual(1, value.durationOutlierCount)
        self.assertAlmostEqual(0.032, value.durationOutlierTotalExcessSeconds, places=5)
        self.assertEqual(1, value.topDurationOutliers[0].packetIndex)
        self.assertAlmostEqual(0.053333, value.topDurationOutliers[0].packetDurationSeconds)
        self.assertEqual(1024, value.topDurationOutliers[0].decodedFrameSamples)
        self.assertEqual(0, value.positiveGapCount)
        self.assertEqual(0, value.negativeOverlapCount)
        self.assertEqual(3 * 1024, value.decodedSampleCount)

    def test_normal_aac_packet_durations_have_no_outliers(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO", artifactId="regular.mp4",
            artifactFingerprint="known", sizeBytes=10, durationSeconds=1,
            width=1080, height=1920, frameRate="24000/1001", audioPresent=True,
        )
        result = review_artifacts._summarize_audio_packet_timing(
            metadata,
            {"streams": [{"codec_name": "aac", "sample_rate": "48000"}],
             "packets": [
                 {"pts_time": "0", "duration_time": "0.021333"},
                 {"pts_time": "0.021333", "duration_time": "0.021334"},
             ]},
            {"frames": [{"nb_samples": 1024}, {"nb_samples": 1024}]},
        )
        self.assertEqual(0, result.durationOutlierCount)
        self.assertEqual([], result.topDurationOutliers)

    def test_audio_tail_energy_parse_rejects_missing_and_recognizes_silence(self):
        with patch.object(
            review_artifacts, "run_command",
            return_value=SimpleNamespace(
                stderr="[Parsed_volumedetect_0] mean_volume: -inf dB"
            ),
        ):
            value, is_silent = review_artifacts._read_tail_mean_volume_db(
                Path("/approved/gap.mp4"), 4.7, 0.2,
            )
        self.assertIsNone(value)
        self.assertTrue(is_silent)
        with patch.object(
            review_artifacts, "run_command",
            return_value=SimpleNamespace(stderr="FFmpeg filter did not run"),
        ):
            with self.assertRaises(HTTPException):
                review_artifacts._read_tail_mean_volume_db(
                    Path("/approved/gap.mp4"), 4.7, 0.2,
                )

    def test_audio_packet_timing_rejects_unapproved_and_long_artifacts(self):
        with self.assertRaises(HTTPException):
            review_artifacts.review_audio_packet_timing(
                review_artifacts.ReviewArtifactRef(
                    artifactType="ANALYSIS_PROXY", artifactId="anime-analysis-test.mp4"
                )
            )
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO", artifactId="long.mp4",
            artifactFingerprint="fp", sizeBytes=100, durationSeconds=180.1,
            width=1080, height=1920, frameRate="24000/1001",
            audioPresent=True,
        )
        with (
            patch.object(review_artifacts, "resolve_review_artifact",
                         return_value=Path("/approved/long.mp4")),
            patch.object(review_artifacts, "_metadata_for", return_value=metadata),
            patch.object(review_artifacts, "run_command") as runner,
        ):
            with self.assertRaises(HTTPException):
                review_artifacts.review_audio_packet_timing(
                    review_artifacts.ReviewArtifactRef(
                        artifactType="GENERATED_VIDEO", artifactId="long.mp4",
                    )
                )
            runner.assert_not_called()

    def test_review_loudness_returns_ffmpeg_input_metrics(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO",
            artifactId="final-short.mp4",
            artifactFingerprint="abc123",
            sizeBytes=1234,
            durationSeconds=87.0,
            width=1080,
            height=1920,
            frameRate="24000/1001",
            audioPresent=True,
        )
        stderr = """
[Parsed_loudnorm_0 @ 000000] {
    "input_i" : "-14.10",
    "input_tp" : "-1.32",
    "input_lra" : "3.40",
    "input_thresh" : "-24.01",
    "output_i" : "-14.00"
}
"""

        with (
            patch.object(
                review_artifacts,
                "resolve_review_artifact",
                return_value=Path("/tmp/final-short.mp4"),
            ),
            patch.object(
                review_artifacts,
                "_metadata_for",
                return_value=metadata,
            ),
            patch.object(
                review_artifacts,
                "run_command",
                return_value=SimpleNamespace(stdout="", stderr=stderr),
            ) as run_mock,
            patch.object(
                review_artifacts,
                "start_media_task",
                return_value=("task-1", 1.0),
            ),
            patch.object(review_artifacts, "complete_media_task"),
        ):
            response = review_artifacts.review_artifact_loudness(
                review_artifacts.ReviewArtifactRef(
                    artifactType="GENERATED_VIDEO",
                    artifactId="final-short.mp4",
                )
            )

        self.assertEqual(-14.10, response.integratedLufs)
        self.assertEqual(-1.32, response.truePeakDbtp)
        self.assertEqual(3.40, response.loudnessRangeLu)
        self.assertEqual(-24.01, response.thresholdLufs)
        command = run_mock.call_args.args[0]
        self.assertIn(
            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            command,
        )

    def test_review_loudness_rejects_artifact_without_audio(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO",
            artifactId="silent.mp4",
            artifactFingerprint="abc123",
            sizeBytes=1234,
            durationSeconds=10.0,
            width=1080,
            height=1920,
            frameRate="24/1",
            audioPresent=False,
        )

        with (
            patch.object(
                review_artifacts,
                "resolve_review_artifact",
                return_value=Path("/tmp/silent.mp4"),
            ),
            patch.object(
                review_artifacts,
                "_metadata_for",
                return_value=metadata,
            ),
            patch.object(
                review_artifacts,
                "start_media_task",
                return_value=("task-1", 1.0),
            ),
            patch.object(review_artifacts, "fail_media_task"),
        ):
            with self.assertRaises(HTTPException) as context:
                review_artifacts.review_artifact_loudness(
                    review_artifacts.ReviewArtifactRef(
                        artifactType="GENERATED_VIDEO",
                        artifactId="silent.mp4",
                    )
                )

        self.assertEqual(422, context.exception.status_code)

    def test_review_mastering_preview_uses_two_pass_remaster_and_returns_metrics(self):
        metadata = review_artifacts.ReviewArtifactMetadata(
            artifactType="GENERATED_VIDEO",
            artifactId="final-short.mp4",
            artifactFingerprint="abc123",
            sizeBytes=1234,
            durationSeconds=87.0,
            width=1080,
            height=1920,
            frameRate="24000/1001",
            audioPresent=True,
        )
        input_metrics = {
            "input_i": -16.28,
            "input_tp": -1.17,
            "input_lra": 6.90,
            "input_thresh": -26.91,
            "target_offset": -0.02,
        }
        output_metrics = {
            "input_i": -14.03,
            "input_tp": -1.42,
            "input_lra": 5.80,
            "input_thresh": -24.60,
            "target_offset": 0.01,
        }

        with (
            patch.object(
                review_artifacts,
                "resolve_review_artifact",
                return_value=Path("/tmp/final-short.mp4"),
            ),
            patch.object(
                review_artifacts,
                "_metadata_for",
                return_value=metadata,
            ),
            patch.object(
                review_artifacts,
                "remaster_video_audio_two_pass",
                return_value=(input_metrics, output_metrics),
            ) as remaster_mock,
            patch.object(
                review_artifacts.tempfile,
                "mkdtemp",
                return_value="/tmp/review-mastering-test",
            ),
            patch.object(
                review_artifacts,
                "start_media_task",
                return_value=("task-1", 1.0),
            ),
            patch.object(review_artifacts, "complete_media_task"),
            patch.object(review_artifacts.shutil, "rmtree"),
        ):
            response = review_artifacts.review_artifact_mastering_preview(
                review_artifacts.ReviewArtifactRef(
                    artifactType="GENERATED_VIDEO",
                    artifactId="final-short.mp4",
                )
            )

        remaster_mock.assert_called_once()
        self.assertEqual(-16.28, response.inputIntegratedLufs)
        self.assertEqual(-1.17, response.inputTruePeakDbtp)
        self.assertEqual(-14.03, response.outputIntegratedLufs)
        self.assertEqual(-1.42, response.outputTruePeakDbtp)

    def test_review_mastering_preview_rejects_analysis_proxy(self):
        with (
            patch.object(
                review_artifacts,
                "start_media_task",
                return_value=("task-1", 1.0),
            ),
            patch.object(review_artifacts, "fail_media_task"),
        ):
            with self.assertRaises(HTTPException) as context:
                review_artifacts.review_artifact_mastering_preview(
                    review_artifacts.ReviewArtifactRef(
                        artifactType="ANALYSIS_PROXY",
                        artifactId="anime-analysis-test.mp4",
                    )
                )

        self.assertEqual(400, context.exception.status_code)

    def test_review_frames_include_artifact_identity_and_exact_timestamps(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "100.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    }
                ],
            }
            sample = SimpleNamespace(
                shot_start_time_seconds=10.0,
                shot_end_time_seconds=12.0,
                sample_time_seconds=11.0,
                mime_type="image/jpeg",
                base64_data="aW1hZ2U=",
            )

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "sample_visual_context",
                    return_value=[sample],
                ),
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    review_artifacts,
                    "complete_media_task",
                ),
            ):
                response = review_artifacts.review_artifact_frames(
                    review_artifacts.ReviewFramesRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        startTimeSeconds=10.0,
                        endTimeSeconds=12.0,
                        maxSamples=4,
                    )
                )

        self.assertEqual(proxy.name, response.artifactId)
        self.assertTrue(response.artifactFingerprint)
        self.assertEqual(1, len(response.samples))
        self.assertEqual(
            response.artifactFingerprint,
            response.samples[0].artifactFingerprint,
        )
        self.assertEqual(
            11.0,
            response.samples[0].sampleTimeSeconds,
        )

    def test_review_frames_reject_range_beyond_duration(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "20.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    }
                ],
            }

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    review_artifacts,
                    "fail_media_task",
                ),
            ):
                with self.assertRaises(HTTPException) as context:
                    review_artifacts.review_artifact_frames(
                        review_artifacts.ReviewFramesRequest(
                            artifactType="ANALYSIS_PROXY",
                            artifactId=proxy.name,
                            startTimeSeconds=19.0,
                            endTimeSeconds=21.0,
                        )
                    )

        self.assertEqual(400, context.exception.status_code)

    def test_review_audio_transcript_uses_analysis_proxy_audio(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "100.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    },
                    {
                        "codec_type": "audio",
                    },
                ],
            }
            transcript = SimpleNamespace(
                language="en",
                model="large-v3",
                text="Star Plasma Vessel",
                words=[
                    SimpleNamespace(
                        word_index=0,
                        text="Star",
                        start_time_seconds=0.25,
                        end_time_seconds=0.55,
                        confidence=0.99,
                    ),
                    SimpleNamespace(
                        word_index=1,
                        text="Plasma",
                        start_time_seconds=0.56,
                        end_time_seconds=0.9,
                        confidence=0.98,
                    ),
                ],
            )

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "run_command",
                ) as run_command,
                patch.object(
                    review_artifacts,
                    "transcribe_aligned",
                    return_value=transcript,
                ) as transcribe,
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    review_artifacts,
                    "complete_media_task",
                ),
            ):
                response = review_artifacts.review_artifact_audio_transcript(
                    review_artifacts.ReviewAudioTranscriptRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        startTimeSeconds=10.0,
                        endTimeSeconds=20.0,
                        verificationModel="large-v3",
                    )
                )

        run_command.assert_called_once()
        transcribe.assert_called_once()
        self.assertEqual("large-v3", response.model)
        self.assertEqual("Star Plasma Vessel", response.text)
        self.assertEqual(10.25, response.words[0].startTimeSeconds)
        self.assertEqual(10.55, response.words[0].endTimeSeconds)

    def test_review_audio_returns_bounded_proxy_clip_with_fingerprint(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "100.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    },
                    {"codec_type": "audio"},
                ],
            }

            def create_audio(command, _label):
                Path(command[-1]).write_bytes(b"direct-audio-evidence")

            with (
                patch.object(review_artifacts, "ANALYSIS_PROXY_ROOT", root),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "source_fingerprint",
                    return_value="proxy-fingerprint",
                ),
                patch.object(
                    review_artifacts,
                    "run_command",
                    side_effect=create_audio,
                ),
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(review_artifacts, "complete_media_task"),
            ):
                response = review_artifacts.review_artifact_audio(
                    review_artifacts.ReviewAudioClipRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        startTimeSeconds=10.0,
                        endTimeSeconds=25.0,
                    )
                )

        self.assertEqual("proxy-fingerprint", response.artifactFingerprint)
        self.assertEqual("audio/mpeg", response.mimeType)
        self.assertEqual(10.0, response.startTimeSeconds)
        self.assertEqual(25.0, response.endTimeSeconds)
        self.assertTrue(response.base64Data)

    def test_review_audio_allows_window_longer_than_45_seconds(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")
            probe = {
                "format": {"duration": "180.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    },
                    {"codec_type": "audio"},
                ],
            }

            def create_audio(command, _label):
                Path(command[-1]).write_bytes(b"long-direct-audio")

            with (
                patch.object(review_artifacts, "ANALYSIS_PROXY_ROOT", root),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "source_fingerprint",
                    return_value="proxy-fingerprint",
                ),
                patch.object(
                    review_artifacts,
                    "run_command",
                    side_effect=create_audio,
                ) as run_command,
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(review_artifacts, "complete_media_task"),
            ):
                response = review_artifacts.review_artifact_audio(
                    review_artifacts.ReviewAudioClipRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        startTimeSeconds=0.0,
                        endTimeSeconds=120.0,
                    )
                )

        self.assertEqual(120.0, response.endTimeSeconds)
        self.assertTrue(response.base64Data)
        command = run_command.call_args.args[0]
        self.assertEqual("120.000", command[command.index("-t") + 1])

    def test_full_audio_transcript_is_cached_and_window_reuses_cache(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            cache_root = root / "review-cache"
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "100.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    },
                    {
                        "codec_type": "audio",
                    },
                ],
            }
            transcript = SimpleNamespace(
                language="en",
                model="large-v3",
                text="Star Plasma Vessel is safe",
                words=[
                    SimpleNamespace(
                        word_index=0,
                        text="Star",
                        start_time_seconds=10.25,
                        end_time_seconds=10.55,
                        confidence=0.99,
                    ),
                    SimpleNamespace(
                        word_index=1,
                        text="Plasma",
                        start_time_seconds=10.56,
                        end_time_seconds=10.9,
                        confidence=0.98,
                    ),
                    SimpleNamespace(
                        word_index=2,
                        text="Vessel",
                        start_time_seconds=11.0,
                        end_time_seconds=11.4,
                        confidence=0.97,
                    ),
                    SimpleNamespace(
                        word_index=3,
                        text="is",
                        start_time_seconds=50.0,
                        end_time_seconds=50.1,
                        confidence=0.96,
                    ),
                    SimpleNamespace(
                        word_index=4,
                        text="safe",
                        start_time_seconds=50.2,
                        end_time_seconds=50.5,
                        confidence=0.95,
                    ),
                ],
            )

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "REVIEW_AUDIO_CACHE_ROOT",
                    cache_root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "run_command",
                ),
                patch.object(
                    review_artifacts,
                    "transcribe_aligned",
                    return_value=transcript,
                ) as transcribe,
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    review_artifacts,
                    "complete_media_task",
                ),
            ):
                request = review_artifacts.ReviewFullAudioTranscriptRequest(
                    artifactType="ANALYSIS_PROXY",
                    artifactId=proxy.name,
                    verificationModel="large-v3",
                )
                first = review_artifacts.review_artifact_full_audio_transcript(
                    request
                )
                second = review_artifacts.review_artifact_full_audio_transcript(
                    request
                )
                window = review_artifacts.review_artifact_audio_transcript(
                    review_artifacts.ReviewAudioTranscriptRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        startTimeSeconds=10.0,
                        endTimeSeconds=12.0,
                        verificationModel="large-v3",
                    )
                )

        self.assertFalse(first.cacheHit)
        self.assertTrue(second.cacheHit)
        self.assertTrue(window.cacheHit)
        self.assertEqual(
            ["Star", "Plasma", "Vessel"],
            [word.text for word in window.words],
        )
        transcribe.assert_called_once()

    def test_review_shots_preserve_scene_order_and_source_times(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            proxy = root / "anime-analysis-source-config.mp4"
            proxy.write_bytes(b"proxy")

            probe = {
                "format": {"duration": "100.0"},
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 854,
                        "height": 480,
                        "r_frame_rate": "24/1",
                    }
                ],
            }
            decision = SimpleNamespace(
                start_time_seconds=30.25,
                end_time_seconds=33.75,
                framing="PORTRAIT_LEFT",
                motion="STATIC",
                face_count=1,
                focus_x=0.32,
                confidence=0.91,
            )

            with (
                patch.object(
                    review_artifacts,
                    "ANALYSIS_PROXY_ROOT",
                    root,
                ),
                patch.object(
                    review_artifacts,
                    "probe_local_episode",
                    return_value=probe,
                ),
                patch.object(
                    review_artifacts,
                    "analyze_shots",
                    return_value=[decision],
                ),
                patch.object(
                    review_artifacts,
                    "start_media_task",
                    return_value=("task-1", 1.0),
                ),
                patch.object(
                    review_artifacts,
                    "complete_media_task",
                ),
            ):
                response = review_artifacts.review_artifact_shots(
                    review_artifacts.ReviewShotsRequest(
                        artifactType="ANALYSIS_PROXY",
                        artifactId=proxy.name,
                        scenes=[
                            review_artifacts.ReviewShotRange(
                                sceneOrder=7,
                                startTimeSeconds=30.0,
                                endTimeSeconds=34.0,
                            )
                        ],
                    )
                )

        self.assertEqual(1, len(response.edits))
        self.assertEqual(7, response.edits[0].sceneOrder)
        self.assertEqual(30.25, response.edits[0].startTimeSeconds)
        self.assertEqual(33.75, response.edits[0].endTimeSeconds)
        self.assertEqual(0.32, response.edits[0].focusX)


if __name__ == "__main__":
    unittest.main()
