import tempfile
import unittest
from pathlib import Path

from .recap_branding import (
    CHANNEL_TITLE, INTRO_SECONDS, MAX_PARTS, RECAP_TITLE,
    render_recap_brand_ass,
    render_episode_recap_brand_ass,
    render_highlight_brand_ass,
)


class RecapBrandingTests(unittest.TestCase):
    def test_sequential_six_part_headers_remain_white_and_without_backing(self):
        for part in range(1, 7):
            with self.subTest(part=part), tempfile.TemporaryDirectory() as folder:
                path = render_recap_brand_ass(part, Path(folder) / "identity.ass")
                script = path.read_text(encoding="utf-8")
                self.assertIn("PlayResX: 1080", script)
                self.assertIn("PlayResY: 1080", script)
                self.assertIn(RECAP_TITLE, script)
                self.assertIn(f"PART {part} / {MAX_PARTS}", script)
                self.assertIn("&H00FFFFFF", script)
                self.assertNotIn("drawbox", script)
                self.assertNotIn("BorderStyle, 3", script)
                self.assertIn("0:03:00.00,RecapName", script)
                self.assertIn("0:03:00.00,RecapPart", script)

    def test_aml_monogram_animation_lasts_3point5_seconds_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = render_recap_brand_ass(4, Path(folder) / "intro.ass")
            script = path.read_text(encoding="utf-8")
            self.assertEqual(INTRO_SECONDS, 3.5)
            self.assertEqual(script.count("0:00:03.50,AML"), 2)
            self.assertIn("◆ AML", script)
            self.assertIn(CHANNEL_TITLE, script)
            self.assertIn(r"\move(", script)
            self.assertIn(r"\fad(250,400)", script)
            self.assertNotIn("0:03:00.00,AML", script)

    def test_new_episode_aml_is_small_persistent_top_right_not_centered(self):
        with tempfile.TemporaryDirectory() as folder:
            p = render_episode_recap_brand_ass(
                1, 4, "JJK RECAP", Path(folder) / "s2e1.ass"
            )
            script = p.read_text(encoding="utf-8")
            self.assertIn("JJK RECAP", script)
            self.assertIn("PART 1 / 4", script)
            self.assertIn(r"\an9\pos(1052,24)", script)
            self.assertIn(r"\an9\pos(1052,59)", script)
            self.assertEqual(script.count("0:03:00.00,AML"), 2)
            self.assertNotIn(r"\pos(540,475)", script)
            self.assertNotIn(r"\pos(540,556)", script)
            self.assertNotIn(r"\move(", script)
            self.assertIn("Style: AMLMark,DejaVu Sans,27", script)
            self.assertIn("Style: AMLTitle,DejaVu Sans,17", script)
            self.assertNotIn("drawbox", script)
            self.assertIn("0:03:00.00,RecapName", script)

    def test_standalone_highlight_same_top_right_no_part_or_intro(self):
        with tempfile.TemporaryDirectory() as folder:
            p = render_highlight_brand_ass(Path(folder) / "highlight.ass")
            script = p.read_text(encoding="utf-8")
            self.assertEqual(script.count("0:03:00.00,AML"), 2)
            self.assertIn(r"\an9\pos(1052,24)", script)
            self.assertIn(r"\an9\pos(1052,59)", script)
            self.assertIn(CHANNEL_TITLE, script)
            self.assertNotIn("RecapPart", script)
            self.assertNotIn("RecapName", script)
            self.assertNotIn(r"\pos(540,", script)
            self.assertNotIn("drawbox", script)

    def test_cinematic_source_hook_keeps_part_header_without_center_animation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = render_episode_recap_brand_ass(
                3, 4, "JJK RECAP", Path(folder) / "quiet-cinematic-hook.ass",
                include_center_ident=False,
            )
            script = path.read_text(encoding="utf-8")
            self.assertIn("JJK RECAP", script)
            self.assertIn("PART 3 / 4", script)
            self.assertIn("0:03:00.00,RecapName", script)
            self.assertIn("0:03:00.00,RecapPart", script)
            self.assertNotIn("0:03:00.00,AMLMark", script)
            self.assertNotIn("0:03:00.00,AMLTitle", script)
            self.assertNotIn(r"\pos(540,475)", script)
            self.assertNotIn(r"\pos(540,556)", script)
            # Existing caption/shadows and fixed top-left text stay readable.
            self.assertIn(r"\pos(28,24)", script)
            self.assertIn(r"\pos(28,63)", script)

    def test_center_ident_default_preserves_archived_four_part_branding(self):
        with tempfile.TemporaryDirectory() as folder:
            script = render_episode_recap_brand_ass(
                3, 4, "JJK RECAP", Path(folder) / "legacy.ass",
            ).read_text(encoding="utf-8")
            self.assertEqual(script.count("0:03:00.00,AML"), 2)

    def test_new_episode_branding_validates_safe_title_and_part_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "brand.ass"
            for part, total, title in [
                (0, 4, "JJK RECAP"), (5, 4, "JJK RECAP"),
                (1, 1, "JJK RECAP"), (1, 13, "JJK RECAP"),
                (1, 4, r"BAD{\\p1}"),
                (1, 4, "Gojo recap"), (1, 4, "JJK/RECAP"),
            ]:
                with self.subTest(part=part, total=total, title=title):
                    with self.assertRaises(ValueError):
                        render_episode_recap_brand_ass(part,total,title,path)
                    self.assertFalse(path.exists())
            render_episode_recap_brand_ass(12,12,"JJK RECAP",path)
            self.assertIn("PART 12 / 12",path.read_text())

    def test_invalid_part_values_rejected_before_disk_write(self):
        for bad in (-1, 0, 7, "4", True, 4.0, None):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "identity.ass"
                with self.assertRaises(ValueError):
                    render_recap_brand_ass(bad, path)
                self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
