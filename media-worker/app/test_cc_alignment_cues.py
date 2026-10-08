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


if __name__ == "__main__":
    unittest.main()
