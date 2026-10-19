import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from app import dub_transcriber  # noqa: E402


class DubTranscriberTest(unittest.TestCase):
    def test_local_provider_preserves_historical_fingerprint(self):
        with patch.dict(
            os.environ,
            {"ANIME_DUB_TRANSCRIPTION_PROVIDER": "local_whisperx"},
            clear=False,
        ), patch(
            "app.dub_transcriber.whisperx_config_fingerprint",
            return_value="legacy-whisperx-fingerprint",
        ):
            self.assertEqual(
                "legacy-whisperx-fingerprint",
                dub_transcriber.transcription_config_fingerprint(),
            )
            self.assertEqual("WHISPER_X", dub_transcriber.transcription_engine())

    def test_groq_provider_has_separate_cache_identity(self):
        with patch.dict(
            os.environ,
            {
                "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                "WHISPERX_LANGUAGE": "en",
            },
            clear=False,
        ):
            fingerprint = dub_transcriber.transcription_config_fingerprint()
        self.assertEqual(64, len(fingerprint))

    def test_groq_cache_identity_changes_with_long_form_chunk_policy(self):
        with patch.dict(
            os.environ,
            {
                "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                "GROQ_FULL_EPISODE_PREFERRED_CHUNKS": "3",
                "GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS": "600.0",
                "GROQ_FULL_EPISODE_OVERLAP_SECONDS": "6.0",
            },
            clear=False,
        ):
            three_chunk = dub_transcriber.transcription_config_fingerprint()

        with patch.dict(
            os.environ,
            {
                "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                "GROQ_FULL_EPISODE_PREFERRED_CHUNKS": "2",
                "GROQ_FULL_EPISODE_SINGLE_REQUEST_MAX_SECONDS": "600.0",
                "GROQ_FULL_EPISODE_OVERLAP_SECONDS": "6.0",
            },
            clear=False,
        ):
            two_chunk = dub_transcriber.transcription_config_fingerprint()

        self.assertNotEqual(three_chunk, two_chunk)

    def test_groq_cache_identity_includes_whisperx_format_wav_policy(self):
        with patch.dict(
            os.environ,
            {
                "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                "GROQ_TRANSCRIPTION_CONFIG_VERSION": "legacy-local-env-value",
            },
            clear=False,
        ):
            fingerprint = dub_transcriber.transcription_config_fingerprint()

        self.assertEqual(64, len(fingerprint))
        self.assertEqual(
            "groq-v4-quality-wav-3chunk",
            dub_transcriber.GROQ_CONFIG_VERSION,
        )


    def test_groq_context_hint_only_changes_diagnostic_call(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "window.wav"
            audio.write_bytes(b"wav")
            with patch.dict(os.environ, {"ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq"}), \\
                    patch("app.dub_transcriber.groq_transcribe_aligned") as groq_mock:
                dub_transcriber.transcribe_aligned(
                    audio, "en", context_prompt="Riko Amanai and her school classmates."
                )
                groq_mock.assert_called_once_with(
                    audio, "en", context_prompt="Riko Amanai and her school classmates."
                )

    def test_groq_dispatches_without_loading_local_whisper(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            audio = Path(temp_dir) / "window.wav"
            audio.write_bytes(b"wav")
            sentinel = object()
            with patch.dict(
                os.environ,
                {"ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq"},
                clear=False,
            ), patch(
                "app.dub_transcriber.groq_transcribe_aligned",
                return_value=sentinel,
            ) as groq_mock, patch(
                "app.dub_transcriber.whisperx_transcribe_aligned",
            ) as local_mock:
                result = dub_transcriber.transcribe_aligned(audio, "en")
            self.assertIs(sentinel, result)
            groq_mock.assert_called_once_with(audio, "en")
            local_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
