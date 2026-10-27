"""Existing R3 baseline is immutable; only two fixed source rock poses allowed."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from app import forest_v8_complete_three_plane as v8

class RockPoseTests(unittest.TestCase):
    def test_pinned_background_and_two_existing_sources(self):
        self.assertEqual(len(v8.ROCKS),2)
        self.assertEqual(set(v8.ROCKS),{"rocks_left","rocks_right"})
        for source in v8.ROCKS.values():
            self.assertEqual(len(source["sha"]), 64)
            self.assertEqual(set(source["sha"]) - set("0123456789abcdef"), set())
        self.assertEqual(len(v8.APPROVED_R3_SHA),64)
        self.assertEqual(v8.CAMERA, v8.v1.Camera(0,0,0))
        self.assertEqual(v8.ROCK_SCHEMA,"V8_APPROVED_R3_PLUS_2_COMPLETE_ROCK_XY_PROPS_V1")

    def test_no_missing_sources_or_arbitrary_assets(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):
                v8.render_rock_poses(root, {"revision":"r4-rocks-a1","rocks":[
                    {"id":"rocks_left","screenX":70,"screenY":520,"scale":0.42,"z":2.6},
                    {"id":"rocks_right","screenX":1170,"screenY":565,"scale":0.33,"z":2.7},
                ]})
            for revision in ("../escape", "r3", "r4../", "r4-a/b"):
                with self.assertRaises(ValueError):
                    v8.inspect_rock_poses(root, revision)
            with self.assertRaises(ValueError):
                v8.render_rock_poses(root, {"revision":"r4-rocks-a1","rocks":[
                    {"id":"wrong","screenX":70,"screenY":520,"scale":0.42,"z":2.6},
                    {"id":"rocks_right","screenX":1170,"screenY":565,"scale":0.33,"z":2.7},
                ]})

if __name__ == "__main__":
    unittest.main()
