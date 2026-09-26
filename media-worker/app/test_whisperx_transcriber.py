import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app.whisperx_transcriber import (  # noqa: E402
    WhisperXRuntimeConfig,
    _find_faster_whisper_repo_cache,
    _is_corrupt_asr_model_error,
    _load_asr_model,
    _load_asr_model_with_repair,
    _purge_corrupt_asr_model_cache,
    extract_aligned_words,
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


if __name__ == "__main__":
    unittest.main()
