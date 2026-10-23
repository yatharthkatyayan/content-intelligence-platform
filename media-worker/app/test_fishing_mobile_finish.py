"""Regression checks for first Fishing viral-hook HD mobile grade."""
import unittest

from .main import (
    PICTURE_GRADE_FILTERS,
    CREATIVE_RENDER_PROFILES,
    _picture_grade_source_prefix,
)


class FishingMobileFinishTests(unittest.TestCase):
    def test_hook_cleanup_grade_is_neither_raw_nor_anime_bold(self):
        grade = PICTURE_GRADE_FILTERS["FISHING_HOOK_HD"]
        self.assertIn("hqdn3d=", grade)
        self.assertIn("curves=", grade)
        self.assertIn("unsharp=", grade)
        self.assertNotEqual(grade, PICTURE_GRADE_FILTERS["PREMIUM_SDR_BOLD"])
        graph, source = _picture_grade_source_prefix("FISHING_HOOK_HD")
        self.assertIn("hqdn3d", graph)
        self.assertEqual(source, "[graded_source]")

    def test_hook_fullbleed_grade_removes_known_source_letterbox(self):
        grade = PICTURE_GRADE_FILTERS["FISHING_CLEAVER_FULLBLEED_HD"]
        self.assertTrue(grade.startswith("crop=iw:"))
        self.assertIn("hqdn3d=", grade)
        self.assertIn("unsharp=", grade)

    def test_fishing_safe_mobile_profile_preserves_exact_1080_portrait(self):
        p = CREATIVE_RENDER_PROFILES["FISHING_VERTICAL_1080_HD_SAFE"]
        self.assertEqual((p["width"], p["height"]), (1080, 1920))
        self.assertEqual(p["finishFilter"], "cas=strength=0.12,format=yuv420p")

    def test_fullbleed_hook_hides_original_hard_black_bars(self):
        filtergraph = PICTURE_GRADE_FILTERS["FISHING_HOOK_HD_FULLBLEED"]
        self.assertIn("crop=iw:trunc(ih*0.70/2)*2", filtergraph)
        self.assertIn("hqdn3d=", filtergraph)
        self.assertIn("curves=", filtergraph)
        graph, label = _picture_grade_source_prefix("FISHING_HOOK_HD_FULLBLEED")
        self.assertIn("crop=iw:", graph)
        self.assertEqual("[graded_source]", label)

    def test_mobile_hd_is_native_portrait_and_sharpens_after_crop(self):
        profile = CREATIVE_RENDER_PROFILES["FISHING_VERTICAL_1080_HD"]
        self.assertEqual((profile["width"], profile["height"]), (1080, 1920))
        self.assertIn("cas=strength=0.12", profile["finishFilter"])
        self.assertEqual(
            CREATIVE_RENDER_PROFILES["STANDARD_1080"]["finishFilter"], None
        )


if __name__ == "__main__":
    unittest.main()
