import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app.whisperx_transcriber import (  # noqa: E402
    AlignedWordResult,
    WhisperXRuntimeConfig,
    WhisperXTranscriptResult,
    _find_faster_whisper_repo_cache,
    _is_corrupt_asr_model_error,
    _load_asr_model,
    _load_asr_model_with_repair,
    _purge_corrupt_asr_model_cache,
    _subprocess_main,
    extract_aligned_words,
    transcribe_aligned,
)


class WhisperXTranscriberTest(unittest.TestCase):
    def tearDown(self):
        _load_asr_model.cache_clear()

    def test_extract_aligned_words_keeps_only_valid_timed_words(self):
        words = extract_aligned_words({
            "word_segments": [
                {"word": " Nozarashi", "start": 1.1114, "end": 1.7788, "score": 0.98765},
                {"word": "", "start": 1.8, "end": 2.0, "score": 0.5},
                {"word": "drink", "start": 2.1, "end": 2.5, "score": 0.95},
                {"word": "missing-time"},
            ]
        })

        self.assertEqual(2, len(words))
        self.assertEqual(0, words[0].word_index)
        self.assertEqual("Nozarashi", words[0].text)
        self.assertEqual(1.111, words[0].start_time_seconds)
        self.assertEqual(1.779, words[0].end_time_seconds)
        self.assertEqual(0.9877, words[0].confidence)
        self.assertEqual(1, words[1].word_index)
        self.assertEqual("drink", words[1].text)

    def test_corrupt_model_error_is_recognized_narrowly(self):
        self.assertTrue(
            _is_corrupt_asr_model_error(
                RuntimeError(
                    "File model.bin is incomplete: failed to read a buffer of size 3276800"
                )
            )
        )
        self.assertFalse(_is_corrupt_asr_model_error(RuntimeError("CUDA out of memory")))
        self.assertFalse(_is_corrupt_asr_model_error(RuntimeError("network timeout")))

    def test_find_faster_whisper_repo_cache_from_snapshot(self):
        path = Path(
            "/cache/models--Systran--faster-whisper-large-v3/snapshots/abc123"
        )
        self.assertEqual(
            Path("/cache/models--Systran--faster-whisper-large-v3"),
            _find_faster_whisper_repo_cache(path),
        )

    def test_purge_removes_only_affected_model_repository(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            target = root / "models--Systran--faster-whisper-large-v3"
            snapshot = target / "snapshots" / "abc123"
            snapshot.mkdir(parents=True)
            (snapshot / "model.bin").write_bytes(b"broken")

            other = root / "models--Other--alignment-model"
            other.mkdir(parents=True)
            (other / "weights.bin").write_bytes(b"keep")

            fake_package = types.ModuleType("faster_whisper")
            fake_utils = types.ModuleType("faster_whisper.utils")
            fake_utils.download_model = lambda *args, **kwargs: str(snapshot)
            fake_package.utils = fake_utils

            with patch.dict(
                sys.modules,
                {
                    "faster_whisper": fake_package,
                    "faster_whisper.utils": fake_utils,
                },
            ):
                removed = _purge_corrupt_asr_model_cache("large-v3", str(root))

            self.assertEqual(target, removed)
            self.assertFalse(target.exists())
            self.assertTrue(other.exists())

    def test_load_retries_once_after_corrupt_model_cache(self):
        config = WhisperXRuntimeConfig(
            model="large-v3",
            language="en",
            device="cpu",
            compute_type="int8",
            batch_size=8,
            vad_method="silero",
            config_version="v1",
            model_dir="/cache",
        )
        loaded_model = object()

        with patch(
            "app.whisperx_transcriber._load_asr_model",
            side_effect=[
                RuntimeError(
                    "File model.bin is incomplete: failed to read a buffer of size 3276800"
                ),
                loaded_model,
            ],
        ) as load_mock, patch(
            "app.whisperx_transcriber._purge_corrupt_asr_model_cache",
            return_value=Path("/cache/models--Systran--faster-whisper-large-v3"),
        ):
            result = _load_asr_model_with_repair(config)

        self.assertIs(loaded_model, result)
        self.assertEqual(2, load_mock.call_count)

    def test_public_transcribe_runs_in_subprocess_and_rehydrates_result(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "selected.wav"
            audio.write_bytes(b"wav")

            def fake_run(command, **kwargs):
                self.assertIn("--whisperx-subprocess-worker", command)
                request_path = Path(command[-2])
                result_path = Path(command[-1])
                request = json.loads(request_path.read_text(encoding="utf-8"))
                self.assertEqual(str(audio.resolve()), request["audioPath"])
                self.assertEqual("en", request["language"])
                self.assertEqual("large-v3", request["modelOverride"])
                result_path.write_text(
                    json.dumps({
                        "ok": True,
                        "result": {
                            "language": "en",
                            "model": "distil-large-v3",
                            "text": "hello world",
                            "words": [
                                {
                                    "word_index": 0,
                                    "text": "hello",
                                    "start_time_seconds": 1.25,
                                    "end_time_seconds": 1.75,
                                    "confidence": 0.99,
                                }
                            ],
                        },
                    }),
                    encoding="utf-8",
                )
                return subprocess.CompletedProcess(command, 0)

            with patch("app.whisperx_transcriber.subprocess.run", side_effect=fake_run):
                result = transcribe_aligned(audio, "en", "large-v3")

        self.assertEqual("distil-large-v3", result.model)
        self.assertEqual("hello world", result.text)
        self.assertEqual(1, len(result.words))
        self.assertEqual("hello", result.words[0].text)

    def test_subprocess_failure_preserves_original_message(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "selected.wav"
            audio.write_bytes(b"wav")

            def fake_run(command, **kwargs):
                result_path = Path(command[-1])
                result_path.write_text(
                    json.dumps({
                        "ok": False,
                        "error": {
                            "type": "RuntimeError",
                            "message": "WhisperX alignment returned no timed words",
                        },
                    }),
                    encoding="utf-8",
                )
                return subprocess.CompletedProcess(command, 1)

            with patch("app.whisperx_transcriber.subprocess.run", side_effect=fake_run):
                with self.assertRaisesRegex(
                    RuntimeError,
                    "^WhisperX alignment returned no timed words$",
                ):
                    transcribe_aligned(audio, "en")

    def test_missing_subprocess_payload_reports_actual_child_returncode(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "original_dub.wav"
            audio.write_bytes(b"wav")

            def process_killed_without_payload(command, **kwargs):
                # A native crash or OS kill may not write the JSON result.
                return subprocess.CompletedProcess(command, -9)

            with patch(
                "app.whisperx_transcriber.subprocess.run",
                side_effect=process_killed_without_payload,
            ):
                with self.assertRaisesRegex(
                    RuntimeError, r"childReturnCode=-9",
                ):
                    transcribe_aligned(audio, "en", "medium.en")

    def test_subprocess_timeout_is_reported_cleanly(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "selected.wav"
            audio.write_bytes(b"wav")

            with patch(
                "app.whisperx_transcriber.subprocess.run",
                side_effect=subprocess.TimeoutExpired(["python"], 1),
            ), patch.dict(
                "os.environ",
                {"WHISPERX_SUBPROCESS_TIMEOUT_SECONDS": "1"},
            ):
                with self.assertRaisesRegex(
                    RuntimeError,
                    "WhisperX subprocess exceeded 1 seconds",
                ):
                    transcribe_aligned(audio, "en")

    def test_child_protocol_writes_success_payload(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            audio = root / "selected.wav"
            audio.write_bytes(b"wav")
            request = root / "request.json"
            result = root / "result.json"
            request.write_text(
                json.dumps({"audioPath": str(audio), "language": "en"}),
                encoding="utf-8",
            )

            expected = WhisperXTranscriptResult(
                language="en",
                model="large-v3",
                text="Nozarashi",
                words=[
                    AlignedWordResult(
                        word_index=0,
                        text="Nozarashi",
                        start_time_seconds=0.5,
                        end_time_seconds=1.0,
                        confidence=0.99,
                    )
                ],
            )
            with patch(
                "app.whisperx_transcriber._transcribe_aligned_in_process",
                return_value=expected,
            ):
                exit_code = _subprocess_main(request, result)

            payload = json.loads(result.read_text(encoding="utf-8"))

        self.assertEqual(0, exit_code)
        self.assertTrue(payload["ok"])
        self.assertEqual("Nozarashi", payload["result"]["words"][0]["text"])


    def test_cc_forced_alignment_does_not_load_asr_and_rejects_unscored_words(self):
        from app.whisperx_transcriber import _force_align_caption_cues_in_process
        config = WhisperXRuntimeConfig(
            model="medium.en", language="en", device="cpu",
            compute_type="int8", batch_size=1, vad_method="silero",
            config_version="v1", model_dir=None,
        )
        fake_whisperx = types.ModuleType("whisperx")
        fake_whisperx.load_audio = lambda path: [0.0] * (16000 * 5)
        observed = {}
        def fake_align(segments, model, metadata, audio, device, **kwargs):
            observed["segments"] = segments
            observed["device"] = device
            return {"word_segments": [
                {"word": "Guilty!", "start": 1.1, "end": 1.7, "score": .91},
                {"word": "low", "start": 2.1, "end": 2.3, "score": .18},
                {"word": "unscored", "start": 2.4, "end": 2.6},
                {"word": "penalty!", "start": 3.3, "end": 3.8, "score": .88},
            ]}
        fake_whisperx.align = fake_align
        with patch.dict(sys.modules, {"whisperx": fake_whisperx}), patch(
            "app.whisperx_transcriber.resolve_runtime_config", return_value=config
        ), patch(
            "app.whisperx_transcriber._load_alignment_model",
            return_value=("alignment_model", {}),
        ), patch(
            "app.whisperx_transcriber._load_asr_model",
            side_effect=AssertionError("ASR model must never load for CC alignment"),
        ):
            result = _force_align_caption_cues_in_process(
                Path("/tmp/dub.wav"),
                [{"start": 1, "end": 3.9, "text": "Guilty! Death penalty!"}],
                "en",
            )
        self.assertEqual("cpu", observed["device"])
        self.assertEqual(1, len(observed["segments"]))
        self.assertEqual(["Guilty!", "penalty!"],
                         [x["text"] for x in result["words"]])
        self.assertEqual(2, result["rejectedWordCount"])
        self.assertTrue(result["reviewRequired"])
        self.assertEqual("CC_GUIDED_FORCED_ALIGNMENT", result["alignmentMethod"])

    def test_cc_alignment_subprocess_uses_source_cues_not_asr_payload(self):
        from app.whisperx_transcriber import force_align_caption_cues
        with tempfile.TemporaryDirectory() as folder:
            audio = Path(folder) / "dub.wav"
            audio.write_bytes(b"test")
            def fake_run(command, **kwargs):
                request = json.loads(Path(command[-2]).read_text("utf-8"))
                self.assertEqual("cc_forced_alignment", request["mode"])
                self.assertEqual("Guilty!", request["cues"][0]["text"])
                Path(command[-1]).write_text(json.dumps({
                    "ok": True, "result": {"words": [
                        {"wordIndex": 0, "text": "Guilty!",
                         "startTimeSeconds": .2, "endTimeSeconds": .8,
                         "confidence": .9}],
                        "rejectedWordCount": 0, "rejectedWords": [],
                        "alignmentMethod": "CC_GUIDED_FORCED_ALIGNMENT",
                    },
                }), encoding="utf-8")
                return subprocess.CompletedProcess(command, 0)
            with patch(
                "app.whisperx_transcriber.subprocess.run", side_effect=fake_run
            ):
                result = force_align_caption_cues(
                    audio, [{"start": 0.0, "end": 1.0, "text": "Guilty!"}],
                )
            self.assertEqual("Guilty!", result["words"][0]["text"])



if __name__ == "__main__":
    unittest.main()
