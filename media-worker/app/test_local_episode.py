import sys
import tempfile
import unittest
from pathlib import Path

MEDIA_WORKER_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MEDIA_WORKER_ROOT))

from fastapi import HTTPException  # noqa: E402

from app import main  # noqa: E402


class LocalEpisodeTest(unittest.TestCase):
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
                        "tags": {"language": "eng", "title": "SDH"},
                    },
                    {
                        "index": 2,
                        "codec_type": "subtitle",
                        "tags": {"language": "eng"},
                    },
                ]
            },
            None,
        )

        self.assertEqual(2, selected["index"])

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

        self.assertEqual(episode, resolved)


if __name__ == "__main__":
    unittest.main()
