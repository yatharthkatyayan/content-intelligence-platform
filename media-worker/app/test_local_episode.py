import os
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from pathlib import Path

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from fastapi import HTTPException  # noqa: E402

from app import main  # noqa: E402


class LocalEpisodeTest(unittest.TestCase):

    def test_local_whisperx_probe_request_rejects_overlong_or_unvalidated_model(self):
        request = main.LocalEpisodeDubTranscriptWindowRequest(
            relativePath="JJK/S03E09.mkv",
            startTimeSeconds=1070.0,
            endTimeSeconds=1085.0,
            localWhisperxOnly=True,
            modelOverride="medium.en",
        )
        self.assertTrue(request.localWhisperxOnly)
        self.assertEqual("medium.en", request.modelOverride)
        with self.assertRaises(ValueError):
            main.LocalEpisodeDubTranscriptWindowRequest(
                relativePath="JJK/S03E09.mkv",
                startTimeSeconds=1070.0,
                endTimeSeconds=1110.0,
                localWhisperxOnly=True,
            )
        with self.assertRaises(ValueError):
            main.LocalEpisodeDubTranscriptWindowRequest(
                relativePath="JJK/S03E09.mkv",
                startTimeSeconds=1070.0,
                endTimeSeconds=1080.0,
                modelOverride="medium.en",
            )

    def test_contextual_groq_probe_enforces_safe_bounded_diagnostic(self):
        params = {
            "relativePath": "JJK/S02E02.mkv",
            "startTimeSeconds": 995.0,
            "endTimeSeconds": 1007.0,
            "language": "en",
            "contextPrompt": "Riko Amanai, Gojo, school classmates and a teacher.",
        }
        request = main.LocalEpisodeDubTranscriptWindowRequest(**params)
        self.assertTrue(request.contextPrompt)
        for invalid in (
            {**params, "contextPrompt": " "},
            {**params, "contextPrompt": "x" * 481},
            {**params, "contextPrompt": "word " * 76},
            {**params, "localWhisperxOnly": True},
            {**params, "language": "ja"},
            {**params, "endTimeSeconds": 1030.0},
        ):
            with self.assertRaises(ValueError):
                main.LocalEpisodeDubTranscriptWindowRequest(**invalid)

    def test_resolve_local_episode_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_root = main.LOCAL_MEDIA_ROOT
            main.LOCAL_MEDIA_ROOT = Path(temp_dir).resolve()

            try:
                with self.assertRaises(HTTPException):
                    main.resolve_local_episode("../outside.mkv")
            finally:
                main.LOCAL_MEDIA_ROOT = original_root

    def test_parse_srt_cues_preserves_timing_and_removes_markup(self):
        cues = main.parse_srt_cues(
            """1
00:00:13,680 --> 00:00:14,764
Where am I?

2
00:00:37,912 --> 00:00:40,415
<i>I've lived my way full of shame</i>
"""
        )

        self.assertEqual(2, len(cues))
        self.assertAlmostEqual(13.680, cues[0].startTimeSeconds)
        self.assertAlmostEqual(14.764, cues[0].endTimeSeconds)
        self.assertEqual("Where am I?", cues[0].text)
        self.assertEqual(
            "I've lived my way full of shame",
            cues[1].text,
        )

    def test_non_sdh_english_subtitle_is_preferred(self):
        selected = main.select_english_subtitle_stream(
            {
                "streams": [
                    {
                        "index": 3,
                        "codec_type": "subtitle",
                        "tags": {
                            "language": "eng",
                            "title": "SDH",
                        },
                    },
                    {
                        "index": 2,
                        "codec_type": "subtitle",
                        "tags": {
                            "language": "eng",
                        },
                    },
                ]
            }
        )

        self.assertEqual(2, selected["index"])

    def test_dialogue_cc_is_preferred_over_signs_track(self):
        selected = main.select_english_subtitle_stream(
            {
                "streams": [
                    {
                        "index": 2,
                        "codec_type": "subtitle",
                        "tags": {
                            "language": "eng",
                            "title": "English Signs [Generated]",
                        },
                    },
                    {
                        "index": 3,
                        "codec_type": "subtitle",
                        "tags": {
                            "language": "eng",
                            "title": "English Closed Captions [Official]",
                        },
                    },
                ]
            }
        )

        self.assertEqual(3, selected["index"])

    def test_english_dub_audio_is_preferred_over_commentary(self):
        selected = main.select_english_audio_stream(
            {
                "streams": [
                    {
                        "index": 1,
                        "codec_type": "audio",
                        "tags": {
                            "language": "eng",
                            "title": "English Commentary",
                        },
                    },
                    {
                        "index": 2,
                        "codec_type": "audio",
                        "tags": {
                            "language": "eng",
                            "title": "English Dub",
                        },
                    },
                    {
                        "index": 3,
                        "codec_type": "audio",
                        "tags": {
                            "language": "jpn",
                            "title": "Japanese",
                        },
                    },
                ]
            }
        )

        self.assertEqual(2, selected["index"])

    def test_selective_dub_window_offsets_whisper_words_to_absolute_episode_time(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_probe = main.probe_local_episode
            original_run = main.run_command
            original_transcribe = main.transcribe_aligned

            captured = {}

            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root

            main.probe_local_episode = lambda _: {
                "streams": [
                    {
                        "index": 1,
                        "codec_type": "audio",
                        "tags": {
                            "language": "eng",
                            "title": "English Dub",
                        },
                    }
                ],
                "format": {
                    "duration": "200.0",
                },
            }

            def fake_run(
                command,
                label,
                timeout_seconds=7200,
            ):
                captured["command"] = command
                captured["label"] = label

                Path(command[-1]).touch()

                return SimpleNamespace(
                    stdout="",
                    stderr="",
                )

            main.run_command = fake_run

            main.transcribe_aligned = (
                lambda _audio, _language: SimpleNamespace(
                    language="en",
                    model=os.getenv(
                        "WHISPERX_MODEL",
                        "large-v3",
                    ),
                    text="hello world",
                    words=[
                        SimpleNamespace(
                            word_index=0,
                            text="hello",
                            start_time_seconds=1.25,
                            end_time_seconds=1.75,
                            confidence=0.99,
                        ),
                        SimpleNamespace(
                            word_index=1,
                            text="world",
                            start_time_seconds=2.0,
                            end_time_seconds=2.5,
                            confidence=0.98,
                        ),
                    ],
                )
            )

            try:
                response = (
                    main.extract_local_episode_dub_transcript_window(
                        main.LocalEpisodeDubTranscriptWindowRequest(
                            relativePath="episode.mkv",
                            language="en",
                            startTimeSeconds=94.0,
                            endTimeSeconds=116.0,
                        )
                    )
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.probe_local_episode = original_probe
                main.run_command = original_run
                main.transcribe_aligned = original_transcribe

        self.assertEqual(
            94.0,
            response.windowStartTimeSeconds,
        )

        self.assertEqual(
            116.0,
            response.windowEndTimeSeconds,
        )

        self.assertEqual(
            95.25,
            response.words[0].startTimeSeconds,
        )

        self.assertEqual(
            96.5,
            response.words[1].endTimeSeconds,
        )

        self.assertIn(
            "94.000",
            captured["command"],
        )

        self.assertIn(
            "22.000",
            captured["command"],
        )

        self.assertEqual(
            "EXTRACT SELECTED ENGLISH DUB WINDOW FOR TRANSCRIPTION",
            captured["label"],
        )

    def test_selective_dub_window_can_emit_groq_identity_without_changing_response_shape(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_probe = main.probe_local_episode
            original_run = main.run_command
            original_transcribe = main.transcribe_aligned

            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root
            main.probe_local_episode = lambda _: {
                "streams": [{
                    "index": 1,
                    "codec_type": "audio",
                    "tags": {"language": "eng", "title": "English Dub"},
                }],
                "format": {"duration": "200.0"},
            }

            def fake_run(command, label, timeout_seconds=7200):
                Path(command[-1]).touch()
                return SimpleNamespace(stdout="", stderr="")

            main.run_command = fake_run
            main.transcribe_aligned = lambda _audio, _language: SimpleNamespace(
                language="en",
                model="whisper-large-v3",
                text="hello",
                words=[SimpleNamespace(
                    word_index=0,
                    text="hello",
                    start_time_seconds=0.2,
                    end_time_seconds=0.6,
                    confidence=None,
                )],
            )

            try:
                with patch.dict(
                    os.environ,
                    {
                        "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                        "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                    },
                    clear=False,
                ):
                    response = main.extract_local_episode_dub_transcript_window(
                        main.LocalEpisodeDubTranscriptWindowRequest(
                            relativePath="episode.mkv",
                            language="en",
                            startTimeSeconds=10.0,
                            endTimeSeconds=20.0,
                        )
                    )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.probe_local_episode = original_probe
                main.run_command = original_run
                main.transcribe_aligned = original_transcribe

        self.assertEqual("GROQ_WHISPER", response.engine)
        self.assertEqual("whisper-large-v3", response.model)
        self.assertEqual("hello", response.text)
        self.assertEqual(10.2, response.words[0].startTimeSeconds)
        self.assertIsNone(response.words[0].confidence)

    def test_selective_dub_window_caches_silent_action_window_as_empty_transcript(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_probe = main.probe_local_episode
            original_run = main.run_command
            original_transcribe = main.transcribe_aligned

            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root

            main.probe_local_episode = lambda _: {
                "streams": [
                    {
                        "index": 1,
                        "codec_type": "audio",
                        "tags": {
                            "language": "eng",
                            "title": "English Dub",
                        },
                    }
                ],
                "format": {
                    "duration": "200.0",
                },
            }

            def fake_run(
                command,
                label,
                timeout_seconds=7200,
            ):
                Path(command[-1]).touch()

                return SimpleNamespace(
                    stdout="",
                    stderr="",
                )

            main.run_command = fake_run

            def no_words(_audio, _language):
                raise RuntimeError(
                    "WhisperX alignment returned no timed words"
                )

            main.transcribe_aligned = no_words

            try:
                response = (
                    main.extract_local_episode_dub_transcript_window(
                        main.LocalEpisodeDubTranscriptWindowRequest(
                            relativePath="episode.mkv",
                            language="en",
                            startTimeSeconds=50.0,
                            endTimeSeconds=60.0,
                        )
                    )
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.probe_local_episode = original_probe
                main.run_command = original_run
                main.transcribe_aligned = original_transcribe

        self.assertEqual([], response.words)
        self.assertEqual("", response.text)

        self.assertEqual(
            os.getenv(
                "WHISPERX_MODEL",
                "large-v3",
            ),
            response.model,
        )

    def test_groq_short_episode_uses_single_whisperx_format_wav_request(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_probe = main.probe_local_episode
            original_run = main.run_command
            original_transcribe = main.transcribe_aligned

            captured_commands = []
            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root
            main.probe_local_episode = lambda _: {
                "streams": [{
                    "index": 1,
                    "codec_type": "audio",
                    "tags": {"language": "eng", "title": "English Dub"},
                }],
                "format": {"duration": "300.0"},
            }

            def fake_run(command, label, timeout_seconds=7200):
                captured_commands.append((list(command), label))
                output = Path(command[-1])
                output.write_bytes(b"compressed-audio")
                return SimpleNamespace(stdout="", stderr="")

            main.run_command = fake_run
            main.transcribe_aligned = lambda audio, _language: SimpleNamespace(
                language="en",
                model="whisper-large-v3",
                text="hello world",
                words=[
                    SimpleNamespace(
                        word_index=0,
                        text="hello",
                        start_time_seconds=1.0,
                        end_time_seconds=1.4,
                        confidence=None,
                    ),
                    SimpleNamespace(
                        word_index=1,
                        text="world",
                        start_time_seconds=1.5,
                        end_time_seconds=1.9,
                        confidence=None,
                    ),
                ],
            )

            try:
                with patch.dict(
                    os.environ,
                    {
                        "ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq",
                        "GROQ_TRANSCRIPTION_MODEL": "whisper-large-v3",
                    },
                    clear=False,
                ):
                    response = main.extract_local_episode_dub_transcript(
                        main.LocalEpisodeDubTranscriptRequest(
                            relativePath="episode.mkv",
                            language="en",
                        )
                    )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.probe_local_episode = original_probe
                main.run_command = original_run
                main.transcribe_aligned = original_transcribe

        self.assertEqual(1, len(captured_commands))
        self.assertEqual(
            "EXTRACT FULL ENGLISH DUB AUDIO FOR GROQ WAV PCM",
            captured_commands[0][1],
        )
        self.assertIn("pcm_s16le", captured_commands[0][0])
        self.assertEqual("GROQ_WHISPER", response.engine)
        self.assertEqual("whisper-large-v3", response.model)
        self.assertIsNone(response.windowStartTimeSeconds)
        self.assertIsNone(response.windowEndTimeSeconds)
        self.assertEqual(2, len(response.words))

    def test_groq_short_episode_uses_two_whisperx_format_wav_chunks_when_full_wav_is_too_large(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_probe = main.probe_local_episode
            original_run = main.run_command
            original_transcribe = main.transcribe_aligned
            original_safe_bytes = main.FREE_TIER_SAFE_FILE_BYTES

            captured_labels = []
            transcribed_names = []
            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root
            main.FREE_TIER_SAFE_FILE_BYTES = 100
            main.probe_local_episode = lambda _: {
                "streams": [{
                    "index": 1,
                    "codec_type": "audio",
                    "tags": {"language": "eng", "title": "English Dub"},
                }],
                "format": {"duration": "300.0"},
            }

            def fake_run(command, label, timeout_seconds=7200):
                captured_labels.append(label)
                output = Path(command[-1])
                if label == "EXTRACT FULL ENGLISH DUB AUDIO FOR GROQ WAV PCM":
                    output.write_bytes(b"x" * 101)
                else:
                    output.write_bytes(b"x" * 50)
                return SimpleNamespace(stdout="", stderr="")

            def fake_transcribe(audio, _language):
                transcribed_names.append(Path(audio).name)
                is_first = "part-1" in Path(audio).name
                text = "hello" if is_first else "world"
                local_start = 1.0 if is_first else 4.0
                return SimpleNamespace(
                    language="en",
                    model="whisper-large-v3",
                    text=text,
                    words=[
                        SimpleNamespace(
                            word_index=0,
                            text=text,
                            start_time_seconds=local_start,
                            end_time_seconds=local_start + 0.4,
                            confidence=None,
                        )
                    ],
                )

            main.run_command = fake_run
            main.transcribe_aligned = fake_transcribe

            try:
                with patch.dict(
                    os.environ,
                    {"ANIME_DUB_TRANSCRIPTION_PROVIDER": "groq"},
                    clear=False,
                ):
                    response = main.extract_local_episode_dub_transcript(
                        main.LocalEpisodeDubTranscriptRequest(
                            relativePath="episode.mkv",
                            language="en",
                        )
                    )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.FREE_TIER_SAFE_FILE_BYTES = original_safe_bytes
                main.probe_local_episode = original_probe
                main.run_command = original_run
                main.transcribe_aligned = original_transcribe

        self.assertEqual(
            [
                "EXTRACT FULL ENGLISH DUB AUDIO FOR GROQ WAV PCM",
                "EXTRACT GROQ ENGLISH DUB WAV PCM PART 1",
                "EXTRACT GROQ ENGLISH DUB WAV PCM PART 2",
            ],
            captured_labels,
        )
        self.assertCountEqual(
            ["dub-audio-part-1.wav", "dub-audio-part-2.wav"],
            transcribed_names,
        )
        self.assertEqual(2, len(response.words))
        self.assertEqual("hello", response.words[0].text)
        self.assertEqual("world", response.words[1].text)
        self.assertGreater(response.words[1].startTimeSeconds, 140.0)

    def test_groq_long_episode_prefers_three_whisperx_format_wav_chunks_for_quality(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_run = main.run_command

            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root
            captured_labels = []

            def fake_run(command, label, timeout_seconds=7200):
                captured_labels.append(label)
                output = Path(command[-1])
                output.write_bytes(b"lossless-chunk")
                return SimpleNamespace(stdout="", stderr="")

            main.run_command = fake_run

            try:
                windows, paths, strategy = (
                    main._prepare_groq_full_episode_audio(
                        episode,
                        1,
                        1435.0,
                        root,
                    )
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.run_command = original_run

        self.assertEqual("3_chunk_wav_pcm", strategy)
        self.assertEqual(3, len(windows))
        self.assertEqual(3, len(paths))
        self.assertEqual(
            [
                "EXTRACT GROQ ENGLISH DUB WAV PCM PART 1",
                "EXTRACT GROQ ENGLISH DUB WAV PCM PART 2",
                "EXTRACT GROQ ENGLISH DUB WAV PCM PART 3",
            ],
            captured_labels,
        )
        self.assertAlmostEqual(
            6.0,
            windows[0][1] - windows[1][0],
            places=2,
        )
        self.assertAlmostEqual(
            6.0,
            windows[1][1] - windows[2][0],
            places=2,
        )

    def test_local_media_reference_resolves_inside_configured_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode one.mkv"
            episode.touch()

            original_root = main.LOCAL_MEDIA_ROOT
            main.LOCAL_MEDIA_ROOT = root

            try:
                resolved = main.resolve_creative_video_source(
                    "local-media:///episode%20one.mkv",
                    root,
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root

        self.assertEqual(
            episode,
            resolved,
        )


    def test_shot_analysis_resolves_local_episode_with_current_helper(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_analyze = main.analyze_shots

            captured = {}

            main.LOCAL_MEDIA_ROOT = root

            def fake_analyze_shots(
                source_file,
                start_time_seconds,
                end_time_seconds,
            ):
                captured["source_file"] = source_file
                captured["start"] = start_time_seconds
                captured["end"] = end_time_seconds
                return []

            main.analyze_shots = fake_analyze_shots

            try:
                response = main.local_episode_shot_analysis(
                    main.LocalEpisodeShotAnalysisRequest(
                        relativePath="episode.mkv",
                        scenes=[
                            main.ShotAnalysisSceneRequest(
                                sceneOrder=1,
                                startTimeSeconds=10.0,
                                endTimeSeconds=12.0,
                            )
                        ],
                    )
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.analyze_shots = original_analyze

        self.assertEqual(
            episode,
            captured["source_file"],
        )
        self.assertEqual(
            10.0,
            captured["start"],
        )
        self.assertEqual(
            12.0,
            captured["end"],
        )
        self.assertEqual(
            "episode.mkv",
            response.relativePath,
        )
        self.assertEqual(
            [],
            response.edits,
        )


    def test_gemini_video_upload_uses_english_dub_and_returns_active_asset(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir).resolve()
            episode = root / "episode.mkv"
            episode.write_bytes(b"episode")

            original_root = main.LOCAL_MEDIA_ROOT
            original_source_dir = main.SOURCE_DIR
            original_api_key = main.GEMINI_API_KEY
            original_probe = main.probe_local_episode
            original_prepare = main.prepare_gemini_video_proxy
            original_upload = main.upload_video_to_gemini
            original_fingerprint = main.source_fingerprint
            original_config_fingerprint = main.transcription_config_fingerprint

            captured = {}
            main.LOCAL_MEDIA_ROOT = root
            main.SOURCE_DIR = root
            main.GEMINI_API_KEY = "test-key"
            main.source_fingerprint = lambda _: "source-fingerprint-1"
            main.transcription_config_fingerprint = lambda: "whisperx-v1"
            main.probe_local_episode = lambda _: {
                "streams": [
                    {
                        "index": 0,
                        "codec_type": "video",
                        "codec_name": "h264",
                        "width": 1920,
                        "height": 1080,
                        "r_frame_rate": "24000/1001",
                        "tags": {},
                    },
                    {
                        "index": 1,
                        "codec_type": "audio",
                        "codec_name": "aac",
                        "tags": {
                            "language": "eng",
                            "title": "English Commentary",
                        },
                    },
                    {
                        "index": 2,
                        "codec_type": "audio",
                        "codec_name": "aac",
                        "tags": {
                            "language": "eng",
                            "title": "English Dub",
                        },
                    },
                ],
                "format": {"duration": "1440.0"},
            }

            def fake_prepare(source, proxy, audio_stream_index):
                captured["source"] = source
                captured["audio_stream_index"] = audio_stream_index
                proxy.write_bytes(b"proxy-video")

            main.prepare_gemini_video_proxy = fake_prepare
            main.upload_video_to_gemini = lambda proxy, display_name: {
                "name": "files/abc123",
                "uri": "https://generativelanguage.googleapis.com/v1beta/files/abc123",
                "mimeType": "video/mp4",
                "state": "ACTIVE",
                "expirationTime": "2026-09-30T12:00:00Z",
                "sizeBytes": str(proxy.stat().st_size),
            }

            try:
                response = main.upload_local_episode_gemini_video(
                    main.LocalEpisodeRequest(relativePath="episode.mkv")
                )
            finally:
                main.LOCAL_MEDIA_ROOT = original_root
                main.SOURCE_DIR = original_source_dir
                main.GEMINI_API_KEY = original_api_key
                main.probe_local_episode = original_probe
                main.prepare_gemini_video_proxy = original_prepare
                main.upload_video_to_gemini = original_upload
                main.source_fingerprint = original_fingerprint
                main.transcription_config_fingerprint = original_config_fingerprint

        self.assertEqual(episode, captured["source"])
        self.assertEqual(2, captured["audio_stream_index"])
        self.assertEqual("source-fingerprint-1", response.sourceFingerprint)
        self.assertEqual("files/abc123", response.geminiFileName)
        self.assertEqual("ACTIVE", response.state)
        self.assertEqual("video/mp4", response.mimeType)


if __name__ == "__main__":
    unittest.main()

