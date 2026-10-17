import tempfile
import unittest
from pathlib import Path

from .recap_branding import (
    CHANNEL_TITLE, INTRO_SECONDS, MAX_PARTS, RECAP_TITLE,
    render_recap_brand_ass,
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

    def test_invalid_part_values_rejected_before_disk_write(self):
        for bad in (-1, 0, 7, "4", True, 4.0, None):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "identity.ass"
                with self.assertRaises(ValueError):
                    render_recap_brand_ass(bad, path)
                self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
