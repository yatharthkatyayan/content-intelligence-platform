import unittest
from types import SimpleNamespace
from app.cc_alignment_cues import clean_dub_caption, select_caption_candidate_segments


class CaptionCandidateTest(unittest.TestCase):
    def test_speaker_tags_and_sound_effects_never_enter_alignment(self):
        self.assertEqual("Guilty!", clean_dub_caption("[JUDGEMAN] Guilty!"))
        self.assertEqual("I'm not going to deny it.", clean_dub_caption("[YUJI] I'm not going to deny it."))
        self.assertEqual("", clean_dub_caption("[♪ music playing]"))
        self.assertEqual("", clean_dub_caption("[gasps]"))

    def test_only_complete_original_source_cues_are_passed_as_hints(self):
        cues = [
            SimpleNamespace(startTimeSeconds=345.8, endTimeSeconds=348.4, text="[YUJI] One, if the evidence..."),
            SimpleNamespace(startTimeSeconds=349.0, endTimeSeconds=353.0, text="I need to deny it."),
            SimpleNamespace(startTimeSeconds=353.3, endTimeSeconds=355.0, text="[panting]"),
            SimpleNamespace(startTimeSeconds=374.0, endTimeSeconds=375.2, text="Outside the window"),
        ]
        chosen, skipped = select_caption_candidate_segments(cues, 345.0, 375.0)
        self.assertEqual(2, len(chosen))
        self.assertEqual("One, if the evidence...", chosen[0]["text"])
        self.assertAlmostEqual(.8, chosen[0]["start"])
        self.assertEqual(["non_speech", "partial_window_cue"],
                         [x["reason"] for x in skipped])
        self.assertTrue(all(c["start"] >= 0 and c["end"] <= 30 for c in chosen))

    def test_no_automatic_subtitle_timestamps_for_word_level(self):
        cues = [SimpleNamespace(startTimeSeconds=347, endTimeSeconds=349, text="some spoken words")]
        result, _ = select_caption_candidate_segments(cues, 345, 355)
        self.assertEqual([{"start": 2.0, "end": 4.0, "text": "some spoken words"}], result)
        self.assertNotIn("wordStartTimeSeconds", result[0])

    def test_opt_in_cue_end_slack_expands_acoustic_search_only(self):
        cues = [
            SimpleNamespace(startTimeSeconds=346.096, endTimeSeconds=348.347,
                            text="[YUJI] One, if that evidence doesn't prove I entered"),
            SimpleNamespace(startTimeSeconds=348.389, endTimeSeconds=349.641,
                            text="the pachinko parlor"),
        ]
        strict, _ = select_caption_candidate_segments(cues, 345.9, 349.0)
        relaxed, skipped = select_caption_candidate_segments(
            cues, 345.9, 349.0, cue_end_slack_seconds=0.9,
        )
        self.assertEqual(1, len(strict))
        self.assertEqual(1, len(relaxed))
        self.assertAlmostEqual(348.347 - 345.9, strict[0]["end"])
        self.assertEqual(3.1, relaxed[0]["end"])  # Never beyond audio clip.
        self.assertEqual(strict[0]["start"], relaxed[0]["start"])
        self.assertEqual(strict[0]["text"], relaxed[0]["text"])
        self.assertEqual("partial_window_cue", skipped[0]["reason"])
        for bad in (-0.01, 1.26, float("nan")):
            with self.subTest(slack=bad), self.assertRaises(ValueError):
                select_caption_candidate_segments(
                    cues, 345.9, 349.0, cue_end_slack_seconds=bad,
                )

class PinnedSeason2CcTest(unittest.TestCase):
    def test_local_original_dub_candidate_requires_exact_file_identity(self):
        import hashlib
        import tempfile
        from pathlib import Path
        from app.cc_alignment_cues import load_pinned_jjk_season2_cc
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "cc" / "jjk" / "S02" / "05.srt"
            file.parent.mkdir(parents=True)
            file.write_text("1\\n00:13:09,430 --> 00:13:12,550\\nMy granddaughter was nearly killed!\\n", encoding="utf-8")
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            self.assertIn("granddaughter", load_pinned_jjk_season2_cc(root, "S02/05.srt", digest))
            for bad_path in ("../05.srt", "S03/05.srt", "S02/../../05.srt", "S02/05.mp4"):
                with self.subTest(path=bad_path), self.assertRaises(ValueError):
                    load_pinned_jjk_season2_cc(root, bad_path, digest)
            with self.assertRaises(ValueError):
                load_pinned_jjk_season2_cc(root, "S02/05.srt", "0" * 64)
            file.write_text("some other edit", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_pinned_jjk_season2_cc(root, "S02/05.srt", digest)


if __name__ == "__main__":
    unittest.main()
