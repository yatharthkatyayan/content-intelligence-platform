import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app import tts_engine  # noqa: E402


class TtsEngineCleanupTest(unittest.TestCase):
    def tearDown(self):
        tts_engine.KokoroTtsEngine._pipeline.cache_clear()
        tts_engine.get_tts_engine.cache_clear()

    def test_kokoro_default_voice_matches_production_baseline(self):
        with patch.dict("os.environ", {}, clear=True):
            engine = tts_engine.KokoroTtsEngine()

        self.assertEqual("am_michael", engine.voice)
        self.assertEqual(1.0, engine.speed)

    def test_kokoro_per_call_voice_override_is_used(self):
        import numpy as np

        captured = {}

        class FakePipeline:
            def __call__(self, text, voice, speed):
                captured["text"] = text
                captured["voice"] = voice
                captured["speed"] = speed
                yield None, None, np.zeros(240, dtype=np.float32)

        engine = tts_engine.KokoroTtsEngine()

        with tempfile.TemporaryDirectory() as temp_dir, \
                patch.object(
                    tts_engine.KokoroTtsEngine,
                    "_pipeline",
                    return_value=FakePipeline(),
                ):
            output_path = Path(temp_dir) / "voice.wav"
            engine.synthesize(
                "Roast line.",
                output_path,
                voice="am_michael",
            )

            self.assertTrue(output_path.exists())

        self.assertEqual("am_michael", captured["voice"])
        self.assertEqual("Roast line.", captured["text"])


    def test_release_tts_resources_clears_pipeline_and_engine_caches(self):
        fake_pipeline = object()

        with patch.dict(sys.modules, {"kokoro": unittest.mock.MagicMock()}):
            # Populate both caches without loading a real Kokoro model.
            with patch.object(
                tts_engine.KokoroTtsEngine,
                "_pipeline",
                wraps=tts_engine.KokoroTtsEngine._pipeline,
            ):
                pass

        # Use the cache wrappers directly with harmless cached values by
        # replacing the wrapped calls temporarily.
        with patch.dict("os.environ", {"TTS_ENGINE": "espeak"}, clear=False):
            first_engine = tts_engine.get_tts_engine()
            self.assertIs(first_engine, tts_engine.get_tts_engine())
            self.assertEqual(1, tts_engine.get_tts_engine.cache_info().currsize)

        # Populate the Kokoro pipeline cache with a fake module implementation.
        class FakePipeline:
            def __init__(self, lang_code):
                self.lang_code = lang_code

        fake_kokoro = type(sys)("kokoro")
        fake_kokoro.KPipeline = FakePipeline
        with patch.dict(sys.modules, {"kokoro": fake_kokoro}):
            self.assertIsNotNone(tts_engine.KokoroTtsEngine._pipeline("a"))
            self.assertEqual(1, tts_engine.KokoroTtsEngine._pipeline.cache_info().currsize)

        with patch.object(tts_engine.gc, "collect") as collect_mock:
            tts_engine.release_tts_resources()

        self.assertEqual(0, tts_engine.get_tts_engine.cache_info().currsize)
        self.assertEqual(0, tts_engine.KokoroTtsEngine._pipeline.cache_info().currsize)
        collect_mock.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
