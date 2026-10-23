"""Immutable source video + local audio/video phonk soundtrack tests."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from . import highlight_phonk_custom as phonk


class PhonkOverlayTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "audio" / "phonk").mkdir(parents=True)
        (self.root / "videos").mkdir()
        self.video = self.root / "videos" / "jjk-native.mp4"
        self.song = self.root / "audio" / "phonk" / "ladrao.mp4"
        self.song_audio = self.root / "audio" / "phonk" / "other.mp3"
        self.video.write_bytes(b"a" * 2048)
        self.song.write_bytes(b"b" * 2048)
        self.song_audio.write_bytes(b"c" * 2048)

    def test_inventory_accepts_both_video_and_audio_only_sources(self):
        def fake_probe(p):
            streams = [{"codec_type": "audio", "codec_name": "aac"}]
            if p.suffix == ".mp4":
                streams.insert(0, {"codec_type": "video", "codec_name": "h264"})
            return {"format": {"duration": "85.078"}, "streams": streams}
        with patch.object(phonk, "probe", side_effect=fake_probe):
            out = phonk.list_phonk_assets(self.root)
        self.assertEqual(out["videoCount"], 1)
        self.assertEqual(out["audioOnlyCount"], 1)
        self.assertEqual(len(out["files"]), 2)
        self.assertTrue(all("RIGHTS_UNVERIFIED" in x["status"] for x in out["files"]))

    def test_no_arbitrary_paths_or_symlinks_or_overwrites(self):
        directory = self.root / "audio" / "phonk"
        for name in ("../ladrao.mp4", "/tmp/ladrao.mp4", "sub/ladrao.mp4", ".hidden.mp3", "ladrao.exe"):
            with self.assertRaises(ValueError, msg=name):
                phonk.safe_asset(directory, name)
        with self.assertRaises(FileNotFoundError):
            phonk.safe_asset(directory, "not-here.mp4")

    def test_source_preservation_and_audible_bed_filter(self):
        graph = phonk.make_audio_filter(57.683, 33.39, 40.51)
        self.assertIn("[0:a:0]aresample=48000", graph)
        self.assertIn("[native]", graph)
        self.assertIn("loudnorm=I=-14", graph)
        self.assertIn("0.50+0.20", graph)
        self.assertIn("ratio=1.8", graph)
        self.assertIn("[native][ducked]amix=inputs=2", graph)
        self.assertIn("afade=t=out", graph)

    def test_new_dialogue_75_percent_profile_boosts_music_without_changing_r1(self):
        original = phonk.make_audio_filter(57.683, 33.39, 40.51)
        louder = phonk.make_audio_filter(
            57.683, 33.39, 40.51, "DIALOGUE_75_PERCENT"
        )
        self.assertIn("0.50+0.20", original)
        self.assertIn("-0.14*max", original)
        self.assertIn("ratio=1.8", original)
        self.assertIn("0.75+0.10", louder)
        self.assertNotIn("-0.14*max", louder)
        self.assertIn("ratio=1.1", louder)
        self.assertIn("threshold=0.40", louder)
        self.assertIn("[native][ducked]amix=inputs=2", louder)
        self.assertIn("loudnorm=I=-14", louder)
        self.assertIn("alimiter=limit=0.82", louder)
        with self.assertRaisesRegex(ValueError, "mixing profile"):
            phonk.make_audio_filter(57.683, 33.39, 40.51, "UNSUPPORTED")

    def test_r2_output_must_be_new_immutable_revision(self):
        args = dict(
            root=self.root, source_file_name="jjk-native.mp4",
            source_sha256=phonk.sha256(self.video),
            phonk_file_name="ladrao.mp4",
            phonk_sha256=phonk.sha256(self.song),
            start_seconds=0, fight_start_seconds=33,
            fight_end_seconds=40, mix_profile="DIALOGUE_75_PERCENT",
        )
        with self.assertRaisesRegex(ValueError, "Output"):
            phonk.render_phonk_overlay(
                **args, output_file_name="out-phonk-r1-review.mp4"
            )
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            phonk.render_phonk_overlay(
                **dict(args, source_sha256="0" * 64),
                output_file_name="out-phonk-r2-review.mp4",
            )
        with self.assertRaisesRegex(ValueError, "mixing profile"):
            phonk.render_phonk_overlay(
                **dict(args, mix_profile="UNSUPPORTED"),
                output_file_name="out-phonk-r2-review.mp4",
            )

    def test_requires_actual_master_and_song_shas_and_safe_output(self):
        with self.assertRaisesRegex(ValueError, "SHA256"):
            phonk.render_phonk_overlay(
                self.root, source_file_name="jjk-native.mp4", source_sha256="not-sha",
                phonk_file_name="ladrao.mp4", phonk_sha256=phonk.sha256(self.song),
                output_file_name="out-phonk-r1-review.mp4", start_seconds=0,
                fight_start_seconds=33, fight_end_seconds=40,
            )
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            phonk.render_phonk_overlay(
                self.root, source_file_name="jjk-native.mp4", source_sha256="0" * 64,
                phonk_file_name="ladrao.mp4", phonk_sha256=phonk.sha256(self.song),
                output_file_name="out-phonk-r1-review.mp4", start_seconds=0,
                fight_start_seconds=33, fight_end_seconds=40,
            )
        with self.assertRaisesRegex(ValueError, "Output"):
            phonk.render_phonk_overlay(
                self.root, source_file_name="jjk-native.mp4", source_sha256=phonk.sha256(self.video),
                phonk_file_name="ladrao.mp4", phonk_sha256=phonk.sha256(self.song),
                output_file_name="../../old-approved.mp4", start_seconds=0,
                fight_start_seconds=33, fight_end_seconds=40,
            )


if __name__ == "__main__":
    unittest.main()
