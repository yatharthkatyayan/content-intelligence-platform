"""Regression checks for immutable SHA/pixel-identified V2 image source importer."""
from pathlib import Path
import json
import tempfile
import unittest

from PIL import Image
from app import forest_v2_scenic_assets as v2


class V2ScenicSourceTests(unittest.TestCase):
    def test_three_manifest_sources_and_pixel_roles(self):
        items = v2.manifest_items()
        self.assertEqual([x["name"] for x in items], [
            "mountains_far_complete_v2.png",
            "forest_mid_complete_v2.png",
            "terrain_underlay_complete_v2.png"])
        self.assertEqual([x["mode"] for x in items], ["RGBA", "RGBA", "RGB"])
        self.assertEqual(len(set(x["pixelSHA256"] for x in items)), 3)

    def test_wrong_pixel_source_is_not_falsely_imported(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ChatGPT Image.png"
            Image.new("RGBA", (1672, 941), (0, 200, 0, 255)).save(p)
            self.assertIsNone(v2.identify(p, v2.manifest_items()))
            self.assertEqual(v2.verified_installed(Path(d))["status"], "INCOMPLETE")

    def test_cannot_overwrite_existing_owner_generated_asset(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "v2.png"
            original = b"original-owner-content"
            p.write_bytes(original)
            import hashlib
            with self.assertRaises(FileExistsError):
                v2._copy_immutable(p, p, hashlib.sha256(b"different").hexdigest())
            self.assertEqual(p.read_bytes(), original)

    def test_discovery_no_matching_sources_is_explicitly_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            import os
            from unittest.mock import patch
            with patch.dict(os.environ, {"MEDIA_ROOT": d}):
                with patch.object(v2, "DOWNLOADS", Path(d) / "nothing"):
                    state, paths = v2.discover()
                    self.assertEqual(state["status"], "INCOMPLETE")
                    self.assertEqual(state["expectedAssets"], 3)
                    self.assertEqual(len(state["missingAssets"]), 3)
                    self.assertEqual(paths, {})


if __name__ == "__main__":
    unittest.main()
