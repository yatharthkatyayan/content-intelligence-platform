import unittest

from app.anime_shot_analyzer import _choose_edit, _merge_short_ranges


class AnimeShotAnalyzerTest(unittest.TestCase):

    def test_single_left_face_selects_portrait_left(self):
        framing, motion, count, focus_x, _ = _choose_edit(
            [[50, 20, 250, 300, 0.95]],
            1000,
            2.0,
        )
        self.assertEqual("PORTRAIT_LEFT", framing)
        self.assertEqual("STATIC", motion)
        self.assertEqual(1, count)
        self.assertLess(focus_x, 0.4)

    def test_two_widely_separated_faces_create_editorial_pan(self):
        framing, motion, count, _, _ = _choose_edit(
            [
                [50, 20, 300, 400, 0.98],
                [760, 30, 940, 390, 0.90],
            ],
            1000,
            2.5,
        )
        self.assertEqual("PORTRAIT_CENTER", framing)
        self.assertEqual("PAN_RIGHT", motion)
        self.assertEqual(2, count)

    def test_short_detected_ranges_are_merged(self):
        merged = _merge_short_ranges([
            (10.0, 10.3),
            (10.3, 12.0),
            (12.0, 14.0),
        ])
        self.assertEqual((10.0, 12.0), merged[0])


if __name__ == "__main__":
    unittest.main()
