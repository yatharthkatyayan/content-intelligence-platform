"""Four deterministic camera poses, no final-video or 6DOF coverage claims."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from app import forest_v2_visual_flight_preflight as flight


class ForestV2FlightQATests(unittest.TestCase):
    def test_fixed_labels_and_monotone_camera_travel(self):
        self.assertEqual(list(flight.LABEL_TIMES), ["opening", "near", "middle", "late"])
        self.assertEqual(sorted(flight.LABEL_TIMES.values()), list(flight.LABEL_TIMES.values()))
        self.assertEqual((flight.WIDTH, flight.HEIGHT), (1280, 720))

    def test_missing_derived_gold_scene_blocks_render(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((OSError, ValueError, KeyError)):
                flight.render(Path(d))
            with self.assertRaises((OSError, ValueError, KeyError)):
                flight.verify(Path(d))

    def test_no_arbitrary_label_inspection(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                flight.inspect(Path(d), "../other")
            with self.assertRaises(ValueError):
                flight.inspect(Path(d), "tree-wide")


if __name__ == "__main__":
    unittest.main()
