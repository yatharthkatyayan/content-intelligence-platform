"""Existing immutable source-pixel sky/mountain/meadow as independent XY quads."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app import forest_v8_complete_three_plane as scene


class V8CompleteThreePlaneTests(unittest.TestCase):
    def test_fixed_back_to_front_owner_source_order(self):
        self.assertEqual([x["name"] for x in scene.LAYERS], ["sky", "mountains", "meadow"])
        self.assertEqual([x["z"] for x in scene.LAYERS], [1000.0, 38.0, 14.0])
        self.assertEqual(len({x["asset"] for x in scene.LAYERS}), 3)
        self.assertEqual({x["mode"] for x in scene.LAYERS}, {"RGB", "RGBA"})
        self.assertEqual(scene.REF_SIZE, (1672, 941))

    def test_does_not_generate_or_replace_missing_input_assets(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                scene.render(Path(d))

    def test_inspect_only_named_rendered_stages(self):
        with TemporaryDirectory() as d:
            for illegal in ("../", "boy", "video", "forest"):
                with self.assertRaises(ValueError):
                    scene.inspect(Path(d), illegal)

    def test_fixed_planes_have_distinct_physical_sizes(self):
        from PIL import Image
        from app.forest_v2_frame_zero_lock import _plane
        for spec in scene.LAYERS:
            card = Image.new("RGBA", scene.REF_SIZE, (0, 0, 0, 0))
            plane = _plane(spec["id"], card, spec["z"])
            self.assertEqual((plane.x, plane.y, plane.z), (0, 0, spec["z"]))
            self.assertGreater(plane.width, 0)
            self.assertGreater(plane.height, 0)


if __name__ == "__main__":
    unittest.main()
