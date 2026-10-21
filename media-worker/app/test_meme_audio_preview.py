"""Unit gates for safe memo soundtrack discovery and immutable preview."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from .meme_audio_preview import (
    _checked_audio,
    list_meme_audio,
    render_meme_sound_preview,
)


class MemeSoundPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "generated"
        self.audio_root = self.root / "audio" / "meme"
        self.audio_root.mkdir(parents=True)
        self.video_root = self.root / "videos"
        self.video_root.mkdir()
        self.audio_name = "sample-meme.wav"
        self.audio_bytes = b"RIFF" + b"\x01" * 2048
        (self.audio_root / self.audio_name).write_bytes(self.audio_bytes)
        self.video_name = "meme-jjk-s02e04-hollow-purple-mosquito-square-sdr-bold-r2.mp4"
        self.video_bytes = b"sample-h264-video" * 200
        (self.video_root / self.video_name).write_bytes(self.video_bytes)
        self.audio_sha = hashlib.sha256(self.audio_bytes).hexdigest()
        self.video_sha = hashlib.sha256(self.video_bytes).hexdigest()

    def test_audio_list_only_scoped_regular_files_and_sha(self):
        with patch("app.meme_audio_preview._probe", return_value={
            "streams": [{"codec_type": "audio", "codec_name": "pcm_s16le",
                         "sample_rate": "48000", "channels": 1}],
            "format": {"duration": "11.12", "format_name": "wav"},
        }):
            result = list_meme_audio(self.root)
        self.assertEqual(result["audioFileCount"], 1)
        self.assertEqual(result["files"][0]["sha256"], self.audio_sha)
        self.assertEqual(result["files"][0]["durationSeconds"], 11.12)
        self.assertEqual(result["files"][0]["status"], "LOCAL_AUDIO_INSPECTED_RIGHTS_UNVERIFIED")

    def test_reject_traversal_missing_and_symlink_audio(self):
        for invalid in ("../meme.mp3", "C:\\Windows\\f.mp3", "file.mp4"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                _checked_audio(self.root, invalid)
        alternative = self.root / "outside.wav"
        alternative.write_bytes(b"outside" * 300)
        link = self.audio_root / "linked.wav"
        try:
            link.symlink_to(alternative)
        except (OSError, NotImplementedError):
            return
        with self.assertRaises(FileNotFoundError):
            _checked_audio(self.root, link.name)
        data = list_meme_audio(self.root)
        self.assertEqual(data["files"][0]["fileName"], "linked.wav")
        self.assertEqual(data["files"][0]["status"], "UNSAFE_SYMLINK_OR_NONFILE")

    @patch("app.meme_audio_preview.subprocess.run")
    @patch("app.meme_audio_preview._probe")
    def test_mux_is_new_output_video_copy_and_hash_provenance(self, probe, run):
        original_video_info = {
            "streams": [{"codec_type": "video", "codec_name": "h264",
                         "width": 1080, "height": 1080}],
            "format": {"duration": "6.215"},
        }
        original_audio_info = {
            "streams": [{"codec_type": "audio", "codec_name": "pcm_s16le"}],
            "format": {"duration": "11.12"},
        }
        final_video_info = {
            "streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1080},
                {"codec_type": "audio", "codec_name": "aac"},
            ], "format": {"duration": "6.215"},
        }

        def fake_probe(file):
            if file.name == self.video_name:
                return original_video_info
            if file.name == self.audio_name:
                return original_audio_info
            return final_video_info

        def fake_ffmpeg(cmd, **kwargs):
            self.assertEqual(cmd[0], "ffmpeg")
            self.assertIn("-y", cmd)
            self.assertTrue(Path(cmd[-1]).name.startswith(".meme-sound-"))
            self.assertIn("copy", cmd)
            self.assertIn("aac", cmd)
            Path(cmd[-1]).write_bytes(b"preview-video-with-AAC" * 180)
            return None

        probe.side_effect = fake_probe
        run.side_effect = fake_ffmpeg
        result = render_meme_sound_preview(
            self.root, source_file_name=self.video_name, source_sha256=self.video_sha,
            audio_file_name=self.audio_name, audio_sha256=self.audio_sha,
            output_file_name=self.video_name[:-4] + "-soundtest-r1.mp4",
        )
        self.assertEqual(result["audioSha256"], self.audio_sha)
        self.assertTrue(result["videoCodecCopied"])
        self.assertTrue((self.video_root / (self.video_name[:-4] + "-soundtest-r1.mp4")).is_file())
        self.assertEqual((self.video_root / self.video_name).read_bytes(), self.video_bytes)
        with self.assertRaisesRegex(ValueError, "overwrite"):
            render_meme_sound_preview(
                self.root, source_file_name=self.video_name, source_sha256=self.video_sha,
                audio_file_name=self.audio_name, audio_sha256=self.audio_sha,
                output_file_name=self.video_name[:-4] + "-soundtest-r1.mp4",
            )

    @patch("app.meme_audio_preview.subprocess.run")
    @patch("app.meme_audio_preview._probe")
    def test_end_aligned_tail_uses_exact_duration_minus_video_without_loop_or_fade(self, probe, run):
        """15.581s audio ending on a 7.132125s video starts at 8.448875s."""
        video = {
            "streams": [{"codec_type": "video", "codec_name": "h264",
                         "width": 1080, "height": 1080}],
            "format": {"duration": "7.132125"},
        }
        sound = {
            "streams": [{"codec_type": "audio", "codec_name": "aac"}],
            "format": {"duration": "15.581"},
        }
        output = {
            "streams": [
                {"codec_type": "video", "codec_name": "h264",
                 "width": 1080, "height": 1080},
                {"codec_type": "audio", "codec_name": "aac"},
            ], "format": {"duration": "7.132125"},
        }
        def fake_probe(path):
            if path.name == self.video_name:
                return video
            if path.name == self.audio_name:
                return sound
            return output
        def fake_ffmpeg(cmd, **kwargs):
            self.assertIn("-y", cmd)
            self.assertNotIn("-stream_loop", cmd)
            self.assertIn("-ss", cmd)
            self.assertEqual(cmd[cmd.index("-ss") + 1], "8.449")
            self.assertLess(cmd.index("-ss"), cmd.index("-i", cmd.index("-ss")))
            self.assertEqual(cmd[cmd.index("-c:v") + 1], "copy")
            self.assertNotIn("afade", cmd[cmd.index("-af") + 1])
            Path(cmd[-1]).write_bytes(b"end-aligned soundtest" * 220)
        probe.side_effect = fake_probe
        run.side_effect = fake_ffmpeg
        soundtest = self.video_name[:-4] + "-soundtest-r2.mp4"
        result = render_meme_sound_preview(
            self.root,
            source_file_name=self.video_name, source_sha256=self.video_sha,
            audio_file_name=self.audio_name, audio_sha256=self.audio_sha,
            output_file_name=soundtest, alignment_mode="END_ALIGNED",
        )
        self.assertEqual(result["alignmentMode"], "END_ALIGNED")
        self.assertAlmostEqual(result["startSeconds"], 8.448875, places=6)
        self.assertAlmostEqual(result["audioEndSeconds"], 15.581, places=4)
        self.assertTrue(result["audioEndedWithVideo"])
        self.assertFalse(result["audioFadedAtEnd"])
        self.assertTrue(result["videoCodecCopied"])
        self.assertEqual((self.video_root / self.video_name).read_bytes(),
                         self.video_bytes)
        self.assertTrue((self.video_root / soundtest).exists())
        with self.assertRaisesRegex(ValueError, "overwrite"):
            render_meme_sound_preview(
                self.root, source_file_name=self.video_name,
                source_sha256=self.video_sha, audio_file_name=self.audio_name,
                audio_sha256=self.audio_sha, output_file_name=soundtest,
                alignment_mode="END_ALIGNED",
            )

    @patch("app.meme_audio_preview._probe")
    def test_end_alignment_rejects_short_audio_manual_offset_and_old_filename(self, probe):
        video = {
            "streams": [{"codec_type": "video", "codec_name": "h264",
                         "width": 1080, "height": 1080}],
            "format": {"duration": "7.132125"},
        }
        audio = {
            "streams": [{"codec_type": "audio", "codec_name": "aac"}],
            "format": {"duration": "5"},
        }
        probe.side_effect = lambda p: video if p.name == self.video_name else audio
        kw = dict(source_file_name=self.video_name,
                  source_sha256=self.video_sha,
                  audio_file_name=self.audio_name,
                  audio_sha256=self.audio_sha,
                  output_file_name=self.video_name[:-4] + "-soundtest-r2.mp4",
                  alignment_mode="END_ALIGNED")
        with self.assertRaisesRegex(ValueError, "shorter than the video"):
            render_meme_sound_preview(self.root, **kw)
        with self.assertRaisesRegex(ValueError, "startSeconds must be zero"):
            render_meme_sound_preview(self.root, start_seconds=1.0, **kw)
        kw["output_file_name"] = self.video_name[:-4] + "-soundtest-r1.mp4"
        with self.assertRaisesRegex(ValueError, "filename"):
            render_meme_sound_preview(self.root, **kw)

    def test_mismatched_hash_and_output_refused_without_files(self):
        data = dict(source_file_name=self.video_name, source_sha256="a" * 64,
                    audio_file_name=self.audio_name, audio_sha256=self.audio_sha,
                    output_file_name=self.video_name[:-4] + "-soundtest-r1.mp4")
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            render_meme_sound_preview(self.root, **data)
        data["source_sha256"] = self.video_sha
        data["output_file_name"] = "../outside.mp4"
        with self.assertRaisesRegex(ValueError, "filename"):
            render_meme_sound_preview(self.root, **data)
        self.assertEqual(list(self.video_root.glob("*soundtest*")), [])


if __name__ == "__main__":
    unittest.main()
