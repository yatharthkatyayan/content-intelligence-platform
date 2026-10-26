"""Visual-fit experiments preserve frozen Z/camera and never auto-approve."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from app import forest_v2_visual_fit as fit
from app import forest_approach_b_camera_v1 as v1


class ForestVisualFitTests(unittest.TestCase):
    def test_three_named_pinned_options(self):
        self.assertEqual(set(fit.PRESETS), {"tree-gentle", "tree-wide", "tree-rock"})
        self.assertNotIn("rock_cluster_right", {k for p in fit.PRESETS.values() for k in p})
        self.assertNotIn("walking_boy", {k for p in fit.PRESETS.values() for k in p})

    def test_visual_pixel_offsets_hold_depth_and_source(self):
        p = v1.Prop("olive_left_frame", "tree_olive_hero", 3.4, -1.2, .31, 1.48, 1.61,
                    Image.new("RGBA", (6, 4), (1, 2, 3, 255)))
        spec = fit.PRESETS["tree-gentle"]["olive_left_frame"]
        new = fit._adjust(p, spec)
        self.assertEqual(new.id, p.id)
        self.assertEqual(new.asset, p.asset)
        self.assertEqual(new.z, p.z)
        self.assertIs(new.rgba, p.rgba)
        self.assertAlmostEqual(new.x-p.x, spec["dxPx"]*p.z/v1.FOCAL_REF)
        self.assertAlmostEqual(new.y-p.y, -spec["dyPx"]*p.z/v1.FOCAL_REF)
        self.assertAlmostEqual(new.width/p.width, spec["widthRatio"])
        self.assertAlmostEqual(new.height/p.height, spec["heightRatio"])

    def test_unsafe_unbounded_pose_rejected(self):
        p = v1.Prop("left", "tree", 3, 0, 0, 1, 1, Image.new("RGBA", (1, 1)))
        for spec in (
            {"dxPx": 100, "dyPx": 0, "widthRatio": 1, "heightRatio": 1},
            {"dxPx": 0, "dyPx": 0, "widthRatio": 1.5, "heightRatio": 1},
            {"dxPx": 0, "dyPx": 0, "widthRatio": 1, "heightRatio": 1.2},
        ):
            with self.assertRaises(ValueError):
                fit._adjust(p, spec)

    def test_does_not_claim_completed_or_render_without_original(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((ValueError, OSError, KeyError)):
                fit.propose(Path(d))
            with self.assertRaises((ValueError, OSError, KeyError)):
                fit.replay_verify(Path(d))

    def test_reference_pair_has_same_native_resolution(self):
        src = Image.new("RGB", (40, 20), (100, 180, 200))
        target = Image.new("RGB", (40, 20), (170, 190, 200))
        side = fit._compare(src, target, "tree-gentle")
        self.assertEqual(side.size, (80, 60))
        self.assertEqual(side.getpixel((3, 43)), (100, 180, 200))
        self.assertEqual(side.getpixel((43, 43)), (170, 190, 200))


if __name__ == "__main__":
    unittest.main()
