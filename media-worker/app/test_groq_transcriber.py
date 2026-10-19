import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app import groq_transcriber  # noqa: E402


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return json.dumps(self._payload).encode("utf-8")


class GroqTranscriberTest(unittest.TestCase):
    def test_transcribe_returns_word_timestamps_in_existing_shape(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "window.wav"
            audio.write_bytes(b"RIFFtest")
            payload = {
                "language": "en",
                "text": "Gojo is the strongest",
                "words": [
                    {"word": "Gojo", "start": 0.12, "end": 0.48},
                    {"word": "is", "start": 0.49, "end": 0.62},
                    {"word": "the", "start": 0.63, "end": 0.75},
                    {"word": "strongest", "start": 0.76, "end": 1.20},
                ],
            }
            captured = {}

            def fake_urlopen(request, timeout):
                captured["request"] = request
                captured["timeout"] = timeout
                return _FakeResponse(payload)

            with patch.dict(
                os.environ,
                {
                    "GROQ_API_KEY": "test-key",
                    "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                },
                clear=False,
            ), patch("app.groq_transcriber.urlopen", side_effect=fake_urlopen):
                result = groq_transcriber.transcribe_aligned(audio, "en")

        self.assertEqual("en", result.language)
        self.assertEqual("whisper-large-v3", result.model)
        self.assertEqual("Gojo is the strongest", result.text)
        self.assertEqual(4, len(result.words))
        self.assertEqual("Gojo", result.words[0].text)
        self.assertEqual(0.12, result.words[0].start_time_seconds)
        self.assertEqual(1.2, result.words[-1].end_time_seconds)
        self.assertIsNone(result.words[0].confidence)
        self.assertEqual("Bearer test-key", captured["request"].get_header("Authorization"))
        self.assertIn(b"whisper-large-v3", captured["request"].data)
        self.assertIn(b"timestamp_granularities[]", captured["request"].data)

    def test_context_prompt_is_sent_only_when_opted_in(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "window.wav"
            audio.write_bytes(b"RIFFtest")
            captured = {}

            def fake_urlopen(request, timeout):
                captured["request"] = request
                return _FakeResponse({
                    "language": "en", "text": "Some dialogue",
                    "words": [{"word": "Some", "start": 0.1, "end": 0.3}],
                })

            with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}, clear=False), \\
                    patch("app.groq_transcriber.urlopen", side_effect=fake_urlopen):
                groq_transcriber.transcribe_aligned(
                    audio, "en", context_prompt="Gojo, Riko Amanai, English-dub school classmates."
                )
            self.assertIn(b'name="prompt"', captured["request"].data)
            self.assertIn(b"Gojo, Riko Amanai", captured["request"].data)
            with self.assertRaisesRegex(ValueError, "Groq context prompt"):
                groq_transcriber.transcribe_aligned(audio, "en", context_prompt="x" * 481)

    def test_missing_api_key_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "window.wav"
            audio.write_bytes(b"RIFFtest")
            with patch.dict(os.environ, {"GROQ_API_KEY": ""}, clear=False):
                with self.assertRaisesRegex(RuntimeError, "GROQ_API_KEY is required"):
                    groq_transcriber.transcribe_aligned(audio, "en")

    def test_timeout_uses_long_form_minimum_even_with_stale_env(self):
        with patch.dict(
            os.environ,
            {"GROQ_TRANSCRIPTION_TIMEOUT_SECONDS": "180"},
            clear=False,
        ):
            self.assertEqual(
                600,
                groq_transcriber._timeout_seconds(),
            )

    def test_payload_without_timed_words_is_not_accepted(self):
        with self.assertRaisesRegex(RuntimeError, "text without word timestamps"):
            groq_transcriber._parse_transcription_payload(
                {"language": "en", "text": "hello", "words": []},
                "en",
                "whisper-large-v3",
            )


if __name__ == "__main__":
    unittest.main()
