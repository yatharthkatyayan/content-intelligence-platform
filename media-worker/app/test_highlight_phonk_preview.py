"""H05 phonk-from-video safety and audio-mix regression tests."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from . import highlight_phonk_preview as audio


class HighlightPhonkPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "audio" / "phonk").mkdir(parents=True)
        (self.root / "videos").mkdir()
        self.phonk = self.root / "audio" / "phonk" / "roomlost.mp4"
        self.phonk.write_bytes(b"test-video-audio" * 120)
        self.master = self.root / "videos" / audio.MASTER
        self.master.write_bytes(b"not-the-approved-master")

    def test_inventory_uses_generated_audio_phonk_not_meme(self):
        with patch.object(audio, "probe", return_value={
            "format": {"duration": "90.25"},
            "streams": [{"codec_type": "audio", "codec_name": "aac",
                         "sample_rate": "48000", "channels": 2}],
        }):
            result = audio.list_phonk_videos(self.root)
        self.assertEqual(result["videoCount"], 1)
        self.assertEqual(result["files"][0]["fileName"], "roomlost.mp4")
        self.assertEqual(result["files"][0]["durationSeconds"], 90.25)
        self.assertEqual(result["files"][0]["sha256"], audio.file_sha(self.phonk))
        self.assertIn("RIGHTS_UNVERIFIED", result["files"][0]["status"])

    def test_no_audio_metadata_is_explicit(self):
        with patch.object(audio, "probe", return_value={
            "format": {"duration": "90.25"}, "streams": [],
        }):
            result = audio.list_phonk_videos(self.root)
        self.assertEqual(result["files"][0]["status"], "NO_AUDIO_STREAM")

    def test_refuse_unsafe_path_or_missing(self):
        for name in ("../abc.mp4", "/tmp/abc.mp4", "music.mp3", "subfolder/abc.mp4"):
            with self.assertRaises(ValueError, msg=name):
                audio.checked_video(self.root, name)
        with self.assertRaises(FileNotFoundError):
            audio.checked_video(self.root, "missing.mp4")

    def test_refuse_changed_r2_sha_and_phonk_sha(self):
        with self.assertRaisesRegex(ValueError, "master"):
            audio.render_preview(
                self.root, audio_video_file_name="roomlost.mp4",
                audio_video_sha256=audio.file_sha(self.phonk),
            )
        with patch.object(audio, "file_sha", side_effect=lambda p:
                          audio.MASTER_SHA256 if p == self.master else "a" * 64):
            with self.assertRaisesRegex(ValueError, "Phonk video SHA256"):
                audio.render_preview(
                    self.root, audio_video_file_name="roomlost.mp4",
                    audio_video_sha256="b" * 64,
                )

    def test_r2_music_is_audible_and_native_bus_remains_unattenuated(self):
        filtergraph = audio.make_phonk_mix_filtergraph(64.523)
        self.assertIn("[0:a:0]aresample=48000,asetpts=PTS-STARTPTS[native]", filtergraph)
        self.assertIn("loudnorm=I=-14:TP=-2:LRA=8", filtergraph)
        self.assertIn("volume='0.76+0.12", filtergraph)
        self.assertIn("ratio=1.35", filtergraph)
        self.assertIn("threshold=0.25", filtergraph)
        self.assertIn("alimiter=limit=0.78", filtergraph)
        self.assertNotIn("ratio=7", filtergraph)
        self.assertNotIn("volume='0.105+", filtergraph)
        self.assertIn("[native][ducked]amix=", filtergraph)
        self.assertIn("afade=t=out:st=62.423:d=2.1", filtergraph)

    def test_output_is_immutable_and_preview_only(self):
        self.assertTrue(audio.OUTPUT.endswith("-roomlost-phonk-review-r2-louder.mp4"))
        self.assertNotEqual(audio.OUTPUT, audio.MASTER)
        self.assertIn("r2", audio.MASTER)
        self.assertEqual(len(audio.MASTER_SHA256), 64)


if __name__ == "__main__":
    unittest.main()
