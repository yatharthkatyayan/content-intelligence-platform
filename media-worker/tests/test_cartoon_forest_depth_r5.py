"""Regression tests for the fixed-world forest camera."""
import dataclasses
import unittest

from app import cartoon_forest_depth_r5 as world
from app import cartoon_forest_multilevel as sources


class FixedForestTests(unittest.TestCase):
    def test_fixed_geometry(self):
        self.assertEqual(sources.sha(sources.BUNDLED), sources.ATLAS_SHA)
        props = world.stage()
        forms = world.mountains()
        world.validate_world(props, forms)
        self.assertEqual(len(props), len({p.id for p in props}))
        self.assertTrue(all(p.y == 0 for p in props))
        self.assertFalse(hasattr(props[0], "bob"))
        with self.assertRaises(dataclasses.FrozenInstanceError):
            props[0].x = 25

    def test_camera_and_projection(self):
        positions = [world.camera(n * world.SECONDS / 100) for n in range(101)]
        self.assertTrue(all(a.z < b.z for a, b in zip(positions, positions[1:])))
        self.assertLess(world.camera(0).z, world.GATE_Z)
        self.assertGreater(world.camera(8).z, world.GATE_Z)
        char = next(p for p in world.stage() if p.asset == "walk_boy")
        foot = world.project(char.x, 0, char.z, world.camera(0))
        top = world.project(char.x, char.height, char.z, world.camera(0))
        self.assertAlmostEqual(foot[1] - top[1], world.FOCAL * char.height/char.z)

    def test_render_frames_show_distinct_volumes(self):
        images = sources.load_assets(sources.BUNDLED)
        first, one = world.draw_frame(0.1, images)
        last, two = world.draw_frame(8.9, images)
        self.assertEqual(first.size, (world.W, world.H))
        self.assertNotEqual(first.tobytes(), last.tobytes())
        self.assertIn("woodland-walker-fixed", one)
        self.assertIn("grove-quiet-character", two)


if __name__ == "__main__":
    unittest.main()
